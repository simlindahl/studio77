# Premium Labs XIX · Mellan akterna

Vilken övergång lyfter fram nästa akt utan att skymma ställningen? Vi behåller valnöt, marinblått och mässing. Två korta linjer öppnar sig kring PAUS och nästa titel glider in. Knappen står stilla och kan användas direkt.

## Metod

Kör `CHROMIUM=/tmp/chromium python labs/interval19.py` från Studio77 med publicerad klient, Stage byggd i Release och Pythonpaketen från spelproven. Ange lokal Chromium-sökväg vid behov. Programmet skriver 30 skärmbilder och results.json till en ny temporär katalog. Nyckeln anger avslutad akt, bredd, reducerad rörelse (0/1) och variant. Port 5379 behövs.

Stage driver tre pauser med en TV, en mobilvy i Chromium och 15 SignalR-klienter. Samma DOM från den publicerade klienten återges separat med respektive stilmall och klass på pausrubriken. Ursprunglig app.css utan import är referens 0. Tider och förflyttning mäts i webbläsarens animationstidslinje, inte som bildfrekvens. Jämförelsen gäller layout, inte upplevd kvalitet. Ingen mänsklig speltestning ingår.

Krav för slutvalet är noll sidospill, ingen överlappning mellan titel och nästa element, minst 48 px hög startknapp och ingen vertikal rullning på TV. Mobilen får rulla. Ingen titelrörelse med reducerad rörelse. Prioritera en läsbar titel på en rad på TV och fler hela spelarrader på mobilen.

## Tio prov

Mått gäller första pausen på 1280 × 720 om inget annat anges. Varje rad anger sin jämförelse. Rörelseproven 8–9 är avsiktligt isolerade innan tillgänglighetsvillkoret införs i 10.

| Prov mot referens | Hypotes | Observation och beslut | Följdhypotes |
|---|---|---|---|
| 01 mot 0 | En mindre pausetikett gör titeln större än etiketten. | Kvoten mellan teckenstorlekar ökade från 0,75 till 1,68. Behåll etiketten med mässingslinjer. | En större titel kan utnyttja mer bredd. |
| 02 mot 01 | 8 vw ryms på en rad. | Minnesmaskinen bröts över två rader. Förkasta. | Halvera storleken. |
| 03 mot 01 | 3,9 vw ger större titel utan brytning. | 38,4 till 49,92 px, fortfarande en rad. Behåll med gränser. | Förstärk inledningen. |
| 04 mot 03 | Ljusare Härnäst ökar kontrasten. | Textfärgen ändrades från #f0d7b8 till #fff1d2. Beräknad sRGB-kontrast mot basfärgen #254259 steg från 7,55 till 9,37. Behåll. | Kontrollera målytan. |
| 05 mot 04 | 52 px minimihöjd löser för liten knapp. | 960 × 540 gav 51,4 mot 52 px. Redan över 48. Avstå. | Frigör yta i listan. |
| 06 mot 04 | Mindre luft ger ytterligare en hel rad. | 320 × 568 gav 8 till 9 rader och 294 till 252 px kvar att rulla. Behåll. | Reservera plats för poäng. |
| 07 mot 06 | En fast poängkolumn ryms utan namnradbrytning. | 9 till 5 rader på mobilen, 597 px kvar att rulla. Förkasta. | Prova styra blicken med rörelse. |
| 08 mot 06 | En stor entré håller titeln ovanför knappen. | 120 px från slutläget i början av 1 600 ms. Rörelsen går in i knappens yta. Förkasta. | Begränsa avståndet till en del av en bokstavshöjd. |
| 09 mot 06 | Kort rörelse ryms i titelns marginal. | 0 till 10,98 px under 460 ms. Behåll för normal rörelse tillsammans med linjerna under 620 ms. | Kontrollera användarens rörelseval. |
| 10 mot 09 | Villkoret no-preference stoppar rörelsen vid reduce. | 460 till 0 ms med reduce, fortsatt 460 ms annars. Behåll. | Kontrollera läsning från soffan i speltest. |

## Kontroller

Alla tre pauser provades med båda rörelseinställningarna på 320 × 568, 390 × 844, 960 × 540, 1280 × 720 och 1920 × 1080. Akt 2–3 och storlekarna 390 och 1920 ingick endast i slutjämförelsen. Alla 30 kombinationer klarade slutkraven. Felkontrollen upptäckte den brutna titeln i prov 02. Bilder granskades på samtliga fem storlekar. Vid 320 px syns nio spelare mot ursprungliga sju. Övriga nås med rullning.

Alla spelare hade noll poäng i simuleringen. Nästa kontroll bör omfatta fyrsiffriga och negativa poäng samt riktiga telefoner. Kontrasten ovan avser en referensfärg, inte den färdiga gradientens alla pixlar.

## Följdprov

I en andra körning ersatte vi nollorna i den renderade poängtavlan med omväxlande −600 och 9500. Alla 30 kombinationer klarade samma kontroll för sidbredd och titelns avstånd till nästa element. Ingen tv krävde rullning. Värdena provar utrymmet, inte möjliga ställningar vid en viss paus.
