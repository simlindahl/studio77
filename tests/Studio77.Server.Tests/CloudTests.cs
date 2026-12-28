using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.SignalR;
using Microsoft.Extensions.DependencyInjection;

namespace Studio77.Server.Tests;

public class CloudTests
{
    private readonly Clock _clock = new();

    private Rooms CreateRooms() => new(_clock, new Timing(), Episode.Load(false),
        Episode.LoadEncore(), ScheduledAct.Load(1), ScheduledAct.Load(2), ScheduledAct.Load(3), ScheduledAct.Load(4))
        { Cloud = true };

    private static Func<string, Session>[] Routes(Rooms rooms) =>
        [rooms.Create, rooms.CreateShow, rooms.CreateFirstAct, rooms.CreateSecondAct,
         rooms.CreateThirdAct, rooms.CreateFourthAct, rooms.CreateEncore];

    [Fact]
    public void Cloud_AllVariantsShareFourPlaces_AndReleaseAbandonedLobbies()
    {
        var rooms = CreateRooms();
        var old = rooms.Create("h");
        rooms.CreateEncore("encore");
        rooms.CreateShow("show");
        rooms.CreateThirdAct("act");
        rooms.Disconnect("h");
        _clock.Add(119);
        rooms.Tick();
        foreach (var create in Routes(rooms))
            Assert.Throws<HubException>(() => create("blocked"));

        _clock.Add(1);
        rooms.Tick();
        rooms.CreateSecondAct("blocked");
        Assert.Throws<HubException>(() => rooms.Resume("expired", old.Code, old.Key));
        Assert.Throws<HubException>(() => rooms.Create("extra"));
    }

    [Fact]
    public void Cloud_RollingTenMinutes_CountOnlySuccessfulCreations()
    {
        var rooms = CreateRooms();
        for (var i = 0; i < 7; i++)
        {
            Routes(rooms)[i]("h");
            Assert.Throws<HubException>(() => rooms.Create("h"));
            rooms.Disconnect("h");
            _clock.Add(35);
            rooms.Tick();
        }

        // Release all seven lobbies so only the creation rate can reject a ninth room.
        _clock.Add(120);
        rooms.Tick();
        var host = rooms.Create("h");
        var first = rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        var id = rooms.Advance("h").QuestionId!.Value;
        var receipt = rooms.Submit("a", id, 2);
        Assert.NotNull(receipt);
        rooms.Disconnect("a");
        foreach (var create in Routes(rooms))
            Assert.Throws<HubException>(() => create("blocked"));
        Assert.Equal(receipt, rooms.Resume("a2", host.Code, first.Key).State.Receipt);

        _clock.Add(234); // 599 seconds since the first successful creation.
        rooms.Tick();
        Assert.Throws<HubException>(() => rooms.Create("blocked"));
        _clock.Add(1);
        rooms.Tick();
        rooms.Create("blocked");
        Assert.Throws<HubException>(() => rooms.Create("still-limited"));
    }

    [Fact]
    public void Cloud_StartedGamesRetainTheirReconnectionWindow()
    {
        var rooms = CreateRooms();
        var host = rooms.CreateShow("h");
        rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        rooms.Advance("h");
        foreach (var id in new[] { "h", "a", "b" }) rooms.Disconnect(id);
        _clock.Add(121);
        rooms.Tick();
        rooms.Resume("h2", host.Code, host.Key);
        _clock.Add(1801);
        rooms.Tick();
        Assert.True(rooms.Read("h2").Host);
        rooms.Disconnect("h2");
        _clock.Add(1801);
        rooms.Tick();
        Assert.Throws<HubException>(() => rooms.Resume("h3", host.Code, host.Key));
    }

    [Fact]
    public void Local_DefaultHasNoCloudLimits()
    {
        var rooms = new Rooms(_clock, new Timing(), Episode.Load(false));
        var host = rooms.Create("h");
        rooms.Disconnect("h");
        _clock.Add(121);
        rooms.Tick();
        rooms.Resume("h2", host.Code, host.Key);
        for (var i = 0; i < 10; i++) rooms.Create(i.ToString());
    }

    [Fact]
    public async Task Health_CheckIsEmptyAndDoesNotUseCapacity()
    {
        var rooms = CreateRooms();
        var builder = WebApplication.CreateBuilder();
        builder.Services.AddSignalR();
        builder.Services.AddSingleton(rooms);
        await using var app = builder.Build();
        app.MapGame();
        app.Urls.Add("http://127.0.0.1:0");
        await app.StartAsync();
        using var client = new HttpClient { BaseAddress = new Uri(app.Urls.Single()) };
        for (var i = 0; i < 4; i++)
        {
            rooms.Create(i.ToString());
            using var response = await client.GetAsync("/healthz");
            Assert.Equal(System.Net.HttpStatusCode.OK, response.StatusCode);
            Assert.Empty(await response.Content.ReadAsStringAsync());
        }
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;
        public override DateTimeOffset GetUtcNow() => _now;
        public void Add(int seconds) => _now = _now.AddSeconds(seconds);
    }
}
