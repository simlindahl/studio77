namespace Studio77.Domain;

public record Segment(string Id, string Title, int Rounds, int AnswerSeconds, int RevealSeconds);
public record Act(string Title, Segment[] Segments);
public record Cue(int ActNumber, string SegmentId, int Round, bool Reveal, int StartSecond, int EndSecond);

public sealed class RunningOrder
{
    private const int ActSeconds = 15 * 60;

    public RunningOrder(Act[] acts)
    {
        if (acts is not { Length: 4 })
        {
            throw new InvalidDataException("Körplanen måste ha fyra akter.");
        }

        var ids = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var cues = new List<Cue>();
        var start = 0;

        for (var index = 0; index < acts.Length; index++)
        {
            var act = acts[index];
            if (act is null || string.IsNullOrWhiteSpace(act.Title) || act.Segments is not { Length: 3 })
            {
                throw new InvalidDataException($"Akt {index + 1} behöver en rubrik och tre grenar.");
            }

            var actNumber = index + 1;
            var actEnd = actNumber * ActSeconds;
            foreach (var segment in act.Segments)
            {
                if (segment is null || string.IsNullOrWhiteSpace(segment.Title) ||
                    string.IsNullOrWhiteSpace(segment.Id) || !ids.Add(segment.Id.Trim()))
                {
                    throw new InvalidDataException("Varje gren behöver en rubrik och ett unikt id.");
                }

                if (segment.Rounds <= 0 || segment.AnswerSeconds <= 0 || segment.RevealSeconds <= 0)
                {
                    throw new InvalidDataException("Antal omgångar och tider måste vara positiva.");
                }

                var roundSeconds = (long)segment.AnswerSeconds + segment.RevealSeconds;
                if (segment.Rounds > (actEnd - start) / roundSeconds)
                {
                    throw new InvalidDataException($"Grenen {segment.Title} ryms inte i akt {actNumber}. Högst {actEnd - start} sekunder återstår.");
                }

                for (var round = 1; round <= segment.Rounds; round++)
                {
                    var reveal = start + segment.AnswerSeconds;
                    var end = reveal + segment.RevealSeconds;
                    cues.Add(new Cue(actNumber, segment.Id, round, false, start, reveal));
                    cues.Add(new Cue(actNumber, segment.Id, round, true, reveal, end));
                    start = end;
                }
            }

            if (start != actEnd)
            {
                throw new InvalidDataException($"Akt {actNumber} är {actEnd - start} sekunder för kort. Varje akt ska vara {ActSeconds} sekunder.");
            }
        }

        Cues = cues.AsReadOnly();
    }

    public IReadOnlyList<Cue> Cues { get; }

    public Cue? At(int second)
    {
        var low = 0;
        var high = Cues.Count - 1;
        while (low <= high)
        {
            var middle = (low + high) / 2;
            var cue = Cues[middle];
            if (second < cue.StartSecond)
            {
                high = middle - 1;
            }
            else if (second >= cue.EndSecond)
            {
                low = middle + 1;
            }
            else
            {
                return cue;
            }
        }

        return null;
    }
}
