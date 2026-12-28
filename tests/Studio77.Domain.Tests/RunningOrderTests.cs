namespace Studio77.Domain.Tests;

public class RunningOrderTests
{
    [Fact]
    public void Welcome_UsesOnlyFirstRevealTime()
    {
        var acts = FourActs();
        var segments = acts[0].Segments;
        segments[0] = segments[0] with { WelcomeSeconds = 5 };
        var order = new RunningOrder(acts);
        Assert.True(order.At(4)!.Welcome);
        Assert.False(order.At(5)!.Welcome);
        Assert.False(order.At(37)!.Reveal);
        Assert.True(order.At(38)!.Reveal);
        Assert.Equal(2, order.At(48)!.Round);
        Assert.Equal(3600, order.Cues[^1].EndSecond);
    }

    [Theory]
    [InlineData(0, -1)]
    [InlineData(0, 15)]
    [InlineData(1, 5)]
    public void Welcome_RejectsInvalidLengthsAndLateOpenings(int index, int duration)
    {
        var acts = FourActs();
        var segments = acts[0].Segments;
        segments[index] = segments[index] with { WelcomeSeconds = duration };
        Assert.Throws<InvalidDataException>(() => new RunningOrder(acts));
    }

    [Fact]
    public void At_EverySecondMatchesThePublishedCueAndItsHalfOpenInterval()
    {
        // Arrange
        var acts = FourActs();
        var expected = Enumerable.Range(0, 3600).Select(ExpectedAt).ToArray();

        // Act
        var order = new RunningOrder(acts);
        var actual = Enumerable.Range(0, 3600).Select(order.At).ToArray();

        // Assert
        Assert.Equal(120, order.Cues.Count);
        Assert.Equal(expected.Where((cue, second) => cue.StartSecond == second), order.Cues);
        for (var second = 0; second < 3600; second++)
        {
            Assert.Equal(expected[second], actual[second]);
        }
    }

    [Theory]
    [InlineData(int.MinValue)]
    [InlineData(-1)]
    [InlineData(3600)]
    [InlineData(int.MaxValue)]
    public void At_OutsideTheShowReturnsNull(int second)
    {
        // Arrange
        var order = new RunningOrder(FourActs());

        // Act
        var cue = order.At(second);

        // Assert
        Assert.Null(cue);
    }

    [Theory]
    [InlineData("null acts")]
    [InlineData("null act")]
    [InlineData("three acts")]
    [InlineData("five acts")]
    [InlineData("null act title")]
    [InlineData("blank act title")]
    [InlineData("null segments")]
    [InlineData("null segment")]
    [InlineData("two segments")]
    [InlineData("four segments")]
    [InlineData("null id")]
    [InlineData("blank id")]
    [InlineData("null title")]
    [InlineData("blank title")]
    [InlineData("duplicate across acts")]
    [InlineData("different case across acts")]
    [InlineData("short act")]
    [InlineData("long act")]
    [InlineData("balanced but uneven acts")]
    [InlineData("zero rounds")]
    [InlineData("negative rounds")]
    [InlineData("zero answer")]
    [InlineData("negative answer")]
    [InlineData("zero reveal")]
    [InlineData("negative reveal")]
    [InlineData("duration wraps to valid length")]
    [InlineData("round count overflows")]
    public void Constructor_InvalidScheduleFailsBeforeExpansion(string fault)
    {
        // Arrange
        var invalid = InvalidActs(fault);

        // Act
        var error = Record.Exception(() => new RunningOrder(invalid!));

        // Assert
        Assert.IsType<InvalidDataException>(error);
    }

    private static Act[] FourActs() => Enumerable.Range(1, 4)
        .Select(number => new Act($"Akt {number}",
        [
            new Segment($"A{number}", "Bild", 5, 33, 15),
            new Segment($"B{number}", "Tal", 6, 42, 8),
            new Segment($"C{number}", "Duell", 4, 80, 10)
        ]))
        .ToArray();

    // Independent time oracle. The three segments begin at 0, 240 and 540 seconds in every act.
    private static Cue ExpectedAt(int second)
    {
        var act = second / 900 + 1;
        var local = second % 900;
        var (id, offset, length, answer) = local switch
        {
            < 240 => ("A", 0, 48, 33),
            < 540 => ("B", 240, 50, 42),
            _ => ("C", 540, 90, 80)
        };
        var round = (local - offset) / length + 1;
        var start = (act - 1) * 900 + offset + (round - 1) * length;
        var reveal = second >= start + answer;

        return new Cue(act, id + act, round, reveal,
            reveal ? start + answer : start, reveal ? start + length : start + answer);
    }

    private static Act[]? InvalidActs(string fault)
    {
        var acts = FourActs();
        var last = acts[^1];
        var segments = last.Segments;
        var first = segments[0];
        switch (fault)
        {
            case "null acts": return null;
            case "null act": acts[^1] = null!; break;
            case "three acts": return acts[..3];
            case "five acts":
                return [.. acts, new Act("Extra", segments.Select(s => s with { Id = s.Id + "x" }).ToArray())];
            case "null act title": acts[^1] = last with { Title = null! }; break;
            case "blank act title": acts[^1] = last with { Title = " " }; break;
            case "null segments": acts[^1] = last with { Segments = null! }; break;
            case "null segment": segments[0] = null!; break;
            case "two segments":
                acts[^1] = last with { Segments = [first with { Rounds = 10, AnswerSeconds = 45 }, segments[1]] };
                break;
            case "four segments":
                acts[^1] = last with
                {
                    Segments = [first with { Rounds = 2 }, first with { Id = "D4", Rounds = 3 }, .. segments[1..]]
                };
                break;
            case "null id": segments[0] = first with { Id = null! }; break;
            case "blank id": segments[0] = first with { Id = " " }; break;
            case "null title": segments[0] = first with { Title = null! }; break;
            case "blank title": segments[0] = first with { Title = " " }; break;
            case "duplicate across acts": segments[0] = first with { Id = "A1" }; break;
            case "different case across acts": segments[0] = first with { Id = "a1" }; break;
            case "short act": segments[0] = first with { Rounds = 1, AnswerSeconds = 224 }; break;
            case "long act": segments[0] = first with { Rounds = 1, AnswerSeconds = 226 }; break;
            case "balanced but uneven acts":
                segments[0] = first with { AnswerSeconds = 34 };
                acts[0].Segments[0] = acts[0].Segments[0] with { AnswerSeconds = 32 };
                break;
            case "zero rounds":
                segments[0] = first with { Rounds = 0 };
                segments[1] = segments[1] with { AnswerSeconds = 82 };
                break;
            case "negative rounds":
                segments[0] = first with { Rounds = -5 };
                segments[1] = segments[1] with { AnswerSeconds = 122 };
                break;
            case "zero answer": segments[0] = first with { AnswerSeconds = 0, RevealSeconds = 48 }; break;
            case "negative answer": segments[0] = first with { AnswerSeconds = -1, RevealSeconds = 49 }; break;
            case "zero reveal": segments[0] = first with { AnswerSeconds = 48, RevealSeconds = 0 }; break;
            case "negative reveal": segments[0] = first with { AnswerSeconds = 49, RevealSeconds = -1 }; break;
            case "duration wraps to valid length":
                segments[0] = first with { Rounds = 2, AnswerSeconds = int.MaxValue, RevealSeconds = 121 };
                break;
            case "round count overflows": segments[0] = first with { Rounds = int.MaxValue }; break;
            default: throw new ArgumentOutOfRangeException(nameof(fault));
        }

        return acts;
    }
}
