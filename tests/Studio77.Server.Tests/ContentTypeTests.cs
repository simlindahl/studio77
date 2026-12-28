namespace Studio77.Server.Tests;

public class ContentTypeTests
{
    [Fact]
    public void Blazor_CanServeGlobalizationData()
    {
        // Arrange
        var provider = new BlazorContentTypes();

        // Act
        var mapped = provider.TryGetContentType("icudt.dat", out var type);

        // Assert
        Assert.True(mapped);
        Assert.Equal("application/octet-stream", type);
    }
}
