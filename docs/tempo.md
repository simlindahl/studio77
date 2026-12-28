# Premium Labs X – tio minuter i sändning

Baslinjen 945795e ger 35 sekunder för varje fråga och 15 för facit. Spelarna får inget besked om när facit försvinner. Vi prövar en visuell förvarning i samma utrymme som grenens rubrik. Tiderna ska hålla även om alla svarar tidigt eller ingen svarar alls.

| Prov | Hypotes | Jämförelse och kriterium |
|---|---|---|
| 01 | Behåll 35 + 15 | 12 frågor ger 420 sekunder och facit 180. Prisutdelning börjar vid 600 s |
| 02 | 40 + 10 ger mer svarstid | Kontrollera tid för replik, läsning och förvarning |
| 03 | 30 + 20 ger mer lästid | Mät förlust av svarstid och tid utan ny information |
| 04 | Fem sekunders förvarning räcker utan att störa Rune | Jämför 3, 5 och 10 sekunders förvarning efter ett 4,008 s långt klipp |
| 05 | Visa nästa gren utan att ge bort svaret | Bara grennamn på facit. Inga ledtrådar före facit |
| 06 | Förbered växling från bild till tal | På håret visas inför första sifferfrågan |
| 07 | Markera övergång till final | Minifinal visas inför sista frågan |
| 08 | Förbered prisutdelning | Rätt besked efter sista frågan, ingen extra fråga |
| 09 | Återuppta enligt schemat efter en sen uppdatering | Jämför alla 24 tidsgränser med en simulerad serverklocka |
| 10 | Visa tiden utan att flytta facit | Kontrollera läge på TV och mobil, undvik uppläsning varje sekund |

## Tidsbudget

Vi vill ge minst 35 sekunder till de längre räknefrågorna och utrymme för en fyra sekunder lång replik, fem sekunders läsning efter den och en tydlig övergång. Det är en arbetshypotes som ska prövas i soffan.

| Svar och facit | Svar totalt | Facit totalt | Från slutet av ett klipp till femsekunderssignalen |
|---|---:|---:|---:|
| 40 + 10 | 480 s | 120 s | 0,992 s |
| 35 + 15 | 420 s | 180 s | 5,992 s |
| 30 + 20 | 360 s | 240 s | 10,992 s |

Behåll 35 + 15. Med 15 sekunders facit lämnar en förvarning på 3, 5 eller 10 sekunder respektive 7,992, 5,992 eller 0,992 sekunder efter klippet om det börjar direkt. Fem sekunder ger lika lång förvarning för spelarna som den planerade lästiden. En signal på tio sekunder lämnar för lite tid efter repliken. Tre sekunder lämnar mer lästid men ger kortare tid att flytta blicken från TV till mobil.

## Verifiering

Behåll förvarningen. Tre nya tester i TempoTests passerade tillsammans med de 29 befintliga servertesterna. Med simulerad klocka följde frågorna och facit alla 24 tidsgränser även när en uppdatering försenades. Ett förkortat klientprov med `tests/pilot.py` verifierade nästa gren på alla tolv facit med tre SignalR-klienter. Ingen kommande fråga skickades i förväg.

`tests/countdown.py` kördes mot den publicerade testepisoden på port 5188 med fyra sekunder per fråga och ordinarie 15 sekunder per facit. Vi mätte 15 etikettbyten per klient mot serverns tidsgräns. TV:n låg 13–101 ms efter, mobilen som svarade 3–99 ms och den som avstod 10–93 ms. Facits höjdposition ändrades 0 px vid samtliga nio jämförelser. Skärmbilder visade att frågan, svaret och ställningen låg kvar. Bara grenetiketten byttes till nästa moment. Nedräkningen har aria-live avstängt.

För separat realtidsprov används `FULL_SHOW=1 python tests/screens.py` mot den lokala piloten på port 5188 utan tidsinställningar. Provet följer tolv facit och mäter från startknappen till resultatet. Den efterföljande jingeln och tackrepliken ligger utanför de 600 sekunderna. Testet använder tre simulerade webbläsarklienter.

## Tio minuter i realtid

Vi körde baslinjen från labb IX (lokalt 945795e, GitHub 810ea55) med oförändrade 35 och 15 sekunder, en TV och två simulerade mobiler i Chromium. Från anropet som klickade på start till kontrollerat resultat på alla tre skärmarna gick **600,373 sekunder**. Bo vann 700 mot 600. Mobilens omladdning tog 0,855 sekunder och första svaret låg kvar. De tolv faciten observerades 0,139–0,628 sekunder efter respektive planerad tid. I dessa siffror ingår testverktygets väntan och avläsning. De mäter inte enbart serverns fördröjning.

Detta är ett realtidsprov med simulerade deltagare på baslinjen. Senare klientändringar och riktiga enheter behöver egna prov.

## Runes öppning

I den tidigare piloten började bildluckorna öppnas medan Rune hälsade. Hypotesen är att en egen scen gör det lättare att hinna lyssna och därefter läsa frågan. Speltestet får avgöra hur det upplevs.

Servern håller inne fråga, bild och svarsalternativ under hälsningen. Öppning, svar och facit tar 5 + 35 + 10 sekunder. De elva återstående frågorna tar vardera 35 + 15 sekunder. TempoTests kontrollerar gränsen vid 600 sekunder med styrd klocka.

Med fyra sekunders öppning hann Rune spela klart i ett första prov, men nästa prov slog larm när klippet på 4,008 sekunder bröts. Därför fick Rune fem sekunder. I Chromium med två simulerade mobiler spelades hela klippet och fråga ett syntes efter 5,35 s. Med pausad video och omladdad TV kom frågan efter 5,28 respektive 5,49 s utan kvarvarande video eller textning. TV:n söker upp den aktuella repliken vid omladdning. Om uppspelningen släpar avbryts klippet när frågan öppnar.

Kör mot standardservern på port 5188 med FULL_SHOW=1 för hela avsnittet eller WELCOME=pause respektive WELCOME=reload för avbrottsproven i tests/screens.py. Förkortade tekniska prov och rökprov använder ingen separat öppning som standard. Show__WelcomeSeconds kan ändra detta och måste vara kortare än facit.
