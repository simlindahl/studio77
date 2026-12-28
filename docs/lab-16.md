# Premium Labs XVI – när hinner man tänka?

Behåll de tio kortare texterna för sofftestet. Den högsta texttätheten bland 76 frågor sjönk från 8,22 till 6,83 tecken per sekund. Den tätaste minnesscenen gick från 9,20 till 8,40. Inget facit, svarsalternativ eller klockslag i körplanen ändrades. De fyra akterna tar fortfarande 900 sekunder var, utöver pauser mellan akterna.

## Metod

Kör `python3 labs/tempo16.py` från projektroten med Python 3.10 eller senare. Programmet läser `shows/kvall.json` och de fyra aktfilerna. Det återställer de tio originaltexterna i minnet och kontrollerar baslinjens innehåll med en kontrollsumma. Vid framtida innehållsändringar behöver jämförelsen köras på denna version.

Varje försök jämför ett enda textfält i samma tidsfönster. Vi räknar tecken inklusive blanksteg och lägger till fasta alternativ med ett mellanslag före varje. Spelarnamn, poängtavla, animationer och ljud ligger utanför måttet. Minnet får fem egna sekunder inom svarstiden. Öppningen tar fem sekunder från första facit. Vi söker minst tio färre tecken per ändring med bibehållen lösning och begriplig svenska. Det motsvarar en sekund vid en antagen lästakt på tio tecken per sekund. Vid fem blir vinsten dubbelt så stor. Ingendera hastigheten är uppmätt.

## Tio parvisa försök

Numret anger akt och fråga. Kolumnerna visar original och kandidat inom samma fönster. Besluten gäller textversionen inför speltest.

| Nr | Hypotes | Sekunder | Tecken | Skillnad | Beslut och kontroll |
| --- | --- | ---: | ---: | ---: | --- |
| 1.1 | Låt taxen bära skämtet i första facit så att poängen också hinns med. | 7 | 42 → 26 | −16 | Behåll. Hatten är röd och taxen sover. |
| 1.3 | Stryk klockslaget så att läsaren hinner se mottagaren. | 5 | 46 → 32 | −14 | Behåll. Basisten får sillen. Prova om det blir för lätt. |
| 1.17 | Förkorta måttenheten för att ge plats åt huvudräkning. | 35 | 105 → 80 | −25 | Behåll. 7 × 18 / 1,5 ger 84 koppar. |
| 2.9 | Skriv tidsavstånd med siffror för att underlätta jämförelsen. | 18 | 134 → 115 | −19 | Ange ridåöppningen som jämförelsepunkt. Entré 20.03. |
| 2.12 | Lägg debutåret direkt i frågan för att minska omläsning. | 18 | 148 → 105 | −43 | Behåll. Våren 1976 kommer efter hösten 1975. |
| 2.11 | Följ upp årtalen med en kortare formulering över midnatt. | 18 | 128 → 99 | −29 | Behåll. 00.04 är före 00.05. |
| 3.13 | Ett konkret verb kan ge gruppen mer tid att diskutera. | 30 | 88 → 63 | −25 | Behåll. Gardinen finns kvar, nu gäller det sömnad. |
| 4.2 | Ta bort musikerna ur räkneuppgiften så att pauserna blir tydliga. | 45 | 169 → 131 | −38 | Behåll. Fem solon och fyra pauser ger 12 minuter. |
| 4.3 | Sammanfatta färgargumentet före skämtet i facit. | 15 | 102 → 75 | −27 | Behåll. Tre olika färger är möjliga, fjärde strumpan ger ett par. |
| 4.13 | Ge avstånden först så att duellen slutar med en kort fråga. | 20 | 71 → 61 | −10 | Behåll. Siv står 70 cm bort, Bo 75 cm. |

## Kontroller och nästa prov

Skriptet jämför 162 fönster, totalt 11 268 → 11 022 tecken. Det testar sju sekunders första facit, tretton sekunders första svarstid, tolv sekunders andra facit, en känd minnesscen och den sista frågan. En förlängd gren, fel gren och fel öppning ska var för sig underkännas. Semantik och humor bedömdes manuellt.

Vid en illustrativ gräns på sex tecken per sekund ligger 8 → 6 frågor, 2 → 1 facit och 10 → 10 minnesscener över gränsen. Kortare text frigör potentiell lästid men kan också skapa väntan. Testa först om spelare hinner läsa minnesscenerna högt och om de hinner uppfatta ställningen vid första facit. I akt tre bör observatören skilja samtal från tyst väntan efter låsta röster. Mät detta separat i soffan innan ni justerar tider. Ingen deltagarstudie ingår i denna jämförelse.

## Redaktionell efterkontroll

I betapaketet löd sista meningen i 2.9 ”Går jag in före eller efter?”. Den som utgick från planerad entré fick motsatt svar mot den som utgick från ridåöppningen. I nästa version nämner frågan ridåöppningen uttryckligen. Entrétiden anges till 20.08. Rune går in fem minuter för tidigt och alltså tre minuter efter ridåöppningen. Förtydligandet kostar tre tecken jämfört med betan. Tabellen och totalsumman ovan gäller den nya texten.

`AnswerKeyTests` kontrollerar sex sifferfrågor, åtta tidsföljder och fem riskfrågor med egna beräkningar eller separat angiven ordning. Testerna jämför med de valda alternativen i manus. De tolkar inte frågetext automatiskt. Vid redigering behöver även ledtrådarna och de andra svarsalternativen läsas igenom.
