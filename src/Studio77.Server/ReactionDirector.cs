using Studio77.Domain;

[assembly: System.Runtime.CompilerServices.InternalsVisibleTo("Studio77.Server.Tests")]

namespace Studio77.Server;

internal sealed class ReactionDirector
{
    private readonly HashSet<string> _played = [];
    private readonly HashSet<Guid> _pastLeaders = [];
    private Guid? _lastSoleLeader;
    private int _nextAllowed = 1;

    private int _round;

    public string? Evening(int act, int number, bool last, QuestionKind kind, IReadOnlyList<Guid> leaders,
        int players, bool answered, bool scored)
    {
        _round++;
        var previous = _lastSoleLeader;
        _lastSoleLeader = leaders.Count == 1 ? leaders[0] : null;
        // Keep the room's history even when this reveal has no time for a line.
        var returning = _lastSoleLeader is Guid leader && !_pastLeaders.Add(leader);
        if (last || _round < _nextAllowed) return null;

        var cue = kind switch
        {
            QuestionKind.Picture when players == 2 && answered && scored => "jubel",
            QuestionKind.Closest when players == 2 && answered && scored => "lika",
            QuestionKind.Timeline when act == 2 && number == 13 => "bulle",
            QuestionKind.Bluff when act == 3 && number == 3 => "klipp",
            _ when act == 4 && previous.HasValue && _lastSoleLeader.HasValue &&
                previous != _lastSoleLeader => returning ? "retur" : "vandning",
            _ => null
        };
        if (cue is null || !_played.Add(cue)) return null;
        _nextAllowed = _round + 3;
        return cue;
    }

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
