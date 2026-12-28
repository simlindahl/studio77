namespace Studio77.Server;

public static class GameRoutes
{
    public static void MapGame(this WebApplication app)
    {
        app.MapGet("/healthz", () => Results.Ok());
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
    }
}
