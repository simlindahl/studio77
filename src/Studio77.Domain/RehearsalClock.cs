namespace Studio77.Domain;

public sealed record RehearsalState(string Phase, Cue? Cue, DateTimeOffset? Deadline, TimeSpan Elapsed);

public sealed class RehearsalClock(RunningOrder order, TimeProvider clock)
{
    private readonly Lock _gate = new();
    private readonly TimeSpan _duration = TimeSpan.FromSeconds(order.Cues[^1].EndSecond);
    private string _phase = "ready";
    private TimeSpan _accumulated;
    private long _startedAt;
    private DateTimeOffset _origin;

    public static RehearsalClock RestorePaused(RunningOrder order, TimeProvider clock, TimeSpan elapsed)
    {
        var restored = new RehearsalClock(order, clock);
        if (elapsed < TimeSpan.Zero || elapsed >= restored._duration)
        {
            throw new ArgumentOutOfRangeException(nameof(elapsed));
        }

        restored._phase = "paused";
        restored._accumulated = elapsed;
        return restored;
    }

    public RehearsalState Start() => RunFrom("ready");

    public RehearsalState Resume() => RunFrom("paused");

    public RehearsalState Pause()
    {
        lock (_gate)
        {
            var current = Snapshot();
            if (current.Phase != "running")
            {
                return current;
            }

            _accumulated = current.Elapsed;
            _phase = "paused";
            return current with { Phase = _phase, Deadline = null };
        }
    }

    public RehearsalState Read()
    {
        lock (_gate)
        {
            return Snapshot();
        }
    }

    private RehearsalState RunFrom(string phase)
    {
        lock (_gate)
        {
            if (_phase == phase)
            {
                _startedAt = clock.GetTimestamp();
                _origin = clock.GetUtcNow() - _accumulated;
                _phase = "running";
            }

            return Snapshot();
        }
    }

    private RehearsalState Snapshot()
    {
        if (_phase == "ready")
        {
            return new RehearsalState(_phase, null, null, TimeSpan.Zero);
        }

        var elapsed = _accumulated;
        if (_phase == "running")
        {
            elapsed += clock.GetElapsedTime(_startedAt);
        }

        if (elapsed >= _duration)
        {
            _phase = "finished";
            _accumulated = _duration;
            return new RehearsalState(_phase, null, null, _duration);
        }

        var cue = order.At((int)(elapsed.Ticks / TimeSpan.TicksPerSecond))!;
        DateTimeOffset? deadline = _phase == "running" ? _origin.AddSeconds(cue.EndSecond) : null;
        return new RehearsalState(_phase, cue, deadline, elapsed);
    }
}
