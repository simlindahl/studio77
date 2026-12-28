# Premium Labs XVII · Spelbalans för 2–16 spelare

## Protokoll före mätning

Beslutet gäller vilka grenar som kräver mänskliga speltest först. Vi ändrar inga poäng på grundval av modellerat beteende. Tekniskt krav är att alla poäng motsvarar en separat kontrollberäkning och att en medvetet felaktig utdelning upptäcks. Ett enda regelbrott stoppar jämförelsen.

Kör 200 syntetiska kvällar för varje heltalsstorlek från 2 till 16, uppdelade i två lika halvor. Samma svar används inom varje jämförelse utom det som varieras. Minst 10 procentenheters skillnad eller 100 poäng per gren i samma riktning i båda halvorna motiverar uppföljning. Redovisa alla storlekar maskinellt. Jämför särskilt 2, 8 och 16. Högre andel utslagsgivande frågor kan skapa variation men säger inget säkert om spelglädje.

| Nr | Bas och alternativ | Mått |
|---|---|---|
| 1 | På håret med heltalsfel ±50 respektive ±2 | Andel frågor med flera vinnare |
| 2 | Majoritet med 50 respektive 75 % sannolikhet för första valet | Andel utan vinnare |
| 3 | Rumsröstning med fria likformiga val respektive hälften styrda mot första namnet | Andel utan vinnare |
| 4 | Fria rumsval respektive enbart självröster | Andel utan vinnare |
| 5 | Duell med 50 respektive 75 % rätt | Andel frågor med ensam vinnare |
| 6 | Säker respektive dubbel insats vid 35 % rätt | Medelpoäng per person i Riskkapital |
| 7 | Samma jämförelse vid 65 % rätt | Medelpoäng per person i Riskkapital |
| 8 | Före respektive efter Sista ordet | Andel kvällar med delad ledning |
| 9 | Alla svarar respektive var femte fråga uteblir för första spelaren | Medelpoäng för första spelaren |
| 10 | Likformig gissning respektive alltid första knappen i samtliga fasta flervalsfrågor | Medelpoäng per person |

Förhandsvald följdkontroll vid stor effekt i 5–7 är exakt sannolikhet för ensam rätt och väntevärde för dubblering. Vid stor effekt i 10 granskas alla fasta knappositioner utan att optimera frågorna mot utfallet.

## Resultat och beslut

Behåll reglerna. Prioritera Duellen i stora grupper och Vem i rummet i både små och stora grupper vid nästa speltest. En ensam duellvinnare blir ovanlig i stora grupper om många svarar rätt. Rumsröstning kan ge noll poäng till alla vid upprepade tillfällen. Undersök om spelarna fortfarande tycker att det är roligt och om de förstår varför inga poäng delades ut.

3 000 simulerade kvällar med 76 frågor vardera kördes både med full närvaro och en parallell frånvarovariant. Varje fråga spelades i produktionskoden för Scoreboard. De isolerade jämförelserna kördes på samma frågedata. Alla individuella utdelningar och båda slutställningarna per kväll stämde med separat beräkning. Tabellen visar bas → alternativ och differens inom parentes i procentenheter eller poäng. Sista kolumnen anger antal gruppstorlekar som passerade tröskeln i båda halvorna. Avrundning sker efter beräkning.

| Nr | 2 spelare | 8 spelare | 16 spelare | Av 15 |
|---|---:|---:|---:|---:|
| 1 | 2,17 → 35,83 (+33,67) | 6,42 → 65,25 (+58,83) | 14,92 → 88,00 (+73,08) | 15 |
| 2 | 50,80 → 38,60 (-12,20) | 27,40 → 8,80 (-18,60) | 20,60 → 1,70 (-18,90) | 7 |
| 3 | 51,50 → 38,60 (-12,90) | 45,00 → 7,60 (-37,40) | 42,60 → 0,00 (-42,60) | 14 |
| 4 | 51,50 → 100,00 (+48,50) | 45,00 → 100,00 (+55,00) | 42,60 → 100,00 (+57,40) | 15 |
| 5 | 50,00 → 35,50 (-14,50) | 3,44 → 0,06 (-3,38) | 0,06 → 0,00 (-0,06) | 4 |
| 6 | 174,25 → 22,75 (-151,50) | 185,31 → 55,94 (-129,38) | 178,84 → 36,53 (-142,31) | 15 |
| 7 | 326,25 → 478,75 (+152,50) | 332,75 → 498,25 (+165,50) | 328,12 → 484,38 (+156,25) | 15 |
| 8 | 9,00 → 7,00 (-2,00) | 18,50 → 18,50 (+0,00) | 25,50 → 16,50 (-9,00) | 0 |
| 9 | 5150,50 → 4104,00 (-1046,50) | 4662,00 → 3722,50 (-939,50) | 4540,50 → 3607,00 (-933,50) | 15 |
| 10 | 2270,25 → 2100,00 (-170,25) | 2128,12 → 2100,00 (-28,12) | 2087,34 → 2100,00 (+12,66) | 1 |

## Oberoende kontroller och följdfrågor

- **Duell.** Om varje spelare svarar rätt med oberoende sannolikhet p är sannolikheten för exakt en rätt bland n spelare n × p × (1 − p) upphöjt till n − 1. Vid p = 0,5 sjunker den från 50 % vid två till 3,125 % vid åtta och 0,0244 % vid sexton. I den sista gruppen gav simuleringen ett enda sådant utfall av 1 600. Den exakta modellen är mer informativ här. Mät om de verkliga spelarna kan samma frågor och därför svarar mer lika än modellen antar.
- **Risk.** För fem svar ger dubblering i snitt 5 × (200p − 100) extra poäng. Vid 35 respektive 65 % blir skillnaden −150 respektive +150. Brytpunkten är 50 %. Undersök om spelare förstår förlustrisken innan de bekräftar.
- **Röstning.** När alla röstar på sig själva får alla exakt en röst. Ett oavgjort utfall är då oundvikligt. Med två alternativ och udda antal röster utan bortfall kan det däremot aldrig bli oavgjort. Små förändringar i gruppstorlek kan därför synas i mått 2.
- **Knappval.** När alla väljer samma position, räknat från början igen om positionen saknas, ger position 1–4 totalt 2 100, 2 200, 2 000 och 2 100 poäng. Ingen ensam duellvinnare är möjlig i den jämförelsen. Fördelningen gäller just detta manus. Skillnaden i försök 10 ska därför inte tolkas som en ren effekt av var rätt svar ligger.
- **Delad ledning.** Ingen gruppstorlek klarade tröskeln i försök 8. Det utesluter varken en ny vinnare eller en dramatisk final. Registrera dessutom hur många som upplever att de fortfarande har en chans.

## Reproduktion

Kör från projektroten med .NET 10.

```sh
dotnet build labs/Balance17 -c Release -m:1 -p:UseSharedCompilation=false
dotnet labs/Balance17/bin/Release/net10.0/Balance17.dll > balance17.csv
```

Varje rad i CSV-filen visar gruppstorlek, försöksnummer, bas och alternativ i första respektive andra halvan, båda medelvärdena och differensen. Exakta kontroller skrivs separat till standardfel. Programmet läser de fyra aktfilerna, stämmer av ordningen mot körplanen och testar att kontrollfunktionen godtar [100, 0] och förkastar [200, 0] när den väntar sig [100, 0].

Slumpfrö är 170000 + 1000 × gruppstorlek + körnummer 0–199. Basen för en hel kväll använder 65 % rätt på fasta val utom Duellen med 50 %, säker insats, likformiga röster och likformigt fördelade heltalsfel från −50 till +50. Första spelarens bortfall roterar över fem startlägen. I försök 3 ersätts varje röst oberoende med första namnet med sannolikhet 0,5. I 10 byter samtliga spelare strategi samtidigt. Alla utfall är modellresultat. Tröskeln är en prioriteringsregel för speltest och saknar anspråk på statistisk signifikans.

## Följdprov · Skulle par rädda Duellen?

Med åtta oberoende frågor och 50 % träff per spelare är sannolikheten för minst en ensam vinnare under hela grenen 1 − (1 − n/2ⁿ)⁸. Vid två, fyra, åtta och sexton deltagare blir det 99,61 %, 89,99 %, 22,43 % respektive 0,195 %. Förutbestämda par skulle behålla tvåspelarens sannolikhet i varje par. Med sexton spelare blir det i snitt 32 bonusar i stället för 0,00195 över åtta frågor. Det skulle tillföra ungefär 200 poäng per person och kräva en lösning för udda grupper.

Prova först en enklare variant i nästa speltest. Låt grupper svara i lag, vilket redan stöds via en mobil per lag. Jämför igenkänning av bonusregeln och upplevd spänning. Par är än så länge bara en beräkning.
