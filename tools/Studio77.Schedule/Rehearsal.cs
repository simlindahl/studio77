using System.Globalization;
using Studio77.Domain;

internal static class Rehearsal
{
    public static async Task<int> Run(RunningOrder order, Act[] acts, string position)
    {
        if (!TimeSpan.TryParseExact(position, @"mm\:ss", CultureInfo.InvariantCulture, out var elapsed)
            || elapsed.TotalSeconds >= order.Cues[^1].EndSecond)
        {
            Console.Error.WriteLine("Ange en starttid mellan 00:00 och 59:59.");
            return 2;
        }

        var titles = acts.SelectMany(act => act.Segments).ToDictionary(segment => segment.Id, segment => segment.Title);
        var clock = RehearsalClock.RestorePaused(order, TimeProvider.System, elapsed);
        Console.WriteLine("Enter växlar mellan spel och paus. Skriv q och tryck Enter för att avsluta.");
        var state = clock.Read();
        Task<string?> input = Task.Run(Console.ReadLine);
        while (state.Cue is { } cue)
        {
            var label = state.Phase == "paused" ? "Paus" : "Spelar";
            var phase = cue.Welcome ? "Välkomsthälsning" : cue.Reveal ? "Facit" : "Svar";
            Console.WriteLine($@"{state.Elapsed:mm\:ss}  {label} · Akt {cue.ActNumber} · {titles[cue.SegmentId]} · Omgång {cue.Round} · {phase}");
            if (state.Deadline.HasValue)
            {
                var delay = TimeSpan.FromSeconds(cue.EndSecond) - state.Elapsed;
                using var timer = new CancellationTokenSource();
                var transition = Task.Delay((int)Math.Ceiling(delay.TotalMilliseconds), timer.Token);
                if (await Task.WhenAny(input, transition) == transition)
                {
                    state = clock.Read();
                    continue;
                }
                timer.Cancel();
            }

            var command = await input;
            if (command is null || command.Trim().Equals("q", StringComparison.OrdinalIgnoreCase))
            {
                var stop = clock.Pause();
                if (stop.Cue is null) break;
                Console.WriteLine($@"Återuppta med --repetera {stop.Elapsed:mm\:ss}");
                return 0;
            }

            if (string.IsNullOrWhiteSpace(command))
            {
                state = state.Phase == "paused" ? clock.Resume() : clock.Pause();
            }
            else
            {
                Console.WriteLine("Tryck Enter för spel eller paus, q för att avsluta.");
                state = clock.Read();
            }
            input = Task.Run(Console.ReadLine);
        }

        Console.WriteLine("60:00  Repetitionen är slut.");
        return 0;
    }
}
