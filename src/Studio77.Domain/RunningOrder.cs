using System.Text.Json;
using System.Text.Json.Serialization;

namespace Studio77.Domain;

public record Segment(string Id, string Title, int Rounds, int AnswerSeconds, int RevealSeconds, int WelcomeSeconds = 0);
public record Act(string Title, Segment[] Segments);
public record Cue(int ActNumber, string SegmentId, int Round, bool Reveal, int StartSecond, int EndSecond, bool Welcome = false);

public sealed class RunningOrder
{
    private const int ActSeconds = 15 * 60;

    public static RunningOrder Read(Stream input, out Act[] acts)
    {
        var settings = new JsonSerializerOptions(JsonSerializerDefaults.Web)
        {
            RespectRequiredConstructorParameters = true,
            UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
            NumberHandling = JsonNumberHandling.Strict
        };
        acts = JsonSerializer.Deserialize<Act[]>(input, settings)
            ?? throw new InvalidDataException("Körplanen saknas.");
        return new RunningOrder(acts);
    }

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

                if (segment.WelcomeSeconds < 0 || segment.WelcomeSeconds >= segment.RevealSeconds ||
                    (segment.WelcomeSeconds > 0 && start != 0))
                {
                    throw new InvalidDataException("Öppningen måste ligga först och vara kortare än första facit.");
                }

                var roundSeconds = (long)segment.AnswerSeconds + segment.RevealSeconds;
                if (segment.Rounds > (actEnd - start) / roundSeconds)
                {
                    throw new InvalidDataException($"Grenen {segment.Title} ryms inte i akt {actNumber}. Högst {actEnd - start} sekunder återstår.");
                }

                for (var round = 1; round <= segment.Rounds; round++)
                {
                    var end = start + segment.AnswerSeconds + segment.RevealSeconds;
                    if (round == 1 && segment.WelcomeSeconds > 0)
                    {
                        var openingEnd = start + segment.WelcomeSeconds;
                        cues.Add(new Cue(actNumber, segment.Id, round, false, start, openingEnd, Welcome: true));
                        start = openingEnd;
                    }

                    var reveal = start + segment.AnswerSeconds;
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
