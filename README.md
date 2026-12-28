# STUDIO 77

Rune leder en svensk frågeshow från en miniatyrstudio i valnöt, mässing och sammet. TV:n visar showen. Varje spelare eller lag svarar med sin mobil.

## Första etappen

[Sändningsklart](docs/sandningsklart.md) är en tio minuter lång pilot. Första byggstenen är poängmotorn. Kör testerna med .NET 10 och `dotnet test tests/Studio77.Domain.Tests -c Release`.

Nästa steg är ett spelrum i ASP.NET Core med SignalR. Servern ordnar inkommande svar per rum och avgör tiden. Blazor WebAssembly visar kontrollerna och Three.js gestaltar Rune. Prova först med två mobiler, inklusive ett avbrott efter bekräftat svar.

## Vägen till premiär

Efter piloten följer verktyg för avsnitt, fyra akter på vardera 15 minuter, gruppbeta och premiär för 2 till 16 deltagare. Pauser ligger utanför speltiden.

| Akt | Grenar |
| --- | --- |
| Ridån går upp | Fem sekunder, Bit för bit, På håret |
| Minnesmaskinen | Gissa introt, Före eller efter, Röda tråden |
| Vänner och fiender | Bluffmakaren, Majoriteten, Vem i rummet |
| Allt står på spel | Riskkapital, Duellen, Sista ordet |

## Premium Labs

Tio experiment per område. Lås hypotes, referens, mätetal och stoppvillkor före varje försök. Granska resultatet oberoende och kontrollera vinnaren på nya exempel innan den införs.

- I till V omfattar scenografi, kameraregi, Rune, komisk tajming och ljud.
- VI till X omfattar lobby, mobilkontroller, tävlingsmekanik, rättvisa och tempo.
- XI till XV omfattar delaktighet, återspelning, nät och prestanda, helheten och release.

Första försöket jämför frågetext direkt på scenen med samma text på en mörk skylt. Mät lägsta kontrast vid tre ljuslägen i 720p och 1080p. Behåll skylten endast om den förbättrar lägsta kontrast till minst 4,5 gånger bakgrundens nivå enligt WCAG:s kontrastformel utan att täcka Rune eller svar. Kontrollera sedan en tidigare oanvänd finalscen och läsbarheten från soffan.

Inför premiär krävs bland annat 1 000 felfria simulerade spel, inga förlorade bekräftade svar och dokumenterade speltester med människor. Sikta på 60 bilder per sekund med lägst 30, lokal återkoppling under 50 ms och återanslutning under fem sekunder.
