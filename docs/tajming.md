# Premium Labs IV · Röst och komisk tajming

## Protokoll

Jämför med fed39c0, där reaktionerna var tysta och hela kommentaren syntes direkt. Använd Runes sparade syntetiska röst och hans ursprungliga 3D-rigg. Behåll de två meningarna i varje kommentar men visa dem i tur och ordning. Spelregler och ordinarie tider ligger fast.

| Nr | Jämförelse | Krav för att behålla ändringen |
| --- | --- | --- |
| 01 | Jubel med hela texten eller två delar | Andra meningen visas högst 100 ms från röstens andra ansats |
| 02 | Vändning med samma alternativ | Samma krav även i tyst läge |
| 03 | Delning med samma alternativ | Samma krav även efter att ljudet slagits på igen |
| 04 | Direkt följd eller inspelad paus | Mellan 0,4 och 0,8 sekunders tystnad mellan meningarna |
| 05 | Ursprunglig eller justerad nivå | Minska största avvikelsen från de tidigare replikerna, mål −26,6 LUFS ±1 |
| 06 | Ursprunglig gest eller talstyrd mun | Vid varje fras ska munnen öppnas och stängas. Ingen öppen mun mitt i pausen |
| 07 | Fast klockslag eller videoklocka | Pausa under öppningen. Texten måste vänta på videon |
| 08 | Stopp eller tyst reserv vid nekad uppspelning | Exakt ett nytt tyst försök och fortsatt text |
| 09 | Tal på alla klipp eller respekt för värdens ljudval | Tyst vändning mellan två hörbara reaktioner, inga medieelement på mobilerna |
| 10 | Hela sändningen med nya klipp | Samtliga tre avslutas före scenbytet, fasta inhopp och jingel spelas i ordning. Ingen ändrad slutpoäng |

Prov 01–06 mäter teknisk synk och ljudnivå, inte om skämten blir roligare. Det avgörs i speltestet. Mät talets början i respektive fil vid −35 dB före nivåjusteringen. Avrunda textens bytestid till närmaste hundradel. Mät sista ledet i Chromium med en separat händelselogg.

## Tagningar och regi

Vi använde Runes sparade röst. För jubel och delning valde vi den andra tagningen. Den första versionen av ledarbytet hade otydligt uttal och fick en ny slutreplik. Rune blinkar i pausen innan han ger sin förklaring. Filerna är fyra sekunder långa med 24 bilder per sekund. De ersätter de tysta filmerna utan att påverka poäng eller avsnittstid.

| Händelse | Första delen | Andra delen | Uppmätt paus | Textbyte | Nivå före justering |
| --- | --- | --- | ---: | ---: | ---: |
| Två rätt | Båda rätt! | Dubbel konfetti. | 559 ms | 1,80 s | −29,6 LUFS |
| Ny ledare | Ny ledare! | Jag blinkade ju bara. | 696 ms | 1,91 s | −26,4 LUFS |
| Delning | Lika nära. | Jag har mätt. | 662 ms | 2,11 s | −30,4 LUFS |

Pausen är intervallet mellan de två fraserna under −35 dB i den ursprungliga inspelningen. De fyra tidigare talade inslagen låg mellan −27,7 och −25,3 LUFS. Vi justerade nivåerna med +3,0, −0,2 respektive +3,8 dB. Slutlig mätning sker på de kodade WebM-filerna med FFmpeg ebur128.

## Reproduktion

- `python tests/caption_clock.py` testar att ett nekat uppspelningsförsök ger ett enda tyst återförsök. Det pausar också under första meningen i två sekunder och kontrollerar att nästa textrad väntar tills videon hunnit i kapp.
- `python tests/reactions.py` förutsätter server på port 5188 med tre sekunders svarstid och fem sekunders facit. Använd FFprobe och samma webbläsarinstallation som för skärmtestet.
- Vid ny rendering krävs den ursprungliga Rune-Tal-arbetsmappen och tre nivåjusterade WAV-filer med namnen jubel.wav, vandning.wav och lika.wav. Kör `python labs/render_reactions.py RIGGMAPP LJUDMAPP` från projektroten. Detta ersätter de tre filmerna. Filen labs/tal.json anger munformer i hundradelar av en sekund. Stjärnor anger betoning för blickar och ögonbryn. För att köra spelet räcker de incheckade videofilerna.

## Resultat

Samtliga tre levererade WebM-filer har 96 bildrutor och uppmätt integrerad ljudnivå −26,6 LUFS. Kontrollen `python labs/speech_check.py` med NumPy och FFmpeg verifierar ljudstyrkan och att riggens viloläge sammanfaller med en tyst mittpunkt i varje paus. Munkurvor och bildrutor har även granskats visuellt. Detta mäter inte den exakta fonemträffen för varje enskilt språkljud.

Vid simulerat nekad uppspelning med ljud lyckades det enda tysta återförsöket. Den första textraden stod kvar när videon pausades i två sekunder. Efter återupptagning visades den andra raden. Provet omfattar Chromium och simulerad ljudblockering. Det återstår att kontrollera en riktig TV, särskilt vid casting och fördröjd ljudutgång.

Slutprovet gav textbyten vid 1,814 s, 1,923 s och 2,114 s. Det motsvarar cirka 14, 13 och 4 ms efter planerad tid på videoklockan. Både tyst läge på fråga 7 och återställt ljud på fråga 11 fungerade. Alla tre reaktioner hann avslutas och båda mobilklienterna förblev utan ljud och film. Prisutdelningen slutade 600–500 och jingeln följdes av avskedet. Spelet kördes med förkortad tid i tre lokala webbläsarkontexter.
