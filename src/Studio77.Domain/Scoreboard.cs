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
    Connection
}

public static class QuestionKindExtensions
{
    public static int ChoiceCount(this QuestionKind kind) => kind switch
    {
        QuestionKind.Picture or QuestionKind.Five or QuestionKind.Intro or QuestionKind.Connection => 4,
        QuestionKind.Timeline => 2,
        _ => 0
    };

    public static bool Accepts(this QuestionKind kind, int answer)
    {
        var count = kind.ChoiceCount();
        return count == 0 || (answer >= 0 && answer < count);
    }
}

public sealed record AnswerReceipt(Guid QuestionId, Guid PlayerId, int Answer, DateTimeOffset ReceivedAt);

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
            if (_questions.Values.Any(question => question.Scores is null))
            {
                throw new InvalidOperationException("Close the current question first.");
            }

            _questions.Add(questionId, new Question(kind, correctAnswer, deadline));
        }
    }

    public AnswerReceipt? Submit(Guid questionId, Guid playerId, int? answer, DateTimeOffset receivedAt)
    {
        lock (_gate)
        {
            if (answer is null || !_totals.ContainsKey(playerId) || !_questions.TryGetValue(questionId, out var question))
            {
                return null;
            }

            if (question.Answers.TryGetValue(playerId, out var receipt))
            {
                return receipt.Answer == answer ? receipt : null;
            }

            if (question.Scores is not null || receivedAt >= question.Deadline ||
                !question.Kind.Accepts(answer.Value))
            {
                return null;
            }

            var accepted = new AnswerReceipt(questionId, playerId, answer.Value, receivedAt);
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

    private sealed class Question(QuestionKind kind, int correctAnswer, DateTimeOffset deadline)
    {
        public QuestionKind Kind { get; } = kind;
        public DateTimeOffset Deadline { get; } = deadline;
        public Dictionary<Guid, AnswerReceipt> Answers { get; } = [];
        public FrozenDictionary<Guid, int>? Scores { get; set; }

        public FrozenDictionary<Guid, int> CalculateScores(IEnumerable<Guid> players)
        {
            long Distance(AnswerReceipt receipt) => Math.Abs((long)receipt.Answer - correctAnswer);

            var best = Kind.ChoiceCount() > 0 ? 0 : Answers.Values.Select(Distance).DefaultIfEmpty().Min();
            var points = Kind == QuestionKind.Final ? 200 : 100;

            return players.ToFrozenDictionary(player => player, player =>
                Answers.TryGetValue(player, out var receipt) && Distance(receipt) == best ? points : 0);
        }
    }
}
