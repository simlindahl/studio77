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

## Status

Körplanen är en förhandskontroll för produktionen. Den lägger inga nya val på pilotens startsida. Nästa steg är att koppla varje gren till sina uppgifter, serverns regler, mobilens kontroller och TV:ns regi. Först därefter kan hela timmen spelas.
