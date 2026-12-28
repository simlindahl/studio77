namespace Studio77.Domain.Tests;

public class RehearsalClockTests
{
    private static readonly RunningOrder Order = new(Enumerable.Range(1, 4)
        .Select(act => new Act($"Akt {act}", Enumerable.Range(1, 3)
            .Select(number => new Segment($"{act}-{number}", "Gren", 6, 35, 15))
            .ToArray()))
        .ToArray());

    private readonly Clock _time = new();

    [Fact]
    public void Start_OnlyStartsOnceAndNeverStartsOnResume()
    {
        // Arrange
        var clock = new RehearsalClock(Order, _time);
        var ready = clock.Read();

        // Act
        var early = clock.Resume();
        var started = clock.Start();
        _time.Advance(TimeSpan.FromSeconds(4));
        var retry = clock.Start();

        // Assert
        Assert.Equal(new RehearsalState("ready", null, null, TimeSpan.Zero), ready);
        Assert.Equal(ready, early);
        Assert.Equal("running", started.Phase);
        Assert.Equal(Order.Cues[0], started.Cue);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(35), started.Deadline);
        Assert.Equal(started.Deadline, retry.Deadline);
        Assert.Equal(TimeSpan.FromSeconds(4), retry.Elapsed);
    }

    [Fact]
    public void Read_ChangesCueExactlyOnEachBoundaryAndFinishesAtOneHour()
    {
        // Arrange
        var clock = new RehearsalClock(Order, _time);
        clock.Start();
        var tick = TimeSpan.FromTicks(1);

        // Act
        foreach (var cue in Order.Cues)
        {
            var start = clock.Read();
            _time.Advance(TimeSpan.FromSeconds(cue.EndSecond - cue.StartSecond) - tick);
            var last = clock.Read();
            _time.Advance(tick);

            // Assert
            Assert.Equal(cue, start.Cue);
            Assert.Equal(cue, last.Cue);
            Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(cue.EndSecond), start.Deadline);
            Assert.Equal(start.Deadline, last.Deadline);
        }

        var finished = new RehearsalState("finished", null, null, TimeSpan.FromHours(1));
        Assert.Equal(finished, clock.Read());
        _time.Advance(TimeSpan.FromDays(2));
        Assert.Equal(finished, clock.Pause());
        Assert.Equal(finished, clock.Resume());
        Assert.Equal(finished, clock.Start());
    }

    [Fact]
    public void Pause_KeepsFractionalSecondsAcrossRepeatedPausesAndRetries()
    {
        // Arrange
        var clock = new RehearsalClock(Order, _time);
        clock.Start();
        var pause = TimeSpan.FromTicks(15_000_001);

        // Act
        for (var index = 0; index < 100; index++)
        {
            _time.Advance(TimeSpan.FromMilliseconds(349));
            var paused = clock.Pause();
            _time.Advance(pause);
            Assert.Equal("paused", paused.Phase);
            Assert.Null(paused.Deadline);
            Assert.Equal(paused, clock.Read());
            Assert.Equal(paused, clock.Pause());
            Assert.Equal(paused, clock.Start());
            Assert.Equal(clock.Resume(), clock.Resume());
        }

        // Assert
        var state = clock.Read();
        Assert.Equal(TimeSpan.FromMilliseconds(34900), state.Elapsed);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(35) + pause * 100, state.Deadline);
        _time.Advance(TimeSpan.FromMilliseconds(100));
        Assert.Equal(Order.Cues[1], clock.Read().Cue);
        _time.Advance(TimeSpan.FromSeconds(3565));
        Assert.Equal("finished", clock.Read().Phase);
    }

    [Fact]
    public void Read_AfterLongDisconnectFindsCurrentActWithoutReplayingSkippedCues()
    {
        // Arrange
        var clock = new RehearsalClock(Order, _time);
        clock.Start();

        // Act
        _time.Advance(TimeSpan.FromSeconds(2736));
        var state = clock.Read();

        // Assert
        Assert.Equal(new Cue(4, "4-1", 1, true, 2735, 2750), state.Cue);
        Assert.Equal(DateTimeOffset.UnixEpoch.AddSeconds(2750), state.Deadline);
        Assert.Equal(state, clock.Read());
    }

    [Fact]
    public void RestorePaused_RebuildsCueWithoutChargingTimeSpentOffline()
    {
        // Arrange
        var original = new RehearsalClock(Order, _time);
        original.Start();
        _time.Advance(TimeSpan.FromMilliseconds(935125));
        var saved = original.Pause();
        var replacement = new Clock();
        replacement.Advance(TimeSpan.FromDays(3));

        // Act
        var restored = RehearsalClock.RestorePaused(Order, replacement, saved.Elapsed);
        replacement.Advance(TimeSpan.FromHours(4));
        var paused = restored.Read();
        var resumed = restored.Resume();

        // Assert
        Assert.Equal(saved, paused);
        Assert.Equal(new Cue(2, "2-1", 1, true, 935, 950), resumed.Cue);
        Assert.Equal(replacement.GetUtcNow().AddMilliseconds(14875), resumed.Deadline);
    }

    [Theory]
    [InlineData(-1)]
    [InlineData(3600)]
    public void RestorePaused_RejectsPositionsOutsideTheShow(int seconds)
    {
        // Arrange
        var elapsed = TimeSpan.FromSeconds(seconds);

        // Act
        var error = Record.Exception(() => RehearsalClock.RestorePaused(Order, _time, elapsed));

        // Assert
        Assert.IsType<ArgumentOutOfRangeException>(error);
    }

    private sealed class Clock : TimeProvider
    {
        private TimeSpan _elapsed;

        public override long TimestampFrequency => TimeSpan.TicksPerSecond;

        public override long GetTimestamp() => _elapsed.Ticks;

        public override DateTimeOffset GetUtcNow() => DateTimeOffset.UnixEpoch + _elapsed;

        public void Advance(TimeSpan duration) => _elapsed += duration;
    }
}
