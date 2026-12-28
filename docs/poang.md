# Premium Labs IX – vad står på spel i finalen?

Utgångsläget är 100 poäng per ordinarie fråga, 200 i finalen och delat pris vid lika total. I version 4019b95 ser spelarna sin nya total men behöver minnas förra ställningen för att se vem som fick poäng.

Vi vill att ett underläge på 100 ska gå att vända, att den som ligger 200 efter ska kunna dela priset och att en större ledning ska hålla. Vi prövar alternativa poängtal i en modell. De ändrar inte spelarnas regler.

| Prov | Hypotes | Mått |
|---|---|---|
| 01 | 100 poäng kan räcka | Andel matcher där en ensam ledare förlorar mot en ensam vinnare |
| 02 | 150 ger färre delade priser | Andel lika slutresultat och möjlighet att hämta in 200 |
| 03 | 200 kan uppfylla alla tre önskemålen | Ställningar med skillnad 100, 200, 300 |
| 04 | 300 håller fler matcher öppna | Andel där båda kan vinna eller dela priset |
| 05 | Samma regler fungerar vid olika skicklighet | Segrar för spelare A i ett scenario med övertag |
| 06 | Fler delade frågor påverkar finalens betydelse | Andel lika slutresultat när svaren ofta ger samma poäng |
| 07 | Startordningen saknar betydelse | Spegelvänd modell och omvänd anslutningsordning på servern |
| 08 | En synlig utdelning förklarar totalen | Samma frågepoäng på tre klienter för alla tolv facit, inga annars |
| 09 | Frånkoppling ska inte ändra utdelningen | Jämför lagrat svar och utdelning före och efter återanslutning |
| 10 | En kort finaltext kan förklara vad som krävs | Jämför TV-besked med möjliga slutresultat och kontrollera mobilens utrymme |

## Modell och beslut

Behåll 200 poäng. Vid 100 i underläge går det att gå om. Vid 200 krävs en ensam finalträff för att dela segern. Vid större ledning kan avståndet minska men ledaren behåller förstaplatsen.

Kör `python labs/balance.py`. Modellen summerar sannolikheterna för alla poängskillnader efter fem bildfrågor och sex sifferfrågor. Frågorna antas oberoende. För två jämna spelare antar vi 25/50/25 procent för att bara A får poäng, att båda får samma poäng eller att bara B får poäng på varje bild. För sifferfrågor inklusive finalen antar vi 45/10/45. Antagandena kommer inte från speltest.

| Final | Båda kan fortfarande vinna eller dela | Ensam ledare förlorar till ensam vinnare | Delat pris |
|---|---:|---:|---:|
| 100 | 40,11 % | 0,00 % | 13,19 % |
| 150 | 40,11 % | 11,80 % | 1,39 % |
| 200 | 62,10 % | 11,80 % | 11,28 % |
| 300 | 78,44 % | 21,69 % | 8,74 % |

Procenttalen avser alla matcher. 150 ger nästan inga delade priser eftersom ett helt hundratal inte kan kvittas med 150. Med 300 kan frågan ensam vända ett underläge på två ordinarie frågor. Det strider mot vårt mål för piloten.

Med övertag för A (35/50/15 och 55/10/35) vinner A ensam i 73,61 procent med 200 i finalen och 71,23 procent med 300. När frågorna ofta ger samma poäng (15/70/15 och 30/40/30) stiger andelen delade priser till 14,17 procent vid 200. Att spegelvända spelarna byter deras segerchanser exakt i samtliga tolv kombinationer.

## Verifiering i spelet

Behåll visningen av frågepoäng och de fyra finaltexterna. De 13 nya serverfallen i AwardTests ingick i 29 godkända servertester. Vid 97 och 103 mot 100 fick båda 100 även när den ena kopplades ned, återanslöt och skickade sitt svar igen. Samma poäng gällde i omvänd anslutningsordning.

- `tests/pilot.py` med 3 sekunder per fråga och 1 sekund per facit kontrollerade utdelningen på värden och båda spelarna under tolv frågor. Bo vann med 700 mot 600. Inga frågepoäng visades utanför facit.
- `tests/controls.py` med testavsnittet, 6 sekunder per fråga och 3 per facit, kontrollerade +0, +100 och +200 på tre skärmar inklusive 320 × 568.
- `tests/stakes.py` med piloten, 3 sekunder per fråga och 2 per facit, körde fyra rum med varsin TV i Chromium och två simulerade SignalR-spelare. Bo tog ensam 200 i finalen. Från lika och från 100 poängs underläge vann Bo. Med 200 upp till Ada delade de priset. Vid 300 behöll Ada segern.

![Bo går om från 100 poängs underläge i det förkortade provet](poang.webp)

Läsbarhet från soffan och upplevd rättvisa återstår att bedöma i speltestet med människor.
