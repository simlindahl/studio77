using System.Text.Json;

namespace Studio77.Server.Tests;

public class SecondActTests
{
    [Fact]
    public void NumericQuestion_RejectsOptionsThatWouldSelectTheWrongControl()
    {
        var questions = Episode.Load(true);
        questions[^1] = questions[^1] with { Options = ["Före", "Efter"] };
        Assert.Throws<InvalidDataException>(() => Episode.Validate(questions));
    }

    [Fact]
    public void Rehearsal_ScoresOnlyExactAnswersAcrossAllThreeSegments()
    {
        var clock = new Clock();
        var rooms = new Rooms(clock, new Timing(), Episode.Load(false), secondAct: ScheduledAct.Load(2));
        var host = rooms.CreateSecondAct("tv");
        var a = rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        rooms.Advance("tv");
        var keys = JsonSerializer.Deserialize<JsonElement[]>(
            File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "Episodes", "second-act.json")))!;
        Assert.Equal(20, keys.Length);
        var second = 0;
        for (var i = 0; i < keys.Length; i++)
        {
            var (phase, choices, answerSeconds, revealSeconds) = i switch
            {
                < 6 => ("intro", 4, 30, 15),
                < 14 => ("timeline", 2, 18, 12),
                _ => ("connection", 4, 45, 20)
            };
            var state = rooms.Read("b");
            Assert.Equal(2, state.ActNumber);
            Assert.Equal(phase, state.Phase);
            Assert.Equal(i + 1, state.Number);
            Assert.Null(state.CorrectAnswer);
            Assert.Null(state.Explanation);
            Assert.Equal(choices, state.Options.Length);
            var id = state.QuestionId!.Value;
            Assert.Equal(phase == "intro" ? i + 1 : (int?)null, rooms.CurrentIntro(id));
            var correct = keys[i].GetProperty("answer").GetInt32();
            Assert.Null(rooms.Submit("a", id, -1));
            Assert.Null(rooms.Submit("a", id, choices));
            Assert.NotNull(rooms.Submit("a", id, correct));
            Assert.NotNull(rooms.Submit("b", id, (correct + 1) % choices));
            second += answerSeconds;
            clock.At(rooms, second);
            Assert.Null(rooms.CurrentIntro(id));
            var result = rooms.Read("tv");
            Assert.Equal("reveal", result.Phase);
            Assert.Equal(correct, result.CorrectAnswer);
            Assert.Equal(100, result.Players.Single(p => p.Name == "Ada").Award);
            Assert.Equal(0, result.Players.Single(p => p.Name == "Bo").Award);
            second += revealSeconds;
            clock.At(rooms, second);
        }

        Assert.Equal(900, second);
        Assert.Equal("result", rooms.Read("a").Phase);
        Assert.Equal(a.State.Me, Assert.Single(rooms.Read("tv").Winners));
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;
        public override DateTimeOffset GetUtcNow() => _now;

        public void At(Rooms rooms, int second)
        {
            _now = DateTimeOffset.UnixEpoch.AddSeconds(second);
            rooms.Tick();
        }
    }
}
