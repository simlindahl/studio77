---
title: "Sändningsklart"
description: "Acceptans för första spelbara föreställningen i STUDIO 77."
---

# Sändningsklart

Denna sida äger beteendekraven för milstolpe 1. Målet är att två personer ska kunna spela en hel föreställning på cirka tio minuter utan spelledare. Fullängdsformatet med fyra akter hör till senare milstolpar.

## Beslutad omfattning

| ID | Observerbar acceptans |
| --- | --- |
| M1-01 | Öppna startsidan på en gemensam skärm och skapa ett spel. Två deltagare skannar lobbyns QR-kod med varsin mobil, väljer namn och avatar och ser båda spelarna på TV:n. Inget konto och ingen installation krävs. Mät från öppnad startsida till att spelet startar. Målet är under 60 sekunder. |
| M1-02 | När båda är anslutna kan värden starta showen. Rune presenterar kvällen med svensk röst och synlig animation. Därefter visar TV:n den aktuella uppgiften och varje mobil rätt kontroll. Deltagarna behöver inte läsa upp frågor, rätta svar eller klicka fram nästa scen. |
| M1-03 | I Bit för bit visar TV:n först en delvis dold bild. Fler delar syns med tiden. Deltagaren kan gissa på mobilen innan tiden går ut. TV:n visar sedan hela bilden och facit. |
| M1-04 | I På håret lämnar deltagarna numeriska gissningar. Om rätt svar är 100 och deltagarna svarar 94 och 103 vinner 103 eftersom avståndet är 3 mot 6. |
| M1-05 | Efter varje fråga visar TV:n utfallet och uppdaterad ställning. Ett accepterat svar påverkar totalen en gång även vid upprepad leverans. Ett uteblivet svar får inte hindra nästa fråga. |
| M1-06 | Koppla ned ena mobilen efter bekräftat svar. Återställ nätet och återanslut på samma mobil. Namn, avatar, poäng och det bekräftade svaret finns kvar utan extra spelare. Om scenen har bytts visas den aktuella scenen. Målet är under fem sekunder från återställt nät. |
| M1-07 | Efter sista ordinarie frågan går showen automatiskt till en minifinal. Även den som ligger sist får delta. Slutresultatet inkluderar finalen. Därefter visar prisutdelningen rätt vinnarnamn och avatar utan att någon behöver välja vinnare. |
| M1-08 | Spela från start till prisutdelning med två verkliga mobiler och en gemensam skärm. Kontrollera läsbarhet från soffan, hörbara repliker, musik, ljudeffekter och animationer i STUDIO 77:s visuella identitet. Mät speltiden från start av showen till prisutdelningen. Redovisa väntetider och behov av hjälp separat. |

## Provisoriska regler för första testomgången

Följande är reversibla förslag från kravanalysen. Vi provar oss fram med poängtal, svarssätt, antal frågor och finalformat. Testa först individuellt. Dokumentera avvikelser här före ändrat beteende.

- **M1-03** För en bild av Eiffeltornet är Paris rätt bland fyra svarsalternativ. Rätt svar ger 100 poäng. Fel eller inget svar ger 0. Tiden för första accepterade svar avgör om det är giltigt. Ingen snabbhetsbonus.
- **M1-04** Närmast vinner 100 poäng. Vid 97 och 103 mot facit 100 får båda 100. Tomt svar räknas aldrig som talet noll.
- **M1-05** Bara första giltiga svar per spelare och fråga räknas. Ett svar som når servern exakt vid eller efter frågans sluttid avvisas. Vid omsändning av ett redan accepterat svar gäller den ursprungliga bekräftelsen.
- **M1-07** Använd en sista numerisk fråga för 200 poäng med samma avståndsregel. Vid ställningen 200 mot 100 tar den andra spelaren hem segern med 300 mot 200 om bara den spelaren är närmast. Vid lika högsta total får samtliga på förstaplatsen dela priset.

## Verifiering

Knyt varje kontroll till krav-ID, testad revision, testdata, observerat utfall och eventuella öppna frågor. Prova även med en frånkopplad deltagare när finaltiden går ut. Webbläsarsimulering kan ge tekniskt underlag för M1-01 till M1-07. M1-08 kräver ett dokumenterat speltest med människor. Testning av förkortade tidsgränser belägger inte showens längd eller tempo.
