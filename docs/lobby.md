# Premium Labs VI – från QR-kod till första frågan

Målet är att två personer ska kunna starta på under en minut utan att be om hjälp. Ett automatiserat test mäter enbart de tekniska stegen. Baslinjen är ljudversionen 41ff6eb lokalt.

| Prov | Baslinje | Hypotes och beslutskriterium |
|---|---|---|
| 01 | Rumskod först vid QR | Första formulärfältet ska vara namnet |
| 02 | Enter gör inget | Enter vid giltigt namn ska ansluta |
| 03 | Manuell kod har vanligt tangentbord | Begär siffertangenter med inputmode |
| 04 | 000000 kan skickas | Stoppa koder utanför 100000–999999 lokalt |
| 05 | Skannad kod kan rättas direkt | Behåll möjlighet att byta rum utan omladdning |
| 06 | Samma väntetext med noll och en spelare | Visa hur många som är anslutna på TV |
| 07 | Start spärrad tills båda kommit | Behåll spärren vid noll och en, öppna vid två |
| 08 | Ingen sidscroll på 320 px | Behåll bredden med nya kontroller |
| 09 | QR avläst i fyra TV-storlekar | Behåll fyra av fyra även vid halv upplösning |
| 10 | Startknapp synlig i alla fyra storlekar | Ingen knapp får hamna nedanför bilden |

## Resultat och beslut

Behåll den nya lobbyn. Samtliga tio kriterier uppfylldes i den lokala Release-versionen. Den skannade koden visas bredvid **Ändra kod**. Namn och symbol kan behållas om rummet är fel. En tom plats syns nu även när bara en mobil har anslutit.

Kör `python tests/lobby.py` och `python tests/qr.py` mot den publicerade servern på 127.0.0.1 port 5188 med beroendena i tests/screens-requirements.txt. Två Chromium-körningar med en QR-väg och en manuell väg tog 5,69 respektive 5,80 sekunder till första frågan, inklusive felaktig kod och rättning. Ingen sidscroll på 320 × 568. Start var låst vid noll och en spelare. Vid två kom alla tre skärmarna till fråga ett.

TV-bilder i 960 × 540, 1280 × 720, 1366 × 768 och 1920 × 1080 gick att avkoda i hel, halv, 37,5 och 25 procents storlek både före och efter ändringen. Startknappen syntes i alla fyra fallen. Vi behåller QR-storleken. Verkligt läsavstånd, mobilkameror och tid för två personer kvarstår enligt [speltestet](speltest.md).

## Betaprov med övergiven plats

En stängd mobilflik kunde blockera hela lobbyn. Värden kan nu välja **Frigör plats** för en frånkopplad deltagare före start. Den gamla nyckeln slutar då fungera. Om mobilen hinner ansluta igen först kan värden inte frigöra platsen. Efter spelstart ligger deltagarnas platser och poäng kvar även vid avbrott.

I Chromium anslöt en extra mobilvy och stängdes. Värden frigjorde platsen och kunde sedan starta med två nya mobilvyer via samma rumskod. LobbySeatTests kontrollerar även återanslutning och behörighet.
