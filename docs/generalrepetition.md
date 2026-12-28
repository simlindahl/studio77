# Premium Labs XIV – generalrepetition

Baslinjen är 4c2ae10. Tidigare prov använde antingen två samtidiga rum i serverns minne eller ett avsnitt åt gången i webbläsaren. Nu körs två avsnitt på samma Kestrel-server samtidigt. Behåll utökningen av regressionstestet om den uppfyller följande kriterier.

| Prov | Hypotes | Krav |
|---|---|---|
| 01 | Båda programmen kan startas på samma server | Två avkodade QR-inbjudningar och olika deltagarnamn |
| 02 | Stadsresan bevaras | Fem rätta städer på samtliga tre skärmar |
| 03 | Extranumret behåller sina föremål | Fem rätta föremål på samtliga tre skärmar |
| 04 | Ingen blandning vid samma frågenummer | Två korrekta deltagare per skärm vid alla 24 facit |
| 05 | Återuppta båda rummen | Första låsta svar åter inom fem sekunder efter omladdning |
| 06 | Bevara sifferfrågorna | Sex korrekta tal i respektive rum |
| 07 | Rätt poäng per namn i parallella rum | 100 och 0 före final, 200 och 0 i final |
| 08 | Rätt vinnare och rätt namn | Bo respektive Dan med 700 mot 600 på alla sex skärmar |
| 09 | Priset får spelas klart | Prisjingel före tack på båda TV-skärmarna, ingen mobiljingel |
| 10 | En ny omgång börjar om från noll | Ny QR-kod och inga kvarvarande spelare |

## Resultat och beslut

Behåll den gemensamma körningen. Installera tests/requirements.txt och tests/screens-requirements.txt samt Playwright Chromium. Kör `bash tests/rehearse.sh` efter publicering. Servern väljer en ledig loopbackport. Provet startar två separata Chromium-processer med tre webbläsarkontexter vardera.

Efter oberoende granskning knöt vi poängen till namn, införde ett hårt krav på återställning under fem sekunder, kontrollerade ljudhändelsernas ordning, avkodade den nya inbjudan och mätte att föreställningarna överlappade. Under en tidig körning ändrades skalfilen medan den lästes. De båda webbläsarna gick i mål men körningen avslutades med ett skriptfel. Slutprovet kördes därför från en separat kopia av det färdiga skriptet.

Alla tio kriterier passerade. Med 6 sekunders svarstid och 5 för facit var båda spelen aktiva samtidigt i 132,542 sekunder. Omladdning till låst svar tog 0,783 respektive 0,710 sekunder. Samtliga 24 facit visade rätt deltagare, svar och poäng på de tre respektive skärmarna. Bo och Dan vann i var sitt rum med 700 mot 600. Prisjingeln avslutades före tackrepliken i båda rummen. Ingen hörbar medieuppspelning registrerades i mobilernas HTML-medieelement.

Detta är en teknisk generalrepetition med förkortad tid och simulerade deltagare. Den mäter inte nätet hemma, upplevt tempo eller fysisk läsbarhet.
