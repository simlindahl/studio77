namespace Studio77.Server.Tests;

public class TempoTests
{
    private static readonly string[] Kinds =
    [
        "picture", "picture", "picture", "picture", "picture",
        "closest", "closest", "closest", "closest", "closest", "closest", "final"
    ];

    [Fact]
    public void Pilot_AllTwentyFourDeadlinesPreserveCurrentQuestionAndRevealOnlyNextKind()
    {
        // Arrange
        var clock = new Clock();
        var rooms = Start(clock);

        // Act
        for (var index = 0; index < Kinds.Length; index++)
        {
            var start = index * 50;
            var question = rooms.Read("h");
            var id = question.QuestionId!.Value;
            rooms.Submit("a", id, 1);
            clock.TickAt(rooms, start + 35, before: true);

            // Assert
            Assert.Equal(index + 1, question.Number);
            Assert.Equal(Kinds[index], question.Phase);
            Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(start + 35), question.Deadline);
            foreach (var connection in new[] { "h", "a", "b" })
            {
                var current = rooms.Read(connection);
                Assert.Equal(question.Phase, current.Phase);
                Assert.Null(current.NextKind);
                Assert.Null(current.CorrectAnswer);
                Assert.Null(current.Explanation);
                Assert.All(current.Players, player => Assert.Null(player.Award));
                Assert.Equal(connection == "a", current.Receipt is not null);
            }

            clock.TickAt(rooms, start + 35);
            foreach (var connection in new[] { "h", "a", "b" })
            {
                var reveal = rooms.Read(connection);
                Assert.Equal("reveal", reveal.Phase);
                Assert.Equal(Kinds.ElementAtOrDefault(index + 1), reveal.NextKind);
                Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(start + 50), reveal.Deadline);
                Assert.Equal(id, reveal.QuestionId);
                Assert.Equal(question.Prompt, reveal.Prompt);
                Assert.Equal(question.Options, reveal.Options);
                Assert.Equal(connection == "a", reveal.Receipt is not null);
            }

            clock.TickAt(rooms, start + 50, before: true);
            Assert.Equal("reveal", rooms.Read("h").Phase);
            clock.TickAt(rooms, start + 50);
        }

        var result = rooms.Read("h");
        Assert.Equal("result", result.Phase);
        Assert.Null(result.NextKind);
        Assert.Null(result.Deadline);
    }

    [Fact]
    public void Pause_CatchesUpWithoutExtendingDeadlinesOrReplayingAwards()
    {
        // Arrange
        var clock = new Clock();
        var rooms = Start(clock);
        rooms.Submit("a", rooms.Read("h").QuestionId!.Value, 2);

        // Act
        clock.TickAt(rooms, 248);
        var fifth = rooms.Read("h");
        clock.TickAt(rooms, 501);
        var eleventh = rooms.Read("a");
        clock.TickAt(rooms, 547);
        var lastRevealBeforeFinal = rooms.Read("a");
        clock.TickAt(rooms, 650);
        var result = rooms.Read("a");

        // Assert
        Assert.Equal(5, fifth.Number);
        Assert.Equal("closest", fifth.NextKind);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(250), fifth.Deadline);
        Assert.Equal(11, eleventh.Number);
        Assert.Null(eleventh.NextKind);
        Assert.Null(eleventh.Receipt);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(535), eleventh.Deadline);
        Assert.Equal("final", lastRevealBeforeFinal.NextKind);
        Assert.Equal("result", result.Phase);
        Assert.Null(result.NextKind);
        Assert.Equal(100, result.Players.Single(p => p.Name == "Ada").Score);
    }

    [Fact]
    public void Smoke_UsesShortEpisodeOrderInsteadOfPilotOrder()
    {
        // Arrange
        var clock = new Clock();
        var rooms = Start(clock, smoke: true);

        // Act
        clock.TickAt(rooms, 35);
        var first = rooms.Read("h");
        clock.TickAt(rooms, 85);
        var second = rooms.Read("h");
        clock.TickAt(rooms, 135);
        var third = rooms.Read("h");

        // Assert
        Assert.Equal("closest", first.NextKind);
        Assert.Equal("final", second.NextKind);
        Assert.Null(third.NextKind);
    }

    [Fact]
    public void Welcome_KeepsQuestionsPrivateAndPreservesAnswerTimeAndShowLength()
    {
        var clock = new Clock();
        var rooms = Start(clock, welcome: 5);
        clock.TickAt(rooms, 5, before: true);
        foreach (var connection in new[] { "h", "a", "b" })
        {
            var intro = rooms.Read(connection);
            Assert.Equal("welcome", intro.Phase);
            Assert.Null(intro.QuestionId);
            Assert.Empty(intro.Prompt);
            Assert.Empty(intro.Options);
            Assert.Null(intro.Image);
        }

        clock.TickAt(rooms, 5);
        var first = rooms.Read("a");
        Assert.Equal("picture", first.Phase);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(40), first.Deadline);
        clock.TickAt(rooms, 40);
        Assert.Equal("reveal", rooms.Read("h").Phase);
        clock.TickAt(rooms, 50);
        Assert.Equal(2, rooms.Read("b").Number);
        clock.TickAt(rooms, 600, before: true);
        Assert.Equal("reveal", rooms.Read("h").Phase);
        clock.TickAt(rooms, 600);
        Assert.Equal("result", rooms.Read("h").Phase);
    }

    private static Rooms Start(Clock clock, bool smoke = false, int welcome = 0)
    {
        var rooms = new Rooms(clock, new Timing(WelcomeSeconds: welcome), Episode.Load(smoke));
        var host = rooms.Create("h");
        Assert.Null(host.State.NextKind);
        rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        rooms.Advance("h");
        return rooms;
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => _now;

        public void TickAt(Rooms rooms, int seconds, bool before = false)
        {
            _now = DateTimeOffset.UnixEpoch.AddSeconds(seconds).AddTicks(before ? -1 : 0);
            rooms.Tick();
        }
    }
}
