# Ridån går upp

Starta servern enligt [README](../README.md). Lägg till `?akt=1` sist i TV:ns adress och välj **Repetera akt 1**. Två deltagare skannar QR-koden med varsin mobil. Efter 15 minuters spel får ni se ställningen och en prisutdelning för akten. Vanliga startsidan behåller de två tiominutersavsnitten.

## Fem sekunder

![TV med minnestext under fem sekunder](minne.png)

Rune ger er fem sekunder att minnas en mening. När den försvinner visar mobilerna fyra svarsalternativ. Ni har 13 sekunder på er. Varje rätt svar ger 100 poäng. Vid facit kommer meningen tillbaka så att ni kan se vad ni missade.

<img src="minnessvar.png" width="220" alt="Mobilen frågar vilken färg hatten hade och visar fyra svarsalternativ">

## Tider och innehåll

| Tid | Gren | Omgångar |
|---|---|---|
| 00:00–05:00 | Fem sekunder | 10 nya minnestexter |
| 05:00–10:00 | Bit för bit | 6 bilder från pilotens båda avsnitt |
| 10:00–15:00 | På håret | 6 nya räknefrågor |

Den första halvminuten består av Runes hälsning i fem sekunder, minnestext i fem, svarstid i tretton och facit i sju. Övriga minnesfrågor har tolv sekunders facit. De två följande grenarna har 35 sekunder för svar och 15 för facit. Akten har en egen [frågefil](../src/Studio77.Server/Episodes/first-act.json). Servern och terminalverktyget läser samma [körplan](../shows/kvall.json).

## Vad som har provats

Serverprovet FirstActTests spelar igenom alla 22 omgångar med styrd tid. Det provar bland annat för tidiga svar, låsta svar vid återanslutning och sista poängen vid 900 sekunder. Chromium med en TV och två simulerade mobiler visade första minnestexten efter 5,31 s, frågan efter 10,54 s, facit efter 23,37 s och nästa omgång efter 30,09 s från klicket.

Kör `python tests/first_act.py` mot den publicerade servern på port 5188 för första rundan. Sätt `FULL_ACT=1` för ett 15-minutersprov. Skärmbilder sparas i `artifacts/first-act`. Beroenden finns i [testinstruktionerna](../README.md).

Ett speltest med människor behöver visa om fem sekunder räcker för de längre meningarna och om minnesfrågorna håller i tio omgångar. Repetitionsklockans paus gäller terminalen. Spelrummen följer fortfarande serverns tid utan paus.
