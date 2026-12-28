namespace Studio77.Server.Tests;

public class EpisodeTests
{
    [Fact]
    public void Picture_OnlyHostSeesNeutralImageReferenceBeforeReveal()
    {
        // Arrange
        var clock = new Clock();
        var rooms = new Rooms(clock, new Timing(), Episode.Load(false));
        var host = rooms.Create("h");
        rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");

        // Act
        var question = rooms.Advance("h");
        var player = rooms.Read("a");
        clock.Add(35);
        rooms.Tick();

        // Assert
        Assert.Null(player.Image);
        Assert.Equal("01.svg", question.Image);
        Assert.Equal(question.Image, rooms.Read("a").Image);
    }

    [Fact]
    public void Pilot_AutomaticallyRevealsTwelveAnswersInTenMinutes()
    {
        // Arrange
        var clock = new Clock();
        var rooms = new Rooms(clock, new Timing(), Episode.Load(false));
        var host = rooms.Create("h");
        rooms.Join("a", host.Code, "Ada", "A");
        rooms.Join("b", host.Code, "Bo", "B");
        int[] answers = [2, 0, 3, 1, 2, 365, 31, 77, 144, 60, 24, 1977];
        string[] cities = ["Paris", "London", "Stockholm", "Pisa", "New York"];

        // Act
        rooms.Advance("h");
        var questions = new List<State>();
        var reveals = new List<State>();
        for (var index = 0; index < answers.Length; index++)
        {
            var question = rooms.Read("h");
            questions.Add(question);
            rooms.Submit("a", question.QuestionId!.Value, answers[index]);
            clock.Add(35);
            rooms.Tick();
            reveals.Add(rooms.Read("h"));
            clock.Add(15);
            rooms.Tick();
        }

        // Assert
        for (var index = 0; index < answers.Length; index++)
        {
            var question = questions[index];
            var reveal = reveals[index];
            Assert.Equal(index + 1, question.Number);
            Assert.Equal(12, question.Count);
            Assert.Equal(35, question.QuestionSeconds);
            Assert.Null(question.Explanation);
            Assert.Null(question.CorrectAnswer);
            Assert.False(string.IsNullOrWhiteSpace(question.Prompt));
            Assert.Equal("reveal", reveal.Phase);
            Assert.Equal(question.Options, reveal.Options);
            Assert.Equal(answers[index], reveal.CorrectAnswer);
            Assert.False(string.IsNullOrWhiteSpace(reveal.Explanation));
            if (index < cities.Length)
            {
                Assert.Equal("picture", question.Phase);
                Assert.Equal(cities[index], question.Options[answers[index]]);
                Assert.Equal($"{index + 1:00}.svg", question.Image);
            }
            else
            {
                Assert.Equal(index == 11 ? "final" : "closest", question.Phase);
                Assert.Empty(question.Options);
                Assert.Null(question.Image);
            }
        }

        var result = rooms.Read("h");
        Assert.Equal("result", result.Phase);
        Assert.Null(result.Explanation);
        Assert.Equal(1300, result.Players.Single(p => p.Name == "Ada").Score);
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => _now;

        public void Add(int seconds) => _now = _now.AddSeconds(seconds);
    }
}
