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
    smoke ? null : ScheduledAct.Load(1), smoke ? null : ScheduledAct.Load(2), smoke ? null : ScheduledAct.Load(3)));
builder.Services.AddHostedService<ShowClock>();

var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions { ContentTypeProvider = new BlazorContentTypes() });
app.MapGet("/intro/{questionId:guid}", (Guid questionId, Rooms rooms, HttpResponse response) =>
{
    response.Headers.CacheControl = "no-store";
    var number = rooms.CurrentIntro(questionId);
    return number is null
        ? Results.NotFound()
        : Results.File(Path.Combine(AppContext.BaseDirectory, "Intros", $"{number}.mp3"),
            "audio/mpeg", enableRangeProcessing: true);
});
app.MapHub<ShowHub>("/show");
app.Run();
