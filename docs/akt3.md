# Vänner och fiender

Lägg till `?akt=3` sist i serveradressen på TV:n. Välj **Repetera akt 3** och låt 2–16 spelare eller lag ansluta med olika namn. Värden kan starta när alla registrerade spelare är anslutna. Efter start går det att återansluta i samma flik. Nya spelare får vänta till nästa spel.

## Spelregler

| Tid | Gren | Uppgift |
|---|---|---|
| 00:00–06:40 | Bluffmakaren | Hitta det enda falska påståendet av tre. |
| 06:40–10:50 | Majoriteten | Välj det av två alternativ som får mer än hälften av de avgivna rösterna. |
| 10:50–15:00 | Vem i rummet | Välj det namn som får flest röster. Du får rösta på dig själv. |

Varje gren har fem frågor. Rätt svar eller en röst på det vinnande alternativet ger 100 poäng. Minst två spelare måste rösta. Vid lika högsta röstetal vinner ingen. Med två spelare krävs alltså enighet. För mer variation rekommenderar vi minst tre.

Varje mobil ser sitt eget låsta val. Först vid facit visar TV:n röstsiffrorna och poängen. Spelet visar ingen lista över vem som röstat på vad. I en liten grupp kan man ändå lista ut det via poängen. Vid fler än fyra spelare visar mobilen den egna poängen och TV:n hela ställningen.

## Tekniskt prov

Serverprovet ThirdActTests täcker 2, 3 och 16 deltagare, återanslutning, dublettnamn, låst deltagarlista, oavgjort och resultat vid 900 sekunder. I Chromium kopplades en TV och en mobil till samma rum som 15 simulerade SignalR-spelare. Vi provade bland annat 8–8 i Majoriteten och 15–1 i Vem i rummet. På en 320 × 568-skärm krympte röstfacit från 2 053 till 568 pixlars sidhöjd. Listan med 16 svar är fortfarande rullbar. Testet valde sista namnet.

Kör följande från projektroten efter publicering med `publish.ps1`. Installera först beroendena för både SignalR och skärmtesterna.

```sh
dotnet build tests/Studio77.Stage -c Release
python tests/third_act.py
```

Testservern använder den byggda webbklienten och samma spelmotor. Den hoppar fram klockan via standardindata och ingår inte i spelpaketet. Provet mäter varken mänsklig svarstid eller en hel kvart i realtid. Två och sexton deltagare behöver fortfarande provas med människor.
