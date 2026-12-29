# Premium Labs XXIII · Kontrollrummet

[Öppna Kontrollrummet](https://simlindahl.github.io/studio77/) och välj **Ljudprov & spel**. Rune provar mikrofonen och lämnar över till tre numrerade lampor. Upprepa följden med mus, pekskärm eller tangenterna 1–3. Vid fel visas samma följd igen. Vid rätt svar tillkommer en lampa. Efter fem nivåer kan ni börja om. Inga poäng sparas eller förs över till spelet.

**Slå på studion** väcker spelservern precis som tidigare. Om signalen dröjer mer än 1,4 sekunder börjar ljudprovet automatiskt. Pågående övning får fortsätta medan studion startar. Klarsignal bryter uppvärmningen direkt. Använd **Öppna direkt** för att gå förbi väntesidan.

## Prov och beslut

- Ett separat ljudprov gör det möjligt att höra hela skämtet även vid varmstart eller utan att starta servern. Webbläsare som blockerar ljud får tyst film med text och en knapp för ljud. Reducerad rörelse ger stillbild med text.
- Runes sparade svenska röst och 3D-rigg används för tre fyrasekunderstagningar. [Artikulationen](../labs/kontrollrum.json) anger ljud i hundradels sekunder och markerar betoning med stjärna. Text och lampor följer filmens uppspelningstid.
- På 568 × 320 behövde den första versionen 340 pixlar på höjden. Kortare mellanrum och kompaktare knappar tog bort överflödet. Fasta minimihöjder för panelens rubrik och återkoppling håller lamporna stilla mellan visning och svar.
- Kör `python tests/prelude.py` med Playwright och Chromium. Testet avkodar den riktiga filmen och provar fem nivåer. Servern simuleras för att kunna prova nätfel och lång väntan utan Azure-anrop. Publicering sker via Pages. Spelservern och QR-koderna är oförändrade.
