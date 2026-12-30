using Microsoft.AspNetCore.SignalR;
using Studio77.Domain;

namespace Studio77.Server;

public sealed class ShowHub(Rooms rooms) : Hub
{
    public ShowInfo[] Specials() => rooms.Specials.Select(show => show.Info).ToArray();

    public Session CreateSpecial(string id) => Run(connection => rooms.CreateSpecial(connection, id));

    public bool HasShow() => rooms.HasShow;

    public long ServerTime() => rooms.ServerTime();

    public Session Create() => Run(rooms.Create);

    public Session CreateShow() => Run(rooms.CreateShow);

    public Session CreateFourthAct() => Run(rooms.CreateFourthAct);

    public Session CreateThirdAct() => Run(rooms.CreateThirdAct);

    public Session CreateSecondAct() => Run(rooms.CreateSecondAct);

    public Session CreateFirstAct() => Run(rooms.CreateFirstAct);

    public Session CreateEncore() => Run(rooms.CreateEncore);

    public Session Join(string code, string name, string avatar) =>
        Run(id => rooms.Join(id, code, name, avatar));

    public Session Resume(string code, string key) => Run(id => rooms.Resume(id, code, key));

    public bool ReleaseSeat(Guid playerId) => Run(id => rooms.ReleaseSeat(id, playerId));

    public State Advance() => Run(rooms.Advance);

    public State Read() => Run(rooms.Read);

    public AnswerReceipt? SubmitDouble(Guid questionId, int? answer) =>
        Run(id => rooms.Submit(id, questionId, answer, doubled: true));

    public AnswerReceipt? Submit(Guid questionId, int? answer) =>
        Run(id => rooms.Submit(id, questionId, answer));

    public override Task OnDisconnectedAsync(Exception? exception)
    {
        lock (rooms)
        {
            rooms.Disconnect(Context.ConnectionId);
        }

        return base.OnDisconnectedAsync(exception);
    }

    private T Run<T>(Func<string, T> action)
    {
        lock (rooms)
        {
            rooms.Tick();
            return action(Context.ConnectionId);
        }
    }
}

public sealed class ShowClock(Rooms rooms, IHubContext<ShowHub> hub) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromMilliseconds(100));
        while (await timer.WaitForNextTickAsync(stoppingToken))
        {
            (string Connection, State State)[] updates;
            lock (rooms)
            {
                rooms.Tick();
                updates = rooms.Changes().ToArray();
            }

            await Task.WhenAll(updates.Select(update =>
                hub.Clients.Client(update.Connection).SendAsync("State", update.State, stoppingToken)));
        }
    }
}
