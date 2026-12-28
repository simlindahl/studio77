# Premium Labs XXI · Studio i molnet

Simon valde Azure Container Apps för betan den 28 december 2026. Beslutet gäller förberedelser för molndrift och kompletterar [vägen till 1.0](status.md). Den lokala versionen ska fortfarande fungera utan Azure. Testgränserna nedan är tekniska förslag för betan.

## Före publicering

| ID | Godkännandekriterium |
|---|---|
| XXI-01 | Bygg en Dockeravbildning av en känd revision. Starta den utan Azure-åtkomst. Startsidan laddar och `GET /healthz` ger 200 utan att skapa spelrum eller visa deltagardata. |
| XXI-02 | Bicep beskriver Consumption, 0,25 vCPU, 0,5 GiB, noll till en replik och en aktiv revision. Kontrollera kompilerad mall. |
| XXI-03 | En PR får bygga och testa utan att publicera eller få Azure-behörighet. Publicering sker genom manuell GitHub Actions-körning från main med OIDC. Avbryt om målappen redan finns. |
| XXI-04 | I molnläge tillåts högst fyra samtidiga rum totalt. Prova alla sju vägar att skapa rum, även vid samtidiga försök. Det femte avvisas. När ett rum har städats bort kan platsen återanvändas. |
| XXI-05 | Dokumentera en separat gräns för skapandetakt och dess tidsfönster. Prova gränsen, första nekade försöket och återhämtning. Nekade försök ska lämna befintliga rum, svar och återanslutningar intakta. Lokala standardinställningar ska vara oförändrade. |
| XXI-06 | Prova helkvällen med två och sexton spelare samt parallella rum. Kontrollera att spelarna får rätt kvitton och att poäng stannar i rätt rum. Ange om försöken kördes utan molnets resursgränser. |

## Inför och efter en godkänd driftsättning

Simon behöver bekräfta målmiljö och eventuell kostnadsrisk innan resurser med debiteringsrisk skapas. Kontrollera återstående fri kvot, trafik, lagring och loggar. Ange budget, larmgräns, mottagare och hur miljön stängs ned. Ett budgetlarm garanterar inget kostnadstak.

- **XXI-07** Verifiera vald revision och kallstart på den publika adressen. QR-koden ska leda till samma HTTPS-adress med rätt rumskod. Bekräfta anslutning över WSS.
- **XXI-08** Kör alla 76 frågor i realtid med tre pauser. Kontrollera sex hela intro, alla facit och slutpoäng. Redovisa faktisk resursanvändning och kostnadsutfall när mätvärden finns.
- **XXI-09** Kontrollera återanslutning efter tio sekunders bortfall på en testmobil. Målet är återställt kvitto inom fem sekunder från återställt nät utan dubbla poäng. Följ [speltestprotokollet](speltest.md) för riktiga deltagare.

Rummen finns i processminnet. Omstart, byte av revision eller nedskalning till noll kan radera pågående spel. En replik ger ingen garanti för återställning. Planera ändringar mellan spelkvällar. Redovisa lokala prov, molnprov och speltest med människor var för sig.
