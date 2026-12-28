namespace Studio77.Server.Tests;

public class ServerTimeTests
{
    [Fact]
    public void ServerTime_UsesCurrentUnixMillisecondsWithoutJoiningARoom()
    {
        // Arrange
        var clock = new Clock();
        var hub = new ShowHub(new Rooms(clock, new Timing(), Episode.Load(true)));

        // Act
        var first = hub.ServerTime();
        clock.Now = clock.Now.AddMilliseconds(517);
        var second = hub.ServerTime();

        // Assert
        Assert.Equal(1_700_000_000_123L, first);
        Assert.Equal(1_700_000_000_640L, second);
    }

    private sealed class Clock : TimeProvider
    {
        public DateTimeOffset Now { get; set; } = DateTimeOffset.FromUnixTimeMilliseconds(1_700_000_000_123L);

        public override DateTimeOffset GetUtcNow() => Now;
    }
}
