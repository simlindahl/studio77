using Studio77.Domain;

namespace Studio77.Server;

public sealed class FirstAct
{
    private FirstAct(Question[] questions, Timing[] timings) => (Questions, Timings) = (questions, timings);

    internal Question[] Questions { get; }
    internal Timing[] Timings { get; }

    public static FirstAct Load()
    {
        using var file = File.OpenRead(Path.Combine(AppContext.BaseDirectory, "Episodes", "kvall.json"));
        var order = RunningOrder.Read(file, out _);
        var questions = Episode.Read("first-act.json", requireFinal: false);
        var opening = order.Cues[0];
        if (!opening.Welcome || opening.EndSecond != 5)
            throw new InvalidDataException("Rune behöver en öppning på fem sekunder.");

        var cues = order.Cues.Skip(1).TakeWhile(cue => cue.ActNumber == 1).ToArray();
        if (cues.Length != questions.Length * 2)
            throw new InvalidDataException("Första aktens antal frågor stämmer inte med körplanen.");

        var timings = new Timing[questions.Length];
        for (var i = 0; i < questions.Length; i++)
        {
            var answer = cues[2 * i];
            var reveal = cues[2 * i + 1];
            var welcome = i == 0 ? opening.EndSecond : 0;
            var timing = new Timing(answer.EndSecond - answer.StartSecond,
                reveal.EndSecond - reveal.StartSecond + welcome, welcome);
            if (answer.SegmentId != questions[i].Kind.ToString().ToLowerInvariant() ||
                timing.RevealSeconds <= timing.WelcomeSeconds ||
                (questions[i].Kind == QuestionKind.Five && timing.QuestionSeconds <= 5))
                throw new InvalidDataException($"Kontrollera gren och tider för fråga {i + 1} i första akten.");

            timings[i] = timing;
        }

        return new FirstAct(questions, timings);
    }
}
