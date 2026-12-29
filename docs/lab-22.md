# Premium Labs XXII · Innan sändning

[Öppna testbilden](https://simlindahl.github.io/studio77/). Värden slår på studion på den stora skärmen. QR-koden visas i spelet och tar mobilerna direkt till rätt rum.

## Varför en separat sida?

Efter verifierad nedskalning till noll tog första hälsosvaret [52,89 s](https://github.com/simlindahl/studio77/actions/runs/52405190870) respektive [52,24 s](https://github.com/simlindahl/studio77/actions/runs/52406479333) i Azure. Nästa svar tog 0,38 respektive 0,41 s. En laddningsbild från samma server skulle dyka upp för sent. GitHub Pages serverar därför en fristående sida, en stillbild och Runes befintliga film. Ingen Azure-trafik behövs innan värden aktiverar länken.

## Jämförelse

Målet är återkoppling före första serversvaret och ingen konstgjord väntan vid varmstart. En fast nedräkning från 53 skulle lägga till över 52 sekunder vid ett svar efter 350 ms och visa noll för tidigt om servern behöver längre tid. Vi visar i stället korta textrepliker medan servern vaknar. Rune rör sig i tysta klipp. Vid svar efter minst tre sekunder får värden en överhoppningsbar tresekundersnedräkning. Detta är ett dramaturgiskt val som ännu inte testats med publik.

Webbläsaren hämtar en befintlig spelbild med unik frågesträng. Bilden måste kunna avkodas innan vi navigerar. Det visar att servern levererar statiska filer. SignalR och själva rummet prövas separat i spelet. Vid byte av speladress eller borttagning av 01.svg behöver startsidan uppdateras.

## Automatiska prov

Kör `python tests/prelude.py` med Chromium och beroendena i `tests/screens-requirements.txt`. Alla ursprung simuleras. Provet startar ingen Azure-instans.

| Fall | Kontroll |
|---|---|
| Före klick | Inget anrop till Azure eller videon |
| 350 ms | Direkt till spelet |
| 53 sekunder | 3, 2, 1 efter signal |
| Reducerad rörelse | Stillbild och direkt övergång |
| Nätfel | Nytt försök |
| HTTP 503 | Ingen automatisk navigering |
| 90 sekunder | Ignorera försenat svar och erbjud nytt försök |
| Öppna direkt | Kan användas under väntan |
| JavaScript av | Vanlig länk till spelet |
| Åtta skärmstorlekar | Alla sex repliker ryms från 320 × 568 till 1920 × 1080 |

Publiceringsjobbet kopierar enbart tre filer. Det har inga Azure-behörigheter. [Helkvällsprovet i Azure](https://github.com/simlindahl/studio77/actions/runs/52393944517) avser spelet före införandet av den separata startsidan.
