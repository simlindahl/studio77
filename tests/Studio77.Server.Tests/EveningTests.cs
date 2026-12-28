using Studio77.Domain;

namespace Studio77.Server.Tests;

public class EveningTests
{
    [Theory]
    [InlineData(1, 12, QuestionKind.Picture, 2, true, "jubel")]
    [InlineData(1, 12, QuestionKind.Picture, 3, true, null)]
    [InlineData(1, 18, QuestionKind.Closest, 2, true, "lika")]
    [InlineData(1, 18, QuestionKind.Closest, 2, false, null)]
    [InlineData(2, 13, QuestionKind.Timeline, 16, true, "bulle")]
    [InlineData(3, 3, QuestionKind.Bluff, 4, true, "klipp")]
    public void Cue(int act, int number, QuestionKind kind, int count, bool answered, string? expected)
    {
        Assert.Equal(expected, new ReactionDirector().Evening(act, number, false, kind, [], count, answered, answered));
    }

    [Theory]
    [InlineData(false, "vandning")]
    [InlineData(true, null)]
    public void Lead(bool tie, string? expected)
    {
        var director = new ReactionDirector();
        var a = Guid.NewGuid();
        var b = Guid.NewGuid();
        Assert.Null(director.Evening(4, 1, false, QuestionKind.Risk, [a], 16, true, false));
        Assert.Equal(expected, director.Evening(4, 2, false, QuestionKind.Risk, tie ? [a, b] : [b], 16, true, false));
    }

    [Fact]
    public void Once()
    {
        var director = new ReactionDirector();
        for (int i = 11; i <= 16; i++)
            Assert.Equal(i == 11 ? "jubel" : null, director.Evening(1, i, false, QuestionKind.Picture, [], 2, true, true));
    }

    [Fact]
    public void BreathingRoom()
    {
        var director = new ReactionDirector();
        Assert.Equal("jubel", director.Evening(1, 16, false, QuestionKind.Picture, [], 2, true, true));
        for (int i = 17; i <= 18; i++)
            Assert.Null(director.Evening(1, i, false, QuestionKind.Closest, [], 2, true, true));
        Assert.Equal("lika", director.Evening(1, 19, false, QuestionKind.Closest, [], 2, true, true));
        Assert.Null(new ReactionDirector().Evening(1, 22, true, QuestionKind.Closest, [], 2, true, true));
    }
}
