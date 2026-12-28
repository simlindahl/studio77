using Studio77.Domain;

namespace Studio77.Server;

internal sealed class ReactionDirector
{
    private readonly HashSet<string> _played = [];
    private Guid? _lastSoleLeader;
    private int _nextAllowed = 1;

    public string? Choose(int number, QuestionKind kind, IReadOnlyList<Guid> leaders, bool bothAnswered, bool bothScored)
    {
        var changedLeader = false;
        if (leaders.Count == 1)
        {
            changedLeader = _lastSoleLeader.HasValue && _lastSoleLeader != leaders[0];
            _lastSoleLeader = leaders[0];
        }

        if (!bothAnswered || number < _nextAllowed || number is 4 or 5 or 6 or 8 or 9 or 10 or 12)
        {
            return null;
        }

        var reaction = kind switch
        {
            _ when changedLeader => "vandning",
            QuestionKind.Picture when bothScored => "jubel",
            QuestionKind.Closest when bothScored => "lika",
            _ => null
        };

        if (reaction is null || !_played.Add(reaction))
        {
            return null;
        }

        _nextAllowed = number + 2;
        return reaction;
    }
}
