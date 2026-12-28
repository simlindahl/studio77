# Premium Labs III · Rune reagerar på spelet

Den här rapporten beskriver det tysta försöket i fed39c0. För nuvarande talade reaktioner, se [Premium Labs IV](tajming.md).
## Försöksplan

Utgångspunkt är 0864128, där Rune alltid hälsar välkommen, gör två fasta inhopp och avslutar kvällen. Jämför samma spelhistorik med och utan situationsstyrd regi. Mät träff när den efterfrågade händelsen syns och falskt utfall när den visas olämpligt. Referensen ger noll träffar och noll falska utfall. Jämför även en enkel regel som spelar en reaktion vid varje träff, utan hänsyn till scen eller tidigare visningar. Behåll utökad regi om alla positiva exempel får rätt reaktion, alla skydd fungerar och poängen är oförändrade. Detta är riktade beteendeprov. Om deltagarna uppskattar humorn måste undersökas separat.

| Nr | Hypotes | Förväntad observation |
| --- | --- | --- |
| 01 | Gemensam framgång motiverar konfetti | Båda rätt på samma bild ger jubel |
| 02 | Två lika nära gissningar kan uppmärksammas utan att röja värden | Lika avstånd på varsin sida om facit ger delning |
| 03 | Ledarbyte behöver minne över en oavgjord ställning | A leder, därefter lika, sedan B leder. Rune blir förvånad |
| 04 | Före första ledaren saknas en tidigare vinnare | Ingen vändning när ledningen går från 0–0 till 100–0 |
| 05 | Ett uteblivet svar ska inte behandlas som en förlust i en duell | Inget inhopp med bara ett svar |
| 06 | Repetitioner tappar överraskningen | Samma reaktion högst en gång per spel |
| 07 | En fråga mellan reaktioner ger andrum | Ingen ny dynamisk reaktion på direkt följande fråga |
| 08 | Fasta repliker behöver utrymme | Fråga 4–6 och 8–10 är reserverade för fast regi och pauser. Finalen har egen avslutning |
| 09 | Reaktionen får inte bli en ledtråd | Ingen reaktion före facit eller på mobil. Poäng oförändrade |
| 10 | En sammanhängande sändning ska tåla flera utfall | Oberoende prov med flera byten, fasta inhopp och prisutdelning i Chromium |

Före genomförandet upptäcktes att 100-poängsstegen gör ett direkt byte av ensam ledare omöjligt före finalen. Därför minns regin vem som senast ledde ensam. En vändning måste inträffa under den aktuella frågan.

## Regi i piloten

![Rune firar att båda spelarna hittade Paris](jubel.png)

Tre tysta tagningar har renderats på nytt med Runes ursprungliga Three.js-modell. Varje tagning är 60 bildrutor vid 24 bilder per sekund. Kropp, antenner, mustasch och ögon följer riggen. Munnen använder en reaktion utan tal i stället för de tidigare fonemen. En separat textrad under Rune är synlig tillsammans med klippet på större TV-vyer. Mobilspelarna får ingen reaktionskod. Reaktionerna använder facittiden och förlänger inte avsnittet.

## Reproduktion

- Kör `dotnet test tests/Studio77.Server.Tests -c Release`. ReactionTests omfattar även två rum på samma server, förlorad värdanslutning, tidssteg över flera scener och en ändrad frågeordning för att isolera pausen mellan två olika reaktioner.
- Kör `python tests/reactions.py` mot den publicerade piloten på port 5188 med Show__QuestionSeconds satt till 3 och Show__RevealSeconds till 4. Använd samma Playwright-installation som för det övriga webbläsarprovet. Skärmbilder sparas under artifacts/reactions.
- Filmerna ligger i media och ingår i publiceringen. Bara ny rendering kräver den ursprungliga Rune-Tal-arbetsmappen med speaker.js, header, Three.js och esbuild, samt Playwright och FFmpeg. Kör då `python labs/render_reactions.py SÖKVÄG` från projektroten. Renderingen skriver över de tre reaktionsfilmerna.

## Avgränsning

Reglerna är knutna till den nuvarande pilotens tolv frågor. De behöver placeras i avsnittets regi innan fler avsnitt får en annan struktur. En ny värdflik som återställer facit kan starta om det aktuella klippet. Ingen återspelningshistorik sparas på disk.

## Jämförelse av utfall

I det fasta testfallet Pilot_ReservesTransitionsAndRemembersLastSoleLeaderThroughTies gav den gamla regin inga situationsanpassade klipp. En regel utan spärr skulle på samma svar ge jubel på fråga 1, delning på 6, 8, 9, 10 och 11 och vändning på 7, totalt sju tillfällen beräknade från svaren. Den implementerade regin gav tre observerade tillfällen, på 1, 7 och 11. Övriga fyra delningar sammanföll med eller låg intill fasta inslag. Slutställningen blev 1 000 mot 1 100.

Prov 01–09 klarade de automatiska kontrollerna. Vid den särskilda frågeordningen i prov 07 gav två raka chanser till olika reaktioner bara ett klipp. Nästa chans på fråga 3 gav det andra klippet. Svaret som tidigare hade spärrats förbrukade alltså inte reaktionen. I ett separat spel gav en obesvarad fråga ingen reaktion vid omkörning. Vid körningen av 1 000 simulerade spel med oberoende poängkontroll hittades inga avvikelser.

Prov 10 passerade med tre separata Chromium-sessioner och förkortade tider. Spelarna svarade på åtta av tolv frågor. TV:n startade exakt tre tysta reaktioner vid facit på fråga 1, 7 och 11. Båda mobilerna saknade medieelement. Remsan låg under bilden och försvann vid scenbyte. Slutställningen blev 600 mot 500. Detta prov använder andra svar än servertestet ovan.
