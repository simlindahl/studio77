# Första speltestet i soffan

Testa med två personer, två mobiler och en gemensam skärm. Använd alias. Lämna serverns tidsinställningar oförändrade. Skriv upp vilken version som testas och om enheterna använder wifi eller kabel.

## Start

1. Hämta **Studio77-pilot** från en godkänd körning i GitHub Actions och packa upp zip-filen på en dator med ASP.NET Core Runtime 10. Öppna en terminal i mappen med Studio77.Server.dll.
2. Välj datorns egen lokala IP-adress på ett betrott hemnät. Om adressen exempelvis är 192.168.1.25, kör `dotnet Studio77.Server.dll --urls http://192.168.1.25:5188`. Använd samma adress i datorns webbläsare. Visa den på TV:n. Exponera ingen port på internet.
3. Starta tidtagning när sidan öppnas. Låt deltagarna hitta in själva. Notera var någon behöver hjälp. Mät tiden till **Starta showen**.
4. Kontrollera att båda hör Rune och kan läsa poängen från soffan. Mät tiden från startknappen till prisutdelningen.
5. Under en fråga, lås ett svar och ladda om samma mobilflik. Vid en senare fråga, stäng av wifi och mobildata i tio sekunder efter låst svar och återställ wifi. Mät från återställt nät till återställt spel. Kontrollera att svaret och spelaren finns kvar en gång.
6. Låt en deltagare avstå från en fråga. Kontrollera att spelet går vidare och att poängen stämmer. Kontrollera slutvinnare, symbol, prisjingel och vem som hör ljudet.
7. Avsluta servern med Ctrl+C.

## Anteckningar

| Observation | Utfall |
| --- | --- |
| Version, webbläsare, enheter och nät | |
| Tid till start, mål under 60 s | |
| Tid till prisutdelning, mål 10 min | |
| Återanslutning, mål under 5 s | |
| Förlorade svar eller dubbla poäng, mål 0 | |
| Missade repliker, svårläst text eller behov av hjälp | |
| Fråga där väntan blev för lång | |
| Ögonblick då ni mest ville spela vidare | |

Efteråt får varje deltagare svara enskilt på vilken del som borde kortas och vilken de skulle vilja spela igen.

## Teknisk förkontroll

Kandidat 1291287 i GitHub. Detta är simulerade tester före det mänskliga speltestet.

- Playwright körde Chromium med en TV på 1280 × 720 och två separata webbläsarkontexter på 390 × 844 respektive 360 × 740. Testet avkodade QR-bilden, gick med i rummet och verifierade uppspelning av välkomstklippet. Från start till show tog det 4,84 s med automatiska klick. Omladdning i samma flik till synligt kvitto tog 0,65 s på samma dator.
- Alla tolv frågor och facit passerade med sex sekunders svarstid och två sekunders facit. Bo vände 500 mot 600 till vinst med 700 mot 600. Jingelns uppspelningsposition avancerade på TV:n. Högtalarnas ljud och upplevd tajming återstår.
- En separat SignalR-körning provade tre anslutningar med tre sekunders svarstid och en sekund för facit. Före rättningen avslöjade bildfilens namn staden. Efter rättningen fick spelarna ingen bildreferens före facit.
- Regressionstestet i SimulationTests.cs kör 1 000 spel med virtuell klocka, ett avbrott per fråga och en oberoende poängberäkning. Samtliga 12 000 frågor gav förväntat utfall lokalt. Detta mäter serverlogik utan nätverksbelastning.

Öppna risker är bland annat en lång väntan vid tidiga svar, klockskillnader mellan mobiler och server, små marginaler längst ned på mindre mobiler och åtkomst till statiska bildfiler via känd sökväg.
