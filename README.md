# STUDIO 77

Rune leder en svensk frågeshow från en miniatyrstudio i valnöt, mässing och sammet. TV:n visar showen. Varje spelare eller lag svarar med sin mobil.

[Slå på studion](https://simlindahl.github.io/studio77/) · [XXIII · Kontrollrummet](docs/lab-23.md) · [XXII · Innan sändning](docs/lab-22.md) · [XXI · Studio i molnet](docs/azure.md)

## Spela hela kvällen

Välj **Spela hela kvällen** för [fyra akter med Rune](docs/helkvall.md). Samma rum och poängställning följer 2–16 spelare genom tolv grenar och 76 frågor. Speltiden är en timme plus tre pauser som värden avslutar.

Premium Labs [XVI · Tempo](docs/lab-16.md) · [XVII · Balans](docs/lab-17.md) · [XVIII · Rune](docs/lab-18.md) · [XIX · Aktövergångar](docs/lab-19.md) · [XX · Generalrepetition](docs/lab-20.md)

## Tiominuterspiloten

[Sändningsklart](docs/sandningsklart.md) är en tio minuter lång pilot. Välj **Skapa spel** för resan genom fem städer eller **Spela extranumret** för tolv nya frågor med föremål från 70-talet. Kör testerna med .NET 10 och `dotnet test tests/Studio77.Domain.Tests -c Release`.

Spelrummet körs i ASP.NET Core med SignalR. Servern ordnar inkommande svar per rum och avgör tiden. Blazor WebAssembly visar kontrollerna och Rune medverkar i förinspelade bredbildsklipp från Blender och Cycles (640 × 360, 24 bilder/s). Prova först med två mobiler, inklusive ett avbrott efter bekräftat svar.

## Repetera akterna

Lägg till `?akt=1` i serverns adress på TV:n och välj **Repetera akt 1**. [Ridån går upp](docs/akt1.md) ger två spelare 22 frågor på 15 minuter med minnesprovet Fem sekunder, Bit för bit och På håret.

Välj `?akt=2` för [Minnesmaskinen](docs/akt2.md). Lyssna på sex originalintro, red ut händelserna bakom scenen och lös musikgåtor. Med `?akt=3` kan 2–16 spelare prova [Vänner och fiender](docs/akt3.md). Välj `?akt=4` för [Allt står på spel](docs/helkvall.md#allt-står-på-spel).

## Vägen till premiär

Helkvällen finns för teknisk repetition. Speltest med människor och gruppbeta återstår före premiären.

| Akt | Grenar |
| --- | --- |
| Ridån går upp | Fem sekunder, Bit för bit, På håret |
| Minnesmaskinen | Gissa introt, Före eller efter, Röda tråden |
| Vänner och fiender | Bluffmakaren, Majoriteten, Vem i rummet |
| Allt står på spel | Riskkapital, Duellen, Sista ordet |

## Premium Labs

Tio experiment per område. Lås hypotes, referens, mätetal och stoppvillkor före varje försök. Granska resultatet oberoende och kontrollera vinnaren på nya exempel innan den införs.

- I till V omfattar scenografi, kameraregi, Rune, komisk tajming och ljud.
- VI till X omfattar lobby, mobilkontroller, tävlingsmekanik, rättvisa och tempo.
- XI till XV omfattar delaktighet, återspelning, nät och prestanda, helheten och release.

Första försöket jämför frågetext direkt på scenen med samma text på en mörk skylt. Mät lägsta kontrast vid tre ljuslägen i 720p och 1080p. Behåll skylten endast om den förbättrar lägsta kontrast till minst 4,5 gånger bakgrundens nivå enligt WCAG:s kontrastformel utan att täcka Rune eller svar. Kontrollera sedan en tidigare oanvänd finalscen och läsbarheten från soffan.

Inför premiär krävs bland annat 1 000 felfria simulerade spel, inga förlorade bekräftade svar och dokumenterade speltester med människor. Sikta på 60 bilder per sekund med lägst 30, lokal återkoppling under 50 ms och återanslutning under fem sekunder.

## Kör teknikprovet

Installera .NET 10 SDK och PowerShell 7.3 eller senare. Från projektroten kör du följande.

```powershell
pwsh -NoProfile -File publish.ps1
Set-Location artifacts/show
dotnet Studio77.Server.dll --urls http://127.0.0.1:5188
```

Bygget ersätter katalogerna `artifacts/client` och `artifacts/show`. Öppna adressen på värdskärmen. Välj **Skapa spel**. För test på en dator kan två separata webbläsarprofiler gå med via rumskoden. För två mobiler på samma betrodda lokala nät behöver värden lyssna på datorns LAN-adress och TV:n öppna den adressen så att QR-koden blir rätt. Använd inga personuppgifter över okrypterad HTTP.

Pilotens rum har plats för två spelare. Återanslut i samma flik. Rummen ligger i minnet och försvinner vid serveromstart. Rune öppnar i fem sekunder innan första bilden visas. Pilotens fem bilder, sex sifferfrågor och minifinal får vardera 35 sekunder för svar. Första facit ligger kvar i 10 sekunder och övriga i 15. Vid facit 5 och 9 gör Rune korta inhopp på TV:n. Efter prisjingeln bugar han. Vid dubbla rätt, ledarbyte och delade poäng kan Rune även kommentera utfallet. På mindre värdskärmar får välkomsthälsningen enbart ljud och övriga videoinslag utgår. Show__Smoke=true väljer ett separat testavsnitt med tre frågor.

## Kontroller

- Kör `dotnet test tests/Studio77.Server.Tests -c Release` för serverreglerna.
- Se GitHub Actions för integrationstest med två samtidiga SignalR-klienter och en värd.
- För webbläsartestet, sätt miljövariablerna `Show__QuestionSeconds=6` och `Show__RevealSeconds=2` före serverstart på port 5188. Installera `python -m pip install -r tests/screens-requirements.txt` och `python -m playwright install chromium`. Kör `python tests/screens.py` från projektroten. Skärmbilder hamnar i `artifacts/screens`.
- [Första kontrastförsöket](docs/lab-01.md) jämför två sätt att placera text vid rampljuset.

[Packa upp och speltesta piloten](docs/speltest.md)

[Scenprov med TV och mobiler](docs/scenprov.md)

[Kameraregi och klipptester](docs/kameraregi.md)

[Runes tre reaktioner på spelarnas svar](docs/reaktioner.md)

[Runes röst och komiska tajming](docs/tajming.md)

[Finalmusik och ljudsignaler](docs/ljud.md)

[Från QR-kod till första frågan](docs/lobby.md)

[Mobilkontroller och svarskvitton](docs/mobil.md)

[Bit för bit och avståndet till rätt svar](docs/luckor.md)

[Poängbalans och fyra finallägen](docs/poang.md)

[Tempo och övergångar](docs/tempo.md)

[Textning och tangentbordsstöd](docs/tillganglighet.md)

[Extranumret och dess tolv frågor](docs/extra.md)

[Klocksynk och nätavbrott](docs/klocka.md)

[Generalrepetition med två samtidiga rum](docs/generalrepetition.md)

[Innehåll och verifiering av pilotpaketet](docs/pilotpaket.md)

[Körplan och tidskontroll för fyra akter](docs/korplan.md)

[Status mot 1.0 och kvarvarande speltest](docs/status.md)
