using System.Text.Json;

namespace Studio77.Server.Tests;

// Derive the answers from the published clues, without using the scoring engine.
public class AnswerKeyTests
{
    private static JsonElement[] Act(string name) =>
        JsonSerializer.Deserialize<JsonElement[]>(File.ReadAllText(Path.Combine(
            AppContext.BaseDirectory, "Episodes", $"{name}-act.json")))!;

    private static string Choice(JsonElement question) =>
        question.GetProperty("options")[question.GetProperty("answer").GetInt32()].GetString()!;

    [Fact]
    public void Closest_CountObjectsAndElapsedSeconds()
    {
        int[] expected =
        [
            7 * 180 / 15,
            string.Concat(Enumerable.Range(1, 51)).Length,
            Enumerable.Range(1, 9).Sum(i => 9 - i),
            (int)(new TimeOnly(20, 2) - new TimeOnly(19, 58, 45)).TotalSeconds,
            10 * 6 - 8 * 4,
            1200 / (2 * 35)
        ];
        Assert.Equal(expected, Act("first").Skip(16).Select(q => q.GetProperty("answer").GetInt32()));
    }

    [Fact]
    public void Timeline_CompareWithTheNamedEvent()
    {
        var questions = Act("second").Skip(6).Take(8).ToArray();
        Assert.Contains("före eller efter ridåöppningen", questions[2].GetProperty("prompt").GetString());
        var curtain = new TimeOnly(20, 0);
        var rehearsal = new TimeOnly(15, 10).AddMinutes(-15);
        var pause = new TimeOnly(21, 12).AddMinutes(-18);
        bool[] before =
        [
            new TimeOnly(19, 42) < new TimeOnly(19, 45),
            1972 + 4 < 1975,
            new TimeOnly(20, 8).AddMinutes(-5) < curtain,
            Array.IndexOf(Order, "duo") < Array.IndexOf(Order, "kör"),
            23 * 60 + 55 + 9 < 24 * 60 + 5,
            1970 + 6 < 1975,
            new TimeOnly(15, 0) < rehearsal,
            pause < new TimeOnly(20, 57)
        ];
        Assert.Equal(before.Select(b => b ? "Före" : "Efter"), questions.Select(Choice));
    }

    private static readonly string[] Order = ["duo", "solist", "kör"];

    [Fact]
    public void Risk_OnlyOneSwapAndFourGaps()
    {
        var swaps = new List<string>();
        for (var i = 0; i < 4; i++)
            for (var j = i + 1; j < 4; j++)
            {
                var digits = "1977".ToCharArray();
                (digits[i], digits[j]) = (digits[j], digits[i]);
                swaps.Add(new string(digits));
            }
        var clock = new TimeOnly(18, 0).AddMinutes(2.5 * 62);
        string[] expected = [swaps.Max(StringComparer.Ordinal)!, $"{(5 * 120 + 4 * 30) / 60} min",
            (3 + 1).ToString(), "Britt", clock.ToString("HH.mm")];
        Assert.Equal(expected, Act("fourth").Take(5).Select(Choice));
    }
}
