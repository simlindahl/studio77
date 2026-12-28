# Körplan för fyra akter

Det första utkastet fördelar en timme på 76 omgångar. Varje akt har tre grenar och varar exakt 900 sekunder. Pauser räknas utanför. Instruktioner och repliker ska rymmas inom angiven tid. Antal och fördelning är förslag för redaktionellt arbete. De behöver provas med deltagare.

| Akt | Gren | Omgångar | Svar + facit i sekunder | Start |
|---|---|---:|---|---|
| Ridån går upp | Fem sekunder | 10 | 18 + 12 | 00:00 |
| | Bit för bit | 6 | 35 + 15 | 05:00 |
| | På håret | 6 | 35 + 15 | 10:00 |
| Minnesmaskinen | Gissa introt | 6 | 30 + 15 | 15:00 |
| | Före eller efter | 8 | 18 + 12 | 19:30 |
| | Röda tråden | 6 | 45 + 20 | 23:30 |
| Vänner och fiender | Bluffmakaren | 5 | 55 + 25 | 30:00 |
| | Majoriteten | 5 | 30 + 20 | 36:40 |
| | Vem i rummet | 5 | 30 + 20 | 40:50 |
| Allt står på spel | Riskkapital | 5 | 45 + 15 | 45:00 |
| | Duellen | 8 | 20 + 10 | 50:00 |
| | Sista ordet | 6 | 40 + 20 | 54:00 |

## Prova en annan fördelning

Ändra en kopia av [kvall.json](../shows/kvall.json). Kör följande från projektroten och byt filnamn till din kopia.

```sh
dotnet run --project tools/Studio77.Schedule -c Release -- shows/kvall.json
```

Varje gren behöver ett eget id, en rubrik och positiva heltal för antal omgångar, svarstid och facittid. Verktyget avvisar bland annat okända fält, dubbletter och akter som blir för långa eller korta. Varje tidsintervall inkluderar sin start och slutar precis där nästa börjar. Vid 900 sekunder gäller första omgången i andra akten. Vid 3 600 sekunder är programmet slut.

## Repetera ett avsnitt

Börja en sekund före första aktbytet med följande kommando.

```sh
dotnet run --project tools/Studio77.Schedule -c Release -- shows/kvall.json --repetera 14:59
```

Klockan står i paus tills du trycker Enter. Tryck Enter igen för paus. Skriv q och tryck Enter för att få en tid att starta från i samma körplan. Vid omstart avrundas tiden nedåt till hel sekund. Om du utelämnar tiden börjar repetitionen vid 00:00.

Terminalen skriver ut akt, gren, omgång och om den visar svarstid eller facit. Varje rad anger tiden då läget ändrades. Repetitionen stannar vid 60:00. Den styr inga spelrum och sparar inga deltagaruppgifter.

Kör `bash tests/rehearsal.sh` efter Release-bygget för att prova paus, aktbyte, avslut och ogiltig starttid. Domäntesterna i RehearsalClockTests använder styrd tid för bland annat 100 pauser och återställning efter ett avbrott.

## Status

[Första akten](akt1.md) är spelbar separat. Öppningen ligger i körplanen och tar fem sekunder från första facit. Det första svarsblocket på 18 sekunder innehåller fem sekunder för att memorera och tretton för att svara. [Andra akten](akt2.md) går också att repetera i ett eget rum. [Tredje akten](akt3.md) har plats för 2–16 spelare. Även akt 4 och [hela kvällen](helkvall.md) går att spela.
