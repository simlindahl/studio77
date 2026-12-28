namespace Studio77.Domain.Tests;

public class FourthActTests
{
    private static readonly DateTimeOffset Now = DateTimeOffset.UnixEpoch;
    private readonly Guid _question = Guid.NewGuid();
    private readonly Guid _a = Guid.NewGuid();
    private readonly Guid _b = Guid.NewGuid();

    [Theory]
    [InlineData(true, 3, 200)]
    [InlineData(true, 1, -100)]
    [InlineData(false, 3, 100)]
    [InlineData(false, 1, 0)]
    public void Risk_FirstStakeIsFinalAndScoresOnce(bool doubled, int answer, int expected)
    {
        // Arrange
        var board = new Scoreboard([_a, _b]);
        board.OpenQuestion(_question, QuestionKind.Risk, 3, Now.AddSeconds(1));
        var accepted = board.Submit(_question, _a, answer, Now, doubled);

        // Act
        var changed = board.Submit(_question, _a, answer, Now, !doubled);
        board.CloseQuestion(_question);
        var retry = board.Submit(_question, _a, answer, Now.AddDays(1), doubled);
        var scores = board.CloseQuestion(_question);

        // Assert
        Assert.NotNull(accepted);
        Assert.Equal(doubled, accepted.Doubled);
        Assert.Null(changed);
        Assert.Equal(accepted, retry);
        Assert.Equal(expected, scores[_a]);
        Assert.Equal(expected, board.Totals[_a]);
        Assert.Equal(0, scores[_b]);
    }

    [Theory]
    [InlineData(QuestionKind.Duel, 1, null, 200, 0)]
    [InlineData(QuestionKind.Duel, 1, 0, 200, 0)]
    [InlineData(QuestionKind.Duel, 1, 1, 100, 100)]
    [InlineData(QuestionKind.Duel, 0, 0, 0, 0)]
    [InlineData(QuestionKind.Last, 1, 1, 200, 200)]
    [InlineData(QuestionKind.Last, 3, null, 0, 0)]
    public void FixedStakes_RejectDoublingAndRewardCorrectAnswers(QuestionKind kind, int a, int? b, int left, int right)
    {
        // Arrange
        var board = new Scoreboard([_a, _b]);
        board.OpenQuestion(_question, kind, 1, Now.AddSeconds(1));

        // Act
        var invalid = board.Submit(_question, _a, a, Now, doubled: true);
        var valid = board.Submit(_question, _a, a, Now);
        board.Submit(_question, _b, b, Now);
        var scores = board.CloseQuestion(_question);

        // Assert
        Assert.Null(invalid);
        Assert.NotNull(valid);
        Assert.False(valid.Doubled);
        Assert.Equal(left, scores[_a]);
        Assert.Equal(right, scores[_b]);
    }

    [Theory]
    [InlineData(QuestionKind.Risk, 4)]
    [InlineData(QuestionKind.Duel, 2)]
    [InlineData(QuestionKind.Last, 4)]
    public void InvalidChoices_AreRejected(QuestionKind kind, int count)
    {
        // Arrange
        var board = new Scoreboard([_a]);
        board.OpenQuestion(_question, kind, 0, Now.AddSeconds(1));

        // Act
        var negative = board.Submit(_question, _a, -1, Now);
        var outside = board.Submit(_question, _a, count, Now);
        var valid = board.Submit(_question, _a, count - 1, Now);

        // Assert
        Assert.Null(negative);
        Assert.Null(outside);
        Assert.NotNull(valid);
    }
}
