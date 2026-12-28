using Microsoft.AspNetCore.SignalR;

namespace Studio77.Server.Tests;

public class ThirdActTests
{
    [Theory]
    [InlineData(2)]
    [InlineData(3)]
    [InlineData(16)]
    public void Party_FreezesBallotAndRevealsVotesOnlyAfterDeadline(int count)
    {
        var clock = new Clock();
        var rooms = new Rooms(clock, new Timing(), Episode.Load(false), thirdAct: ScheduledAct.Load(3));
        var host = rooms.CreateThirdAct("h");
        var first = rooms.Join("0", host.Code, "Åsa", "A");
        Assert.Throws<HubException>(() => rooms.Join("x", host.Code, " åsa ", "X"));
        Assert.Throws<HubException>(() => rooms.Advance("h"));
        for (var i = 1; i < count; i++)
            rooms.Join(i.ToString(), host.Code, $"Lag {i}", "B");
        if (count == 16)
            Assert.Throws<HubException>(() => rooms.Join("extra", host.Code, "Extra", "C"));

        rooms.Disconnect("0");
        Assert.Throws<HubException>(() => rooms.Advance("h"));
        rooms.Resume("0", host.Code, first.Key);
        var bluff = rooms.Advance("h");
        Assert.Equal("bluff", bluff.Phase);
        Assert.Equal(3, bluff.Options.Length);
        Assert.Throws<HubException>(() => rooms.Join("late", host.Code, "Sen", "C"));

        clock.At(rooms, 400);
        var majority = rooms.Read("h");
        Assert.Equal("majority", majority.Phase);
        Assert.Equal(2, majority.Options.Length);
        rooms.Submit("0", majority.QuestionId!.Value, 0);
        rooms.Submit("1", majority.QuestionId.Value, 1);
        Assert.Null(rooms.Read("h").Votes);
        Assert.Null(rooms.Read("h").Receipt);
        clock.At(rooms, 430);
        var tie = rooms.Read("h");
        Assert.Null(tie.CorrectAnswer);
        Assert.Equal(new[] { 1, 1 }, tie.Votes);
        Assert.All(tie.Players, p => Assert.Equal(0, p.Award));

        clock.At(rooms, 650);
        var ballot = rooms.Read("0");
        Assert.Equal("room", ballot.Phase);
        Assert.Equal(count, ballot.Options.Length);
        Assert.Null(ballot.Votes);
        var id = ballot.QuestionId!.Value;
        Assert.Null(rooms.Submit("0", id, count));
        var index = Array.IndexOf(ballot.Options, "Åsa");
        var receipt = rooms.Submit("0", id, index);
        rooms.Disconnect("0");
        rooms.Submit("1", id, index);
        var resumed = rooms.Resume("0", host.Code, first.Key).State;
        Assert.Equal(ballot.Options, resumed.Options);
        Assert.Equal(receipt, resumed.Receipt);
        Assert.Null(resumed.Votes);
        clock.At(rooms, 680);
        var result = rooms.Read("h");
        Assert.Equal(index, result.CorrectAnswer);
        Assert.Equal(2, result.Votes![index]);
        Assert.Equal(2, result.Votes.Sum());
        clock.At(rooms, 900);
        var end = rooms.Read("h");
        Assert.Equal("result", end.Phase);
        Assert.Equal(2, end.Winners.Length);
        Assert.Null(end.Votes);
    }

    private sealed class Clock : TimeProvider
    {
        private DateTimeOffset _now = DateTimeOffset.UnixEpoch;
        public override DateTimeOffset GetUtcNow() => _now;

        public void At(Rooms rooms, int second)
        {
            _now = DateTimeOffset.UnixEpoch.AddSeconds(second);
            rooms.Tick();
        }
    }
}
