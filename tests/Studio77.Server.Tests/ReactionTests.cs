namespace Studio77.Server.Tests;

public class ReactionTests
{
    [Fact]
    public void Pilot_ReservesTransitionsAndRemembersLastSoleLeaderThroughTies()
    {
        // Arrange
        var show = new Show();
        (int A, int B)[] answers =
        [
            (2, 2), (0, 1), (3, 0), (0, 1), (0, 2), (360, 370),
            (30, 31), (77, 77), (144, 144), (60, 60), (23, 25), (1977, 1977)
        ];

        // Act
        var reactions = answers.Select(pair => show.Play(pair.A, pair.B)).ToArray();

        // Assert
        string?[] expected = ["jubel", null, null, null, null, null, "vandning", null, null, null, "lika", null];
        Assert.Equal(expected, reactions);
        Assert.Equal("result", show.Host.Phase);
        Assert.Null(show.Host.Reaction);
        Assert.Equal(1000, show.Host.Players.Single(p => p.Name == "Ada").Score);
        Assert.Equal(1100, show.Host.Players.Single(p => p.Name == "Bo").Score);
    }

    [Fact]
    public void Pilot_AllowsEachReactionOnceAndCountsIdenticalNumericGuesses()
    {
        // Arrange
        var show = new Show();

        // Act
        var first = show.Play(2, 2);
        show.Play(1, 1);
        var repeated = show.Play(3, 3);
        show.Skip(3);
        var same = show.Play(20, 20);
        show.Skip(3);
        var again = show.Play(23, 25);

        // Assert
        Assert.Equal("jubel", first);
        Assert.Null(repeated);
        Assert.Equal("lika", same);
        Assert.Null(again);
    }

    [Theory]
    [InlineData(true, "vandning")]
    [InlineData(false, null)]
    public void Pilot_RequiresBothAnswersForOvertakeAndReservesFourthQuestion(bool both, string? third)
    {
        // Arrange
        var show = new Show();
        show.Play(2, 0);
        show.Play(1, 0);

        // Act
        var reaction = show.Play(both ? 0 : null, 3);
        var next = show.Play(1, 1);

        // Assert
        Assert.Equal(third, reaction);
        Assert.Null(next);
    }

    [Fact]
    public void Host_ResumingDuringRevealKeepsReactionAndSkippedDeadlinesClearIt()
    {
        // Arrange
        var show = new Show();
        show.Answer(2, 2);
        show.Rooms.Disconnect("h");

        // Act
        show.Advance(35);
        var restored = show.Rooms.Resume("h", show.Session.Code, show.Session.Key).State;
        show.Advance(15 + 50 * 5);

        // Assert
        Assert.Equal("jubel", restored.Reaction);
        Assert.Null(show.Host.Reaction);
        Assert.Equal(7, show.Host.Number);
        Assert.Equal("lika", show.Play(31, 31));
    }

    [Fact]
    public void Smoke_NeverReacts()
    {
        // Arrange
        var show = new Show(smoke: true);

        // Act
        var reaction = show.Play(2, 2);

        // Assert
        Assert.Null(reaction);
    }

    [Fact]
    public void Cooldown_BlocksNextQuestionWithoutConsumingTheReaction()
    {
        // Arrange
        var episode = Episode.Load(false);
        episode[1] = episode[5];
        episode[2] = episode[6];
        var show = new Show(episode: episode);

        // Act
        var first = show.Play(2, 2);
        var second = show.Play(364, 366);
        var third = show.Play(30, 32);

        // Assert
        Assert.Equal("jubel", first);
        Assert.Null(second);
        Assert.Equal("lika", third);
        Assert.All(show.Host.Players, player => Assert.Equal(300, player.Score));
    }

    [Fact]
    public void FirstSoleLeader_AndReturnToTiedScoresAreNotOvertakes()
    {
        // Arrange
        var show = new Show();

        // Act
        var firstLeader = show.Play(2, 0);
        var tie = show.Play(1, 0);
        var sameLeader = show.Play(3, 0);

        // Assert
        Assert.Null(firstLeader);
        Assert.Null(tie);
        Assert.Null(sameLeader);
        Assert.Equal(200, show.Host.Players.Single(p => p.Name == "Ada").Score);
        Assert.Equal(100, show.Host.Players.Single(p => p.Name == "Bo").Score);
    }

    [Fact]
    public void TwoRooms_SharingServerCanBothPlayTheSameReaction()
    {
        // Arrange
        var show = new Show();
        var first = show.Play(2, 2);
        var rooms = show.Rooms;
        var second = rooms.Create("h2");
        rooms.Join("a2", second.Code, "Ada", "A");
        rooms.Join("b2", second.Code, "Bo", "B");

        // Act
        var id = rooms.Advance("h2").QuestionId!.Value;
        rooms.Submit("a2", id, 2);
        rooms.Submit("b2", id, 2);
        show.Advance(35);

        // Assert
        Assert.Equal("jubel", first);
        Assert.Equal("jubel", rooms.Read("h2").Reaction);
        Assert.Null(show.Host.Reaction);
    }

    private sealed class Show : TimeProvider
    {
        private DateTimeOffset _time = DateTimeOffset.UnixEpoch;

        public Show(bool smoke = false, Question[]? episode = null)
        {
            Rooms = new Rooms(this, new Timing(), episode ?? Episode.Load(smoke));
            Session = Rooms.Create("h");
            Rooms.Join("a", Session.Code, "Ada", "A");
            Rooms.Join("b", Session.Code, "Bo", "B");
            Rooms.Advance("h");
        }

        public Rooms Rooms { get; }
        public Session Session { get; }
        public State Host => Rooms.Read("h");

        public override DateTimeOffset GetUtcNow() => _time;

        public void Advance(int seconds)
        {
            _time = _time.AddSeconds(seconds);
            Rooms.Tick();
        }

        public void Skip(int questions) => Advance(50 * questions);

        public void Answer(int? a, int b)
        {
            var id = Host.QuestionId!.Value;
            Rooms.Submit("a", id, a);
            Rooms.Submit("b", id, b);
        }

        public string? Play(int? a, int b)
        {
            Answer(a, b);
            Assert.Null(Host.Reaction);
            Advance(35);
            Assert.Null(Rooms.Read("a").Reaction);
            Assert.Null(Rooms.Read("b").Reaction);
            var reaction = Host.Reaction;
            Advance(15);
            return reaction;
        }
    }
}
