using Studio77.Server;

// Test-only host. Advance time from stdin without exposing test controls to game clients.
var builder = WebApplication.CreateBuilder(new WebApplicationOptions
{
    Args = args,
    WebRootPath = Path.GetFullPath("artifacts/show/wwwroot")
});
var clock = new StageClock();
builder.Logging.ClearProviders();
builder.Services.AddSignalR();
builder.Services.AddSingleton(new Rooms(clock, new Timing(), Episode.Load(true), null, ScheduledAct.Load(1),
    ScheduledAct.Load(2), ScheduledAct.Load(3), ScheduledAct.Load(4)) { Specials = ShowCatalog.Load() });
builder.Services.AddHostedService<ShowClock>();
var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions { ContentTypeProvider = new BlazorContentTypes() });
app.MapGame();
await app.StartAsync();
Console.WriteLine("ready");
while (int.TryParse(Console.ReadLine(), out var seconds) && seconds > 0)
{
    clock.Advance(seconds);
    Console.WriteLine("advanced");
}
await app.StopAsync();

sealed class StageClock : TimeProvider
{
    private long _seconds;
    public void Advance(int seconds) => Interlocked.Add(ref _seconds, seconds);
    public override DateTimeOffset GetUtcNow() => DateTimeOffset.UtcNow.AddSeconds(Interlocked.Read(ref _seconds));
}
