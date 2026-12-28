# STUDIO 77 – vägen till 1.0

## Beta 3 · redo för speltest med publik

[PR 1–4 är mergade i main](https://github.com/simlindahl/studio77/commit/c061667532885831cd39052eed8cb2f7d74fabce). [CI för PR 4](https://github.com/simlindahl/studio77/actions/runs/52360397880) passerade. Vi har ingen separat bekräftad körning på merge-committen.

Det uppackade paketet `Studio77-Beta3.zip` användes för en sammanhängande timme med tre simulerade Chromium-vyer och ordinarie serverklocka. Paketets lokala revision är `b51b7964dc88b63ed453c14ee23e5a3d69672913`. SHA-256 är `ffcc450cc792e4a705ab5390550c5ed212eb19e58d17abb80f9312aa124d9b4d`. Spelkoden överensstämmer med main. Den sista ändringen i PR 4 gällde testets tidtagning och dokumentation. Körningen använde den tidigare avläsningen, utan simulerade avbrott och utan automatiska tidsgränser för avvikelsen.

| Akt | Frågor | Aktlängd i sekunder | Median för facitavvikelse i sekunder | Största avvikelse i sekunder |
|---|---:|---:|---:|---:|
| 1 | 22 | 900,289 | 0,295 | 0,310 |
| 2 | 20 | 900,292 | 0,298 | 0,324 |
| 3 | 15 | 900,288 | 0,298 | 0,314 |
| 4 | 19 | 900,290 | 0,295 | 0,306 |

Alla 76 facit stämde på samtliga skärmar. Resultatet blev 9500 mot 1000. Avvikelserna inkluderar tiden för att kontrollera skärmarna. Aktlängderna inkluderar avläsning av paus eller vinnare och summeras till 3601,159 sekunder utan pauser. Sex olika intro hämtades en gång vardera med HTTP 206. Samtliga spelades till slutet vid åtta sekunder utan tyst läge. Den extra hämtning som underkände [Beta 2](helkvall.md) uteblev.

### Kvar före 1.0

1. Genomför [piloten](speltest.md) med två personer, två fysiska mobiler och en gemensam skärm enligt [M1-08](sandningsklart.md). Anteckna hjälptillfällen, hörbarhet, läsbarhet och tid för start och återanslutning.
2. Spela hela kvällen med publik. Följ upp [läsbelastning](lab-16.md), [Duellen och röstningarna](lab-17.md), [Rune](lab-18.md) och [pauserna](lab-19.md). Notera vilket akt- och frågenummer varje observation gäller. Håll isär upplevelse och tekniska fel.
3. Verifiera vald leveransmiljö med QR, ljud, återanslutning och final. Ingen extern driftmiljö är vald.

## Tidigare kontrollpunkt efter Premium Labs XVI–XX

[Betakoden](https://github.com/simlindahl/studio77/commit/5162d841c4a14d4e9d12e64667e2ed62eda1150d) klarade [76 frågor och tre nätavbrott](lab-20.md) med styrd tid. Två kortade pilotspel överlappade i 132 sekunder.

## Tidigare spelbar helkväll

[Repetitionsversionen](https://github.com/simlindahl/studio77/commit/0849ad79baae15371478d260551d7301c62d5709) innehåller hela programmet. [Testprotokollet](helkvall.md) skiljer de 1 000 simuleringarna från kontrollen av alla 76 frågor i Chromium. Båda använde styrd tid. I ett annat prov deltog en TV-vy, en mobilvy och 15 SignalR-klienter. Riktiga deltagare och fysiska enheter återstår inför beta.

## Pilot för speltest

Pilotens källkod på GitHub är [15b2a1c](https://github.com/simlindahl/studio77/commit/15b2a1c42673c2103f581841b8a244fd6d5dc77c). [Byggkörningen](https://github.com/simlindahl/studio77/actions/runs/52333556982) innehåller tester och paketsteget. GitHub testar en sammanfogad PR-version. Ange därför alltid revisionen från paketets VERSION.txt i testanteckningarna.

Två avsnitt om tio minuter har tekniska prov. En tv och två separata mobiler i ett riktigt vardagsrum återstår. Efter ändringen till fem sekunders öppning tog piloten 600,12 sekunder i Chromium med två simulerade mobilklienter. Samtliga tolv facit kom inom en halv sekund från planerad tid. De senare avsnitten provades parallellt i förkortat tempo. Pilotens faktiska användarupplevelse kan inte godkännas utifrån automatiska prov.

| Krav | Underlag | Återstår |
|---|---|---|
| M1-01 | [QR och lobby](lobby.md) | Två personer till start på under 60 sekunder |
| M1-02 | [Rune](tajming.md) och [textning](tillganglighet.md) | Kontrollera läsbarheten i soffan efter [separat öppning](tempo.md#runes-öppning) |
| M1-03–05 | [Luckor](luckor.md), [mobil](mobil.md) och [poäng](poang.md) | Svårighetsgrad och begriplighet i soffan |
| M1-06 | [Klocka och avbrott](klocka.md) | Verkligt nätbortfall och återställning under fem sekunder |
| M1-07 | [Generalrepetition](generalrepetition.md) | Upplevd final och prisutdelning |
| M1-08 | [Speltestprotokoll](speltest.md) | Hela speltestet med människor |

## Produktionsplattform

Första steget är en [körplan](korplan.md) med fyra akter. Körplanen kan repeteras i terminalen med paus och återstart från valfri sekund. Den ligger separat från pilotens två avsnitt. [Akt 1](akt1.md) använder nu körplanens tider i spelrummen. [Akt 2](akt2.md) kan spelas separat med sex originalintro. [Akt 3](akt3.md) stöder upp till 16 deltagare i ett eget rum. [Helkvällen](helkvall.md) kopplar ihop alla fyra akterna och har provats med styrd tid. Akt 1 tog 900,22 sekunder i ett separat realtidsprov i Chromium med simulerade mobilklienter. Verkliga speltester, gruppbeta och verifierad leverans av 1.0 återstår.

Ändra inte pilotens facit för att fylla ut timmen. Bevara originalmaterial och ge nya frågor och spelmoment egna kontroller. Musikgrenar behöver klarerat material. Säkerställ återupptagning före längre speltest.
