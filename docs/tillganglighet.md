# Premium Labs XI – följ Rune även med ljudet av

I aab94e2 har tre reaktionsklipp text men fyra fasta inslag saknar text. Vi vill låta samma paus bära skämtet i både tal och skrift. Tidpunkterna är valda efter avlyssning av originalklippen och mätning av tystnad vid −35 dB. Runes bild och ljud lämnas orörda.

| Prov | Hypotes | Observerbar kontroll |
|---|---|---|
| 01 | Hälsningen behöver text från start | God afton följs av presentation vid 1,82 s |
| 02 | Behåll pausen i bullskämtet | Andra meningen vid 2,17 s |
| 03 | En sammanhängande replik ryms på två skyltar | Ny rad vid 1,25 s i klipprepliken |
| 04 | Avskedet behöver samma stöd | God natt vid 2,42 s i tackklippet |
| 05 | Tyst läge ska ge samma berättelse | Samma åtta texter med och utan ljud |
| 06 | Medieklockan ska styra texten | Paus får inte förbruka nästa replik |
| 07 | Håll spelplanen fri | Inga kvarvarande texter eller överlapp med ställningen |
| 08 | Tala om vad symbolerna betyder | Sex svenska namn och ett aktivt val med tangentbord |
| 09 | Läs upp ny uppgift, inte varje sekund | En ny text per fråga, facit och slutresultat |
| 10 | Skydda svaren | Inget facit i mobilens meddelande innan frågan är stängd |

## Utfall

Behåll de fyra textade klippen, symbolnamnen och meddelandena vid scenbyte. Hela bygget publicerades lokalt. Kör mot port 5188 med Playwright.

- `tests/captions.py` använder en isolerad TV-vy med spelets videor, ljud och stilmall. Vid baslinjen saknades första textraden. Med ändringen kom alla åtta textdelar i rätt ordning i båda ljudlägena. Varje klipp pausades i 750 ms. Största avvikelsen från vald bytestid var 16 ms. Texten försvann efter klippen och höll sig inom TV-rutan.
- `tests/announcements.py` kör testavsnittet med 6 sekunders svarstid och 3 sekunders facit. Tab och mellanslag fungerade för alla sex val. TV och två simulerade mobiler fick vardera sju uppdateringar av meddelandefältet. Tre frågor, tre facit och en vinnare. Varken tidsslag eller låsta svar gav extra uppdateringar där.
- `tests/caption_clock.py` kontrollerar att reaktionsklippets paus och tysta återförsök fortfarande fungerar.

Proven verifierar innehållet i webbläsaren. De visar inte vad en fysisk skärmläsare faktiskt säger, om texten kan läsas från soffan eller om bildfrågor fungerar för deltagare med synnedsättning.
