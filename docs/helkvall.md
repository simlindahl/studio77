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

## Generalrepetition med ordinarie serverklocka

På Beta 2 (samma spelkod som i main vid a30c9af) körde vi det uppackade paketet med tre Chromium-vyer och simulerade svar utan ändrad klocka. Från att klicket på start slutfördes till observerad paus eller final gick 900,287, 900,285, 900,288 och 900,291 sekunder. Pauserna låg utanför mätningen. Sista avläsningen av respektive facit på de tre skärmarna låg som mest 0,355 sekunder efter körplanen. Tiderna inkluderar testverktygets väntan.

Alla 76 facit stämde. Ada vann med 9500 mot 1000. Alla sex intro nådde slutet efter åtta sekunder med ljudet aktiverat. Trots detta underkändes körningen i den avslutande nätkontrollen. Efter en lyckad hämtning av tredje introt fick en extra hämtning av samma fil HTTP 404. Servern ska bara lämna ut ett intro under dess egen fråga.

För att upprepa provet, starta det uppackade paketet utan tidsinställningar på 127.0.0.1:5294. Kör sedan från projektroten med samma manus och webbläsarberoenden som ovan.

```sh
REALTIME=1 python tests/all_rounds.py
```

Testet väntar 15 sekunder i varje paus. Det mäter uppspelningsposition och att elementet inte är tystat. Det bedömer varken ljudet från högtalarna eller om deltagarna tycker att tempot fungerar.

## Följdprov på återspolning

När frågan stängdes spolade klienten tillbaka klippet. Det kan starta en ny hämtning efter att länken blivit ogiltig. I `tests/second_act.py` krävde vi att det färdigspelade klippet låg kvar vid slutet utan någon sökning i samband med facit. Beta 2 underkändes på den kontrollen. När enbart knappen för omspelning fick spola tillbaka passerade provet, inklusive tyst läge, omspelning, 404 vid en avsiktlig kontroll av den gamla länken, nästa intro och tysta mobiler. Det riktade provet omfattar övergången mellan de två första frågorna. Det ersätter inte en ny timmes generalrepetition.

## Gränser vid kommande realtidsprov

Vi använder en sekunds tolerans för avläst aktlängd och facit. Det ger utrymme för avläsningen i tre webbläsarkontexter. När tv:n avsiktligt kopplas från just vid facit används fem sekunder för det facitet. Testet sparar avvikelser och underkänner körningen efter finalen. Aktens tid läses av när pausknappen eller vinnaren syns, före eventuell avbrottsövning i pausen. Gränserna gäller det automatiserade provet på samma dator.
