# Spela hela kvällen

Starta spelpaketet enligt [speltestet](speltest.md). Välj **Spela hela kvällen** på TV:n. Anslut 2–16 spelare eller lag med varsin mobil och olika namn. Använd alias. Ljudet kommer från TV:n.

| Akt | Grenar | Omgångar |
|---|---|---:|
| [Ridån går upp](akt1.md) | Fem sekunder, Bit för bit, På håret | 22 |
| [Minnesmaskinen](akt2.md) | Gissa introt, Före eller efter, Röda tråden | 20 |
| [Vänner och fiender](akt3.md) | Bluffmakaren, Majoriteten, Vem i rummet | 15 |
| Allt står på spel | Riskkapital, Duellen, Sista ordet | 19 |

Varje akt pågår i 15 minuter. Mellan akterna stannar klockan och ställningen visas på alla skärmar. När minst två deltagare är anslutna kan värden välja **Starta akt 2**, **Starta akt 3** eller **Starta akt 4**. Även frånkopplade spelare behåller sina poäng. Vid avbrott kan deltagaren ladda om samma flik. Rummen ligger i minnet och försvinner om servern stängs.

## Allt står på spel

För ett separat prov av sista kvarten, öppna TV-adressen med `?akt=4`.

- **Riskkapital** har fem frågor. Välj Säkert för 100 poäng vid rätt och noll vid fel. Välj Dubbel för 200 vid rätt och minus 100 vid fel. Första godkända svaret låser både val och insats. Nästa fråga börjar på Säkert.
- **Duellen** har åtta frågor med två alternativ. Ensam rätt ger 200 poäng. Om flera svarar rätt får de 100 var. Svarshastigheten påverkar inte poängen.
- **Sista ordet** har sex ordgåtor. Varje rätt svar ger 200 poäng.

Ett uteblivet svar ger alltid noll. Flest poäng efter alla fyra akterna vinner. Vid lika högsta poäng delas segern.

## Prov och begränsningar

FullShowTests kör 1 000 spel med styrd tid. Deltagarantalet varierar mellan 2 och 16. En utsedd spelare svarar rätt genom alla 76 omgångar och dubblar i Riskkapital. En medspelare röstar likadant i omröstningarna. Provet kontrollerar 9 500 slutpoäng, återläsning av kvitton och att värden kan återansluta i varje paus. Det mäter inte nätbelastning eller hur roliga frågorna är.

Webbläsarprovet använder den byggda klienten och en separat testserver med tidsstyrning. Det hoppar mellan akterna och kontrollerar bland annat uppspelning, satsning, förlust, återställning av insatsen och delad seger.

```sh
dotnet build tests/Studio77.Stage -c Release
python tests/whole_show.py
```

Bygg först paketet enligt [README](../README.md) och installera testberoendena. En sammanhängande timme med människor återstår att prova. Anteckna särskilt när spelarna behöver hjälp, om pauserna fungerar och vilka frågor som går för snabbt eller känns utdragna.

## Genomspelning av alla frågor

Kör `python tests/all_rounds.py` med samma bygge och beroenden. I det första godkända provet gick en TV och två simulerade mobiler i Chromium igenom alla 76 frågor. Båda mobilerna låste svar på varje fråga. Alla tre skärmarna visade väntat facit, poängställningen följde med över de tre pauserna och slutpoängen blev 9 500 respektive 1 000.

Provet använder frågefilernas svar som jämförelse. Det testar att svar och poäng hanteras konsekvent. En människa behöver fortfarande bedöma om frågorna är begripliga och facit rimliga. Tiden flyttas fram under provet, vilket även innebär att introlåtarna avbryts i förtid.

## Mobilens återkoppling inför beta

Kör från projektroten efter samma bygge som ovan. Mätningen sker enbart i testwebbläsaren.

```sh
FEEDBACK=1 python tests/all_rounds.py
FEEDBACK=delay python tests/all_rounds.py
```

Målet är lokal återkoppling under 50 ms oavsett när servern kvitterar. Vi mäter från klickets tidsstämpel till första anropet av `requestAnimationFrame` där väntestatus eller kvitto finns i DOM. I fördröjningsprovet håller varje mobil inkommande WebSocket-meddelanden i 120 ms efter varje svarsklick. Samtliga 76 svar per mobil måste då visa väntestatus medan spärren är aktiv. Båda körningarna kräver därefter låst svar och rätt slutresultat.

I det första provet utan spärr var medianen 14,4 ms på båda mobilerna. 95:e percentilen var 15,0 respektive 14,8 ms och högsta värdet 23,1 respektive 25,4 ms. Ingen av de 152 observationerna överskred 50 ms. Medianintervallet mellan bildrutornas callbacks var 16,7 ms i alla tre vyer. Av 5 852 intervall var ett 33,4 ms, strax över gränsen för 30 Hz.

Klockhoppen gäller spelets tid. Mätningen använder webbläsarens monotona klocka. Testet mäter när webbläsaren är redo att rita, utan att mäta själva skärmens uppdatering, fingertryck eller en timmes kontinuerlig belastning. Kontrollera de momenten på fysiska enheter.

Med 120 ms spärr visade båda mobilerna väntestatus innan meddelandena släpptes fram för samtliga 152 svar. Medianerna var 14,3 och 14,4 ms, 95:e percentilen 14,9 och 15,0 ms och maxima 26,9 och 23,7 ms. Ingen observation över 50 ms. Samtliga 9 959 bildintervall var högst 33,33 ms i denna körning. Vi behåller den befintliga återkopplingen och använder provet vid framtida ändringar av svarsknapparna.
