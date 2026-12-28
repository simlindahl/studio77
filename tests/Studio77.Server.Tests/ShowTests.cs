using Microsoft.AspNetCore.SignalR;

namespace Studio77.Server.Tests;

public class ShowTests
{
    private readonly Clock _clock = new();

    [Fact]
    public void Start_RequiresHostAndTwoConnectedPlayers()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(3, 1), Episode.Load(true));
        var host = rooms.Create("h");
        var first = rooms.Join("a", host.Code, "Ada", "A");

        // Act
        Assert.Throws<HubException>(() => rooms.Advance("h"));
        rooms.Join("b", host.Code, "Bo", "B");
        rooms.Disconnect("a");

        // Assert
        Assert.Throws<HubException>(() => rooms.Advance("h"));
        Assert.Throws<HubException>(() => rooms.Advance("b"));
        Assert.Throws<HubException>(() => rooms.Join("c", host.Code, "Cia", "C"));
        rooms.Resume("x", host.Code, first.Key);
        Assert.Equal("picture", rooms.Advance("h").Phase);
        Assert.Throws<HubException>(() => rooms.Advance("h"));
    }

    [Fact]
    public void Resume_IsolatesRoomsReceiptsAndReplacedConnections()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(3, 1), Episode.Load(true));
        var host = rooms.Create("h");
        var other = rooms.Create("other");
        var first = rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        var id = rooms.Advance("h").QuestionId!.Value;

        // Act
        var receipt = rooms.Submit("a", id, 2);
        var resumed = rooms.Resume("x", host.Code, first.Key);
        rooms.Disconnect("a");

        // Assert
        Assert.NotNull(receipt);
        Assert.Equal(receipt, resumed.State.Receipt);
        Assert.Null(rooms.Read("b").Receipt);
        Assert.Null(rooms.Read("h").CorrectAnswer);
        Assert.True(rooms.Read("x").Players.All(player => player.Connected));
        Assert.Empty(rooms.Read("other").Players);
        Assert.Throws<HubException>(() => rooms.Resume("y", other.Code, first.Key));
        Assert.Throws<HubException>(() => rooms.Read("a"));
        Assert.Throws<HubException>(() => rooms.Submit("h", id, 2));
    }

    [Fact]
    public void Tick_ScoresOnlyOnceAndFinishesWithDisconnectedFinalist()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(3, 1), Episode.Load(true));
        var host = rooms.Create("h");
        var first = rooms.Join("a", host.Code, "Ada", "A");
        var second = rooms.Join("b", host.Code, "Bo", "B");
        var picture = rooms.Advance("h").QuestionId!.Value;
        var receipt = rooms.Submit("a", picture, 2);

        // Act
        _clock.Add(3);
        Assert.Null(rooms.Submit("b", picture, 2));
        rooms.Tick();
        Assert.Equal("reveal", rooms.Read("h").Phase);
        Assert.Equal(receipt, rooms.Submit("a", picture, 2));
        _clock.Add(1);
        rooms.Tick();
        var closest = rooms.Read("h").QuestionId!.Value;
        rooms.Submit("a", closest, 94);
        rooms.Submit("b", closest, 103);
        _clock.Add(4);
        rooms.Tick();
        var final = rooms.Read("h").QuestionId!.Value;
        rooms.Submit("b", final, 50);
        rooms.Disconnect("b");
        _clock.Add(4);
        rooms.Tick();
        var result = rooms.Resume("x", host.Code, second.Key).State;

        // Assert
        Assert.Equal("result", result.Phase);
        Assert.Equal(second.State.Me, Assert.Single(result.Winners));
        Assert.Equal(300, result.Players.Single(p => p.Id == second.State.Me).Score);
        Assert.Equal(100, result.Players.Single(p => p.Id == first.State.Me).Score);
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => _now;

        public void Add(int seconds) => _now = _now.AddSeconds(seconds);
    }
}
