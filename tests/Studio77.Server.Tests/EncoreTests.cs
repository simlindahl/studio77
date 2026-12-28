using Microsoft.AspNetCore.SignalR;
using Studio77.Domain;

namespace Studio77.Server.Tests;

public class EncoreTests
{
    private readonly Clock _clock = new();

    [Fact]
    public void ParallelRooms_KeepBothEpisodesAndScoresSeparateThroughTheFinal()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(), Episode.Load(false), Episode.LoadEncore());
        var pilot = rooms.Create("pilot");
        var encore = rooms.CreateEncore("encore");
        var ada = rooms.Join("a", pilot.Code, "Ada", "A");
        rooms.Join("b", pilot.Code, "Bo", "B");
        rooms.Join("c", encore.Code, "Cia", "C");
        var dan = rooms.Join("d", encore.Code, "Dan", "D");
        int[] original = [2, 0, 3, 1, 2, 365, 31, 77, 144, 60, 24, 1977];
        int[] extra = [1, 3, 0, 2, 1, 84, 18, 125, 27, 42, 90, 777];
        string[] objects = ["Radio", "Kamera", "Skrivmaskin", "Telefon", "Skivspelare"];

        // Act
        rooms.Advance("pilot");
        rooms.Advance("encore");
        var rounds = new List<(State Pilot, State Host, State Phone, State Reveal, State OriginalReveal)>();
        for (var i = 0; i < extra.Length; i++)
        {
            var first = rooms.Read("pilot");
            var second = rooms.Read("encore");
            rooms.Submit("a", first.QuestionId!.Value, original[i]);
            rooms.Submit("d", second.QuestionId!.Value, extra[i]);
            var other = rooms.Read("c");
            Tick(rooms, 35);
            rounds.Add((first, second, other, rooms.Read("c"), rooms.Read("pilot")));
            Tick(rooms, 15);
        }

        // Assert
        Assert.NotEqual(pilot.Code, encore.Code);
        for (var i = 0; i < extra.Length; i++)
        {
            var (first, host, phone, reveal, originalReveal) = rounds[i];
            Assert.Equal(12, host.Count);
            Assert.Equal(i + 1, host.Number);
            Assert.Equal(i < 5 ? "picture" : i == 11 ? "final" : "closest", host.Phase);
            Assert.NotEqual(first.QuestionId, host.QuestionId);
            Assert.NotEqual(first.Prompt, host.Prompt);
            Assert.Equal(host.QuestionId, phone.QuestionId);
            Assert.Equal(host.Prompt, phone.Prompt);
            Assert.Equal(host.Options, phone.Options);
            Assert.Null(phone.Image);
            Assert.Null(phone.Receipt);
            Assert.Null(host.CorrectAnswer);
            Assert.Null(phone.CorrectAnswer);
            Assert.Null(phone.Explanation);
            Assert.Null(phone.NextKind);
            Assert.All(phone.Players, player => Assert.Null(player.Award));
            Assert.Equal("reveal", reveal.Phase);
            Assert.Equal(extra[i], reveal.CorrectAnswer);
            Assert.Equal(original[i], originalReveal.CorrectAnswer);
            Assert.False(string.IsNullOrWhiteSpace(reveal.Explanation));
            Assert.Equal(host.Image, reveal.Image);
            Assert.Equal(i == 11 ? 200 : 100, reveal.Players.Single(p => p.Id == dan.State.Me).Award);
            if (i < objects.Length)
            {
                Assert.Equal($"{i + 1:00}.svg", first.Image);
                Assert.Equal($"{i + 6:00}.svg", host.Image);
                Assert.Equal(objects[i], host.Options[extra[i]]);
            }
            else
            {
                Assert.Empty(host.Options);
                Assert.Null(host.Image);
            }
        }

        CheckResult(rooms.Read("pilot"), ada.State.Me!.Value);
        CheckResult(rooms.Read("encore"), dan.State.Me!.Value);
    }

    [Fact]
    public void Resume_RestoresOnlyTheEncoresOwnQuestionAndAcceptedAnswer()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(), Episode.Load(false), Episode.LoadEncore());
        var pilot = rooms.Create("pilot");
        var encore = rooms.CreateEncore("encore");
        var player = rooms.Join("a", encore.Code, "Ada", "A");
        rooms.Join("b", encore.Code, "Bo", "B");
        var question = rooms.Advance("encore");

        // Act
        var receipt = rooms.Submit("a", question.QuestionId!.Value, 1);
        rooms.Disconnect("a");
        var refused = Record.Exception(() => rooms.Resume("again", pilot.Code, player.Key));
        var back = rooms.Resume("again", encore.Code, player.Key).State;
        rooms.Disconnect("encore");
        Tick(rooms, 50);
        var host = rooms.Resume("tv", encore.Code, encore.Key).State;

        // Assert
        Assert.IsType<HubException>(refused);
        Assert.NotNull(receipt);
        Assert.Equal(receipt, back.Receipt);
        Assert.Equal(question.QuestionId, back.QuestionId);
        Assert.Equal(player.State.Me, back.Me);
        Assert.Null(back.Image);
        Assert.Null(back.CorrectAnswer);
        Assert.Null(rooms.Read("b").Receipt);
        Assert.Equal("07.svg", host.Image);
        Assert.Equal(2, host.Number);
        Assert.Equal(100, host.Players.Single(p => p.Id == back.Me).Score);
        Assert.Null(rooms.Read("again").Receipt);
        Assert.Empty(rooms.Read("pilot").Players);
    }

    [Fact]
    public void MissingEncore_RejectsSelectionAndLeavesConnectionFreeForOriginal()
    {
        // Arrange
        var rooms = new Rooms(_clock, new Timing(), Episode.Load(true));

        // Act
        var error = Record.Exception(() => rooms.CreateEncore("host"));
        var fallback = rooms.Create("host");

        // Assert
        Assert.IsType<HubException>(error);
        Assert.Equal(3, fallback.State.Count);
    }

    [Theory]
    [InlineData("null episode")]
    [InlineData("empty episode")]
    [InlineData("null question")]
    [InlineData("missing final")]
    [InlineData("early final")]
    [InlineData("undefined kind")]
    [InlineData("blank prompt")]
    [InlineData("blank explanation")]
    [InlineData("blank image")]
    [InlineData("missing options")]
    [InlineData("three options")]
    [InlineData("blank option")]
    [InlineData("duplicate option")]
    [InlineData("negative index")]
    [InlineData("index beyond options")]
    public void Validate_RejectsMalformedEpisode(string fault)
    {
        // Arrange
        var picture = new Question(QuestionKind.Picture, 1, "Vad syns?", "En radio.",
            ["Kamera", "Radio", "Telefon", "Skivspelare"], "06.svg");
        var final = new Question(QuestionKind.Final, 777, "Hur många?", "777 stycken.");
        Question[]? episode = fault switch
        {
            "null episode" => null,
            "empty episode" => [],
            "null question" => [null!, final],
            "missing final" => [picture],
            "early final" => [final, picture, final],
            "undefined kind" => [picture with { Kind = (QuestionKind)99 }, final],
            "blank prompt" => [picture with { Prompt = " " }, final],
            "blank explanation" => [picture, final with { Explanation = " " }],
            "blank image" => [picture with { Image = " " }, final],
            "missing options" => [picture with { Options = null }, final],
            "three options" => [picture with { Options = ["A", "B", "C"] }, final],
            "blank option" => [picture with { Options = ["A", "B", " ", "D"] }, final],
            "duplicate option" => [picture with { Options = ["A", "B", " b ", "D"] }, final],
            "negative index" => [picture with { Answer = -1 }, final],
            "index beyond options" => [picture with { Answer = 4 }, final],
            _ => throw new ArgumentOutOfRangeException(nameof(fault))
        };

        // Act
        var error = Record.Exception(() => Episode.Validate(episode));

        // Assert
        Assert.IsType<InvalidDataException>(error);
    }

    private void Tick(Rooms rooms, int seconds)
    {
        _clock.Now = _clock.Now.AddSeconds(seconds);
        rooms.Tick();
    }

    private static void CheckResult(State result, Guid winner)
    {
        Assert.Equal("result", result.Phase);
        Assert.Equal(winner, Assert.Single(result.Winners));
        Assert.Equal(1300, result.Players.Single(p => p.Id == winner).Score);
        Assert.Equal(0, result.Players.Single(p => p.Id != winner).Score);
    }

    private sealed class Clock : TimeProvider
    {
        public DateTimeOffset Now { get; set; } = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => Now;
    }
}
