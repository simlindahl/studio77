# Premium Labs VII – svar på mobilen

Vi jämför med lobbyversionen 2cf9cbd lokalt. Målet är att spelaren ska kunna avgöra om svaret skickas, har låsts eller saknas. TV:n visar aldrig en enskild gissning medan frågan pågår.

| Prov | Baslinje | Förväntad förbättring eller skydd |
|---|---|---|
| 01 | Liggande 568 × 320 har 46 px höga val | Minst 48 CSS-pixlar |
| 02 | Stående 320 × 568 och 390 × 844 har 51 px | Fyra synliga alternativ på båda, minst 48 px |
| 03 | 600 ms fördröjning ger tysta, inaktiva knappar | Läsbar väntestatus under fördröjningen |
| 04 | Ingen förtida bekräftelse | Tillåt varken ny gissning eller låst status före serverkvitto |
| 05 | Omladdning återställer Paris | Behåll kvittot efter omladdning |
| 06 | Identiskt facit för alla | Visa eget val för den som svarade |
| 07 | Uteblivet svar syns inte | Ge separat besked om att svaret saknas |
| 08 | Ogiltig text spärras utan förklaring | Visa hjälp och spärra inskick |
| 09 | Enter vid 103 gör inget | Lås 103 via tangentbord |
| 10 | Ett svar räknas per spelare | Dubbeltryck får aldrig ge två poängutdelningar |

## Beslut och mätningar

Behåll ändringarna. Alla tio kriterier uppfylldes i Chromium mot den lokalt publicerade ASP.NET-servern. Spelarnas mobiler simulerades med separata webbläsarkontexter.

![Val, väntan på servern, bekräftelse och facit på 320 × 568](mobil.png)

- Kör `python tests/receipt.py` med Show__Smoke=true, Show__QuestionSeconds=8 och Show__RevealSeconds=3 på port 5188. Knapparna blev 48 px i liggande läge och 51 px i båda stående vyerna. Efter 600 ms med spärrad leverans av inkommande WebSocket-meddelanden visades väntestatus. När meddelandena släpptes fram låstes Paris. Samma kvitto återställdes efter omladdning.
- Kör `python tests/controls.py` med samma inställningar men 6 sekunders svarstid. Två knapptryck på Paris och Berlin i samma JavaScript-körning gav en enda inskickad gissning, Paris. Andra mobilen visade Inget svar. Ogiltig text, decimaler och tal utanför heltalsintervallet spärrades. Enter låste 103 och knappen låste 94. Slutresultatet blev delad seger med 200 poäng var efter finalen.
- Båda proven använder beroendena i tests/screens-requirements.txt. De mäter klientens beteende. Tumgrepp, skärmtangentbord och radiotäckning behöver bedömas med fysiska mobiler.
