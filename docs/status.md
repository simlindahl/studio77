# STUDIO 77 – vägen till 1.0

## Kontrollpunkt efter Premium Labs XVI–XX

[Betakoden](https://github.com/simlindahl/studio77/commit/5162d841c4a14d4e9d12e64667e2ed62eda1150d) och [godkänd CI](https://github.com/simlindahl/studio77/actions/runs/52340697006) är utgångspunkt för speltest. Den lokalt byggda Studio77-Betaprov.zip har versionsrad `80e1b246f57091a7c34cba12294a0b9e0f81b45c`. Båda kodrevisionerna har samma Git-träd `2c7a4f9c59db3ec2b7f049f29ec638ab96050958`. Den lokala zip-filens SHA-256 är `3b0180fd0f9c0f09bd016f4b93f406a83aa1ad20d3af3f750cfaa146d1bd32a7`.

| Steg | Status och nästa kontroll |
|---|---|
| Spelbar beta | 70 server- och 82 domäntester passerade. [Alla 76 frågor och tre nätavbrott](lab-20.md) genomförda med styrd tid. Två kortade pilotspel överlappade i 132 sekunder. |
| Publikprov | [Pilot med två mobiler](speltest.md) och helkväll med riktiga deltagare saknas. Dokumentera hjälpbehov, hörbarhet och läsbarhet per akt. |
| Gruppbeta | Jämför [Duellen](lab-17.md) med få och många spelare. Kontrollera förståelsen av delad röstning och poäng innan regeländring. |
| Leverans | Öppna PR:er. Ingen extern driftmiljö vald. Verifiera den levererade versionen med QR, ljud, återanslutning och final i målmiljön före 1.0. |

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
