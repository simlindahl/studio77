using Studio77.Domain;

namespace Studio77.Server;

public sealed class ScheduledAct
{
    private ScheduledAct(int number, Question[] questions, Timing[] timings) =>
        (Number, Questions, Timings) = (number, questions, timings);

    public int Number { get; }

    internal Question[] Questions { get; }
    internal Timing[] Timings { get; }

    public static ScheduledAct Load(int actNumber) => Load(actNumber, null);

    internal static ScheduledAct Load(int actNumber, string? folder)
    {
        var episode = actNumber switch
        {
            1 => "first-act.json",
            2 => "second-act.json",
            3 => "third-act.json",
            4 => "fourth-act.json",
            _ => throw new ArgumentOutOfRangeException(nameof(actNumber))
        };

        using var file = File.OpenRead(Path.Combine(AppContext.BaseDirectory, "Episodes", "kvall.json"));
        var order = RunningOrder.Read(file, out _);
        var questions = Episode.Read(folder is null ? episode : Path.Combine(folder, episode), requireFinal: false);
        var act = order.Cues.Where(cue => cue.ActNumber == actNumber).ToArray();
        var opening = act[0];
        if (actNumber == 1 && (!opening.Welcome || opening.EndSecond != 5))
            throw new InvalidDataException("Rune behöver en öppning på fem sekunder.");

        var cues = act.Skip(actNumber == 1 ? 1 : 0).ToArray();
        if (cues.Length != questions.Length * 2 || cues.Any(cue => cue.Welcome))
            throw new InvalidDataException($"Akt {actNumber} stämmer inte med körplanen.");

        var timings = new Timing[questions.Length];
        for (var i = 0; i < questions.Length; i++)
        {
            var answer = cues[2 * i];
            var reveal = cues[2 * i + 1];
            var welcome = i == 0 && opening.Welcome ? opening.EndSecond : 0;
            var timing = new Timing(answer.EndSecond - answer.StartSecond,
                reveal.EndSecond - reveal.StartSecond + welcome, welcome);
            if (answer.SegmentId != questions[i].Kind.ToString().ToLowerInvariant() ||
                timing.RevealSeconds <= timing.WelcomeSeconds ||
                (questions[i].Kind == QuestionKind.Five && timing.QuestionSeconds <= 5))
                throw new InvalidDataException($"Kontrollera gren och tider för fråga {i + 1} i akt {actNumber}.");

            timings[i] = timing;
        }

        return new ScheduledAct(actNumber, questions, timings);
    }
}
