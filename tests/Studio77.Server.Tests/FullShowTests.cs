using Microsoft.AspNetCore.SignalR;
using System.Text.Json;

namespace Studio77.Server.Tests;

public class FullShowTests
{
    [Fact]
    public void ThousandShows_KeepReceiptsAndScoresAcrossThreeIntervals()
    {
        var acts = Enumerable.Range(1, 4).Select(ScheduledAct.Load).ToArray();
        var answers = new[] { "first", "second", "third", "fourth" }.Select(name =>
            JsonSerializer.Deserialize<JsonElement[]>(File.ReadAllText(Path.Combine(AppContext.BaseDirectory,
                "Episodes", $"{name}-act.json")))!.Select(q => q.GetProperty("answer").GetInt32()).ToArray()).ToArray();
        var pilot = Episode.Load(false);
        for (var run = 0; run < 1000; run++)
        {
            var clock = new Clock();
            var rooms = new Rooms(clock, new Timing(), pilot, null, acts[0], acts[1], acts[2], acts[3]);
            var host = rooms.CreateShow("h");
            var count = 2 + run % 15;
            var players = Enumerable.Range(0, count).Select(i => rooms.Join(i.ToString(), host.Code, $"Lag {i}", "A")).ToArray();
            var leader = run % count;
            var id = players[leader].State.Me;
            var name = leader.ToString();
            var rounds = 0;
            for (var act = 0; act < 4; act++)
            {
                var start = clock.GetUtcNow();
                rooms.Advance("h");
                if (act == 0) clock.Skip(rooms, 5);
                foreach (var answer in answers[act])
                {
                    var q = rooms.Read("h");
                    Assert.True(q.FullShow);
                    Assert.Equal(act + 1, q.ActNumber);
                    Assert.Null(q.CorrectAnswer);
                    Assert.Null(q.Votes);
                    if (q.Phase == "five") clock.Skip(rooms, 5);
                    var question = q.QuestionId!.Value;
                    var doubled = q.Phase == "risk";
                    var receipt = rooms.Submit(name, question, answer, doubled);
                    Assert.NotNull(receipt);
                    Assert.Equal(receipt, rooms.Submit(name, question, answer, doubled));
                    if (doubled) Assert.Null(rooms.Submit(name, question, answer));
                    if (q.Phase is "room" or "majority")
                        Assert.NotNull(rooms.Submit(((leader + 1) % count).ToString(), question, answer));
                    if (rounds == run % 76)
                    {
                        rooms.Disconnect(name);
                        Assert.Equal(receipt, rooms.Resume(name, host.Code, players[leader].Key).State.Receipt);
                    }
                    clock.To(rooms, q.Deadline!.Value);
                    var reveal = rooms.Read(name);
                    Assert.Equal("reveal", reveal.Phase);
                    Assert.Equal(receipt, reveal.Receipt);
                    Assert.Equal(q.Phase is "risk" or "duel" or "last" ? 200 : 100,
                        reveal.Players.Single(p => p.Id == id).Award);
                    clock.To(rooms, reveal.Deadline!.Value);
                    rounds++;
                }

                Assert.Equal(start.AddSeconds(900), clock.GetUtcNow());
                if (act == 3) break;
                var pause = rooms.Read("h");
                Assert.Equal("interval", pause.Phase);
                Assert.Null(pause.Deadline);
                Assert.Null(pause.QuestionId);
                Assert.Empty(pause.Winners);
                Assert.Throws<HubException>(() => rooms.Advance(name));
                if (count == 2)
                {
                    rooms.Disconnect(name);
                    Assert.Throws<HubException>(() => rooms.Advance("h"));
                    rooms.Resume(name, host.Code, players[leader].Key);
                }
                rooms.Disconnect("h");
                clock.Skip(rooms, run + 1);
                var resumed = rooms.Resume("h", host.Code, host.Key).State;
                Assert.Equal("interval", resumed.Phase);
                Assert.Equal(pause.Players, resumed.Players);
            }

            var end = rooms.Read("h");
            Assert.Equal(76, rounds);
            Assert.Equal("result", end.Phase);
            Assert.Equal(id, Assert.Single(end.Winners));
            Assert.Equal(9500, end.Players.Single(p => p.Id == id).Score);
        }
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _time = DateTimeOffset.UnixEpoch;
        public override DateTimeOffset GetUtcNow() => _time;
        public void Skip(Rooms rooms, int seconds) => To(rooms, _time.AddSeconds(seconds));
        public void To(Rooms rooms, DateTimeOffset time)
        {
            Assert.True(time > _time);
            _time = time;
            rooms.Tick();
        }
    }
}
