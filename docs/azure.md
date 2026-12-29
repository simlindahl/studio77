# Premium Labs XXI · Studio i molnet

[Godkännandekriterier](molnkrav.md) · [Test av hela kvällen](helkvall.md)

Vi provar en ASP.NET Core-process med Blazor, SignalR och befintliga mediefiler. TV och mobiler använder samma HTTPS-adress. QR-koden bygger på webbläsarens publika adress. Kestrel tar emot HTTP på 8080 bakom Azure Container Apps som avslutar TLS. Servern behöver inga lagringsnycklar. Lokala startpaket får sina vanliga inställningar.

## Driftgränser

- En Consumption-miljö, en app, en aktiv revision, noll till en replik. Förslaget är 0,25 vCPU och 0,5 GiB. Reservutrymme för en extra replik vid driftåtgärder är inte garanterat.
- `Show__Cloud=true` i avbildningen tillåter fyra samtidiga rum och åtta lyckade skapanden per rullande tio minuter totalt i processen. En helt övergiven lobby frigörs efter två minuter. För ett påbörjat spel gäller drygt 30 minuter efter sista frånkopplingen så länge processen lever.
- Tappad anslutning kan återställas i samma flik. Omstart eller nedskalning till noll förlorar rummen. En enskild replik gör att alla normalt når samma process. Det skyddar inte mot förlorat spel vid omstart.
- Den som känner till adressen kan skapa spel. Rumsgränsen begränsar varken inkommande anslutningar eller trafik. Betan är avsedd för överenskomna testtider. Dela inga känsliga uppgifter. Använd alias.
- Ingen databas, betald containerregistry, Log Analytics-arbetsyta eller anpassad domän skapas av mallen. Loggar skickas inte till extern lagring. Azure kan ändå debitera exempelvis drift och utgående trafik.

## Innan någon skapar resurser

1. Kontrollera kostnadsmandat, vald prenumeration och region med ägaren. Kontrollera att Microsoft.App är registrerad. Granska den återstående fria kvoten för hela prenumerationen, även trafik och andra appar. [Azure-priser](https://azure.microsoft.com/en-us/pricing/details/container-apps/).
2. Använd en separat, tom resursgrupp `rg-studio77-beta` i vald region. Skapa en [månadsbudget](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) med namnet `studio77` för hela gruppen utan filter. Ange faktiskt kostnadslarm, mottagare och tröskel högst 100 procent. Budgeten stoppar inga kostnader. Data och aviseringar kan dröja. Saknas belopp, aktiv period, uppgift om valuta eller mottagare avbryts installationssteget.
3. Konfigurera GitHub-miljön `studio77-beta` för skyddad main med granskare. Begränsa [OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) till `repo:simlindahl@20333959/studio77@1515288295:environment:studio77-beta` och målgruppen `api://AzureADTokenExchange`. Ge identiteten behörighet att läsa budget och hantera driftsättning, miljö och app enbart i gruppen. I betan används `Container Apps Contributor`, `Container Apps ManagedEnvironments Contributor` och `Reader` på `rg-studio77-beta`. Ingen av rollerna ger rätt att dela ut roller. Behåll båda ID-numren i [GitHubs ämnesformat](https://docs.github.com/en/actions/reference/security/oidc).
4. Ange miljövariablerna `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`, `BETA_LOCATION` (regionkod), `BETA_AMOUNT` (godkänt belopp i faktureringsvalutan) och `BETA_CURRENCY` (tre stora bokstäver). Identiteten använder inga sparade lösenord. Endast för nyinstallation (`deploy`) efter kostnadsbeslut sätts **repo-variabeln** `STUDIO77_AZURE_ENABLED` till `true`. Den läses före åtkomst till GitHub-miljön.

## Första installationen

Efter merge och gröna kontroller körs **Studio 77 Azure beta** manuellt från main. Ingen publicering vid push. Undvik samtidiga ingrepp i resursgruppen.

1. Kör `image` med `PUBLICERA`. Den begränsade containern testas innan den publiceras med Git-versionen som tagg. [GHCR](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) är normalt privat vid första uppladdningen. Kontrollera att paketet får vara offentligt och gör just studio77 läsbart anonymt. Bilden innehåller spelets facit och media som redan finns i det publika repot.
2. Kör `deploy` på samma revision med `GODKÄNN KOSTNAD`. Granska miljön vid godkännandet. Arbetsflödet hämtar avbildningen anonymt, kontrollerar revisionen, installerar med fast digest och läser tillbaka den. Endast en tom grupp tillåts. Hälsokontroll och QR-prov körs mot den rapporterade adressen. Ett misslyckat prov kan lämna debiterbara resurser. Kontrollera gruppen även vid fel.
3. Sätt aktiveringsvariabeln till `false` eller ta bort den efter installationen. Det stänger inte av appen. Vid fel eller avslutad beta kontrollerar ägaren att gruppen bara innehåller testmiljön och att inga spel pågår. Radera därefter testmiljön och kontrollera att resurserna verkligen är borta. Ett rent byte av revision under pågående spel ingår inte.

För versionsbyte i befintlig studio, kör `image` med `PUBLICERA` och sedan `update` med `GODKÄNN KOSTNAD` på samma revision av `main`. Godkänn miljön för respektive körning. `update` kräver ingen aktiveringsvariabel. Budgetkontrollen och kravet på en vilande studio gäller fortfarande. Kontrollera att både `deploy`-jobbet och `verify` lyckas.

## Verifiering i Azure

Den första hälsokontrollen kan träffa en redan varm instans. Kontrollera separat att antalet repliker verkligen är noll efter vila utan externa anrop. Mät sedan tiden till första fungerande hälsosvar. Stoppa andra tester som skulle hålla appen vaken. Jämför med en andra förfrågan. Kontrollera att QR och WSS fungerar med betrodd publik TLS, att sex intro blir hörbara och att en fysisk mobil får tillbaka sitt kvitto efter tio sekunders bortfall.

Kör från projektroten mot en godkänd, isolerad testmiljö med den faktiska adressen. Använd samma version av manus som på servern. Testerna skapar riktiga rum. Räkna med mer än en timmes drift.

```bash
export STUDIO_TEST_URL="https://<appens-domän>"
python tests/cloud_https.py
REALTIME=1 python tests/all_rounds.py
```

Jämför Azure-mätvärden och kostnadsutfall när dessa finns. Vid 0,25 vCPU och 0,5 GiB motsvarar en aktiv timme 900 vCPU-sekunder och 1800 GiB-sekunder. 200 aktiva timmar är det teoretiska beräkningsutrymmet vid helt oanvänd månadskvot. Det är ingen prisgaranti.

## Tio prov inför beslutet

[Docker-körning för b35916c](https://github.com/simlindahl/studio77/actions/runs/52371628521). Samma spelkod, minne och öppningsfråga i båda CPU-proven. En körning per inställning på en GitHub-maskin. Starttiden inkluderar Docker-start och avläsning i intervall om 250 ms men ingen nedladdning av avbildningen. Minnet gäller en avläsning efter provet, inte toppvärdet. Vi prioriterar korrekta svar och återanslutning inom fem sekunder framför kortast uppstart.

| Prov | Hypotes och jämförelse | Utfall och beslut |
|---|---|---|
| 1 | En fjärdedels CPU räcker för serverstart jämfört med en halv. | Första lokala hälsosvaret kom efter 1608 mot 1012 ms. Behåll 0,25 för Azure-provet. |
| 2 | Båda ryms inom 512 MiB vid fyra samtidiga rum. | 41,31 mot 41,73 MiB efter provet. Inget belägg för att höja minnet nu. |
| 3 | Samma tak ska gälla alla sju skapandevägar. | Obegränsat lokalt läge släppte in åtta försök i belastningsprovet. Molnläget släppte in fyra. Separata servertester täckte samtliga sju vägar. Behåll fyra som betagräns. |
| 4 | En rullande gräns ska hejda snabb omsättning även med lediga platser. | Åttonde skapandet godkändes, nionde nekades. Ett nytt godkändes vid 600 sekunder. Behåll separat gräns. |
| 5 | Övergivna lobbyer ska gå att återanvända tidigare än pågående spel. | Femte rummet nekades vid 119 sekunder, platsen frigavs vid 120. Pågående spel behöll sitt längre fönster. |
| 6 | Samma alias i 2, 4, 8 och 16 personers rum ska ge isolerade poäng. | 30 av 30 kvitton och ställningar stämde på första frågan vid båda CPU-gränserna. Gränsen är inte ett kapacitetslöfte för en timme. |
| 7 | Återanslutning och omsändning ska bevara första kvittot. | Fyra återanslutningar per CPU-prov. Som längst 4 ms vid 0,25 och 3 ms vid 0,5 på samma maskin. Inga dubbla poäng. |
| 8 | QR på HTTPS ska behålla adressen och välja WSS. | Lokal Kestrel med tillfälligt certifikat, QR från skärmbild och två WSS-anslutningar på 3,284 s med automatiska klick. Behåll samma ursprung för mobil och tv. |
| 9 | Ändrade repliker, HTTP, flera revisioner eller annan profil ska stoppas. | Den kompilerade mallen godkändes, fem förändrade mallar nekades. Behåll kontrollen i CI. |
| 10 | En budget som bara existerar räcker inte. | Första kontrollen accepterade fel belopp. Skärpt kontroll godkände en giltig testbudget och avvisade tio felvarianter inklusive fel valuta och befintliga resurser. Beloppet 50 i testdata är ett exempel. |

Om Azure ännu inte rapporterar valutan för en ny budget behöver ägaren invänta uppdaterade uppgifter. En separat kravgranskning och en oberoende QA-granskning fann inga hinder för den förberedande PR:n. Godkännande av kostnad, Azure-proven XXI-07–09 och publiktest återstår.

### Kontroll efter revisionsbyte

En frisk instans kan fortfarande svara med den tidigare versionens filer under ett byte. Jobbet `verify` körs efter en lyckad driftsättning. Det väntar på hälsosvar och jämför därefter alla publika spelklipp, ljudfiler och JavaScript-filer med arbetskopian i en sammanhängande kontroll. Vid nätfel eller avvikande innehåll börjar kontrollen om från första filen. Efter högst åtta försök blir jobbet rött. Först när allt stämmer öppnar testet ett rum och ansluter en spelare via QR-koden.

För att upprepa kontrollen utan att byta image, välj **Studio 77 Azure beta** på main, `verify` och `VERIFIERA`. Det kräver ingen Azure-inloggning eller aktiveringsvariabel. Det kan väcka appen och medföra vanlig driftkostnad. Använd när filerna på main motsvarar publicerad version. En grön separat kontroll intygar filinnehåll och anslutning. Den jämför inte containerns digest och ersätter inte en hel spelomgång.
