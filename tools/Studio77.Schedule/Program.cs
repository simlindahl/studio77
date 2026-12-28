using System.Text.Json;
using Studio77.Domain;

var rehearse = args is [_, "--repetera"] or [_, "--repetera", _];
if (args.Length != 1 && !rehearse)
{
    Console.Error.WriteLine("Ange en körplan, till exempel shows/kvall.json [--repetera [mm:ss]].");
    return 2;
}

try
{
    using var input = File.OpenRead(args[0]);
    var order = RunningOrder.Read(input, out var acts);
    if (rehearse)
    {
        return await Rehearsal.Run(order, acts, args.Length == 3 ? args[2] : "00:00");
    }

    foreach (var group in order.Cues.GroupBy(c => c.SegmentId))
    {
        var first = group.First();
        var act = acts[first.ActNumber - 1];
        var segment = act.Segments.Single(s => s.Id == group.Key);
        var start = TimeSpan.FromSeconds(first.StartSecond);
        var end = TimeSpan.FromSeconds(group.Last().EndSecond);
        Console.WriteLine($"{start}–{end}  {act.Title}  ·  {segment.Title}  ·  {segment.Rounds} omgångar");
    }

    Console.WriteLine($"{order.Cues.Count(c => !c.Reveal && !c.Welcome)} omgångar under {order.Cues[^1].EndSecond} sekunder.");
    return 0;
}
catch (Exception error) when (error is JsonException or IOException or InvalidDataException or UnauthorizedAccessException)
{
    Console.Error.WriteLine($"Körplanen kunde inte läsas. {error.Message}");
    return 1;
}
