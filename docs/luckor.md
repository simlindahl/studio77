# Premium Labs VIII – Bit för bit och På håret

Baslinjen är 226afe3. Alla fem städer visades med samma svep från bildens överkant. Från början syntes 20 procent. Med en fjärdedel av tiden kvar syntes 80 procent. Den som vill se hela bilden före låsning behöver få tid att svara. Vi provar fyra tydliga steg utan att ändra poäng eller tidsgränser.

| Prov | Hypotes | Mätning för beslut |
|---|---|---|
| 01 | En öppning på 25 procent ger mer att titta på | Tre öppna av tolv i alla fem bilder |
| 02 | En ny ledtråd vid en fjärdedel | Sex öppna i samtliga bilder |
| 03 | En tredje ledtråd halvvägs | Nio öppna i samtliga bilder |
| 04 | Hela motivet syns med tid kvar | Tolv öppna under sista fjärdedelen |
| 05 | Undvik att alltid börja i himlen | Fem olika öppningar med minst en del av landmärket i varje |
| 06 | Bevara den gemensamma skärmens roll | Ingen bild på spelarnas skärm före facit |
| 07 | Behåll ett tydligt facit | Alla fem motiv syns helt utan luckor vid facit |
| 08 | Låt spelare följa samma bild efter avbrott | Omladdad TV visar aktuellt steg utan omstart |
| 09 | Ge ett exakt svar egen återkoppling | Den som svarat 365 får en träffmarkering |
| 10 | Gör avståndet begripligt | 360 mot 365 ger 5, även stora negativa svar hanteras utan spill i beräkningen |

## Metod

Kör den publicerade servern på 127.0.0.1 port 5188 med beroendena i tests/screens-requirements.txt. Starta om servern mellan inställningarna.

| Prov | Avsnitt | Svar och facit | Vad provet mäter |
|---|---|---|---|
| python tests/hatches.py | Pilot | 8 och 2 s | Tider från första bildvisning, synliga rutor, placering, mobil och facit |
| python tests/resume_picture.py | Show__Smoke=true | 24 och 3 s | Bildutsnitt före och efter omladdning med reducerad rörelse |
| python tests/controls.py | Show__Smoke=true | 6 och 3 s | Kvitton, poäng, uteblivet svar och avstånd för stora tal |

Baslinjens bild ändrades mellan 18 och 17 sekunder kvar eftersom svepet fortsatte. Med luckor blev skärmbilderna av motivet identiska vid samma tidpunkter. Båda var korrekta enligt respektive tidsmodell. De nya luckorna ger en oförändrad ledtråd under varje steg. I första utkastet blev Paris och Pisa identiska i vilka nio rutor som öppnats. Vi bytte plats på två av Pisas luckor och lade till en automatisk jämförelse av alla fem mönster vid tre, sex och nio öppna rutor.

## Resultat och beslut

Behåll luckorna och avståndet i piloten. Alla tio kriterier uppfylldes i de simulerade proven. De 20 bildstegen granskades visuellt. Första steget visar tornfoten, urtavlan, kronorna, valven respektive skyskrapan. Ingen av de två mobilerna visade motivet före facit.

![Paris, London, Stockholm, Pisa och New York i fyra steg från vänster till höger](luckor.webp)

| Tid i ms från första visning | Andra steget | Tredje steget | Hela bilden börjar visas |
|---|---:|---:|---:|
| Paris | 2010 | 4034 | 6048 |
| London | 2019 | 4040 | 6061 |
| Stockholm | 1974 | 3985 | 5997 |
| Pisa | 2040 | 3984 | 6004 |
| New York | 2061 | 4074 | 5990 |

Största avvikelsen från 2, 4 och 6 sekunder var 74 ms i omprovet. Själva rörelsen tar ytterligare 260 ms när reducerad rörelse är avstängd. Mobilen visade ”Mitt i prick!” för 365 och ”Avstånd · 5” för 360. Svaret −2147483648 mot 50 gav avståndet 2147483698. Detta mäter teknik och tydlighet i visade besked. Hur tidigt deltagare känner igen städerna behöver prövas med människor.
