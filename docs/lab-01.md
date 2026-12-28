# Premium Labs I · Scenografi

## I.01 Läsbarhet på en belyst scen

Protokoll före mätning. Jämför samma gräddvita text (#ffedcb) direkt på scenen och på en marinblå skylt (#15172a, 90 % opacitet). Samma storlek och placering i båda fallen. Testa mot Runes vänstra ljusramp som ett krävande exempel. Använd bilden vid 1,0 s i välkomstklippet, sRGB med ljusfaktorerna 0,65, 1 och 1,25 samt höjderna 720 och 1080. Bevara bildens proportioner. Mät lägsta kontrast över ytan x 0 till 22 % och y 25 till 70 % med WCAG:s relativa luminans. Om referensen redan når 4,5 i alla lägen, behåll den enklare varianten. Förkasta skylten om något läge hamnar under 4,5. Kontrollera även att svart mot vitt ger 21 och att identiska färger ger 1.

Detta är en teknisk sållning. Den avgör inte om skylten ryms i den slutliga scenen. Reservera finalscenen och test från soffan för validering. Kontrollera att varken Rune eller svarsalternativ skyms.

Kör `python labs/contrast.py` med FFmpeg och NumPy. Båda upplösningarna gav följande minima, avrundade till två decimaler.

| Ljusfaktor | Direkt | Skylt |
| --- | ---: | ---: |
| 0,65 | 2,16 | 13,12 |
| 1,00 | 1,00 | 11,61 |
| 1,25 | 1,00 | 11,61 |

Skylten går vidare till visuell kontroll. En stillbild med tre simulerade ljusnivåer säger inget om hela animationen eller läsavståndet.
