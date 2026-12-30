using Studio77.Server;

var builder = WebApplication.CreateBuilder(args);
var questionSeconds = builder.Configuration.GetValue("Show:QuestionSeconds", 35);
var revealSeconds = builder.Configuration.GetValue("Show:RevealSeconds", 15);
var smoke = builder.Configuration.GetValue<bool>("Show:Smoke");
var welcomeSeconds = !smoke && questionSeconds == 35 && revealSeconds == 15 ? 5 : 0;
var timing = new Timing(questionSeconds, revealSeconds,
    builder.Configuration.GetValue("Show:WelcomeSeconds", welcomeSeconds));
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.QuestionSeconds);
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.RevealSeconds);
ArgumentOutOfRangeException.ThrowIfNegative(timing.WelcomeSeconds);
ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(timing.WelcomeSeconds, timing.RevealSeconds);

var original = Episode.Load(smoke);
var encore = smoke ? null : Episode.LoadEncore();

builder.Services.AddSignalR();
builder.Services.AddSingleton(new Rooms(TimeProvider.System, timing, original, encore,
    smoke ? null : ScheduledAct.Load(1), smoke ? null : ScheduledAct.Load(2), smoke ? null : ScheduledAct.Load(3),
    smoke ? null : ScheduledAct.Load(4))
{
    Specials = smoke ? [] : ShowCatalog.Load(),
    Cloud = builder.Configuration.GetValue<bool>("Show:Cloud")
});
builder.Services.AddHostedService<ShowClock>();

var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions { ContentTypeProvider = new BlazorContentTypes() });
app.MapGame();
app.Run();
