# Premium Labs XIII – när skärmarna går olika fort

Vi ställde fram TV:ns webbläsarklocka 90 sekunder och drog tillbaka ena mobilens klocka 120 sekunder. Den andra mobilen och servern gick som vanligt. I 63fb575 visade skärmarna 0, 134 och 14 sekunder vid en mätning med 13 sekunder kvar. TV:n hade redan öppnat alla tolv luckor.

## Lösning

Klienten frågar efter serverns Unix-tid två gånger vid anslutning och återanslutning. Den använder mittpunkten för det snabbaste anropet för att uppskatta tidsskillnaden. Hela försöket får ta en sekund. Servern avgör som tidigare när ett svar kom in. Bara presentationen av frågetid, ljud och bild anpassas.

| Prov | Hypotes | Acceptans |
|---|---|---|
| 01 | Använd samma tidskälla för server och klient | Testklockans ändring med 517 ms ger exakt samma ändring via hubben |
| 02 | TV:n ska inte gå före | Högst en sekund från serverns återstående tid |
| 03 | En långsam mobil ska inte få längre svarstid | Samma tolerans vid −120 sekunder |
| 04 | Rättställd mobil ska inte försämras | Samma tolerans på kontrollenheten |
| 05 | Luckorna ska följa servern | 3, 6, 9 och 12 öppna i tur och ordning |
| 06 | Ljuden ska använda samma korrigering | Tre tick inom 200 ms från rätt tid |
| 07 | Behåll första svaret | Paris kvar på den långsamma mobilen efter omladdning |
| 08 | Byt scen samtidigt | Rätt etiketter vid 5, 3 och 1 sekunder samt gemensam sifferfråga |
| 09 | Tåla ett kort avbrott medan frågan pågår | Tio sekunder offline, åter inom fem sekunder med låst svar |
| 10 | Tåla avbrott över en scengräns | Sex sekunder offline, ny fråga, två spelare och oförändrad utdelning |

## Reproduktion

Använd den lokalt publicerade testepisoden på port 5188. Kör `tests/skew.py` med 15 sekunder per fråga och 8 sekunder per facit. Mät både enheternas klockor och tiden från serverns SignalR-meddelande. Kör `tests/outage.py` med 18 respektive 5 sekunder. Det senare provet stänger mobilens WebSocket och sätter Chromium offline. Det mäter återhämtningen efter ett känt avbrott, inte hur snabbt ett tyst nätbortfall upptäcks.

## Resultat och beslut

Behåll synkningen. Alla tio kontroller passerade lokalt. I första omprovet vid hela sekundgränser låg samtliga skärmar upp till en visad sekund efter, inom toleransen. För att skilja avrundning från klockfel upprepade vi provet 650 ms in i varje mätsekund. Alla tre visade 13, 9, 6 och 2 sekunder, med 3, 6, 9 och 12 öppna luckor. Nästa fråga visade 13 på alla enheter. Ljudnoderna startades med 2,973, 2,001 och 1,001 sekunder kvar. De tre facitkontrollerna stämde.

Efter nätet återkom visade mobilen DIREKT efter 0,080 respektive 0,081 sekunder i det lokala provet. Paris var fortfarande låst efter första avbrottet. Efter andra avbrottet visades sifferfrågan, ställningen 100 mot 0 och två spelare. Svaret 101 gick att låsa.

Ingen garanti ges för asymmetrisk nätfördröjning eller ändrad systemtid mitt i ett pågående spel. Om tiden inte kan hämtas inom budgeten används senaste uppskattningen eller enhetens egen klocka vid första anslutningen. Mät med verkliga enheter innan premiär.
