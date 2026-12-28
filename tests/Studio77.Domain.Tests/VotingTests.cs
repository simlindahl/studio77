namespace Studio77.Domain.Tests;

public class VotingTests
{
    private static readonly DateTimeOffset Now = DateTimeOffset.UnixEpoch;
    private static readonly Guid[] Players = Enumerable.Range(0, 5).Select(_ => Guid.NewGuid()).ToArray();
    private readonly Guid _id = Guid.NewGuid();

    [Theory]
    [InlineData(QuestionKind.Majority, 1, 1, 0, 1)]
    [InlineData(QuestionKind.Majority, 0, 1, null, null)]
    [InlineData(QuestionKind.Majority, 0, null, null, null)]
    [InlineData(QuestionKind.Room, 4, 4, 1, 4)]
    [InlineData(QuestionKind.Room, 0, 1, 2, null)]
    [InlineData(QuestionKind.Room, 0, null, null, null)]
    [InlineData(QuestionKind.Room, null, null, null, null)]
    public void Votes_RequireTwoBallotsAndAnOutrightWinner(QuestionKind kind, int? a, int? b, int? c, int? winner)
    {
        // Arrange
        var board = new Scoreboard(Players);
        board.OpenQuestion(_id, kind, 0, Now.AddSeconds(1));
        int?[] choices = [a, b, c, null, null];
        for (var i = 0; i < Players.Length; i++)
        {
            board.Submit(_id, Players[i], choices[i], Now);
        }

        // Act
        var early = board.Votes(_id);
        var scores = board.CloseQuestion(_id);
        var result = board.Votes(_id);

        // Assert
        Assert.Null(early);
        Assert.NotNull(result);
        Assert.Equal(winner, result.Winner);
        Assert.Equal(kind == QuestionKind.Room ? Players.Length : 2, result.Counts.Length);
        for (var i = 0; i < result.Counts.Length; i++)
        {
            Assert.Equal(choices.Count(choice => choice == i), result.Counts[i]);
        }

        for (var i = 0; i < Players.Length; i++)
        {
            Assert.Equal(winner.HasValue && winner == choices[i] ? 100 : 0, scores[Players[i]]);
        }
    }

    [Fact]
    public void Room_UniquePluralityWinsEvenWithoutMajorityAndSnapshotsAreIndependent()
    {
        // Arrange
        var board = new Scoreboard(Players);
        board.OpenQuestion(_id, QuestionKind.Room, 0, Now.AddSeconds(1));
        Assert.Null(board.Submit(_id, Players[0], 5, Now));
        Assert.Null(board.Submit(_id, Players[0], -1, Now));
        int[] choices = [0, 0, 2, 3, 4];
        for (var i = 0; i < Players.Length; i++)
        {
            board.Submit(_id, Players[i], choices[i], Now);
        }

        // Act
        board.CloseQuestion(_id);
        board.Votes(_id)!.Counts[0] = 77;
        board.CloseQuestion(_id);

        // Assert
        Assert.Equal(0, board.Votes(_id)!.Winner);
        Assert.Equal(new[] { 2, 0, 1, 1, 1 }, board.Votes(_id)!.Counts);
        Assert.Equal(200, board.Totals.Values.Sum());
        Assert.Null(board.Votes(Guid.NewGuid()));
    }

    [Theory]
    [InlineData(1)]
    [InlineData(17)]
    public void Room_RejectsUnsupportedRoster(int count)
    {
        // Arrange
        var board = new Scoreboard(Enumerable.Range(0, count).Select(_ => Guid.NewGuid()));

        // Act
        var error = Record.Exception(() => board.OpenQuestion(_id, QuestionKind.Room, 0, Now));

        // Assert
        Assert.IsType<InvalidOperationException>(error);
    }

    [Fact]
    public void Bluff_OnlyExactChoicesEarnPointsAndNoVoteIsPublished()
    {
        // Arrange
        var board = new Scoreboard(Players);
        board.OpenQuestion(_id, QuestionKind.Bluff, 2, Now.AddSeconds(1));
        Assert.Null(board.Submit(_id, Players[0], 3, Now));
        board.Submit(_id, Players[0], 2, Now);
        board.Submit(_id, Players[1], 1, Now);

        // Act
        var scores = board.CloseQuestion(_id);

        // Assert
        Assert.Equal(100, scores[Players[0]]);
        Assert.Equal(100, scores.Values.Sum());
        Assert.Null(board.Votes(_id));
    }
}
