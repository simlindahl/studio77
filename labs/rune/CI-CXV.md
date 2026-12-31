# Den levande studion · Premium Labs CI–CXV

Utgångspunkt är 9445967b08bde0764d901feb5a0c2df61e3d7693. Rune förblir en TV-docka från 1977. Spelaren laddar färdiga medier. Inga ändringar i spelregler, uppspelning eller körtidsberoenden.

## Vad vi prövade

- CI–CV. Bredare varmt huvudljus, sval kant, varmt ljusspill vid bågen, skuggor och blå ridå. Vi tonade ner nivåmätarna, behöll kontaktskuggorna från Cycles och använde skärpedjup för att separera scenplanen.
- CVI–CX. Dämpad reflektion i bildröret, orange lack, textilier med mjuk glans, borstad mässing och mattare kort. Vi behöll originalets modell, sömmar och silhuett.
- CXI–CXIV. Tre oberoende regiförslag för bullskämtet. Blick mot kortet, paus och oskyldig återgång till kameran vann det första bildtestet. Replikerna använder tidsatta munformer. Antenner, ärmar och fluga följer rörelsen. Vila fick tidigare blinkning och en kort sidoblick.
- CXV. Kameran växlar mellan helbild och närbild när handlingen kräver det. Fast utsnitt i slutet av nyårspresentationen. Rörelseoskärpa genom blandning av tre bildrutor förkastades efter prov på blinkningen och bullskämtet.

## Blindtest

Varje kolumn visar röster för ny version / original / lika. Tre separata AI-granskare per omgång fick anonymiserade bildserier, med varierad sidplacering och ordning, sex bildrutor per sekund. Kriterierna var skådespeleri, kontakt, studio och bildrytm. Testet gäller visuella preferenser. Det mäter inte läppsynk, publikrespons eller flyt vid 24 bilder/s.

I första omgången förlorade åtta scener enhälligt. Vi återställde kroppsspelet och helbilderna, inklusive hela uppräkningen på tavlan. Tacket fick samma kostym och ljus på båda sidor om klippet. Andra omgången bedömde alla klipp igen.

| Klipp | Första provet | Andra provet |
| --- | --- | --- |
| blick | 1 / 0 / 2 | 2 / 0 / 1 |
| blink | 1 / 1 / 1 | 1 / 1 / 1 |
| bulle | 3 / 0 / 0 | 3 / 0 / 0 |
| jubel | 0 / 3 / 0 | 3 / 0 / 0 |
| klipp | 0 / 3 / 0 | 2 / 1 / 0 |
| lika | 0 / 3 / 0 | 3 / 0 / 0 |
| nick | 1 / 0 / 2 | 0 / 0 / 3 |
| retur | 0 / 3 / 0 | 2 / 1 / 0 |
| rune | 0 / 3 / 0 | 3 / 0 / 0 |
| slut | 0 / 3 / 0 | 1 / 0 / 2 |
| start | 0 / 3 / 0 | 1 / 2 / 0 |
| tack | 2 / 1 / 0 | 3 / 0 / 0 |
| vandning | 2 / 1 / 0 | 2 / 1 / 0 |
| vila | 0 / 3 / 0 | 0 / 0 / 3 |

Nio klipp fick majoritet för den nya versionen i andra omgången. Fyra saknade majoritet. Vi behöll den nya ljussättningen i dessa fyra för att hålla ihop studion. I nyårsintroduktionen (start) trängde kameran undan antennerna. Efter korrigerat utsnitt föredrog två av tre nya blindgranskare fortfarande originalet. Spelet behåller därför originalet i start.

## Kontroll

Kör följande med Python 3, ffprobe och FFmpeg från en ren arbetskopia av PR-grenen. Använd en ledig katalog för jämförelsen.

```bash
git worktree add --detach ../studio77-bas 9445967b08bde0764d901feb5a0c2df61e3d7693
python3 labs/rune/verify_clips.py ../studio77-bas .
```

14 VP9-klipp, 1280 × 720, 24 bilder/s, 1 332 rutor. Tio talade klipp har samma Opus-paket som basen. De fyra tysta saknar ljudspår. Vilobilden är en WebP från första rutan.
