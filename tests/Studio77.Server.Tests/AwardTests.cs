namespace Studio77.Server.Tests;

public class AwardTests
{
    private readonly Clock _clock = new();

    [Theory]
    [InlineData(false, 2, 2, 100, 100)]
    [InlineData(true, 2, 2, 100, 100)]
    [InlineData(false, 2, null, 100, 0)]
    [InlineData(true, 2, null, 100, 0)]
    [InlineData(false, 1, 2, 0, 100)]
    [InlineData(true, 1, 2, 0, 100)]
    [InlineData(false, null, null, 0, 0)]
    public void Picture_RevealsEachAwardOnlyAfterClose(bool reverse, int? ada, int? bo, int adaPoints, int boPoints)
    {
        // Arrange
        var (rooms, _, _) = Lobby(reverse);
        var lobby = rooms.Read("host");
        var picture = rooms.Advance("host").QuestionId!.Value;

        // Act
        if (ada.HasValue) rooms.Submit("a", picture, ada);
        if (bo.HasValue) rooms.Submit("b", picture, bo);
        var pending = rooms.Read("b");
        Tick(rooms, 3);
        var updates = rooms.Changes().ToArray();
        Tick(rooms, 1);
        var next = rooms.Read("host");

        // Assert
        Assert.All(lobby.Players, p => Assert.Null(p.Award));
        Assert.All(pending.Players, p => Assert.Null(p.Award));
        Assert.Equal(3, updates.Length);
        Assert.All(updates, update => CheckReveal(update.State, adaPoints, boPoints));
        Assert.Equal("closest", next.Phase);
        Assert.All(next.Players, p => Assert.Null(p.Award));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void Closest_EqualDistanceAwardsBothEvenWhenOneReconnects(bool reverse)
    {
        // Arrange
        var (rooms, code, key) = Lobby(reverse);
        var picture = rooms.Advance("host").QuestionId!.Value;
        rooms.Submit("a", picture, 2);
        Tick(rooms, 4);
        var closest = rooms.Read("host").QuestionId!.Value;

        // Act
        rooms.Submit("a", closest, 97);
        var receipt = rooms.Submit("b", closest, 103);
        rooms.Disconnect("b");
        Tick(rooms, 3);
        var disconnected = rooms.Read("host");
        var resumed = rooms.Resume("again", code, key).State;
        var retry = rooms.Submit("again", closest, 103);
        rooms.Tick();
        var repeated = rooms.Read("a");
        Tick(rooms, 1);
        var final = rooms.Read("again");

        // Assert
        Assert.False(disconnected.Players.Single(p => p.Name == "Bo").Connected);
        Assert.NotNull(receipt);
        Assert.Equal(receipt, resumed.Receipt);
        Assert.Equal(receipt, retry);
        foreach (var state in new[] { disconnected, resumed, repeated })
        {
            CheckReveal(state, 100, 100);
            Assert.Equal(200, state.Players.Single(p => p.Name == "Ada").Score);
            Assert.Equal(100, state.Players.Single(p => p.Name == "Bo").Score);
        }

        Assert.Equal("final", final.Phase);
        Assert.All(final.Players, p => Assert.Null(p.Award));
    }

    [Theory]
    [InlineData(false, 48, 51, 0, 200)]
    [InlineData(true, 48, 51, 0, 200)]
    [InlineData(false, 48, 52, 200, 200)]
    [InlineData(true, 48, 52, 200, 200)]
    public void Final_SeparatesLastAwardFromTotalsAndPrize(bool reverse, int ada, int bo, int adaPoints, int boPoints)
    {
        // Arrange
        var (rooms, code, key) = Lobby(reverse);
        var picture = rooms.Advance("host").QuestionId!.Value;
        rooms.Submit("a", picture, 2);
        rooms.Submit("b", picture, 2);
        Tick(rooms, 8);
        var final = rooms.Read("host").QuestionId!.Value;

        // Act
        rooms.Submit("a", final, ada);
        rooms.Submit("b", final, bo);
        var pending = rooms.Read("a");
        rooms.Disconnect("b");
        Tick(rooms, 3);
        var reveal = rooms.Read("host");
        Tick(rooms, 1);
        var result = rooms.Resume("again", code, key).State;

        // Assert
        Assert.All(pending.Players, p => Assert.Null(p.Award));
        CheckReveal(reveal, adaPoints, boPoints);
        Assert.Equal("result", result.Phase);
        Assert.All(result.Players, p => Assert.Null(p.Award));
        Assert.Equal(100 + adaPoints, result.Players.Single(p => p.Name == "Ada").Score);
        Assert.Equal(100 + boPoints, result.Players.Single(p => p.Name == "Bo").Score);
        Assert.Contains(result.Me!.Value, result.Winners);
        Assert.Equal(adaPoints == boPoints ? 2 : 1, result.Winners.Length);
    }

    private (Rooms Rooms, string Code, string BoKey) Lobby(bool reverse)
    {
        var rooms = new Rooms(_clock, new Timing(3, 1), Episode.Load(true));
        var code = rooms.Create("host").Code;
        if (!reverse) rooms.Join("a", code, "Ada", "A");
        var bo = rooms.Join("b", code, "Bo", "B");
        if (reverse) rooms.Join("a", code, "Ada", "A");

        return (rooms, code, bo.Key);
    }

    private void Tick(Rooms rooms, int seconds)
    {
        _clock.Now = _clock.Now.AddSeconds(seconds);
        rooms.Tick();
    }

    private static void CheckReveal(State state, int ada, int bo)
    {
        Assert.Equal("reveal", state.Phase);
        Assert.Equal(ada, state.Players.Single(p => p.Name == "Ada").Award);
        Assert.Equal(bo, state.Players.Single(p => p.Name == "Bo").Award);
    }

    private sealed class Clock : TimeProvider
    {
        public DateTimeOffset Now { get; set; } = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => Now;
    }
}
