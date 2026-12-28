using Studio77.Domain;

namespace Studio77.Server.Tests;

public class SimulationTests
{
    private static readonly int[] Answers = [2, 0, 3, 1, 2, 365, 31, 77, 144, 60, 24, 1977];

    [Fact]
    public void Pilot_OneThousandGamesPreserveReceiptsAndScoresAcrossDisconnects()
    {
        // Arrange
        var episode = Episode.Load(false);

        // Act
        for (var seed = 0; seed < 1_000; seed++)
        {
            var clock = new Clock();
            var rooms = new Rooms(clock, new Timing(), episode);
            var code = rooms.Create("host").Code;
            var ada = rooms.Join("a", code, "Ada", "A");
            var bo = rooms.Join("b", code, "Bo", "B");
            var random = new Random(seed);
            var left = 0;
            var right = 0;
            rooms.Advance("host");

            for (var index = 0; index < Answers.Length; index++)
            {
                var question = rooms.Read("host");
                Assert.Equal(index + 1, question.Number);
                Assert.Null(question.CorrectAnswer);
                var id = question.QuestionId!.Value;
                var (a, b) = Guesses(random, index);
                clock.Add(random.Next(35));
                var time = clock.GetUtcNow();
                var first = Answer(rooms, "a", ada, id, a, time);
                var second = Answer(rooms, "b", bo, id, b, time);

                var dropFirst = random.Next(2) == 0;
                rooms.Disconnect(dropFirst ? "a" : "b");
                clock.Set(question.Deadline!.Value);
                rooms.Tick();
                var revealed = rooms.Read("host");
                Assert.Equal("reveal", revealed.Phase);
                Assert.Equal(Answers[index], revealed.CorrectAnswer);
                Assert.Null(revealed.Receipt);

                var session = dropFirst ? ada : bo;
                var resumed = rooms.Resume(dropFirst ? "a" : "b", code, session.Key);
                Assert.Equal(session.State.Me, resumed.State.Me);
                Assert.Equal(dropFirst ? first : second, resumed.State.Receipt);
                Assert.Equal(first, rooms.Submit("a", id, a ?? 0));
                Assert.Equal(second, rooms.Submit("b", id, b ?? 0));

                left += Points(index, a, b);
                right += Points(index, b, a);
                Assert.Equal(left, revealed.Players.Single(p => p.Name == "Ada").Score);
                Assert.Equal(right, revealed.Players.Single(p => p.Name == "Bo").Score);
                clock.Add(15);
                rooms.Tick();
            }

            // Assert
            var result = rooms.Read("host");
            Assert.True(result.Phase == "result", $"Seed {seed} ended in {result.Phase}");
            Assert.Equal(DateTimeOffset.UnixEpoch.AddMinutes(10), clock.GetUtcNow());
            Assert.Equal(2, result.Players.Length);
            Assert.Equal(left, result.Players.Single(p => p.Id == ada.State.Me).Score);
            Assert.Equal(right, result.Players.Single(p => p.Id == bo.State.Me).Score);
            Assert.Equal(left == right ? 2 : 1, result.Winners.Length);
            Assert.Equal(left >= right, result.Winners.Contains(ada.State.Me!.Value));
            Assert.Equal(right >= left, result.Winners.Contains(bo.State.Me!.Value));
        }
    }

    private static (int?, int?) Guesses(Random random, int index)
    {
        var answer = Answers[index];
        int Guess() => index < 5 ? random.Next(4) : answer + random.Next(-30, 31);
        var guess = Guess();

        return random.Next(8) switch
        {
            0 => (null, null),
            1 => (null, guess),
            2 => (guess, null),
            3 => (guess, guess),
            4 => (answer, answer),
            5 when index >= 5 => (answer - 3, answer + 3),
            _ => (guess, Guess())
        };
    }

    private static AnswerReceipt? Answer(Rooms rooms, string connection, Session player, Guid id,
        int? guess, DateTimeOffset time)
    {
        Assert.Null(rooms.Read(connection).Receipt);
        if (guess is not int value)
        {
            return null;
        }

        var expected = new AnswerReceipt(id, player.State.Me!.Value, value, time);
        Assert.Equal(expected, rooms.Submit(connection, id, value));
        Assert.Null(rooms.Submit(connection, id, value == 0 ? 1 : 0));
        Assert.Equal(expected, rooms.Read(connection).Receipt);
        return expected;
    }

    private static int Points(int index, int? guess, int? opponent)
    {
        if (guess is null)
        {
            return 0;
        }

        var answer = Answers[index];
        if (index < 5)
        {
            return guess == answer ? 100 : 0;
        }

        if (opponent.HasValue && Math.Abs(guess.Value - answer) > Math.Abs(opponent.Value - answer))
        {
            return 0;
        }

        return index == 11 ? 200 : 100;
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;

        public override DateTimeOffset GetUtcNow() => _now;

        public void Add(int seconds) => _now = _now.AddSeconds(seconds);

        public void Set(DateTimeOffset now) => _now = now;
    }
}
