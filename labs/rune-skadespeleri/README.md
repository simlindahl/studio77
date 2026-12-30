# Runes tre reaktioner

Kör från den här mappen med Blender 4.3.2 och originalscenen Rune-Studio77.blend (extern arbetsfil).

```sh
blender -b /sökväg/Rune-Studio77.blend --python-exit-code 1 -P regi.py
```

Rendera i en tom arbetskatalog när kurvorna ändras. Befintliga PNG-filer återanvänds. Koda 24 bilder/s i VP9, 1280 × 720, utan ljud. Använd filtret `hqdn3d=8:6:8:6,nlmeans=s=8:p=5:r=9,gblur=sigma=0.52`, CRF 33, yuv420p och noll i målbithastighet.

- Blick (84 bilder). Kortet får en andra läsning. Huvudet hinner upp till facit på bild 48.
- Nick (60 bilder). En tydlig bekräftelse med öppna ögon och stadig mikrofon.
- Blink (60 bilder). Kort blinkning med kvarhållen huvudlutning. Den här gesten får vara busig.

Behåll ljudet i den befintliga spelmixen. Kontrollera återgången till vila. Jämför särskilt ögonkontakt vid facit och att kortet följer handsken. Vid blindgranskning av bildserier föredrogs tydligheten i ny blick och nick av tre av tre granskare. De äldre versionerna uppfattades som roligare. Den nya blinkningen valdes för humor, med delade omdömen om närvaro.
