using System.Text.Json;
using System.Text.Json.Serialization;
using Studio77.Domain;

if (args.Length != 1)
{
    Console.Error.WriteLine("Ange en körplan, till exempel shows/kvall.json.");
    return 2;
}

try
{
    var settings = new JsonSerializerOptions(JsonSerializerDefaults.Web)
    {
        RespectRequiredConstructorParameters = true,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        NumberHandling = JsonNumberHandling.Strict
    };
    using var input = File.OpenRead(args[0]);
    var acts = JsonSerializer.Deserialize<Act[]>(input, settings)
        ?? throw new InvalidDataException("Körplanen saknas.");
    var order = new RunningOrder(acts);
    foreach (var group in order.Cues.GroupBy(c => c.SegmentId))
    {
        var first = group.First();
        var act = acts[first.ActNumber - 1];
        var segment = act.Segments.Single(s => s.Id == group.Key);
        var start = TimeSpan.FromSeconds(first.StartSecond);
        var end = TimeSpan.FromSeconds(group.Last().EndSecond);
        Console.WriteLine($"{start}–{end}  {act.Title}  ·  {segment.Title}  ·  {segment.Rounds} omgångar");
    }

    Console.WriteLine($"{order.Cues.Count(c => !c.Reveal)} omgångar under {order.Cues[^1].EndSecond} sekunder.");
    return 0;
}
catch (Exception error) when (error is JsonException or IOException or InvalidDataException or UnauthorizedAccessException)
{
    Console.Error.WriteLine($"Körplanen kunde inte läsas. {error.Message}");
    return 1;
}
