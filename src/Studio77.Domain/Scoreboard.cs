using System.Collections.Frozen;

namespace Studio77.Domain;

public enum QuestionKind
{
    Picture,
    Closest,
    Final,
    Five,
    Intro,
    Timeline,
    Connection,
    Bluff,
    Majority,
    Room,
    Risk,
    Duel,
    Last
}

public static class QuestionKindExtensions
{
    public static int ChoiceCount(this QuestionKind kind) => kind switch
    {
        QuestionKind.Picture or QuestionKind.Five or QuestionKind.Intro or QuestionKind.Connection => 4,
        QuestionKind.Risk or QuestionKind.Last => 4,
        QuestionKind.Bluff => 3,
        QuestionKind.Timeline or QuestionKind.Majority or QuestionKind.Duel => 2,
        _ => 0
    };

    public static bool Accepts(this QuestionKind kind, int answer)
    {
        var count = kind == QuestionKind.Room ? 16 : kind.ChoiceCount();
        return count == 0 || (answer >= 0 && answer < count);
    }
}

public sealed record AnswerReceipt(Guid QuestionId, Guid PlayerId, int Answer, DateTimeOffset ReceivedAt, bool Doubled = false);

public sealed record VoteResult(int? Winner, int[] Counts);

public sealed class Scoreboard
{
    private readonly Lock _gate = new();
    private readonly Dictionary<Guid, Question> _questions = [];
    private readonly Dictionary<Guid, int> _totals;

    public Scoreboard(IEnumerable<Guid> players)
    {
        _totals = players.ToDictionary(id => id, _ => 0);
        if (_totals.Count == 0)
        {
            throw new ArgumentException("At least one player is required.", nameof(players));
        }
    }

    public IReadOnlyDictionary<Guid, int> Totals
    {
        get
        {
            lock (_gate)
            {
                return _totals.ToFrozenDictionary();
            }
        }
    }

    public IReadOnlyList<Guid> Winners
    {
        get
        {
            var totals = Totals;
            var best = totals.Values.Max();
            return totals.Where(pair => pair.Value == best).Select(pair => pair.Key).ToArray();
        }
    }

    public void OpenQuestion(Guid questionId, QuestionKind kind, int correctAnswer, DateTimeOffset deadline)
    {
        if (!Enum.IsDefined(kind))
        {
            throw new ArgumentOutOfRangeException(nameof(kind));
        }

        if (!kind.Accepts(correctAnswer))
        {
            throw new ArgumentOutOfRangeException(nameof(correctAnswer));
        }

        lock (_gate)
        {
            if (kind == QuestionKind.Room && _totals.Count is < 2 or > 16)
            {
                throw new InvalidOperationException("Rumsröstning kräver 2–16 spelare.");
            }

            if (_questions.Values.Any(question => question.Scores is null))
            {
                throw new InvalidOperationException("Close the current question first.");
            }

            _questions.Add(questionId, new Question(kind, correctAnswer, deadline));
        }
    }

    public AnswerReceipt? Submit(Guid questionId, Guid playerId, int? answer, DateTimeOffset receivedAt, bool doubled = false)
    {
        lock (_gate)
        {
            if (answer is null || !_totals.ContainsKey(playerId) || !_questions.TryGetValue(questionId, out var question))
            {
                return null;
            }

            if (question.Answers.TryGetValue(playerId, out var receipt))
            {
                return receipt.Answer == answer && receipt.Doubled == doubled ? receipt : null;
            }

            if (question.Scores is not null || receivedAt >= question.Deadline ||
                (doubled && question.Kind != QuestionKind.Risk) || !question.Kind.Accepts(answer.Value) ||
                (question.Kind == QuestionKind.Room && answer.Value >= _totals.Count))
            {
                return null;
            }

            var accepted = new AnswerReceipt(questionId, playerId, answer.Value, receivedAt, doubled);
            question.Answers.Add(playerId, accepted);
            return accepted;
        }
    }

    public IReadOnlyDictionary<Guid, int> CloseQuestion(Guid questionId)
    {
        lock (_gate)
        {
            var question = _questions[questionId];
            if (question.Scores is not null)
            {
                return question.Scores;
            }

            question.Scores = question.CalculateScores(_totals.Keys);
            foreach (var (player, points) in question.Scores)
            {
                _totals[player] += points;
            }

            return question.Scores;
        }
    }

    public VoteResult? Votes(Guid questionId)
    {
        lock (_gate)
        {
            var vote = _questions.GetValueOrDefault(questionId)?.Vote;
            return vote is null ? null : vote with { Counts = [.. vote.Counts] };
        }
    }

    private sealed class Question(QuestionKind kind, int correctAnswer, DateTimeOffset deadline)
    {
        public QuestionKind Kind { get; } = kind;
        public DateTimeOffset Deadline { get; } = deadline;
        public Dictionary<Guid, AnswerReceipt> Answers { get; } = [];
        public FrozenDictionary<Guid, int>? Scores { get; set; }

        public VoteResult? Vote { get; private set; }

        public FrozenDictionary<Guid, int> CalculateScores(IReadOnlyCollection<Guid> players)
        {
            if (Kind is QuestionKind.Majority or QuestionKind.Room)
            {
                Vote = CountVotes(Kind == QuestionKind.Room ? players.Count : 2);
                return players.ToFrozenDictionary(player => player, player =>
                    Answers.TryGetValue(player, out var receipt) && receipt.Answer == Vote.Winner ? 100 : 0);
            }

            long Distance(AnswerReceipt receipt) => Math.Abs((long)receipt.Answer - correctAnswer);

            var best = Kind.ChoiceCount() > 0 ? 0 : Answers.Values.Select(Distance).DefaultIfEmpty().Min();
            var points = Kind switch
            {
                QuestionKind.Final or QuestionKind.Last => 200,
                QuestionKind.Duel when Answers.Values.Count(r => r.Answer == correctAnswer) == 1 => 200,
                _ => 100
            };

            int Award(Guid player)
            {
                if (!Answers.TryGetValue(player, out var receipt))
                {
                    return 0;
                }

                if (receipt.Doubled)
                {
                    return receipt.Answer == correctAnswer ? 200 : -100;
                }

                return Distance(receipt) == best ? points : 0;
            }

            return players.ToFrozenDictionary(player => player, Award);
        }

        private VoteResult CountVotes(int options)
        {
            var counts = new int[options];
            foreach (var receipt in Answers.Values)
            {
                counts[receipt.Answer]++;
            }

            var highest = counts.Max();
            var hasWinner = Answers.Count >= 2 && counts.Count(count => count == highest) == 1 &&
                (Kind != QuestionKind.Majority || highest > Answers.Count / 2);
            return new VoteResult(hasWinner ? Array.IndexOf(counts, highest) : null, counts);
        }
    }
}
