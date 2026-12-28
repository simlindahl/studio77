using Microsoft.AspNetCore.StaticFiles;

namespace Studio77.Server;

public sealed class BlazorContentTypes : FileExtensionContentTypeProvider
{
    public BlazorContentTypes()
    {
        Mappings[".dat"] = "application/octet-stream";
    }
}
