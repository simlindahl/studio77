# STUDIO 77 – vägen till 1.0

## Pilot för speltest

Pilotens källkod på GitHub är [15b2a1c](https://github.com/simlindahl/studio77/commit/15b2a1c42673c2103f581841b8a244fd6d5dc77c). [Byggkörningen](https://github.com/simlindahl/studio77/actions/runs/52333556982) innehåller tester och paketsteget. GitHub testar en sammanfogad PR-version. Ange därför alltid revisionen från paketets VERSION.txt i testanteckningarna.

Två avsnitt om tio minuter har tekniska prov. En tv och två separata mobiler i ett riktigt vardagsrum återstår. En tidig pilot spelades genom i realtid med simulerade klienter. De senare avsnitten provades parallellt i förkortat tempo. Pilotens faktiska användarupplevelse kan inte godkännas utifrån automatiska prov.

| Krav | Underlag | Återstår |
|---|---|---|
| M1-01 | [QR och lobby](lobby.md) | Två personer till start på under 60 sekunder |
| M1-02 | [Rune](tajming.md) och [textning](tillganglighet.md) | Kontrollera läsbarheten i soffan efter [separat öppning](tempo.md#runes-öppning) |
| M1-03–05 | [Luckor](luckor.md), [mobil](mobil.md) och [poäng](poang.md) | Svårighetsgrad och begriplighet i soffan |
| M1-06 | [Klocka och avbrott](klocka.md) | Verkligt nätbortfall och återställning under fem sekunder |
| M1-07 | [Generalrepetition](generalrepetition.md) | Upplevd final och prisutdelning |
| M1-08 | [Speltestprotokoll](speltest.md) | Hela speltestet med människor |

## Produktionsplattform

Första steget är en [körplan](korplan.md) med fyra akter. Körplanen kan repeteras i terminalen med paus och återstart från valfri sekund. Den ligger separat från pilotens två avsnitt. [Akt 1](akt1.md) använder nu körplanens tider i spelrummen. De nio grenarna i akt 2–4 behöver innehåll, regler och kontrollvyer innan hela programmet kan provas. Stöd för upp till 16 deltagare, gruppbeta och verifierad leverans av 1.0 återstår.

Ändra inte pilotens facit för att fylla ut timmen. Bevara originalmaterial och ge nya frågor och spelmoment egna kontroller. Musikgrenar behöver klarerat material. Säkerställ återupptagning före längre speltest.
