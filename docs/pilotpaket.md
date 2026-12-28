# Premium Labs XV – pilotpaket för speltest

Baslinjen är en publicerad mapp med spelet och separata startinstruktioner i källkoden. Vi provar ett portabelt paket med guide, versionsnummer och ett frivilligt PowerShell-skript för betrodda hemnät. Detta är en testkandidat för två spelare.

| Prov | Hypotes | Krav |
|---|---|---|
| 01 | En ren mapp räcker | Packa upp i ny katalog med mellanslag, starta från annan arbetskatalog |
| 02 | Speltestaren kan ange exakt bygge | VERSION.txt matchar byggd Git-revision |
| 03 | Båda avsnitten följer med | Validera pilot, extranummer och samtliga tio bilder |
| 04 | Rune finns lokalt | Alla filmer, ljud och klientfiler har innehåll |
| 05 | Undvik utvecklingsfiler | Inga testkataloger, privata nyckelfiler eller utvecklingsinställningar |
| 06 | Kontrollera utan serverstart | CheckOnly med loopback ger tydlig varning och lyckat svar |
| 07 | Neka olämplig adress | Anrop med 0.0.0.0 ska avvisas |
| 08 | Fånga ofullständig kopia | Kontroll ska avvisa paket med saknad mediefil |
| 09 | Startskriptet kan driva spelet | Via uppackad server, spela till slutet med två simulerade deltagare |
| 10 | Gör samma kontroller vid leverans | Kontroller i GitHub Actions före publicering av testpaketet |

## Gräns för leveransen

Speltest med fysiska mobiler och gemensam skärm återstår. Kontrollen av lokala nätverksadresser fungerar olika beroende på miljö och behörigheter. Det finns därför även en manuell startväg i SPELTEST.md. Servern kör okrypterad HTTP på valt lokalt gränssnitt. Skriptet öppnar inga portar i brandväggen och installerar inga program.

## Lokalt paketprov

Kör `pwsh -NoProfile -File publish.ps1` och därefter `bash tests/portable.sh` på Linux med PowerShell 7, .NET 10 och beroendena i tests/requirements.txt. Testet använder en tillfällig katalog med mellanslag, startar den uppackade servern från en annan katalog och stänger den efter provet.

De nio lokala kontrollerna passerade. Den äldre mappen saknade startskriptet och avvisades. I det nya provet godkändes båda avsnitten och deras filer. En borttagen rune.webm gav förväntat fel. Skriptet avvisade 0.0.0.0 och varnade för 127.0.0.1. Via loopback gick tre frågor igenom med en frånkopplad finalist och slutresultatet 200 mot 300. CI kör paketprovet före uppladdningen. Kontrollera alltid den aktuella körningens utfall.

Automatiskt val av nätverkskort kunde endast prövas med simulerade kort. PowerShell 7 användes på Linux. Windows PowerShell 5.1 och anslutning över hemmets wifi återstår. Programmet kräver ASP.NET Core Runtime 10. GitHub Actions sparar testpaketet i sju dagar.
