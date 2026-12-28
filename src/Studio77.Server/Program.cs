using Studio77.Server;

var builder = WebApplication.CreateBuilder(args);
var timing = new Timing(builder.Configuration.GetValue("Show:QuestionSeconds", 35),
    builder.Configuration.GetValue("Show:RevealSeconds", 15));
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.QuestionSeconds);
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.RevealSeconds);

var smoke = builder.Configuration.GetValue<bool>("Show:Smoke");
var original = Episode.Load(smoke);
var encore = smoke ? null : Episode.LoadEncore();

builder.Services.AddSignalR();
builder.Services.AddSingleton(new Rooms(TimeProvider.System, timing, original, encore));
builder.Services.AddHostedService<ShowClock>();

var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions { ContentTypeProvider = new BlazorContentTypes() });
app.MapHub<ShowHub>("/show");
app.Run();
