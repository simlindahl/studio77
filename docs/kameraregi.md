# Premium Labs II · Kameraregi

## Protokoll

Jämför med c189406. Behåll bildens proportioner, synliga frågor, synliga poäng och originalets läppsynk. Undvik att spela två repliker samtidigt. Mät i Chromium. Ge varje prov en referens och ett alternativ. Ett tekniskt utfall säger inte hur roligt inslaget blir.

| Nr | Hypotes och referens | Mätning och beslutskriterium |
| --- | --- | --- |
| 01 | Sidobild i stället för helbild vid start frigör frågan | Mät andelen täckt frågeruta i 1280 × 720, kräv noll |
| 02 | Fast plats för Rune minskar hopp när en replik slutar | Jämför ställningens överkant med och utan reserverad plats. Högst 1 px rörelse |
| 03 | Stillbild från scenen ger mjukare klipp till bullskämtet än en mörk skylt | Mät medelabsolut luminansskillnad i första bildrutan |
| 04 | Samma jämförelse vid slutet av bullskämtet | Mät i sista bildrutan |
| 05 | Samma jämförelse vid starten av klippskämtet | Mät i första bildrutan |
| 06 | Samma jämförelse vid slutet av klippskämtet | Mät i sista bildrutan |
| 07 | Behåll bugningen som osett prov för valet ovan | Både ingång och utgång ska förbättras, annars ompröva |
| 08 | En mindre bildfil för viloläget kan ge samma motiv | Jämför WebP-kvalitet 91 och 75 från samma ruta, kräv minst 15 % mindre fil och SSIM minst 0,98 mot källan |
| 09 | Att vänta på jingelns slut undviker att den maskerar avskedet | Mät överlapp mot samtidig start med faktiska klipplängder. Kräv noll |
| 10 | Kompakt regi under 960 px håller första frågan fri | Jämför helbild och ljudläge på liten värdskärm. Kräv synlig fråga och fungerande ljudval |

För 03 till 06 krävs lägre skillnad i minst tre av fyra klipp. Referens är en enfärgad marinblå ruta (#0e2131) utan logotyp. Kandidat är samma stillbild i alla försök. Jämför i källans upplösning, inte komprimerade skärmbilder. Skillnaden mäter bildbyte, inte tittarens preferens. Om kandidaten går vidare, kontrollera även visuellt att Runes min inte stör när bilden hålls stilla.

## Utfall

![Rune med bullen bredvid facit till New York](rune.png)

| Prov | Referens | Kandidat | Beslut |
| --- | ---: | ---: | --- |
| 01 · Täckt yta vid 1280 × 720 | 100 % | 0 % | Visa Rune till höger |
| 02 · Förflyttning vid tillfälligt borttagen ruta | 8,77 px | 0 px vid återställning | Kontrollera även under pågående uppspelning |
| 03 · Bulle in | 26,91 | 45,37 | Behåll referens |
| 04 · Bulle ut | 33,46 | 10,45 | Lägre med stillbild |
| 05 · Klipp in | 24,11 | 45,15 | Behåll referens |
| 06 · Klipp ut | 24,38 | 46,09 | Behåll referens |
| 07 · Bugning in och ut | 33,59 och 33,20 | 9,02 och 8,82 | Förbättring, men enbart 1 av 4 tidigare klipp klarade urvalet |
| 08 · WebP för vilobild | 49 992 byte, SSIM 0,989 | 22 636 byte, SSIM 0,975 | Under gränsen. Ingen vilobild distribueras |
| 09 · Ljudöverlapp vid samtidig start | 4,008 s | 0 s | Vänta på jingelns slut |
| 10 · Täckt yta vid 812 × 375 | 100 % | 0 % | Hälsning med enbart ljud. Knappen växlade tyst läge i båda formaten |

Behåll 77-vinjetten i vila. Luminansprovet jämförde bakgrundsfärgen med en stillbild. Det testade inte själva logotypens bidrag till ljusskiftet. Stillbilden i labs är hämtad 1,74 sekunder in i originalet Rune-Tal. SSIM mättes mot samma bildruta i originalfilen med FFmpeg. Försöket kan bara upprepas med tillgång till originalet.

## Kör om

Kör `python labs/cuts.py` med FFmpeg och NumPy. För webbläsarproven behövs samma installation som för tests/screens.py och ett publicerat bygge på port 5188. Välj Chromium med miljövariabeln CHROMIUM om du använder en lokalt installerad version.

- `python labs/framing.py c189406` använder standardtiderna och föregående CSS hämtad från Git. Referensen återger den tidigare videoplaceringen i en kopia av samma vy.
- `python tests/direction.py` använder tre sekunders svarstid och fem sekunders facit. Första repliken avbryts därför vid scenbytet i det här provet. Den normala svarstiden är 35 sekunder.

Under den förkortade sändningen låg ställningens överkant vid 439,23 px både under och efter de två inhoppens repliker. Inget överlapp registrerades med frågan eller ställningen. Uppspelningsloggen visade att jingeln avslutades innan bugningen började. Ingen replik upprepades när en spelare lämnade efter resultatet. Mobilklienterna fick inga medieelement. Provet mäter händelser i webbläsaren, inte ljudet från högtalarna.
