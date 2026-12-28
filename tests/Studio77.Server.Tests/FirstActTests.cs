using System.Text.Json;

namespace Studio77.Server.Tests;

public class FirstActTests
{
    [Fact]
    public void Rehearsal_PlaysAllThreeSegmentsWithNoEarlyAnswersOrLostReceipts()
    {
        var clock = new Clock();
        var rooms = new Rooms(clock, new Timing(3, 1), Episode.Load(true), firstAct: ScheduledAct.Load(1));
        var host = rooms.CreateFirstAct("h");
        var a = rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        var intro = rooms.Advance("h");
        Assert.Equal(1, intro.ActNumber);
        Assert.Equal("welcome", intro.Phase);
        Assert.Equal(22, intro.Count);
        Assert.Empty(intro.Prompt);
        var questions = JsonSerializer.Deserialize<JsonElement[]>(
            File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "Episodes", "first-act.json")))!;

        var second = 0;
        for (var i = 0; i < 22; i++)
        {
            var answer = questions[i].GetProperty("answer").GetInt32();
            var start = second + (i == 0 ? 5 : 0);
            var reveal = start + (i < 10 ? 18 : 35);
            clock.At(rooms, start);
            var tv = rooms.Read("h");
            Assert.Equal(i + 1, tv.Number);
            Assert.Equal(i < 10 ? "five" : i < 16 ? "picture" : "closest", tv.Phase);
            Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(reveal), tv.Deadline);
            var id = tv.QuestionId!.Value;
            if (i < 10)
            {
                Assert.False(string.IsNullOrWhiteSpace(tv.Memory));
                Assert.Empty(tv.Prompt);
                Assert.Empty(tv.Options);
                clock.At(rooms, start + 5, before: true);
                Assert.Null(rooms.Read("a").Memory);
                Assert.Empty(rooms.Read("b").Options);
                Assert.Null(rooms.Submit("a", id, answer));
                _ = rooms.Changes().ToArray();
                clock.At(rooms, start + 5);
                Assert.Equal(3, rooms.Changes().Count());
                Assert.Null(rooms.Read("h").Memory);
                Assert.Equal(4, rooms.Read("a").Options.Length);
                Assert.Null(rooms.Submit("a", id, 4));
            }
            Assert.False(string.IsNullOrWhiteSpace(rooms.Read("a").Prompt));
            Assert.Null(rooms.Read("a").CorrectAnswer);
            var receipt = rooms.Submit("a", id, answer);
            Assert.NotNull(receipt);
            rooms.Disconnect("a");
            Assert.Equal(receipt, rooms.Resume("a", host.Code, a.Key).State.Receipt);
            clock.At(rooms, reveal);
            var solution = rooms.Read("a");
            Assert.Equal("reveal", solution.Phase);
            Assert.Equal(answer, solution.CorrectAnswer);
            Assert.Equal(i < 10, solution.Memory != null);
            Assert.Null(rooms.Submit("b", id, answer));
            Assert.Equal((i + 1) * 100, solution.Players.Single(p => p.Name == "Ada").Score);
            second += i < 10 ? 30 : 50;
            Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(second), solution.Deadline);
        }

        clock.At(rooms, 900);
        Assert.Equal("result", rooms.Read("h").Phase);
        Assert.Equal(a.State.Me, Assert.Single(rooms.Read("h").Winners));
        Assert.Null(rooms.Read("h").Deadline);
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;
        public override DateTimeOffset GetUtcNow() => _now;

        public void At(Rooms rooms, int second, bool before = false)
        {
            _now = DateTimeOffset.UnixEpoch.AddSeconds(second).AddTicks(before ? -1 : 0);
            rooms.Tick();
        }
    }
}
