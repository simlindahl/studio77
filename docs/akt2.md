# Minnesmaskinen

Lägg till `?akt=2` sist i TV:ns serveradress och välj **Repetera akt 2**. Anslut två mobiler med QR-koden. Slå på TV-ljudet före start. Första introt börjar direkt när värden startar.

| Tid i akten | Gren | Uppgift |
|---|---|---|
| 00:00–04:30 | Gissa introt | Identifiera soloinstrumentet i sex åtta sekunder långa stycken |
| 04:30–08:30 | Före eller efter | Avgör ordningsföljden i åtta små berättelser från studion |
| 08:30–15:00 | Röda tråden | Koppla ihop tre ledtrådar i sex musikgåtor |

Varje rätt svar ger 100 poäng. TV:n kan spela om introt utan att förlänga svarstiden. Ljudet bryts när facit visas. Vid omladdning kan webbläsaren kräva att värden väljer **Spela igen**.

## Ljud och facit

De sex instrumentala originalen är skapade med Sound för STUDIO 77. Gitarr, dragspel, trumpet, piano, fiol och saxofon har varsin melodi. Klippen är nivåjusterade för TV och exporterade till MP3. Ett speltest med människor får visa hur väl instrumenten går att skilja åt genom vanliga TV-högtalare.

Servern håller klippen utanför den publika webbkatalogen. En aktiv introfrågas id räcker för att hämta dess ljud. När frågan är över går det inte längre att hämta ljudet med det id:t. Källkoden och spelpaketet innehåller frågorna, facit och klippen. Den som vill tävla utan att veta vad som kommer bör vänta med att öppna dem.

## Teknisk kontroll

Serverprovet SecondActTests spelar alla 20 omgångar med styrd tid. Det testar bland annat felaktiga svarsindex, poäng, åtkomst till ljud och avslut vid 900 sekunder. Kör `python tests/second_act.py` mot den publicerade servern på port 5188 för att granska de första två introna, omspelning, tyst läge, facit och vilka skärmar som spelar ljud.
