# Build the release once with publish.ps1, then copy only the verified payload.
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY artifacts/show/ ./
ENV ASPNETCORE_HTTP_PORTS=8080 Show__Cloud=true DOTNET_PROCESSOR_COUNT=1 Logging__LogLevel__Microsoft=Warning
EXPOSE 8080
USER $APP_UID
ENTRYPOINT ["dotnet", "Studio77.Server.dll"]
