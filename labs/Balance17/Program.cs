using Studio77.Domain;
using System.Globalization;
using System.Text.Json;

CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
var questions = new[] { "first", "second", "third", "fourth" }.SelectMany(name =>
    JsonDocument.Parse(File.ReadAllText($"src/Studio77.Server/Episodes/{name}-act.json")).RootElement
        .EnumerateArray().Select(q => new Item(Enum.Parse<QuestionKind>(q.GetProperty("kind").GetString()!, true),
            q.GetProperty("answer").GetInt32(), q.TryGetProperty("options", out var choices) ? choices.GetArrayLength() : 0)))
    .ToArray();
using var file = File.OpenRead("shows/kvall.json");
var order = RunningOrder.Read(file, out _);
if (!questions.Select(q => q.Kind.ToString().ToLowerInvariant()).SequenceEqual(
    order.Cues.Where(c => !c.Reveal && !c.Welcome).Select(c => c.SegmentId))) throw new InvalidDataException();

Check([100, 0], [100, 0]);
try
{
    Check([200, 0], [100, 0]);
    throw new Exception("Kontrollen missade en felaktig utdelning.");
}
catch (InvalidDataException) { }

Console.WriteLine("players,experiment,a1,b1,a2,b2,a,b,delta");
for (int n = 2; n <= 16; n++)
{
    var sums = new double[10, 2, 2];
    var players = Enumerable.Range(1, n).Select(i => new Guid(i, 0, 0, new byte[8])).ToArray();
    for (int trial = 0; trial < 200; trial++)
    {
        var random = new Random(170000 + n * 1000 + trial);
        var board = new Scoreboard(players);
        var absent = new Scoreboard(players);
        var baseline = new int[n];
        var reduced = new int[n];
        var half = trial / 100;
        int index = 0;
        void Pair(int test, double a, double b)
        {
            sums[test - 1, half, 0] += a;
            sums[test - 1, half, 1] += b;
        }

        foreach (var q in questions)
        {
            var id = new Guid(++index, 0, 0, new byte[8]);
            var p = players.Select(_ => random.NextDouble()).ToArray();
            int?[] Exact(double chance) => p.Select(v => (int?)(v < chance ? q.Key : (q.Key + 1) % q.Count)).ToArray();
            int?[] Uniform(int choices) => p.Select(v => (int?)(int)(v * choices)).ToArray();
            int?[] Near(int width) => Uniform(2 * width + 1).Select(v => q.Key + v - width).ToArray();
            int?[] input = q.Kind switch
            {
                QuestionKind.Room => Uniform(n),
                QuestionKind.Majority => Uniform(2),
                QuestionKind.Closest => Near(50),
                QuestionKind.Duel => Exact(.5),
                _ => Exact(.65)
            };
            int[] Score(int?[] answers, bool doubled = false, Scoreboard? target = null)
            {
                target ??= new Scoreboard(players);
                target.OpenQuestion(id, q.Kind, q.Key, DateTimeOffset.UnixEpoch.AddSeconds(1));
                for (int i = 0; i < n; i++)
                {
                    if (answers[i] != null && target.Submit(id, players[i], answers[i], DateTimeOffset.UnixEpoch, doubled) == null)
                        throw new InvalidDataException("Giltigt svar avvisades");
                }

                var scores = target.CloseQuestion(id);
                var actual = players.Select(player => scores[player]).ToArray();
                Check(actual, Reference(q, answers, doubled));
                return actual;
            }

            var a = Score(input, target: board);
            var partial = (int?[])input.Clone();
            if ((index + trial) % 5 == 0) partial[0] = null;
            var b = Score(partial, target: absent);
            for (int i = 0; i < n; i++)
            {
                baseline[i] += a[i];
                reduced[i] += b[i];
            }

            static double None(int[] s) => s.Max() == 0 ? 20 : 0;
            static double Tie(int[] s) => s.Count(v => v > 0) > 1 ? 100d / 6 : 0;
            static double Solo(int[] s) => s.Contains(200) ? 100d / 8 : 0;
            switch (q.Kind)
            {
                case QuestionKind.Closest:
                    Pair(1, Tie(a), Tie(Score(Near(2))));
                    break;
                case QuestionKind.Majority:
                    Pair(2, None(a), None(Score(p.Select(v => (int?)(v < .75 ? 0 : 1)).ToArray())));
                    break;
                case QuestionKind.Room:
                    Pair(3, None(a), None(Score(input.Select(v => random.Next(2) == 0 ? 0 : v).ToArray())));
                    Pair(4, None(a), None(Score(Enumerable.Range(0, n).Cast<int?>().ToArray())));
                    break;
                case QuestionKind.Duel:
                    Pair(5, Solo(a), Solo(Score(Exact(.75))));
                    break;
                case QuestionKind.Risk:
                    Pair(6, Score(Exact(.35)).Average(), Score(Exact(.35), true).Average());
                    Pair(7, a.Average(), Score(input, true).Average());
                    break;
            }

            if (q.Count > 0 && q.Kind is not (QuestionKind.Room or QuestionKind.Majority))
                Pair(10, Score(Uniform(q.Count)).Average(), Score(Enumerable.Repeat<int?>(0, n).ToArray()).Average());

            if (index == questions.Length - 6) Pair(8, board.Winners.Count > 1 ? 100 : 0, 0);
        }

        var totals = board.Totals;
        var limited = absent.Totals;
        Check(players.Select(i => totals[i]).ToArray(), baseline);
        Check(players.Select(i => limited[i]).ToArray(), reduced);
        Pair(8, 0, board.Winners.Count > 1 ? 100 : 0);
        Pair(9, totals[players[0]], limited[players[0]]);
    }

    for (int test = 0; test < 10; test++)
    {
        double Value(int half, int side) => sums[test, half, side] / 100;
        var a = (Value(0, 0) + Value(1, 0)) / 2;
        var b = (Value(0, 1) + Value(1, 1)) / 2;
        Console.WriteLine($"{n},{test + 1},{Value(0, 0):F2},{Value(0, 1):F2},{Value(1, 0):F2},{Value(1, 1):F2},{a:F2},{b:F2},{b - a:F2}");
    }
}

// Exact controls independent of the simulated responses. Keep CSV on standard output.
foreach (var n in new[] { 2, 8, 16 })
{
    foreach (var chance in new[] { .5, .75 })
        Console.Error.WriteLine($"Duell n={n}, p={chance}: {100 * n * chance * Math.Pow(1 - chance, n - 1):F6} %");
}

foreach (var chance in new[] { .35, .65 })
    Console.Error.WriteLine($"Risk p={chance}: {5 * (200 * chance - 100):F0} p i skillnad");

for (int position = 0; position < 4; position++)
{
    var points = questions.Where(q => q.Count > 0 && q.Kind is not (QuestionKind.Room or QuestionKind.Majority))
        .Where(q => q.Key == position % q.Count).Sum(q => q.Kind == QuestionKind.Last ? 200 : 100);
    Console.Error.WriteLine($"Fast knapp {position + 1}: {points} p");
}

static void Check(int[] actual, int[] expected)
{
    if (!actual.SequenceEqual(expected)) throw new InvalidDataException("Poängavvikelse");
}

static int[] Reference(Item q, int?[] answers, bool doubled)
{
    var valid = answers.OfType<int>().ToArray();
    var ranked = valid.GroupBy(v => v).OrderByDescending(g => g.Count()).ToArray();
    int Points(int? value)
    {
        if (value is not int v) return 0;
        if (q.Kind == QuestionKind.Closest)
            return valid.Any(x => Math.Abs(x - q.Key) < Math.Abs(v - q.Key)) ? 0 : 100;
        if (q.Kind is QuestionKind.Room or QuestionKind.Majority)
        {
            if (valid.Length < 2 || ranked[0].Key != v) return 0;
            if (q.Kind == QuestionKind.Majority) return valid.Count(x => x == v) * 2 > valid.Length ? 100 : 0;
            return ranked.Skip(1).Any(group => group.Count() == ranked[0].Count()) ? 0 : 100;
        }

        if (v != q.Key) return doubled ? -100 : 0;
        if (doubled || q.Kind == QuestionKind.Last) return 200;
        return q.Kind == QuestionKind.Duel && valid.Where(x => x == v).Skip(1).Any() == false ? 200 : 100;
    }

    return answers.Select(Points).ToArray();
}

record Item(QuestionKind Kind, int Key, int Count);
