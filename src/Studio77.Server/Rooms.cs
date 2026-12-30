using System.Security.Cryptography;
using Microsoft.AspNetCore.SignalR;
using Studio77.Domain;

namespace Studio77.Server;

public sealed record Timing(int QuestionSeconds = 35, int RevealSeconds = 15, int WelcomeSeconds = 0);
public sealed record Player(Guid Id, string Name, string Avatar, int Score, bool Connected, int? Award = null);
public sealed record State(string Code, string Phase, Player[] Players, Guid? Me, bool Host, Guid? QuestionId,
    string? Kind, DateTimeOffset? Deadline, AnswerReceipt? Receipt, int? CorrectAnswer, Guid[] Winners,
    int Number, int Count, string Prompt, string[] Options, string? Image, int QuestionSeconds, string? Explanation,
    string? Reaction, string? NextKind = null, string? Memory = null, int ActNumber = 0, int[]? Votes = null, bool FullShow = false, ShowInfo? Special = null);
public sealed record Session(string Code, string Key, State State);

public sealed class Rooms(TimeProvider clock, Timing timing, Question[] questions, Question[]? encore = null,
    ScheduledAct? firstAct = null, ScheduledAct? secondAct = null, ScheduledAct? thirdAct = null,
    ScheduledAct? fourthAct = null)
{
    public bool Cloud { get; init; }

    private readonly Queue<DateTimeOffset> _created = new();
    private readonly Dictionary<string, Room> _rooms = [];
    private readonly Dictionary<string, Member> _connections = [];

    public int? CurrentIntro(Guid questionId)
    {
        lock (this)
        {
            var now = clock.GetUtcNow();
            return _rooms.Values.FirstOrDefault(room =>
                room.QuestionId == questionId && room.Deadline > now)?.IntroNumber;
        }
    }

    public Special[] Specials { get; init; } = [];

    public Session CreateSpecial(string connection, string id)
    {
        var show = Specials.SingleOrDefault(x => x.Info.Id == id)
            ?? throw new HubException("Programmet finns inte.");
        var first = show.Acts[0];
        return CreateRoom(connection, first.Questions, first, show.Acts[1..], show.Info);
    }

    public bool HasShow => firstAct is not null && secondAct is not null && thirdAct is not null && fourthAct is not null;

    public long ServerTime() => clock.GetUtcNow().ToUnixTimeMilliseconds();

    public Session Create(string connection) => CreateRoom(connection, questions);

    public Session CreateFirstAct(string connection) => CreateAct(connection, firstAct);

    public Session CreateSecondAct(string connection) => CreateAct(connection, secondAct);

    public Session CreateThirdAct(string connection) => CreateAct(connection, thirdAct);

    public Session CreateFourthAct(string connection) => CreateAct(connection, fourthAct);

    public Session CreateShow(string connection)
    {
        if (firstAct is null || secondAct is null || thirdAct is null || fourthAct is null)
            throw new HubException("Hela kvällen är inte tillgänglig.");

        return CreateRoom(connection, firstAct.Questions, firstAct, [secondAct, thirdAct, fourthAct]);
    }

    private Session CreateAct(string connection, ScheduledAct? act) =>
        CreateRoom(connection, act?.Questions ?? throw new HubException("Akten är inte tillgänglig."), act);

    public Session CreateEncore(string connection) =>
        CreateRoom(connection, encore ?? throw new HubException("Extranumret är inte tillgängligt."));

    private Session CreateRoom(string connection, Question[] episode, ScheduledAct? schedule = null,
        ScheduledAct[]? remaining = null, ShowInfo? special = null)
    {
        EnsureFree(connection);
        // ShowHub.Run holds the room lock from Tick through admission and registration.
        if (Cloud)
        {
            if (_rooms.Count >= 4)
                throw new HubException("Alla fyra spelrum är upptagna. Försök igen senare.");

            var cutoff = clock.GetUtcNow().AddMinutes(-10);
            while (_created.TryPeek(out var oldest) && oldest <= cutoff)
                _created.Dequeue();
            if (_created.Count >= 8)
                throw new HubException("För många spelrum har skapats. Försök igen senare.");
        }

        string code;
        do
        {
            code = RandomNumberGenerator.GetInt32(100000, 1000000).ToString();
        } while (_rooms.ContainsKey(code));

        var room = new Room(code, episode, timing, schedule, remaining, special);
        _rooms.Add(code, room);
        var session = Connect(connection, new Member(room, null, "", ""));
        if (Cloud) _created.Enqueue(clock.GetUtcNow());
        return session;
    }

    public Session Join(string connection, string code, string name, string avatar)
    {
        EnsureFree(connection);
        var room = Find(code);
        if (room.Board is not null || room.Members.Count > room.Capacity || string.IsNullOrWhiteSpace(name) || name.Length > 24 ||
            string.IsNullOrWhiteSpace(avatar) || avatar.Length > 32)
        {
            throw new HubException("Rummet är fullt eller uppgifterna är ogiltiga.");
        }

        name = name.Trim().Normalize();
        if (room.Capacity > 2 && room.Players.Any(p => string.Equals(p.Name, name, StringComparison.OrdinalIgnoreCase)))
        {
            throw new HubException("Namnet används redan. Välj ett annat namn.");
        }

        return Connect(connection, new Member(room, Guid.NewGuid(), name, avatar.Trim()));
    }

    public bool ReleaseSeat(string connection, Guid playerId)
    {
        var host = Current(connection);
        var room = host.Room;
        if (host.Id.HasValue || room.Board is not null)
            throw new HubException("Bara värden kan frigöra platser före start.");

        var player = room.Players.SingleOrDefault(p => p.Id == playerId);
        if (player is null || player.Connection is not null) return false;

        room.Members.Remove(player);
        room.Dirty = true;
        return true;
    }

    public Session Resume(string connection, string code, string key)
    {
        EnsureFree(connection);
        var member = Find(code).Members.SingleOrDefault(m => m.Key == key)
            ?? throw new HubException("Ogiltig nyckel.");
        if (member.Connection is not null)
        {
            _connections.Remove(member.Connection);
        }

        return Connect(connection, member);
    }

    public void Disconnect(string connection)
    {
        if (_connections.Remove(connection, out var member))
        {
            member.Connection = null;
            member.Room.Dirty = true;
            member.Room.LastDisconnect = clock.GetUtcNow();
        }
    }

    public State Advance(string connection)
    {
        var member = Current(connection);
        var room = member.Room;
        if (!member.Id.HasValue && room.InInterval)
        {
            if (room.Players.Count(p => p.Connection is not null) < 2)
                throw new HubException("Minst två spelare behöver vara anslutna för nästa akt.");
            room.Next(clock.GetUtcNow());
            return Read(connection);
        }

        if (member.Id.HasValue || room.Board is not null || room.Members.Count < 3 ||
            room.Members.Any(m => m.Connection is null))
        {
            throw new HubException("Bara värden kan starta när minst två spelare är med och alla är anslutna.");
        }

        room.Board = new Scoreboard(room.Players.Select(m => m.Id!.Value));
        room.Next(clock.GetUtcNow());
        return Read(connection);
    }

    public AnswerReceipt? Submit(string connection, Guid questionId, int? answer, bool doubled = false)
    {
        var member = Current(connection);
        var player = member.Id ?? throw new HubException("Värden kan inte svara.");
        var room = member.Room;
        if (room.Memorizing && questionId == room.QuestionId) return null;
        var receipt = room.Board?.Submit(questionId, player, answer, clock.GetUtcNow(), doubled);
        if (receipt is not null && questionId == room.QuestionId && member.Receipt is null)
        {
            member.Receipt = receipt;
            room.Dirty = true;
        }

        return receipt;
    }

    public State Read(string connection)
    {
        var member = Current(connection);
        return member.Room.Snapshot(member);
    }

    public void Tick()
    {
        var now = clock.GetUtcNow();
        foreach (var room in _rooms.Values)
        {
            var expired = Cloud && room.Board is null
                ? room.LastDisconnect <= now.AddMinutes(-2)
                : room.LastDisconnect < now.AddMinutes(-30);
            if (expired && room.Members.All(m => m.Connection is null))
            {
                _rooms.Remove(room.Code);
                continue;
            }

            while (room.Deadline is { } deadline && deadline <= now)
            {
                room.Next(deadline);
            }

            room.CheckMemory(now);
        }
    }

    public IEnumerable<(string Connection, State State)> Changes()
    {
        foreach (var room in _rooms.Values.Where(r => r.Dirty))
        {
            room.Dirty = false;
            foreach (var member in room.Members)
            {
                if (member.Connection is { } connection)
                {
                    yield return (connection, room.Snapshot(member));
                }
            }
        }
    }

    private Room Find(string code) => code is not null && _rooms.TryGetValue(code, out var room)
        ? room : throw new HubException("Okänt rum.");

    private Member Current(string connection) => _connections.GetValueOrDefault(connection)
        ?? throw new HubException("Anslut till ett rum först.");

    private void EnsureFree(string connection)
    {
        if (_connections.ContainsKey(connection))
        {
            throw new HubException("Redan ansluten.");
        }
    }

    private Session Connect(string connection, Member member)
    {
        member.Room.Members.Add(member);
        member.Connection = connection;
        _connections.Add(connection, member);
        member.Room.Dirty = true;
        return new Session(member.Room.Code, member.Key, Read(connection));
    }

    private sealed class Member(Room room, Guid? id, string name, string avatar)
    {
        public Room Room { get; } = room;
        public Guid? Id { get; } = id;
        public string Name { get; } = name;
        public string Avatar { get; } = avatar;
        public string Key { get; } = RandomNumberGenerator.GetHexString(64);
        public string? Connection { get; set; }
        public AnswerReceipt? Receipt { get; set; }
    }

    private sealed class Room(string code, Question[] initial, Timing fallback, ScheduledAct? first, ScheduledAct[]? remaining, ShowInfo? special)
    {
        private readonly Queue<ScheduledAct> _remaining = new(remaining ?? []);
        private readonly bool _fullShow = remaining is not null;
        private ScheduledAct? _schedule = first;
        private Question[] _questions = initial;
        public bool InInterval => _phase == "interval";
        private Timing Duration => _schedule?.Timings[Math.Max(0, _index)] ?? fallback;
        private DateTimeOffset? _memoryEnd;
        public bool Memorizing => _memoryEnd.HasValue;

        public void CheckMemory(DateTimeOffset now)
        {
            if (_memoryEnd <= now)
            {
                _memoryEnd = null;
                Dirty = true;
            }
        }

        private readonly ReactionDirector? _director = remaining is not null || initial.Length == 12 ? new() : null;
        private string? _reaction;
        private IReadOnlyDictionary<Guid, int>? _awards;
        private int _index = -1;
        private string _phase = "lobby";
        private string? _kind;

        public int Capacity => _fullShow || _schedule?.Number >= 3 ? 16 : 2;
        private string[]? _candidates;
        public string Code { get; } = code;
        public HashSet<Member> Members { get; } = [];
        public IEnumerable<Member> Players => Members.Where(m => m.Id.HasValue);
        public Scoreboard? Board { get; set; }
        public int? IntroNumber => _phase == "intro" ? _index + 1 : null;
        public Guid? QuestionId { get; private set; }
        public DateTimeOffset? Deadline { get; private set; }
        public DateTimeOffset? LastDisconnect { get; set; }
        public bool Dirty { get; set; }

        public void Next(DateTimeOffset start)
        {
            Dirty = true;
            _memoryEnd = null;
            if (_phase == "lobby" && Duration.WelcomeSeconds > 0)
            {
                _phase = "welcome";
                Deadline = start.AddSeconds(Duration.WelcomeSeconds);
                return;
            }

            if (_phase == _kind)
            {
                var scores = Board!.CloseQuestion(QuestionId!.Value);
                _awards = scores;
                var answered = Players.All(player => player.Receipt is not null);
                var scored = scores.Values.All(points => points > 0);
                _reaction = _fullShow
                    ? _director!.Evening(_schedule!.Number, _index + 1, _index == _questions.Length - 1,
                        _questions[_index].Kind, Board.Winners, scores.Count, answered, scored)
                    : _director?.Choose(_index + 1, _questions[_index].Kind, Board.Winners, answered, scored);
                _phase = "reveal";
                Deadline = start.AddSeconds(Duration.RevealSeconds - (_index == 0 ? Duration.WelcomeSeconds : 0));
                return;
            }

            if (InInterval)
            {
                _schedule = _remaining.Dequeue();
                _questions = _schedule.Questions;
                _index = -1;
            }
            else if (_index == _questions.Length - 1)
            {
                _phase = _remaining.Count > 0 ? "interval" : "result";
                if (InInterval)
                {
                    _kind = null;
                    QuestionId = null;
                    foreach (var player in Players) player.Receipt = null;
                }
                Deadline = null;
                return;
            }

            foreach (var player in Players)
            {
                player.Receipt = null;
            }

            var question = _questions[++_index];
            _phase = _kind = question.Kind.ToString().ToLowerInvariant();
            if (question.Kind == QuestionKind.Room)
                _candidates ??= Players.Select(p => p.Name).ToArray();
            if (question.Kind == QuestionKind.Five) _memoryEnd = start.AddSeconds(5);
            QuestionId = Guid.NewGuid();
            Deadline = start.AddSeconds(Duration.QuestionSeconds);
            Board!.OpenQuestion(QuestionId.Value, question.Kind, question.Answer, Deadline.Value);
        }

        public State Snapshot(Member member)
        {
            var totals = Board?.Totals;
            var question = _index < 0 || InInterval ? null : _questions[_index];
            var votes = _phase == "reveal" && question?.Kind is QuestionKind.Room or QuestionKind.Majority
                ? Board!.Votes(QuestionId!.Value) : null;
            var options = question?.Kind == QuestionKind.Room ? _candidates : question?.Options;
            var players = Players.Select(p => new Player(p.Id!.Value, p.Name, p.Avatar,
                totals?[p.Id.Value] ?? 0, p.Connection is not null,
                _phase == "reveal" ? _awards?[p.Id.Value] : null)).ToArray();

            return new State(Code, _phase, players, member.Id, member.Id is null, QuestionId, _kind,
                Deadline, member.Receipt, _phase == "reveal" ? (votes is null ? question?.Answer : votes.Winner) : null,
                _phase == "result" ? Board!.Winners.ToArray() : [],
                _index + 1, _questions.Length, Memorizing ? "" : question?.Prompt ?? "", Memorizing ? [] : options ?? [],
                question?.Kind == QuestionKind.Picture && (member.Id is null || _phase == "reveal") ? question.Image : null,
                Duration.QuestionSeconds, _phase == "reveal" ? question?.Explanation : null,
                member.Id is null && _phase == "reveal" ? _reaction : null,
                _phase == "reveal" && _index + 1 < _questions.Length
                    ? _questions[_index + 1].Kind.ToString().ToLowerInvariant()
                    : null,
                (_phase == "reveal" || (Memorizing && member.Id is null)) ? question?.Memory : null,
                _schedule?.Number ?? 0, votes?.Counts, _fullShow, special);
        }
    }
}
