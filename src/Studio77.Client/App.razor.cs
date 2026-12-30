using Microsoft.AspNetCore.Components;
using Microsoft.AspNetCore.SignalR.Client;
using Microsoft.JSInterop;
using QRCoder;
using System.Text.Json;

namespace Studio77.Client;

public partial class App : IAsyncDisposable
{
    [Inject] private NavigationManager Nav { get; set; } = null!;
    [Inject] private IJSRuntime JS { get; set; } = null!;

    private record Player(Guid Id, string Name, string Avatar, int Score, bool Connected, int? Award);
    private record Receipt(int Answer, bool Doubled = false);
    private record ProgramInfo(string Id, string Title, string Theme, string[] Acts);
    private ProgramInfo[] specials = [];
    private record View(string Code, string Phase, Player[] Players, Guid? Me, bool Host,
        Guid? QuestionId, string? Kind, DateTimeOffset? Deadline, Receipt? Receipt,
        int? CorrectAnswer, Guid[] Winners, int Number, int Count, string Prompt, string[] Options,
        string? Image, int QuestionSeconds, string? Explanation, string? Reaction, string? NextKind,
        string? Memory, int ActNumber, int[]? Votes, bool FullShow, ProgramInfo? Special = null);
    private record Session(string Code, string Key, View State);
    private record Ticket(string Code, string Key);

    private static readonly (string Icon, string Label)[] Avatars =
    [
        ("★", "Stjärna"), ("♠", "Spader"), ("♥", "Hjärta"),
        ("☀", "Sol"), ("♫", "Not"), ("◆", "Ruter")
    ];
    private readonly CancellationTokenSource lifetime = new();
    private HubConnection hub = null!;
    private Ticket? ticket;
    private View? view;
    private string code = "", name = "", avatar = Avatars[0].Icon, guess = "", qr = "";
    private string announcement = "";
    private string? error;
    private Guid? pendingQuestion;
    private TimeSpan serverOffset;
    private int? NumericAnswer => int.TryParse(guess, System.Globalization.NumberStyles.AllowLeadingSign,
        System.Globalization.CultureInfo.InvariantCulture, out var value) ? value : null;
    private bool InvalidGuess => guess.Length > 0 && NumericAnswer is null;
    private string GuessHelp
    {
        get
        {
            if (!InvalidGuess) return "";
            var digits = guess[0] is '-' or '+' ? guess[1..] : guess;
            return digits.Length > 0 && digits.All(char.IsAsciiDigit)
                ? "Talet är för stort. Prova ett kortare tal."
                : "Skriv ett heltal, till exempel 77.";
        }
    }

    private bool joining, online, busy, muted, prefilled;
    private int rehearsal;
    private bool? hasShow;
    private bool doubled;
    private bool ValidCode => code.Length == 6 && code[0] != '0' && code.All(char.IsAsciiDigit);
    private bool CodeError => code.Length > 0 && !ValidCode;
    private bool CanJoin => online && !busy && ValidCode && !string.IsNullOrWhiteSpace(name);
    private (string Code, string Phase, int Number)? directed;
    // One row of numbers per picture in the round. Each group of three uncovers one clue.
    private static readonly int[][] RevealOrder =
    [
        [2, 8, 10, 4, 7, 9, 1, 6, 11, 3, 5, 12],
        [1, 6, 12, 3, 8, 10, 2, 5, 11, 4, 7, 9],
        [3, 5, 11, 1, 7, 10, 4, 6, 9, 2, 8, 12],
        [2, 7, 9, 4, 6, 11, 1, 8, 12, 3, 5, 10],
        [3, 6, 12, 1, 7, 11, 2, 8, 9, 4, 5, 10]
    ];

    private DateTimeOffset? LocalDeadline(View state) => state.Deadline - serverOffset;

    private (int Seconds, int Visible) ReadClock(View state)
    {
        if (LocalDeadline(state) is not { } end) return (0, 0);
        var left = Math.Max(0, (end - DateTimeOffset.UtcNow).TotalSeconds);
        var quarter = Math.Clamp((int)(4 * (1 - left / Math.Max(1, state.QuestionSeconds))), 0, 3);
        return ((int)Math.Ceiling(left), 3 * (quarter + 1));
    }

    protected override async Task OnInitializedAsync()
    {
        var query = System.Web.HttpUtility.ParseQueryString(new Uri(Nav.Uri).Query);
        code = query["rum"] ?? "";
        rehearsal = query["akt"] switch { "1" => 1, "2" => 2, "3" => 3, "4" => 4, _ => 0 };
        joining = code.Length > 0;
        prefilled = ValidCode;
        hub = new HubConnectionBuilder().WithUrl(Nav.ToAbsoluteUri("show")).Build();
        hub.On<View>("State", state => InvokeAsync(() => Update(state)));
        hub.Closed += reason => InvokeAsync(() =>
        {
            online = false;
            StateHasChanged();
            _ = Connect();
        });
        var saved = await JS.InvokeAsync<string?>("sessionStorage.getItem", "studio77");
        if (saved != null && JsonSerializer.Deserialize<Ticket>(saved) is { } stored &&
            (code == "" || stored.Code == code))
            ticket = stored;
        _ = Tick();
        await Connect();
    }

    protected override async Task OnAfterRenderAsync(bool firstRender)
    {
        if (view is { Host: false } mobile && (mobile.FullShow || mobile.ActNumber is 3 or 4))
        {
            var step = (mobile.Code, mobile.Phase, mobile.Number);
            if (directed != step)
            {
                directed = step;
                await JS.InvokeVoidAsync("window.scrollTo", 0, 0);
            }
            return;
        }

        if (view is not { Host: true } host) return;
        var scene = (host.Code, host.Phase, host.Number);
        if (directed == scene) return;
        directed = scene;
        await JS.InvokeVoidAsync("studio.direct", host.Phase, host.Number, muted, host.Reaction,
            LocalDeadline(host), host.QuestionSeconds, host.ActNumber, host.QuestionId,
            host.Phase == "reveal" ? host.Players.Count(p => p.Award is > 0) : 0);
    }

    private async Task ToggleSound()
    {
        muted = !muted;
        await JS.InvokeVoidAsync("studio.mute", muted);
    }

    private async Task SyncClock()
    {
        using var budget = CancellationTokenSource.CreateLinkedTokenSource(lifetime.Token);
        budget.CancelAfter(TimeSpan.FromSeconds(1));
        var shortest = TimeSpan.MaxValue;
        try
        {
            for (var sample = 0; sample < 2; sample++)
            {
                var sent = DateTimeOffset.UtcNow;
                var timestamp = await hub.InvokeAsync<long>("ServerTime", budget.Token);
                var roundTrip = DateTimeOffset.UtcNow - sent;
                if (roundTrip < TimeSpan.Zero || roundTrip >= shortest || budget.IsCancellationRequested)
                    continue;

                var midpoint = sent + roundTrip / 2;
                serverOffset = DateTimeOffset.FromUnixTimeMilliseconds(timestamp) - midpoint;
                shortest = roundTrip;
            }
        }
        catch (Microsoft.AspNetCore.SignalR.HubException)
        {
            // Older hosts do not implement ServerTime. Room access is independent of clock sync.
        }
        catch (OperationCanceledException) when (!lifetime.IsCancellationRequested)
        {
            // Keep the last estimate if the network is slow.
        }
    }

    private async Task Connect()
    {
        while (!lifetime.IsCancellationRequested)
        {
            try
            {
                if (hub.State == HubConnectionState.Disconnected)
                {
                    await hub.StartAsync(lifetime.Token);
                    await SyncClock();
                }
                if (ticket is null && hasShow is null && rehearsal == 0)
                {
                    try { hasShow = await hub.InvokeAsync<bool>("HasShow", lifetime.Token); }
                    catch (Microsoft.AspNetCore.SignalR.HubException) { hasShow = false; }
                    if (hasShow == true)
                    {
                        try { specials = await hub.InvokeAsync<ProgramInfo[]>("Specials", lifetime.Token); }
                        catch (Microsoft.AspNetCore.SignalR.HubException) { specials = []; }
                    }
                }
                if (ticket is not null)
                    await Enter(await hub.InvokeAsync<Session>("Resume", ticket.Code, ticket.Key));
                online = true;
                StateHasChanged();
                return;
            }
            catch (Microsoft.AspNetCore.SignalR.HubException)
            {
                await Forget();
                error = "Rummet är stängt. Välj ett nytt spel.";
            }
            catch (Exception) when (!lifetime.IsCancellationRequested)
            {
                await Task.Delay(1000, lifetime.Token);
            }
        }
    }

    private async Task Tick()
    {
        (int Seconds, int Visible) previous = default;
        while (!lifetime.IsCancellationRequested)
        {
            var precise = view is { Host: true, Phase: "picture" } or { Phase: "five", Prompt: "" } ||
                view?.Phase == "reveal" && LocalDeadline(view) is { } end && (end - DateTimeOffset.UtcNow).TotalSeconds <= 6;
            await Task.Delay(precise ? 100 : 500, lifetime.Token);
            if (view?.Deadline == null) continue;
            var clock = ReadClock(view);
            if (clock == previous) continue;
            previous = clock;
            StateHasChanged();
        }
    }

    private async Task Enter(Session session)
    {
        ticket = new Ticket(session.Code, session.Key);
        Update(session.State);
        await JS.InvokeVoidAsync("sessionStorage.setItem", "studio77", JsonSerializer.Serialize(ticket));
    }

    private void Update(View state)
    {
        if (view?.QuestionId != state.QuestionId) doubled = false;
        if (view?.QuestionId != state.QuestionId || view?.Phase != state.Phase || view?.Prompt != state.Prompt)
        {
            announcement = Announce(state);
            guess = "";
            error = null;
        }
        if (state.Host && state.Phase == "lobby" && qr.Length == 0)
        {
            using var data = QRCodeGenerator.GenerateQrCode(Nav.BaseUri + "?rum=" + Uri.EscapeDataString(state.Code), QRCodeGenerator.ECCLevel.M);
            using var image = new PngByteQRCode(data);
            qr = "data:image/png;base64," + Convert.ToBase64String(image.GetGraphic(8));
        }
        view = state;
        StateHasChanged();
    }

    private async Task Run(Func<Task> action)
    {
        if (busy || !online) return;
        error = null;
        busy = true;
        try { await action(); }
        catch (Exception)
        {
            error = "Det gick inte. Kontrollera rumskod och anslutning och försök igen.";
        }
        finally { busy = false; }
    }

    private Task Create() => Run(async () => await Enter(await hub.InvokeAsync<Session>(rehearsal switch
    {
        1 => "CreateFirstAct",
        2 => "CreateSecondAct",
        3 => "CreateThirdAct",
        4 => "CreateFourthAct",
        _ => "Create"
    })));
    private Task CreateSpecial(string id) =>
        Run(async () => await Enter(await hub.InvokeAsync<Session>("CreateSpecial", id)));

    private Task CreateShow() => Run(async () => await Enter(await hub.InvokeAsync<Session>("CreateShow")));
    private Task CreateEncore() => Run(async () => await Enter(await hub.InvokeAsync<Session>("CreateEncore")));
    private void ClearError() => error = null;

    private void Back()
    {
        joining = false;
        ClearError();
    }

    private Task Join()
    {
        if (!CanJoin) return Task.CompletedTask;
        return Run(async () =>
        {
            try
            {
                await Enter(await hub.InvokeAsync<Session>("Join", code, name.Trim(), avatar));
                var roomUrl = Nav.GetUriWithQueryParameter("rum", code);
                if (roomUrl != Nav.Uri) Nav.NavigateTo(roomUrl, replace: true);
            }
            catch (Microsoft.AspNetCore.SignalR.HubException ex) when (ex.Message.Contains("Namnet används redan", StringComparison.Ordinal))
            {
                error = "Namnet används redan. Välj ett annat namn.";
            }
            catch (Microsoft.AspNetCore.SignalR.HubException)
            {
                error = "Rummet saknas eller är fullt. Kontrollera koden på TV:n.";
            }
        });
    }

    private Task ReleaseSeat(Guid playerId) => Run(async () =>
    {
        if (!await hub.InvokeAsync<bool>("ReleaseSeat", playerId))
            error = "Platsen har ändrats. Kontrollera deltagarlistan.";
    });

    private Task Start() => Run(() => hub.InvokeAsync("Advance"));

    private static string FirstRound(View state) => RoundTitle(state.ActNumber switch { 1 => "five", 2 => "intro", 3 => "bluff", 4 => "risk", _ => "picture" });

    private static string NextAct(View state) =>
        state.Special is { } special && state.ActNumber is >= 1 and < 4
            ? special.Acts[state.ActNumber]
            : state.ActNumber switch
    {
        1 => "Minnesmaskinen",
        2 => "Vänner och fiender",
        3 => "Allt står på spel",
        _ => ""
    };

    private static string Announce(View state) => state.Phase switch
    {
        "interval" => $"Paus. Nästa akt är {NextAct(state)}.",
        "welcome" => $"Rune hälsar välkommen. Först ut är {FirstRound(state)}.",
        "five" when state.Prompt.Length == 0 => state.Host ? "Kom ihåg det du ser på TV:n." : "Titta på TV:n.",
        "five" or "picture" or "intro" or "timeline" or "connection" or "bluff" or "majority" or "room" or "risk" or "duel" or "last" or "closest" or "final" =>
            $"Fråga {state.Number}. {state.Prompt} {Points(state.Kind)} poäng.",
        "reveal" when state.CorrectAnswer is int answer =>
            $"Rätt svar på fråga {state.Number} är {AnswerText(state, answer)}.",
        "reveal" => "Ingen vinnare.",
        "result" => $"Segern går till {string.Join(" och ", state.Players
            .Where(player => state.Winners.Contains(player.Id)).Select(player => player.Name))}.",
        _ => ""
    };

    private static string NextScene(View state) => state.NextKind switch
    {
        null when state.FullShow && state.ActNumber < 4 => "Paus",
        null => "Prisutdelning",
        var next when next == state.Kind => "Nästa fråga",
        _ => RoundTitle(state.NextKind)
    };

    private static string RoundTitle(string? kind) => kind switch
    {
        "risk" => "Riskkapital",
        "duel" => "Duellen",
        "last" => "Sista ordet",
        "bluff" => "Bluffmakaren",
        "majority" => "Majoriteten",
        "room" => "Vem i rummet",
        "intro" => "Gissa introt",
        "timeline" => "Före eller efter",
        "connection" => "Röda tråden",
        "five" => "Fem sekunder",
        "picture" => "Bit för bit",
        "closest" => "På håret",
        "final" => "Minifinal",
        _ => "Nästa fråga"
    };

    private static string Points(string? kind) => kind switch
    {
        "risk" or "duel" => "100 eller 200",
        "last" or "final" => "200",
        _ => "100"
    };

    private static string OwnAnswer(View state, Receipt receipt) =>
        AnswerText(state, receipt.Answer) + (state.Kind == "risk" ? receipt.Doubled ? " · Dubbel" : " · Säkert" : "");

    private static string AwardText(int award) => award >= 0 ? $"+{award}" : award.ToString();

    private static string FinalStakes(Player first, Player second) =>
        Math.Abs(first.Score - second.Score) switch
        {
            0 => "Lika poäng. Vid lika utfall blir det delad seger.",
            100 => "100 poäng skiljer. Tvåan kan gå om genom att ensam komma närmast.",
            200 => "200 poäng skiljer. Tvåan kan nå delad seger genom att ensam komma närmast.",
            var gap => $"{gap} poäng skiljer. Hur mycket kan avståndet krympa?"
        };

    private static string AnswerText(View state, int answer) =>
        state.Options.Length > 0 ? state.Options[answer] : answer.ToString();

    private void FlipSign()
    {
        guess = guess.StartsWith('-') ? guess[1..] : "-" + guess.TrimStart('+');
        ClearError();
    }

    private Task SubmitGuess(Guid question) => NumericAnswer is int value
        ? Submit(question, value) : Task.CompletedTask;

    private async Task Submit(Guid question, int answer)
    {
        if (!online || busy || pendingQuestion == question || view?.QuestionId != question ||
            view.Receipt != null || view.Phase is "reveal" or "result") return;

        pendingQuestion = question;
        ClearError();
        try
        {
            var method = view.Kind == "risk" && doubled ? "SubmitDouble" : "Submit";
            var receipt = await hub.InvokeAsync<Receipt?>(method, question, answer);
            if (view?.QuestionId != question || view.Receipt != null) return;
            if (receipt != null) view = view with { Receipt = receipt };
            else if (view.Phase == view.Kind) error = "Svaret togs inte emot.";
        }
        catch (Exception)
        {
            if (view?.QuestionId == question && view.Phase == view.Kind && view.Receipt == null)
                error = "Inget kvitto. Kontrollera anslutningen och försök igen.";
        }
        finally
        {
            if (pendingQuestion == question) pendingQuestion = null;
        }
    }

    private async Task Forget()
    {
        ticket = null;
        view = null;
        announcement = "";
        qr = "";
        await JS.InvokeVoidAsync("sessionStorage.removeItem", "studio77");
    }

    private async Task Restart()
    {
        var act = view is { Host: true, FullShow: false } host ? host.ActNumber : 0;
        await Forget();
        Nav.NavigateTo(act > 0 ? Nav.BaseUri + $"?akt={act}" : Nav.BaseUri, true);
    }

    public async ValueTask DisposeAsync()
    {
        await lifetime.CancelAsync();
        await hub.DisposeAsync();
        lifetime.Dispose();
    }
}
