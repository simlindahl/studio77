# Runes inspelningsstudio

Spelaren hämtar en färdigrenderad WebM per scen. Modellen och materialet finns i puppet.js. Inga 3D-beroenden behövs i spelet.

För att göra om en scen, kör från repots rot med FFmpeg, Python med NumPy och Playwright samt Chromium installerade. Lägg Three.js 0.188.0 och esbuild 0.28.2 i en överordnad node_modules-katalog. Sätt ESBUILD till sökvägen för esbuild och vid behov CHROMIUM till webbläsaren.

```sh
python labs/rune/render.py retur
python labs/rune/check.py
```

Utan namn renderas alla scener. Ange CONTACT=1 för fyra stillbilder per tagning utan att ersätta spelklippen. Bilder sparas under artifacts/rig. Renderaren läser talet ur befintliga klipp och kopierar Opus-spåret till den nya filmen. Behåll därför klippen tills renderingen är färdig. Använd separata arbetskataloger om en scen ska renderas i två varianter.

## Regi

Varje objekt i shots.json motsvarar fyra sekunder vid 24 bilder/s. Index anger huvudpose. Acting innehåller i tur och ordning tankepausens mitt i sekunder, blickriktning och riktning för viktförskjutning. Syllables styr munformer i hundradels sekunder. Understreck betyder vila och stjärna anger betoning. Ljudets energi modulerar munöppningen. Det är manuell fonetisk regi med ljudstöd, ingen automatisk taligenkänning.

Renderingen kör två fysiksteg per bild. Kameran är fixerad så att de nya blickarna, gesterna och pauserna kan jämföras mot samma utsnitt. Kontrollrummet består av tre tagningar på samma ljudspår.

Kontrollen mäter upplösning, antal bildpaket, längd, början och slut av tal samt tystnad vid den markerade tankepausen. Granska också mimik, handkontakt och övergångar visuellt. Kontrollvärdena räcker inte för att avgöra om en gest är rolig.

## Premium Labs XXIX–XXXV

| Labb | Vad man kan kontrollera i spelet |
| --- | --- |
| XXIX | Munformerna följer den valda Göteborgsrösten. |
| XXX | Blicken leder huvudrörelsen innan Rune möter kameran. |
| XXXI | Viktförskjutning och handgester följer repliken. |
| XXXII | Antenner och mustasch fortsätter röra sig när huvudet stannar. |
| XXXIII | Fibrer och material syns i studioljuset utan extra arbete på mobilen. |
| XXXIV | I klipprepliken stänger Rune munnen under konstpausen. |
| XXXV | I fjärde akten kan Rune känna igen ett lag som återtar ledningen. |

Återkomsten kräver en ensam ledare både före och efter bytet. Rune säger repliken högst en gång per spelomgång. Han avstår vid sista frågan och låter minst två frågor passera mellan reaktionerna. Historiken finns bara i rummets minne.
