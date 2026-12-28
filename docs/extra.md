# Premium Labs XII – Extranumret

Utgångsläget bd8b6c1 hade ett avsnitt. En andra spelomgång gav samma tolv svar. Målet med Extranumret är tolv nya uppgifter med samma kontroller och tidsram. Inga nya konton eller sparade deltagarprofiler behövs.

| Prov | Hypotes | Mått |
|---|---|---|
| 01 | Bevara den första föreställningen | Skapa spel ger samma tolv facit |
| 02 | Byt motiv från städer till föremål | Fem egna bilder med fyra unika val var |
| 03 | Ge På håret nya svar | Sex nya numeriska facit |
| 04 | Låt finalen knyta an till 77 | 7 × (11 × 10 + 1) = 777 |
| 05 | Gör avsnittet valbart utan förkunskaper | Direktval på startsidan, samma QR-flöde |
| 06 | Bevara spelarnas integritet | Mobilerna får varken bild eller facit i förväg |
| 07 | Håll två olika föreställningar åtskilda | Parallella rum har olika frågor och vinnare |
| 08 | Återuppta valt avsnitt | Första låsta svar kvar efter omladdning |
| 09 | Stoppa trasiga avsnitt före start | Femton ogiltiga exempel ska nekas |
| 10 | Spela igen med ny grupp | Till starten följt av Skapa spel ger ett tomt rum med ny kod |

## Utfall

Behåll ett separat, valbart avsnitt. Testa det genom att välja **Spela extranumret** på TV:n. Efter prisutdelningen leder **Till starten** till valet av ett nytt rum. Alla spelare skannar den nya koden.

![Startvyn och de fem nya föremålen](extra.webp)

Samtliga tio kontroller passerade. De 18 nya fallen i EncoreTests ingick i 50 gröna servertester. Med två parallella rum och simulerad klocka fick rätt spelare 1 300 poäng i respektive rum. Ett försök att återansluta i fel rum nekades. Femton varianter av ofullständigt eller felaktigt innehåll avvisades. Originalets tolv svar stämde i separat SignalR-prov.

Kör `ENCORE=1 python tests/screens.py` med 5 sekunder per fråga och 2 för facit. I Chromium tog det förkortade provet 84,53 sekunder från start till resultat. Vi kontrollerade QR-koden, de fem föremålen, svaren 84, 18, 125, 27, 42, 90 och 777, återställning av det låsta svaret Radio på 0,88 sekunder och byte till ett tomt originalrum. Bo vann med 700 mot 600. Det återstår att prova hur svåra föremålen och räknefrågorna upplevs av en verklig grupp.
