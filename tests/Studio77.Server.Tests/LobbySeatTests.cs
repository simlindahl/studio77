using Microsoft.AspNetCore.SignalR;

namespace Studio77.Server.Tests;

public class LobbySeatTests
{
    [Fact]
    public void ReleaseSeat_ReopensOnlyADisconnectedSeatBeforeStart()
    {
        var rooms = new Rooms(TimeProvider.System, new Timing(), Episode.Load(true));
        var host = rooms.Create("h");
        var a = rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        var id = a.State.Me!.Value;
        Assert.False(rooms.ReleaseSeat("h", id));
        rooms.Disconnect("a");
        Assert.Throws<HubException>(() => rooms.ReleaseSeat("b", id));
        rooms.Resume("a2", host.Code, a.Key);
        Assert.False(rooms.ReleaseSeat("h", id));
        rooms.Disconnect("a2");
        _ = rooms.Changes().ToArray();
        Assert.True(rooms.ReleaseSeat("h", id));
        Assert.False(rooms.ReleaseSeat("h", id));
        Assert.Equal(2, rooms.Changes().Count());
        Assert.Throws<HubException>(() => rooms.Resume("a3", host.Code, a.Key));
        var replacement = rooms.Join("c", host.Code, "Ada", "A");
        Assert.NotEqual(id, replacement.State.Me);
        rooms.Advance("h");
        rooms.Disconnect("c");
        Assert.Throws<HubException>(() => rooms.ReleaseSeat("h", replacement.State.Me!.Value));
        Assert.Equal(replacement.State.Me, rooms.Resume("c2", host.Code, replacement.Key).State.Me);
    }
}
