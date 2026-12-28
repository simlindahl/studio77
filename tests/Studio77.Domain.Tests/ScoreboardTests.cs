namespace Studio77.Domain.Tests;

public class ScoreboardTests
{
    private static readonly DateTimeOffset Deadline = DateTimeOffset.UnixEpoch.AddSeconds(10);
    private static readonly DateTimeOffset OnTime = Deadline.AddTicks(-1);
    private readonly Guid _first = Guid.NewGuid();
    private readonly Guid _second = Guid.NewGuid();
    private readonly Guid _id = Guid.NewGuid();

    [Fact]
    public void Picture_OnlyCorrectChoicesEarnPoints()
    {
        // Arrange
        var board = new Scoreboard([_first, _second]);
        board.OpenQuestion(_id, QuestionKind.Picture, 2, Deadline);
        board.Submit(_id, _first, 2, OnTime);
        board.Submit(_id, _second, 3, OnTime);

        // Act
        var scores = board.CloseQuestion(_id);

        // Assert
        Assert.Equal(100, scores[_first]);
        Assert.Equal(0, scores[_second]);
    }

    [Theory]
    [InlineData(94, 103, 0, 100)]
    [InlineData(97, 103, 100, 100)]
    [InlineData(null, 300, 0, 100)]
    [InlineData(null, null, 0, 0)]
    [InlineData(int.MinValue, int.MaxValue, 0, 100)]
    public void Closest_ScoresByDistanceAndSkipsMissingAnswers(int? left, int? right, int leftScore, int rightScore)
    {
        // Arrange
        var board = new Scoreboard([_first, _second]);
        board.OpenQuestion(_id, QuestionKind.Closest, 100, Deadline);
        board.Submit(_id, _first, left, OnTime);
        board.Submit(_id, _second, right, OnTime);

        // Act
        var scores = board.CloseQuestion(_id);

        // Assert
        Assert.Equal(leftScore, scores[_first]);
        Assert.Equal(rightScore, scores[_second]);
    }

    [Theory]
    [InlineData(null)]
    [InlineData(-1)]
    [InlineData(4)]
    public void Submit_InvalidPictureChoiceLeavesRoomForFirstValidAnswer(int? choice)
    {
        // Arrange
        var board = new Scoreboard([_first]);
        board.OpenQuestion(_id, QuestionKind.Picture, 0, Deadline);

        // Act
        var invalid = board.Submit(_id, _first, choice, OnTime);
        var accepted = board.Submit(_id, _first, 0, OnTime);

        // Assert
        Assert.Null(invalid);
        Assert.Equal(0, accepted?.Answer);
    }

    [Fact]
    public void Submit_OnlyFirstAnswerCountsAndRetriesReturnOriginalReceiptEvenAfterClose()
    {
        // Arrange
        var board = new Scoreboard([_first]);
        board.OpenQuestion(_id, QuestionKind.Picture, 1, Deadline);
        var receipt = board.Submit(_id, _first, 1, OnTime);

        // Act
        var changed = board.Submit(_id, _first, 2, OnTime);
        board.CloseQuestion(_id);
        var retried = board.Submit(_id, _first, 1, Deadline);
        var repeatedScores = board.CloseQuestion(_id);

        // Assert
        Assert.NotNull(receipt);
        Assert.Equal(OnTime, receipt.ReceivedAt);
        Assert.Null(changed);
        Assert.Equal(receipt, retried);
        Assert.Equal(100, repeatedScores[_first]);
        Assert.Equal(100, board.Totals[_first]);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(1)]
    public void Submit_AtOrAfterDeadlineRejectsNewAnswer(int ticks)
    {
        // Arrange
        var board = new Scoreboard([_first]);
        board.OpenQuestion(_id, QuestionKind.Closest, 0, Deadline);

        // Act
        var receipt = board.Submit(_id, _first, 0, Deadline.AddTicks(ticks));

        // Assert
        Assert.Null(receipt);
    }

    [Fact]
    public void Submit_UnknownParticipantsAndQuestionsCannotAffectRanking()
    {
        // Arrange
        var board = new Scoreboard([_first]);
        board.OpenQuestion(_id, QuestionKind.Closest, 12, Deadline);

        // Act
        var stranger = board.Submit(_id, _second, 12, OnTime);
        var wrongQuestion = board.Submit(Guid.NewGuid(), _first, 12, OnTime);
        var scores = board.CloseQuestion(_id);

        // Assert
        Assert.Null(stranger);
        Assert.Null(wrongQuestion);
        Assert.Equal(0, scores[_first]);
    }

    [Fact]
    public void Final_TrailingPlayerCanOvertakeLeader()
    {
        // Arrange
        var board = new Scoreboard([_first, _second]);
        board.OpenQuestion(_id, QuestionKind.Picture, 1, Deadline);
        board.Submit(_id, _first, 1, OnTime);
        board.Submit(_id, _second, 1, OnTime);
        board.CloseQuestion(_id);
        var next = Guid.NewGuid();
        board.OpenQuestion(next, QuestionKind.Closest, 100, Deadline);
        board.Submit(next, _first, 100, OnTime);
        board.CloseQuestion(next);
        var final = Guid.NewGuid();
        board.OpenQuestion(final, QuestionKind.Final, 50, Deadline);
        board.Submit(final, _first, 48, OnTime);
        board.Submit(final, _second, 51, OnTime);

        // Act
        board.CloseQuestion(final);
        var winners = board.Winners;

        // Assert
        Assert.Equal(200, board.Totals[_first]);
        Assert.Equal(300, board.Totals[_second]);
        Assert.Equal(_second, Assert.Single(winners));
    }

    [Fact]
    public void Final_TiedLeadersShareThePrize()
    {
        // Arrange
        var board = new Scoreboard([_first, _second]);
        board.OpenQuestion(_id, QuestionKind.Final, 100, Deadline);
        board.Submit(_id, _first, 97, OnTime);
        board.Submit(_id, _second, 103, OnTime);

        // Act
        board.CloseQuestion(_id);
        var winners = board.Winners;

        // Assert
        Assert.Equivalent(new[] { _first, _second }, winners);
        Assert.Equal(200, board.Totals[_first]);
    }
}
