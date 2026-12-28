# Premium Labs I · Skärmprov 02 till 10

Utgångspunkt är CSS i cbe9d46. Frys renderade vyer med labs/capture.py innan jämförelsen. Ändra ett förslag i taget. Använd mått i CSS-pixlar. Högre är bättre för storlek och lägre är bättre för spill utanför skärmen. Behåll förslag som förbättrar minst ett fall utan att försämra samma mått i andra fall. Kontrollera kombinationen separat och granska visuellt. Ingen beskärning, inga dolda kontroller och ingen överlappning mellan Rune och ställningen får förekomma.

| Nr | Hypotes | Mått |
| --- | --- | --- |
| 02 | Egen plats för Rune ovanför gästerna gör honom större | Videohöjd |
| 03 | Större QR-kod med ram förbättrar marginalen för skanning | Kodbredd med lyckad avkodning |
| 04 | Glesare siffror ger tydligare rumskod | Bredd på siffrorna utan radbrytning |
| 05 | Tre symboler per rad ger större träffytor på smal mobil | Minsta knappbredd, minst 44 |
| 06 | Mindre luft runt formuläret minskar skroll på mobil | Vertikalt spill vid anslutning |
| 07 | Kompakt ställning på mobil ger plats åt facit | Vertikalt spill vid facit |
| 08 | Två svar per rad sparar höjd på liggande mobil | Vertikalt spill vid bildfråga |
| 09 | Mindre marginaler runt talfältet gör låsknappen lättare att nå | Låsknappens nederkant utanför vyn |
| 10 | En bredare textruta för långa frågor minskar antalet rader | Radhöjder i rubriken |

TV 1024 × 600 och 1280 × 720, mobil 320 × 568 och 360 × 740, liggande 740 × 360 och 741 × 360. Reservera 1920 × 1080, 390 × 844 samt 812 × 375 för kombinationen. Detta mäter layout och avkodning från bild, inte läsbarhet i ett fysiskt rum eller användarpreferenser.

## Separata resultat

| Nr | Första skärmen, före → efter | Andra skärmen, före → efter | Beslut |
| --- | --- | --- | --- |
| 02 | 74,9 → 243 | 90 → 291,6 | Går vidare |
| 03 | 180 → 204 | 216 → 244,8 | Går vidare, koder avlästa |
| 04 | 113 → 156,2 | 141,3 → 187,5 | Går vidare |
| 05 | 40,1 → 85,2 | 46,3 → 97,8 | Går vidare |
| 06 | 52 → 0 | 0 → 0 | Går vidare |
| 07 | 110 → 66 | 0 → 0 | Går vidare, kräver mer utrymme |
| 08 | 167 → 24 | 141 → 0 | Går vidare, kräver mer utrymme |
| 09 | 74,5 → 7,5 | 61,6 → 0 | Går vidare, kräver mer utrymme |
| 10 | 4 → 4 | 4 → 4 | Behåll ursprunglig bredd |

Kör från version c189406 med beroenden för skärmtest och publicerad pilot på port 5188 med tre sekunders svar och en sekund för facit. Använd först `python labs/capture.py`. Därefter kan servern stoppas. Kör `python labs/layout.py cbe9d46` och `python labs/layout.py cbe9d46 combined` med full Git-historik. Filerna i artifacts/layout är lokala ögonblicksbilder. De innehåller en tillfällig rumskod, inga återanslutningsnycklar. Visuell kontroll av slutkombinationen är separat från de nio urvalstesterna.

## Kombinerat prov

Efter urvalet minskades också mellanrummen på låga skärmar. Följande gäller den kombinationen, inga enskilda orsaker kan isoleras här.

- Vid 1920 × 1080 ökade videons höjd från 135 till 437 px. QR-koden gick från 324 till 367 px, gick att läsa från skärmbilden och rumskoden fick plats på en rad.
- På 390 × 844 ökade symbolernas bredd från 50 till 104 px. På 320 × 568 rymdes både anslutning och det första facit utan vertikal skroll.
- På 812 × 375 försvann 131 px vertikalt spill vid bildsvar och låsknappen kom helt i bild. Samma kontroller passerade vid 740 och 741 px bredd.
- Hårdvarutangentbord, skärmtangentbord, verklig QR-skanning, ljus i rummet och läsavstånd ingick inte i måtten.

## TV-vyn efter ändringarna

Skärmbild ur den lokala genomspelningen. QR-koden hör till det avslutade testet.

![Rune ovanför deltagarna och QR-koden till vänster](lobby.png)

## Oberoende efterkontroll

Granskningen hittade 65 px spill vid facit och 185 px i lobbyn på 740 × 360. Vid 741 × 360 kunde videon täcka spelarlistan. Ett extra kompakt läge lägger ställningen bredvid innehållet och döljer den lilla förhandsvisningen på låga skärmar. Välkomstfilmen visas fortfarande. Vid båda bredderna ryms även två namn på 24 breda bokstäver. På 320 × 568 kan långa namn kräva vertikal skroll. Namnen får därför brytas över flera rader.

Testet kontrollerar nu minsta bredd bland alla symbolknappar och avbryter när ett mätvärde försämras. Det testar även liggande lobby, facit och prisutdelning på tre bredder. De efterkontrollerna använder korta namn.
