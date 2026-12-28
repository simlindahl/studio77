using Studio77.Server;

var builder = WebApplication.CreateBuilder(args);
var timing = new Timing(builder.Configuration.GetValue("Show:QuestionSeconds", 35),
    builder.Configuration.GetValue("Show:RevealSeconds", 15));
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.QuestionSeconds);
ArgumentOutOfRangeException.ThrowIfNegativeOrZero(timing.RevealSeconds);

builder.Services.AddSignalR();
builder.Services.AddSingleton(new Rooms(TimeProvider.System, timing, Episode.Load(builder.Configuration.GetValue<bool>("Show:Smoke"))));
builder.Services.AddHostedService<ShowClock>();

var app = builder.Build();
app.UseDefaultFiles();
app.UseStaticFiles(new StaticFileOptions { ContentTypeProvider = new BlazorContentTypes() });
app.MapHub<ShowHub>("/show");
app.Run();
