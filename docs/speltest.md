# Första speltestet i soffan

Testa med två personer, två mobiler och en gemensam skärm. Använd alias. Lämna serverns tidsinställningar oförändrade. Skriv upp versionen från VERSION.txt och om enheterna använder wifi eller kabel.

## Start

1. Hämta **Studio77-pilot** från en godkänd körning i GitHub Actions och packa upp zip-filen på en dator med ASP.NET Core Runtime 10. Öppna en terminal i mappen med Studio77.Server.dll.
2. Anslut dator och mobiler till samma betrodda hemnät. Kör `.\start.ps1` i PowerShell i den uppackade mappen. Om flera nät hittas väljer du datorns adress på hemnätet i listan. Om skript inte kan köras kan du ange datorns adress direkt, exempelvis `dotnet Studio77.Server.dll --urls http://192.168.1.25:5188` om datorn har den adressen. Öppna den angivna adressen på datorn och visa den på TV:n. Undvik localhost eftersom QR-koden då pekar på mobilen själv. Servern använder HTTP utan kryptering. Exponera ingen port på internet.
3. Starta tidtagning när sidan öppnas. Välj **Skapa spel** för tiominuterspiloten. Låt deltagarna hitta in själva. Notera var någon behöver hjälp. Mät tiden till **Starta showen**.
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

Historisk baslinje från kandidat 1291287 i GitHub. Detta är simulerade tester före det mänskliga speltestet.

- Playwright körde Chromium med en TV på 1280 × 720 och två separata webbläsarkontexter på 390 × 844 respektive 360 × 740. Testet avkodade QR-bilden, gick med i rummet och verifierade uppspelning av välkomstklippet. Från start till show tog det 4,84 s med automatiska klick. Omladdning i samma flik till synligt kvitto tog 0,65 s på samma dator.
- Alla tolv frågor och facit passerade med sex sekunders svarstid och två sekunders facit. Bo vände 500 mot 600 till vinst med 700 mot 600. Jingelns uppspelningsposition avancerade på TV:n. Högtalarnas ljud och upplevd tajming återstår.
- En separat SignalR-körning provade tre anslutningar med tre sekunders svarstid och en sekund för facit. Före rättningen avslöjade bildfilens namn staden. Efter rättningen fick spelarna ingen bildreferens före facit.
- Regressionstestet i SimulationTests.cs kör 1 000 spel med virtuell klocka, ett avbrott per fråga och en oberoende poängberäkning. Samtliga 12 000 frågor gav förväntat utfall lokalt. Detta mäter serverlogik utan nätverksbelastning.

Senare byggen synkar klockan vid anslutning och erbjuder två avsnitt. Prova gärna Extranumret efter första testet. Bedöm särskilt väntan vid tidiga svar och marginaler på små skärmar. Statiska bilder kan nås via känd sökväg. Använd piloten för sällskapsspel utan ekonomiska insatser.

## Testa en helkväll

Välj **Spela hela kvällen** för alla 76 frågor. Anslut 2–16 deltagare med unika namn. Prova gärna med minst tre så att röstningarna kan avgöras även vid delade meningar. Värden startar varje ny akt efter pausen. Mät de fyra kvartarna utan paustid. Anteckna poängen före och efter varje paus. Kontrollera att insatsen återgår till Säkert efter varje fråga i Riskkapital.
