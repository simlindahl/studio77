using System.Text.Json;

namespace Studio77.Server;

// Only this small descriptor reaches the clients. The scripts and keys stay on the server.
public sealed record ShowInfo(string Id, string Title, string Theme, string[] Acts);
public sealed record Special(ShowInfo Info, ScheduledAct[] Acts);

public static class ShowCatalog
{
    public static Special[] Load()
    {
        var root = Path.Combine(AppContext.BaseDirectory, "Episodes", "Shows");
        if (!Directory.Exists(root)) return [];
        return Directory.GetDirectories(root).Order().Select(folder =>
        {
            var info = JsonSerializer.Deserialize<ShowInfo>(File.ReadAllText(Path.Combine(folder, "show.json")),
                new JsonSerializerOptions(JsonSerializerDefaults.Web));
            if (info is null || info.Id != Path.GetFileName(folder) || string.IsNullOrWhiteSpace(info.Title)
                || info.Acts is not { Length: 4 } || info.Acts.Any(string.IsNullOrWhiteSpace))
                throw new InvalidDataException($"Ogiltigt program i {folder}.");
            var acts = Enumerable.Range(1, 4).Select(n => ScheduledAct.Load(n, folder)).ToArray();
            return new Special(info, acts);
        }).ToArray();
    }
}
