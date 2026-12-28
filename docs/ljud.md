# Premium Labs V – hörbara signaler

Utgångsläge är Runes tal och prisjingeln. Vi provar tre nya originalljud från Sound. Behåll bara signaler som ryms mellan repliker och kan stängas av. Mät filerna med FFmpeg ebur128 och prova regin i Chromium.

| Prov | Hypotes och jämförelse | Godkänt om |
|---|---|---|
| 01 | Dämpad final mot råmix på −18,9 LUFS | −24 ±1 LUFS |
| 02 | Jämna ut priset från −17,5 LUFS | inom 1 LU från finalen |
| 03 | Ta bort tyst svans från sekundslag på 1 s | högst 350 ms |
| 04 | Korta facitklockan från 1,5 s | högst 1,3 s |
| 05 | Markera slutet av svarstiden jämfört med tyst klocka | tre slag vid 3, 2 och 1 s ±150 ms |
| 06 | Låt rösten gå före effekterna | inga slag under hälsning eller pling vid replik |
| 07 | Ge finalen andrum även i snabbtest | tyst vid 12 s och en fanfar vid 14 s |
| 08 | Byt scen medan klockan går | inga gamla slag |
| 09 | Stäng av ljud mitt i spel | tyst facit och avbruten effekt |
| 10 | Skydda prisutdelningens ordning | jingel före tack, inga överlapp |

## Utfall

Behåll samtliga tio ändringar i piloten. Vid avlyssning av de exporterade filerna följs trummorna av ett kort blåsackord. Klockslagen är torra klick och facit får en ljus klang. Finalen mätte −24,3 LUFS och priset −24,5 LUFS. Klicket blev 290 ms med topp −19 dBFS och facit 1,20 s med topp −15,2 dBFS.

Kör `python tests/audio.py` med Playwright och den publicerade servern på 127.0.0.1 port 5188. Testet använder en isolerad TV-vy med riktiga ljudfiler och simulerade scenbyten. I Chromium startade slagen med 2,999, 2,000 och 0,998 sekunder kvar enligt webbläsarklockan. En föråldrad nedräkning gav inga slag. Finalen startade en gång vid 14 sekunder och uteblev vid 12. Inget pling under Runes klipp. Ljud av stoppade ett pågående pling efter 5,5 ms. Prisjingeln spelade klart före tackrepliken. Inga överlapp registrerades.

Mätningen avser när webbläsaren startar ljudet. Fördröjning i TV-högtalare, deltagarnas upplevelse av tidspress och talets hörbarhet under samtal återstår att kontrollera i vardagsrum.
