# Voorbereiding presentatie broedseizoen 2026

Deze matrix beschrijft de beoogde lokale release. De officiële levering bepaalt het eindjaar, de opgenomen soorten en kavels en de beschikbare schattingen. De analyse van 156 soorten over 1958–2025 levert voorbeelden voor de presentatie. De banden uit die analyse hebben de status diagnostisch.

De lokale aansluiting en de aantoonbare resterende blokkades staan in [de uitvoeringsnotitie van 4 november](TRIM_RELEASE_2026_AANSLUITING.md).

## Gedeelde presentatie

Gebruik voor elk resultaat dezelfde soort- of groepssleutel, selectie, periode, maat, eenheid, puntwaarde en status. Koppel onzekerheid aan dezelfde bronversie en hetzelfde run-ID. Vermeld bij groepsresultaten ook de samenstelling en variant. Leg per jaar vast of de waarde geteld, modelmatig aangevuld of onbekend is.

| Situatie | Weergave |
|---|---|
| Formeel periode-interval uit TRIM | Toon de periode en procent per jaar met het interval en de methode in de trendtabel. |
| Lange begin/eindverandering | Toon het netto percentage en de exacte begin-, eind- en brugvensters. Geef een vrijgegeven interval bij deze maat in de samenvatting. |
| Jaarindex met vrijgegeven puntgewijze band | Toon de band rond de jaarindex met referentiejaar, indexeenheid en methode. Laat gaten in de band open. |
| Beschrijvende GAM-band | Benoem deze als band rond de gladde lijn in de legenda. Gebruik een afzonderlijk label en een eigen stijl voor bootstraponzekerheid. |
| Diagnostische bootstrap | Toon in de lokale beoordeling met het geldige en geplande aantal trekkingen, status van de grenscontrole en bronsteun. |
| Onvoldoende geldige trekkingen, constante verdeling of onvoldoende dekking | Toon de schatbare puntwaarde en status met reden. Laat het interval leeg. Geef aantallen en reden per schatter in tabel en download. |
| Geen schatbare lange maat | Houd de soort zichtbaar met de concrete reden. Toon beschikbare afzonderlijke perioden en jaarindices onder hun eigen status. |
| Getelde nul, onbekend jaar en referentie-index | Toon de getelde nul als nul, een onbekend jaar als gat en de vaste referentie 100 als schaalanker zonder band. |

De huidige formele laadroute vraagt eindjaar 2026, minimaal 2.000 geplande trekkingen en een manifest met status `publiceerbaar`. De bestaande soort-, groeps- en functionele tabellen vragen een overeenkomend run-ID. Leg vóór activering per type schatter de vrijgaveregels vast. De lange begin/eindmaat en de puntgewijze jaarbanden vragen een eigen uitvoercontract. Neem de diagnostische 2025-bestanden apart op in de lokale review. Een formele groepsband vraagt een eigen groepsberekening voor de juiste samenstelling en variant.

## Website VWG_M

De routes hieronder verwijzen naar `website/vwg-m-linux-app/app/main.py`. Controleer bij CMS-pagina’s ook de opgeslagen inhoud en bijlagen. De lokale checkout toont de routes en sjablonen. De [lokale CMS- en figuurcontrole](TRIM_RELEASE_2026_CMS_CONTROLE.md) beschrijft de aangetroffen teksten en bestanden per pagina. Vergelijk ze tijdens de releaseproef met de gekozen CMS- en uploadbasis.

| Pagina | Werk voor 2026 | Presentatie |
|---|---|---|
| `/tellingen/bmp.asp` | Ververs recente teljaren, soort- en territoriumtotalen en links naar jaartabellen en grafieken. | Vermeld het laatst gevalideerde broedseizoen en de teldekking. |
| `/tellingen/jaar.asp`, `/tellingen/jaar.csv` | Voeg het gevalideerde jaar toe aan keuze, vergelijking en download. | Onderscheid telling, getelde nul en ontbrekende telling. |
| `/tellingen/totaallijst.asp`, `/tellingen/totaallijst.csv`, `/tellingen/euringlijst.asp`, `/tellingen/euringlijst.csv` | Controleer eindjaar, totalen en aansluiting op soort-ID en EURING-code. | Toon tellingen volgens de bronstatus. |
| `/werkgroep/bmp_verslagen.asp` | Controleer jaarlabel en link zodra een officieel verslag beschikbaar is. | Benoem de status van het verslag afzonderlijk van de telgegevens. |
| `/soorten/index.asp`, `/soorten/alle-soorten.asp` | Ververs analysebereik en links naar soortdetails. Controleer welke soorten in de nieuwe levering en selectie voorkomen. | Houd soorten met gedeeltelijke of ontbrekende trend zichtbaar. |
| `/soorten/vogel.asp?id=…` | Ververs tellingen, trendgegevens, grafiek, periode en bronverwijzing. De oude grafiekroute verwijst hierheen. | Gebruik de gedeelde status en periode-indeling. Toon een vrijgegeven band bij de bijbehorende maat en vermeld waarom een band of lange maat ontbreekt. |
| `/groepen/index.asp`, `/groepen/{slug}.asp`, `/groepen/grafiek/{chart_id}.svg` | Ververs alle grafiekcodes en bijbehorende soortlijsten uit de nieuwe groepsuitvoer. Controleer ecologische en habitatgroepen, Rode en Oranje Lijst, Vogelrichtlijn en de binaire en gewogen functionele varianten. | Toon variant en samenstelling. De publieke SVG gebruikt dichtheid uit `groep_dichtheid.csv`. Controleer GAM, MSI en landelijke vergelijkingen afzonderlijk waar die worden getoond. Gebruik een formele groepsband uitsluitend met eigen groepsuitvoer. |
| `/meijendel/index.asp`, `/meijendel/beschrijving.asp`, `/meijendel/vogelonderzoek.asp`, `/meijendel/verhalen.asp` | Controleer eindjaren, tellingen, samenvattingen en verwijzingen naar analyse en verhalen. | Geef de peildatum van cijfers. Houd historische ankerjaren en gepubliceerde bronperioden herkenbaar. |
| `/meijendel/verhalen/landelijke-spiegel.asp` | Controleer lokale eindjaren, landelijke reeks en gemeenschappelijk vergelijkingsvenster. | Benoem het eindjaar per bron en onderbouw eventuele lokale afwijking. |
| `/meijendel/verhalen/riet-en-watervogels.asp`, `/meijendel/verhalen/meeuwenkolonie.asp` | Controleer figuren, eindwaarden en tekst over riet-, water- en kolonievogels. Gebruik per uitspraak de bijbehorende broedvogel- of koloniebron. | Scheid tellingen, indices en afgeleide verandering. |
| `/meijendel/verhalen/tapuit-in-meijendel.asp`, `/meijendel/verhalen/raaf-in-meijendel.asp`, `/meijendel/verhalen/grote-karekiet.asp` | Controleer per soort of nieuwe tellingen de laatste waarneming, eindwaarde of conclusie wijzigen. | Vermeld dekking en modelaanvulling waar die de conclusie dragen. |
| `/meijendel/verhalen/steeds-meer-van-hetzelfde.asp`, `/meijendel/verhalen/wisseling-van-de-wacht.asp`, `/meijendel/verhalen/paradox-open-duin.asp` | Controleer soortensamenstelling, indexfiguren, jaartallen en tekst tegen de gebruikte analysemethode. | Herbereken afgeleide conclusies bij een gewijzigd venster of een gewijzigde selectie. |
| Verhalen `broedvogels-en-begrazing`, `broedvogels-en-stikstof`, `recreatie-en-broedvogels`, `natuurherstel`, `klimaatverandering`, `predatie-in-het-duin`, `vogels-op-de-klok-van-het-weer`, `terugkeer-van-de-nacht`, `trekvogels-twee-werelden`, `konijn-en-grijs-duin`, `pq-vegetatie` en `geschiedenis-vogelwerkgroep` | Controleer in ieder verhaal cijfers, figuuronderschriften en uitspraken met een voortschrijdend lokaal broedvogeleindjaar. Koppel ieder getroffen onderdeel aan de exacte onderliggende analyse. | Behoud de bronperiode bij historische, beheer- en contextanalyses. Beoordeel gewijzigde samenhang in het licht van de beschikbare referentie en andere mogelijke verklaringen. |

## Dashboard en Shiny

| Onderdeel | Werk voor 2026 | Presentatie |
|---|---|---|
| Dashboard Trends, ruwe territoria en kavelgrafieken | Ververs tellingen, keuzes, dekking en eindjaar uit de browserdataset. | Toon gaten en nullen volgens de bron. Behoud de waarschuwing voor de methodebreuk rond 1984. |
| Dashboard Trends, TRIM-soortindex en trendkaart | Ververs jaarindices, modelstatus, trendoverzicht en bronsteun. Koppel een vrijgegeven onzekerheidsbestand aan de juiste soort, periode en maat. | Gebruik de gedeelde regels voor jaarband, lange samenvatting en uitval. |
| Dashboard MSI, robuust en volledig, inclusief landelijke vergelijking | Ververs MSI, GAM, beschikbare landelijke referentie en soortlijsten per variant. | Label bronperiodes, varianten en bandtype. Toon groepsbootstrap in de aparte trendinformatie bij een geldige groepsuitkomst. |
| Dashboard MSI, functionele groepen, Rode/Oranje Lijst, Vogelrichtlijn en habitat | Ververs per beschikbare groepscode, inclusief binair en gewogen waar van toepassing. | Vermeld samenstelling, exploratieve status en eigen bandtype per reeks. |
| Dashboard kenmerken, winter en overige vergelijkingen | Controleer de bronafhankelijkheid per paneel. Ververs alleen onderdelen die de nieuwe broedvogelgegevens daadwerkelijk gebruiken. | Geef de eigen bronperiode per analyse. |
| Shiny TRIM → Selectie en Controle | Ververs beschikbare jaren, kaveldekking, oppervlak, modelstatus en downloads. | Geef herkenbaar aan welke selectie actief is en waarom een periode of jaar ontbreekt. |
| Shiny TRIM → Soorten (`species_plot`, `species_table`, onzekerheidstabel en CSV’s) | Ververs standaarduitvoer en controleer berekening op een eigen selectie. | Toon standaardbootstrap alleen bij exact passende selectie, periode en maat. Toon voor eigen selecties de daadwerkelijk berekende resultaten en hun eigen status. |
| Shiny TRIM → Groepen en Functionele groepen | Ververs grafieken, trendtabellen, samenstelling en downloads. Controleer robuust/volledig en binair/gewogen. | Houd GAM, groepsbootstrap en soortbootstrap herkenbaar gescheiden. |
| Shiny TRIM → Rode/Oranje Lijst en Habitatgroep | Ververs MSI, trendtabellen, soortenlijsten en downloads. | Toon de eigen status van de groep. |
| Shiny LAMBDA, NMDS, GEE en GLMM | Controleer jaarbereik en herbereken de onderdelen die de broedvogelbron of standaardselectie gebruiken. | Toon onzekerheid volgens de eigen methode en selectie van ieder model. |

## Lokale vrijgaveproef

1. Valideer de officiële levering en leg herkomst, import, dekking en aantallen vast volgens het draaiboek. Maak daarna de overeengekomen verse dump en cache.
2. Stel vóór de bootstrap vast welke schatters en vensters worden gebruikt. Valideer de nieuwe run getrapt en beoordeel uitval, stabiliteit, bronsteun en dekking. Leg de beslissing per schatter en variant vast.
3. Genereer dashboarddataset, Shiny-cache, TRIM-tabellen en websitegrafieken uit dezelfde vastgelegde bronversie. Maak voor iedere getroffen CMS-pagina een reviewbare tekst- en figuurwijziging.
4. Draai `R/check_dashboard_website_parity.R`, `R/check_shiny_dashboard_parity.R`, de bestaande onzekerheids- en releasecontractcontroles en een lokale routeproef voor website, dashboard en Shiny. Vergelijk per gedeelde grafiek waarden, eindjaar, schaal, labels, legenda en type band. Controleer ook downloads.
5. Neem in de lokale schermproef een volledige reeks, een soort met bruguitval, een soort met alleen een afzonderlijke periode, een getelde nul en een onbekend jaar op. Controleer dat een eigen Shiny-selectie de standaardband niet overneemt.
6. Leg in de releasebeschrijving bronversie, beide codecommits, gewijzigde pagina’s, grafieken, bestanden en openstaande uitzonderingen vast. Leg die concrete release daarna ter goedkeuring voor.

Hoofdroutes en controles zijn afgeleid uit `VWG_M/website/vwg-m-linux-app/app/main.py`, `bmp_meijendel_index.html`, `shiny_meijendel/app.R`, `R/trim_uncertainty_presentation.R` en `deploy/update_en_deploy_meijendel.sh`. Zie ook [het 2026-draaiboek](TRIM_BOOTSTRAP_2026_RUNBOOK.md).


## Doorlopende integrale voorbereiding — afspraak 4 november 2026

Na iedere wijziging worden bronproducten, consumenten, onzekerheids-/uitvalweergave, documentatie en controles in dezelfde taak in de lokale releaseketen verwerkt. Eén gecontroleerde actualisering omvat website, dashboard en Shiny. De actuele zelfstandige periode-/jaarindexuitvoer wordt daarom via `--period-source` in hetzelfde gedeelde bootstrapblok opgenomen; het kandidaatmanifest bindt alle drie consumenten via `--website-root` aan hun codehashes. De broncontext van de lange en zelfstandige maat moet overeenkomen. Beoordeelde en geldige aantallen blijven schattergebonden.

Vóór de uiteindelijke publicatie moet één releasekandidaat database/bronexport, jaargrens, soort-/kavelselectie, drie bootstrap-CSV’s, modelstatussen, jaarindices, groepsproducten, websitefiguren, CMS/migraties/media, dashboard en Shiny onder passende bronidentiteiten en checksums bijeenbrengen. De bovenstaande paginamatrix en de CMS-controle blijven onderdeel van die eindcontrole. Een 2025-artefact is geen gevalideerd 2026-product. Ontbrekende officiële data, onbesliste intervalvrijgave of een afwijkende bron-/jaaridentiteit blokkeren de betreffende publicatie; soorten en uitval verdwijnen daarbij niet uit beeld. Publicatie blijft afzonderlijk te autoriseren.


De actieve gedeelde presentatie en de native release-/herstelcoördinator zijn toegevoegd. Zie [de proefnotitie van 4 november](TRIM_INTEGRALE_RELEASE_HERSTELPROEF_20261104.md) voor de exacte teststand en de afzonderlijke technische Linux/gatewayrestpost. De paginamatrix hierboven blijft de inhoudelijke controlelijst voor de officiële 2026-uitkomsten. Een lokaal groen pakket is geen reeds uitvoerbare of goedgekeurde VPS-publicatie.

### Nestplek — 10 december 2026

De losse figuur Nestplek toont de volledige gewogen TRIM-MSI voor
grondbroeders, struweelbroeders en boomkroonbroeders, elk met 69 jaarwaarden
over 1958–2026 en 1990 = 100. De berekening uit de levende lokale
Meijendel-database (162.146 regels in `territoria`, 1958–2026 vóór
analyseselectie) bevestigt alle 207 waarden en soortenaantallen uit de
gewogen, volledige variant in
[`functionele_msi_per_groep_per_jaar.csv`](../trim_msi_evg/functionele_msi_per_groep_per_jaar.csv)
tot op afrondprecisie. Gebruik bij een volgende gegevensactualisering
dezelfde variant uit de herberekende gedeelde uitvoer. De figuur toont
beschrijvende jaarindices op één schaal met de groepsnamen boven de panelen.

De PNG, invoerselectie, scripts en controlegegevens staan in de
geregistreerde T7-werkmap `nestplek-2026-12-10`. PNG-SHA-256
`a5060a7e20e980be6d00deb3e7b4a4acc1cea39c31ad05e1527d1d5084164fa1`.
De Avimap-hercontrole van M4-5 en M105 Hertenkamp voor 2026 blijft staan.

De aanvullende figuur met groepsdichtheden gebruikt de volledige
soortenlijsten en telt ieder territorium binnen een groep eenmaal.
Voor de drie nestplekgroepen komen over 1973–2026 alle 162
territoriumtotalen, jaaroppervlakten en dichtheden overeen met de
binaire variant in [`groep_dichtheid.csv`](../groepen_grafieken/groep_dichtheid.csv).
De staande gegevens in MySQL zijn op 10 december 2026 opnieuw gelezen.
De vlakgrafiek toont per jaar het aandeel van iedere groep in de som
van de drie dichtheden. De absolute waarden staan in de bijbehorende CSV.
PNG, CSV, scripts en controlebewijs staan in de geregistreerde T7-werkmap
`nestplek-groepsdichtheden-2026-12-10`. PNG-SHA-256
`683baa07d92d3f262893c6499ed793d15d2b45e5f825359a09540ba066b60e54`.

De twee lijnfiguren tonen absolute dichtheden in territoria per km² met
dezelfde verticale schaal. De historische figuur geeft 207 jaarwaarden
voor M1a t/m M17a in 1958–2026. Binnen deze selectie hebben 17 kavels
samen 80.074 territoriumregels over die periode. De tweede figuur geeft
162 jaarwaarden voor alle kavels binnen het Natura 2000-analysegebied,
inclusief deze historische kavels, in 1973–2026. De twee lokale
invoerselecties van 10 december 2026 zijn afgezien van de opnametijd
bytegelijk. Beide PNG's, de bijbehorende jaarwaarden en de controle
staan in `nestplek-groepsdichtheden-2026-12-10`. PNG-SHA-256 historisch
`71c934eeb960b1dc3e1dd8c7e8cd91fbe31fd7e4cab8d9ef7dad03cf9c6a4bcb`,
alle kavels `2c304990ee11d57dcc86e11f73497c273e70d4c72b9a03693199fe9630d8e768`.

De hertekende absolute figuren zijn gestapelde vlakgrafieken met de legenda
onder de plot. De hoogte van een vlak is de groepsdichtheid. De bovenrand
geeft de som van de drie dichtheden. De historische figuur (1958–2026,
207 jaarwaarden) heeft een verticale schaal van 0–1.800 territoria per km²
en de figuur voor alle kavels (1973–2026, 162 jaarwaarden) van 0–1.000.
Alle 369 vlakhoogten zijn gecontroleerd tegen de bestaande CSV's.
De actieve PNG's staan in dezelfde T7-werkmap. SHA-256 historisch
`a6864bf6c3d49554ac7c02b13c3ed1f46ebe5858ee64abef689ef37888b409a2`,
alle kavels `81641a67b6d963bf0829a9be29f40d18ad39060bda20f7a55268811a9ea35be3`.

De definitieve verhoudingengrafieken staan op 0–100%. Per jaar is de
groepsdichtheid gedeeld door de som van de drie groepsdichtheden.
Alle 369 aandelen komen overeen met de bestaande CSV's. De drie
aandelen tellen in alle 69 jaren van M1a t/m M17a (1958–2026) en alle
54 jaren van het volledige kavelnetwerk (1973–2026) op tot 100%.
De PNG's staan in dezelfde T7-werkmap. SHA-256 historisch
`fc9f9873875ec14fb35e46fc44ea359aa5f99818a3070b1bed5de34d50b2359d`,
alle kavels `a61e9cfb9064941780d6ee3d59c65a9b3b379382ac12ba96705e0a82d7d4d4b1`.

De GAM-versie van de oorspronkelijke Nestplek-indexfiguur gebruikt
dezelfde volledige gewogen selectie voor 1958–2026. Per groep is een
doorlopende GAM op de logindex geschat met REML via `fit_gam_curve`.
De gladde reeks is voor elke groep op 1990 = 100 gezet.
Alle 207 schattingen zijn gecontroleerd. De PNG en het script staan
in de T7-werkmap `nestplek-2026-12-10`. PNG-SHA-256
`26df42c2c17f1786002c576783c00138e444658b9ab9fb714bf874dd8e9c8543`.

### Verschillen binnen de holenbroeders — GAM

De figuur gebruikt de volledige gewogen Holenbroeders-MSI en de
soortindices voor Grote bonte specht, Pimpelmees, Tapuit en Bergeend.
De Matkop vervalt als afzonderlijke lijn. Per reeks is via
`fit_gam_curve` een doorlopende log-GAM geschat en herijkt op 1990 = 100.
De 327 jaarwaarden lopen tot en met 2026, met 1958 als begin voor
Holenbroeders, Tapuit en Bergeend, 1961 voor Pimpelmees en 1973 voor
Grote bonte specht. De PNG, het script en de jaarwaarden staan in
`holenbroeders-gam-2026-12-11` op T7. PNG-SHA-256
`499aceffa91d5f1020d97506cc1494767c8725d751f8fcd55655e26684f4bb77`.

De herziene figuur heet Holenbroeders en toont drie groepscurven voor
1958–2026. De gewogen MSI voor Algehele Groep is gereproduceerd met
de soortindices uit de gedeelde uitvoer. Boomholtenbroeders en
Grondholenbroeders volgen de goedgekeurde Nederlandse voorkeurswaarden
`tree` en `ground_burrow` van `TR1_NEST_CAVITY_TYPE` binnen de
bestaande Holenbroeders-selectie. Van de 42, 22 en 9 ingedeelde soorten
dragen respectievelijk 33, 18 en 7 bij. Grondholenbroeders heeft 2–7
bijdragende soorten per jaar en blijft verkennend. De Bosuil behoort
volgens de soortkenmerken tot beide subgroepen.

Elke curve gebruikt dezelfde log-GAM met REML en herijking op 1990 = 100.
De indicatieve banden volgen de GAM-modelonzekerheid rond de gladde MSI.
De PNG, exacte soortselectie, 207 jaarwaarden en bandgrenzen staan in
dezelfde T7-werkmap. PNG-SHA-256
`5fc9b833cba519c5b972f6692a896246c9714cecb488d821486de8f7dbfc93ec`.

De Nestplek-GAM is ook beschikbaar met indicatieve banden rond de drie
gladgestreken MSI's over 1958–2026. De 207 lijnwaarden zijn exact
gereproduceerd. Alle 414 bandgrenzen en de PNG zijn gecontroleerd.
De figuur staat in `nestplek-2026-12-10/outputs/Nestplek-GAM-met-banden.png`
op T7. PNG-SHA-256
`77235f24f09061bd3756546648abf8359d0a0c7f6e5b7a7b8e11d42b74a6b5f2`.

### Voedsel zoeken — MSI-GAM

De figuur gebruikt de volledige gewogen selectie uit de gedeelde
functionele groeps-MSI. Bodemfoeragerende insecteneters en zaadeters
hebben elk 69 jaarwaarden over 1958–2026. Luchtfoerageerders hebben
68 jaarwaarden over 1959–2026, met 2–12 soorten per jaar en een eigen
verticale schaal. Alle 206 GAM-punten zijn herijkt op 1990 = 100 en
hebben indicatieve modelbanden. De PNG en controle staan op T7 in
`voedsel-zoeken-gam-2026-12-11`. PNG-SHA-256
`fbe415f34a9411a3061dfed4516064e89deb7dade571d05c1600e7b7be61bafb`.
