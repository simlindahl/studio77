# XX · Teknisk generalrepetition

**Beslut:** gå vidare till ett speltest med publik. Spela hela 4 × 15 minuter med riktiga mobiler och en tv. Stoppa premiären om någon förlorar sitt svar, en fråga saknar begripligt facit eller en akt inte går att återuppta.

## Tio felprov

Hypotes: ett ofullständigt paket kan stoppas redan innan värden startar servern. Kör `python3 labs/release20.py` efter publicering. Testet utgår från en kopia, ändrar en sak i taget och kräver rätt felorsak. Det intakta paketet ska godkännas både före och efter.

| Prov | Avvikelse | Utfall |
|---|---|---|
| 1 | Tomt startskript | Stopp |
| 2 | Felaktig versionsrad | Stopp |
| 3 | Tom stilmall för pauserna | Stopp efter tillägg i paketkontrollen |
| 4 | Tomt bullklipp | Stopp |
| 5 | Tomt sjätte intro | Stopp |
| 6 | Publik statisk sökväg för intro | Stopp |
| 7 | Första akten tio sekunder för lång | Stopp |
| 8 | Sista frågan i akt 3 saknas | Stopp |
| 9 | Andra pilotbilden tom | Stopp |
| 10 | Miljöfil i paketet | Stopp |

Kontrollen bevisar inte att varje mediefil kan avkodas eller att en versionsrad stämmer med innehållet.

## Genomspelning

`OUTAGES=1 python tests/all_rounds.py` med byggd Stage och publicerad klient. En tv och två mobila webbläsarkontexter. Vi hoppade över väntetider med testklockan. Alla 76 facit stämde på alla tre skärmarna, samtliga pauser fick den nya övergången och slutresultatet blev 9500 mot 1000 med och utan avbrott.

| Avbrott | Kontroll efter att nätet återkom | Sekunder i en lokal körning |
|---|---|---|
| Mobil i tredje pausen | Värden måste vänta tills spelaren är tillbaka | 1,328 |
| Mobil tio sekunder efter låst dubbelinsats i akt 4 | Samma insats och svar, två spelare kvar | 0,188 |
| Tv vid övergång till facit | Rätt lösning visas | 1,295 |

Tidsgränsen är fem sekunder från återställt nät. Det är en funktionskontroll med lokala anslutningar. I en separat körning med 16 platser, varav 15 simulerade meddelandeklienter, kontrollerades alla pauser, förlust på dubbelinsats, återställt säkert val och delad seger.

## Kvar i soffan

Låt en ny värd följa SPELTEST.md. Notera var spelarna ber om mer lästid, om de hinner läsa första facit, vilka av Runes kommentarer som landar och om bonusvillkoret i Duellen förstås. Pröva även lika röstetal och fråga varför det blev noll poäng. Kontrollera pauserna med långa namn på riktiga telefoner. Dokumentera avbrott och utfall separat från subjektiva omdömen.
