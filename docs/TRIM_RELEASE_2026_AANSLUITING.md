# Lokale aansluiting bootstrap

4 november 2026. Uitvoering van de goedgekeurde presentatiematrix.

## Keuze en afrondcriteria

Eén gegenereerd, zelfstandig HTML-blok voor website, dashboard en Shiny. De code en gegevens blijven in Meijendel. VWG_M serveert uitsluitend het aangewezen bestand. Zo blijven de indexwaarden, schaal, kleur, legenda, tabellen en downloads identiek. De eigen periode-indices komen in afzonderlijke grafieken omdat ieder model zijn eigen referentiejaar heeft. Zij worden niet over de gebrugde index of de dichtheid getekend.

De bestaande 156 soorten, 312 perioden en 10.608 jaarposities over 1958–2025 blijven zichtbaar. Netto begin/eindverandering en jaarlijkse formele TRIM-trend krijgen afzonderlijke labels. Iedere rij behoudt aantallen, status, reden, vensters, bronsteun en stabiliteit. Geen diagnostische band bij uitval, constante verdeling of referentie 100. Onbekende jaren blijven gaten, nulindices blijven nul. Downloads bevatten alle oorspronkelijke velden.

Een expliciete lokale preview-instelling activeert de diagnostische kandidaat. De website accepteert deze uitsluitend vanaf loopback. Een eigen Shiny-selectie neemt het blok niet over. De productieactivering van formele 2026-intervallen blijft geblokkeerd totdat de schattergebonden vrijgave is vastgesteld en getoetst. Dit werk verricht geen nieuwe bootstrapberekeningen.

## Uitvoeringsplan

1. Schrijf een contracttest voor de volledige bestaande uitvoer, uitval, referentie, constante verdeling en ontbrekende waarden. Laat deze falen vóór implementatie.
2. Bouw de gedeelde presentatie en bronmanifest met SHA-256 van de drie invoerbestanden en de modelselectie. Verifieer aantallen en rij-identiteiten vóór generatie.
3. Koppel het blok aan soortdetails, dashboard en Shiny. Toets ontbrekend bestand, lokale preview en selectieblokkade.
4. Maak een afzonderlijke lokale CMS-kopie. Pas bestaande migraties 167 en 174 toe en controleer effectieve tekst, afbeeldingen en figuren. Behoud historische analysevensters.
5. Controleer gerichte contracten en routes, bekijk de gedeelde grafieken en leg bevindingen en resterend werk vast.

Geen nieuwe ecologische identiteit of bronstructuur. De oorspronkelijke `soort_id` met broncontext blijft sleutel, soortnaam uitsluitend label. Dit is presentatie van bestaande modeluitvoer. Bronregister en brondata veranderen niet.

## Uitgevoerd en gecontroleerd

De generator `scripts/build_trim_bootstrap_presentation.py` leest de drie beoordeelde CSV’s. Hij controleert unieke soort-, periode- en jaarposities, de volledige inventaris en de voorwaarden voor iedere diagnostische band. Het bronmanifest koppelt de presentatie aan bestandscontrolesommen, oudermanifest, modelcontext, bronhash, cachehash en de oorspronkelijke 52 kavels. `R/export_trim_bootstrap_selection.R` leest hiervoor de opgeslagen modelcontext met hashcontrole. Er worden geen modellen geschat.

De lokale uitvoer staat onder `outputs/bootstrap-presentatie-2026/`, met `bootstrap.html` en `manifest.json`. Een bewaarkopie van de gegenereerde kandidaat staat in `/Users/ton/Documents/GitHub/Meijendel/outputs/bootstrap-presentatie-2026/`.

De code weigert formele CI-waarden in deze diagnostische route. Het bestand wordt op de website bytegelijk geserveerd. Dashboard en Shiny gebruiken hetzelfde HTML-blok. Shiny voegt uitsluitend het soortnummer aan de beginselectie toe. Een gewijzigde bronhash, kavelpopulatie, soortpopulatie of jaargrens blokkeert het blok. De bestaande formele laadroute is aangescherpt zodat alleen rijen met expliciet `publiceerbaar` een formeel interval krijgen.

De schermproef omvatte Dodaars, Stormmeeuw, Tapuit en Bijeneter. Dodaars toont beide perioden. Stormmeeuw toont 1.999/2.000 en geen lange band. Tapuit toont de waarschuwing over bronsteun. De afgeronde ondergrens wordt bij een waarde boven −100% als `> −100%` weergegeven. Bijeneter blijft zichtbaar met beide onbeschikbare perioden. Geen JavaScriptfouten tijdens deze proef. Downloads behouden alle oorspronkelijke velden. De browserdownload voor Dodaars is gecontroleerd op 68 jaren over 1958–2025 en lege formele CI-kolommen. De grafiek splitst op ontbrekende jaren en ontbrekende banden en tekent nulindices op nul.

Controles op 4 november 2026

- Drie Pythoncontracttests voor inventaris, bandvoorwaarden en ontbrekende waarden geslaagd.
- JavaScriptcontroles voor gaten, nul, referentie, uitval, CSV en dashboardkoppeling geslaagd.
- R-selectiecontrole en Shiny `testServer` met passende en afwijkende selectie geslaagd. De beperkte testfixture zonder telbasis veroorzaakt waarschuwingen bij de bestaande jaarkeuzeberekening. Er zijn geen nieuwe modelfits uitgevoerd.
- Bestaande onzekerheids-, dashboardpresentatie- en releasecontracten geslaagd.
- Dashboard/website-CSV-pariteit geslaagd met 33 grafiekcodes, 2.244 dichtheidsregels, 2.977 GAM-regels en 1.105 soortregels. De 32 codes die de website gebruikt zijn een deelverzameling hiervan.
- VWG_M volledige testuitvoer geslaagd met 1.035 tests en acht financiële integratietests, nul skips. De twee-loginintegratie slaagde zonder verzonden mail en met teruggedraaide testgegevens.

## CMS-kandidaat en concrete beperkingen

VWG_M gebruikt branch `codex/bootstrap-presentatie-2026`, gebaseerd op `7bc1562`. De lokale PostgreSQL-kandidaat `vwg_bootstrap_2026_candidate` is een kopie van `vwg_linux_port_test`. Daarin zijn de bestaande migraties 167 en 174 toegepast. De effectieve begrazingstekst verwijst naar de aanwezige habitatfoto en bevat de juiste beeldverantwoording. Paradox open duin bevat de bestaande Meervleermuispassage en bijbehorende correcties. Beide routes antwoorden lokaal met HTTP 200. De historische analysevensters zijn behouden.

De gekopieerde database miste de tabel `app.species_external_observations`. Voor de soortpagina-proef is migratie 156 uitsluitend op de kandidaatkopie toegepast. De oorspronkelijke testdatabase is niet gewijzigd. Dit maakt de kandidaat geen volledige actuele kopie van productie. CMS en uploads van de gekozen releasebasis blijven bij de eindproef te vergelijken.

Bebouwing en Overige situaties gebruiken dezelfde broncategorie `Vogels van bebouwing/overige`, code 900. De lokale kandidaat vermeldt dat bij beide pagina’s. De routes antwoorden met HTTP 200. Er zijn geen afzonderlijke reeksen verzonnen.

Drie archieffoto’s in het meeuwenverhaal ontbreken ook na controle van genegeerde lokale bestanden. Het betreft albums 7, 10 en 19 met respectievelijk `Nest Gr. kl. mantelmeeuw.jpg`, `Mantelmeeuw.jpg` en `05_Vos_kavel_7.jpg`. De lokale routes naar die bestanden blijven 404. De actuele uploadkopie van de uiteindelijke releasebasis is daarvoor nog nodig. Het bestaande verhaal en de bijschriften blijven behouden.

De standaard Python-MySQL-connector kan met de beschikbare lokale configuratie niet aanmelden. De bestaande beveiligde MySQL-loginroute werkt wel. De lokale leesproef gebruikt daarom een tijdelijke adapter met uitsluitend leestransacties. Daarmee geeft het meeuwenverhaal HTTP 200 en een dynamische SVG. Dit bewijst de gewone Python-connector niet.

De volledige soortdetailroute blijft bovendien geblokkeerd doordat `Meijendel.website_species_mapping` in de actuele lokale analytische database ontbreekt. De bestaande websitequery vraagt deze tabel. De bootstrapkoppeling zelf is met een gecontroleerde mappingfixture en via de zelfstandige website-previewroute getest. Er is geen naamkoppeling als vervanging ingevoerd en geen analytische tabel aangemaakt. Dit verschil tussen de huidige database en het bestaande websitecontract vraagt herstel of een gecontroleerde overgang voordat een integrale release mogelijk is.

De dashboardbrowserdataset is niet lokaal beschikbaar. De dashboardkoppeling is als component getest, de volledige browserroute nog niet. De Shiny/dashboard-pariteitsaanroep stopt in deze worktree door het ontbrekende `meijendel.sql`-pad. De canonieke export is van 8 oktober 2026 en circa 4,27 GB. Deze export is in deze taak niet opnieuw geparseerd of als actuele database-afspiegeling aangemerkt. De nieuwe gevalideerde dump/cache en browserdataset blijven onderdeel van de releaseketen na officiële levering.

Het projectbrede preflight stopt op het reeds bestaande verschil tussen `VWG_Project/main` en `origin/main`. Dat verschil is niet aangepast.

## Lokaal bekijken en opnieuw maken

Genereer de selectie en presentatie vanuit de opgeslagen bron, zonder nieuwe berekening

```sh
Rscript R/export_trim_bootstrap_selection.R \
  /Users/ton/Documents/GitHub/Meijendel/outputs/trim-2025-validation-500-20261103/input \
  /tmp/bootstrap-selection.json
python3 scripts/build_trim_bootstrap_presentation.py \
  --source trim/bootstrap/species_2025_2000_20261103 \
  --period-source trim/bootstrap/periods_2025_2000_20261104 \
  --website-root /Users/ton/Documents/GitHub/_worktrees/VWG_M/bootstrap-presentatie-2026 \
  --parent-manifest /Users/ton/Documents/GitHub/Meijendel/outputs/trim-2025-validation-500-20261103/input/bundle_manifest.json \
  --selection /tmp/bootstrap-selection.json \
  --output outputs/bootstrap-presentatie-2026
```

De zelfstandige HTML werkt ook rechtstreeks vanaf schijf. Voor de dashboardproef staat `?bootstrapPreview=1` expliciet in de URL. De website en Shiny vragen `MEIJENDEL_BOOTSTRAP_PREVIEW=1` en `MEIJENDEL_BOOTSTRAP_PRESENTATION` met het absolute pad naar de uitvoermap. De website accepteert deze route uitsluitend via loopback. Start een lokale webserver met binding aan `127.0.0.1`. De release op de VPS activeert deze proef niet.

De publieke leden- en gebruikershandleidingen beschrijven formele productie-uitvoer. Deze diagnostische lokale proef verandert die uitleg niet. De technische beheerhandleiding van VWG_M bevat de preview-instellingen en beperkingen.

## Wat nog wacht op de release

De aansluiting van de bestaande 2025-proef is gemaakt. Voor formele 2026-uitvoer blijven de schattergebonden vrijgaveregels en het overeenkomstige productiecontract vast te stellen. De bestaande jaarlijkse trendvelden zijn geen opslagplaats voor de nieuwe netto begin/eindmaat. Een groepsinterval vraagt eigen groepsuitvoer. Daarna volgen officiële bronvalidatie, een goedgekeurde verse dump/cache, herberekening, volledige pariteits- en schermproeven, de definitieve CMS-/uploadvergelijking en expliciete VPS-publicatiegoedkeuring. De ontbrekende websitekoppeltabel en drie lokale archieffoto’s staan vóór die integrale proef open.

## Vervolg 4 november 2026

Ton heeft expliciet ingestemd met een afzonderlijke lokale MySQL-proefdatabase, een tijdelijk SELECT-account en uitsluitend het uitlezen van de twee websitekoppeltabellen, zes websiteviews en drie meeuwenfoto’s op de VPS. De eerste automatische goedkeuringscontrole blokkeerde de lokale database-/accountaanmaak omdat expliciet akkoord ontbrak. Vóór dit akkoord was niets aangemaakt.

De eerdere omschrijving van de ontbrekende koppeltabel als mogelijk databasedefect wordt gecorrigeerd. `docs/database/TAXONREGISTER.md` noemt deze tabellen en views productie-eigen objecten. Zij horen buiten de analytische lokale database te blijven. De bestaande productie-export van 20 september 2026 bevat deze objecten. Voor een definitieve lokale kandidaat wordt de expliciet toegestane actuele productieversie gelezen en in een afzonderlijke proefdatabase gebruikt.

De bewaarde cache met parser 13, bronhash `15de9245b0d0fbbd0a65990c6c0d618ff8f0298f712775210fe0b1566a917913` en cachehash `071e66821f706ae1c0c37b11b3295ddde84a1872b194f9a09f43e595b50252d8` bevat de bron van de bootstrap. Die cache kan zonder nieuwe dump of cacheopbouw voor een bevroren controle worden gebruikt. De toenmalige browsergenerator uit commit `9417636e08ce127d7de583fc35ea730ffae0fbee` heeft daaruit een afzonderlijke browserdataset gemaakt. Deze proefset bevat de gegevens tot en met 2025 en blijft een historische reviewbron. Zij vervangt niet de verse, gevalideerde 2026-releasebron.

### Afgeronde lokale vervolgcontrole

De VPS-leesopdracht is via het standaard macOS Terminal-venster geslaagd. De export bevat uitsluitend de twee afgesproken koppeltabellen en zes views. Zij is 88.015 bytes, gedateerd 4 november 2026 en heeft SHA-256 `6633baff77ebeb45a2db14b735e97b57ad546c342ba5f840c2cb4fec5b1743f9`. De drie foto’s zijn eveneens uitsluitend gelezen. Er is niets op de VPS gewijzigd.

De afzonderlijke MySQL-kandidaat gebruikt de actuele productieobjecten. Zij bevat 381 soortmappingrijen, waarvan 320 voor publieke koppeling zijn geaccepteerd, en 69 kavelmappingrijen. De 320 geaccepteerde soort-ID’s zijn alle in de lokale soortentabel en via het centrale taxonregister bereikbaar. Er is geen soort- of kavelkoppeling op basis van een nieuwe naamsvergelijking gemaakt. De analytische database is niet gewijzigd. De overige brongegevens worden via uitsluitend-lezen-views uit de lokale analytische database gelezen.

Het bestaande PyMySQL-programma werkt hiermee zonder tijdelijke queryadapter. Het tijdelijke testaccount heeft uitsluitend SELECT op de kandidaatdatabase. Een rechtstreekse poging om daarmee de analytische taxonkoppeltabel te lezen werd geweigerd. De privéconfiguratie staat buiten Git in een bestand met modus 0600. Het testaccount wordt na de proef gesloten.

De vier volledige soortpagina’s voor Dodaars, Stormmeeuw, Tapuit en Bijeneter antwoorden met HTTP 200 en verwijzen naar het juiste Meijendel-soortnummer in het bootstrapblok. Ook de drie gecontroleerde verhaalroutes geven HTTP 200. De drie eerder ontbrekende archieffoto’s geven nu HTTP 200 en laden zichtbaar in de browser, elk met een natuurlijke breedte van 577 pixels. Foto’s, captions en bestaande credits zijn inhoudelijk behouden.

De actuele productie-koppeltabel bevat bij één van de 320 geaccepteerde koppelingen een ander opgeslagen EURING-veld dan de huidige lokale soortentabel. Het betreft Witvleugelstern, Meijendel-soort-ID 114, met respectievelijk 6060 en 6280. De soort-ID-koppeling is gelijk. Dit veld is geen sleutel voor de bootstrapaansluiting. De bronwaarden zijn behouden. Neem dit metadata-verschil mee bij de bronvergelijking van de definitieve release, zonder het als een ontbrekende of nieuwe soort te behandelen.

De bevroren Shiny/dashboard-pariteitscontrole over 1958–2025 is groen. Zij gebruikt 67 geselecteerde kavels uit de bestaande cache, waarvan 52 in 1958–2025 ten minste één geteld basisjaar hebben. Die 52 leveren de bootstrapclusters. Vergeleken zijn 1.224 ecologische en 1.628 functionele MSI-regels. De grootste absolute verschillen zijn respectievelijk `4,774847e-12` en `5,115908e-13`, dus uitsluitend numerieke afronding binnen de bestaande tolerantie. Eén bestaande lineaire samenvatting meldt een vrijwel perfecte fit. Dat verandert de geslaagde vergelijking van de MSI-waarden niet.

De browserproef gebruikt de 6.534.620 bytes grote dataset uit de oorspronkelijke parser-13-cache. De dataset heeft SHA-256 `71ab5d6ee0bb7e0fb64ee84a16be217ccc8709cc9664dfa60376af8efb65c991`. Er is geen nieuwe dump of Shiny-cache gebouwd. De huidige dashboardcode leest deze afgebakende proefset. Recente beheer-/toegankelijkheidstabellen die niet in parser 13 stonden zijn hiermee niet gevalideerd.

Tijdens deze volledige schermproef kwamen twee fouten in de vorige aansluiting aan het licht. De bootstrappreview zocht eerst in een gedeeltelijk overzicht en verscheen daardoor niet voor iedere passende soort. Ook ontbraken soorten zonder trend in de TRIM-keuze. De lookup is hersteld en `soorten_modelstatus.csv` levert nu de complete inventaris van 156 soorten over 1958–2025. Een soort zonder model krijgt daarmee wel haar status en het diagnostische overzicht. Er wordt geen index ingevuld. Dodaars en Bijeneter zijn met de echte dashboardroute gecontroleerd. Beide krijgen het juiste bootstrapblok. Geen JavaScriptfouten in deze controle.

De volledige VWG_M-testsuite slaagt nu met 1.036 tests en acht financiële integratietests, zonder skips. Ook de twee-logincontrole slaagt. De nieuwe snapshotselectie, de dashboardregressies en bestaande onzekerheids- en presentatiecontracten zijn groen.

De concrete technische blokkades uit de vorige afronding zijn hiermee lokaal opgelost. Het betreft de websitekoppelingen, gewone MySQL-connector, drie foto’s, de volledige dashboardroute en de Shiny/dashboard-vergelijking voor de bewaarde bron tot en met 2025. Voor de 2026-release blijven de officiële validatie, verse bronproducten, herberekeningen, formele vrijgaveregels en eindcontrole op die nieuwe bron gelden. Deze historische proef promoveert geen diagnostische marges tot formele 95%-intervallen.

De MySQL-proefdatabase met de actuele websiteobjecten blijft herkenbaar als lokale testbasis in het privé-runtimebestand en `provenance.json` onder `outputs/bootstrap-presentatie-2026/website-kandidaat-actueel/`. Beoordeel haar bij de definitieve releaseproef. Bij vervanging door een nieuwe kandidaat kan zij na controle van haar acht gekopieerde objecten en uitsluitend-lezen-bronviews worden verwijderd. De automatische goedkeuringscontrole weigerde aanvankelijk het verwijderen van de voorafgaande kandidaat uit september, omdat expliciet verwijderakkoord ontbrak. Na afzonderlijke toestemming van Ton op 4 november 2026 is `meijendel_web_preview_f8438f02ef3a` verwijderd. Vooraf zijn de identiteit van alle 32 objecten, de herstelbron met controlehash, ontbrekende externe afhankelijkheden en ontbrekende actieve verbindingen gecontroleerd. Achteraf is vastgesteld dat de oude database afwezig is en dat de controlesommen van de twee koppeltabellen in `meijendel_web_preview_89d8e74f6422` gelijk zijn gebleven. Het bewijs staat in `outputs/bootstrap-presentatie-2026/website-kandidaat-actueel/cleanup.json`. Beide tijdelijke testaccounts zijn aantoonbaar verwijderd en hun wachtwoorden zijn uit de runtimebestanden gehaald. Bronexporten en herkomstbestanden blijven bewaard.

### Lokale voorbereiding afgerond

De lokale technische voorbereiding op basis van de gegevens over 1958–2025 is afgerond. De oude proefdatabase is verwijderd, de actuele lokale kandidaat en herstelbestanden zijn behouden en er zijn geen tijdelijke testaccounts meer. De eerder geslaagde controles zijn niet herhaald omdat uitsluitend de oude proefdatabase en deze afrondingsregistratie zijn gewijzigd. De officiële 2026-bronvalidatie, herberekeningen, schattergebonden vrijgave en controle van de nieuwe bronproducten blijven voor de daadwerkelijke release nodig. Voor VPS-publicatie blijft afzonderlijk akkoord gelden.

### Eenvoudigere lokale dashboardpresentatie

Op verzoek van Ton is op 4 november 2026 de lokale soortpresentatie vereenvoudigd. De indexgrafiek blijft centraal. Daaronder staan de geschatte verandering tussen de gemiddelde begin- en eindjaren en een korte toelichting per soort op de onzekerheid. Die toelichting onderscheidt een ontbrekende vergelijking, uitval bij herhaalde berekeningen, een nog veranderende proefmarge, een stabiele maar niet formeel vrijgegeven proefmarge en beperkte bronsteun. Venstergevoeligheid blijft in gewone taal zichtbaar wanneer de richting verandert.

De tekst die suggereerde dat nog geen bootstrap was uitgevoerd is vervangen. De oude jaarlijkse samenvatting staat onder `Berekening achter de indexgrafiek`. Het volledige bestaande bootstrapoverzicht, beide perioden, jaarindices, bronsteun, statuscodes en CSV-downloads staan onder `Perioden, berekeningen en downloads`. De algemene methode-uitleg is eveneens uitklapbaar. Deze onderdelen beginnen gesloten.

De compacte weergave gebruikt `bootstrap.html?view=dashboard#species=…`. Zij volgt de soortkeuze van het dashboard. De zelfstandige technische review, website en Shiny gebruiken hun bestaande standaardweergave. De hoogte van het dashboardblok volgt het openen en sluiten van de details. De lange vergelijking behoudt haar vaste vensters, ook wanneer de gebruiker de jaren van de indexgrafiek beperkt. Dat staat bij het blok vermeld.

De drie bron-CSV’s en de aantallen van 156 soorten, 312 perioden en 10.608 jaarposities over 1958–2025 zijn behouden. Er zijn geen modellen of bootstrapuitkomsten opnieuw berekend. De broncontrolesommen zijn vergeleken vóór en na de bouw van de gewijzigde presentatie. De proeven voor gewone taal, nulwaarden, ontbrekende jaren, bandvoorwaarden, volledige soortkeuze en de bestaande presentatiecontracten slagen. De browserproef bevestigt de gesloten technische onderdelen en het uitklappen met aangepaste blokhoogte.

Dit betreft de lokale dashboardkandidaat. Er is geen VPS-publicatie uitgevoerd. De productiehandleidingen zijn door deze lokale previewwijziging niet geraakt.


### Vereenvoudigde weergave in dashboard, website en Shiny — 4 november 2026

De lokale soortpresentatie toont nu de geselecteerde soortnaam of soortnamen in de vraag. Bij meerdere namen staan komma’s en voor de laatste naam “en”; de vraag krijgt het meervoud. Eén gedeeld iframe toont de uitkomsten per geselecteerde soort, zonder een gezamenlijke groepsmarge te suggereren.

Voor alle 156 soorten tot en met 2025 zijn twee beschrijvende jaarlijkse samenvattingen geïnventariseerd: vanaf 1958 en vanaf 1990. De berekening volgt de bestaande loglineaire trendsamenvatting: gewone kleinste kwadraten door de logaritmen van alle jaarindices, omgerekend naar `(exp(helling)-1)*100`. De bron is dezelfde gebrugde hoofdreeks als in het dashboard, aangevuld met de bestaande alleen-post-reeksen. De twee bron-CSV’s staan met SHA-256 in `annual_rate_files`. De afzonderlijk op 100 gezette bootstrapperioden worden niet aan elkaar geplakt voor deze berekening. Een volledig ontbrekend jaar, ongeldige index of nulindex geeft “Niet berekenbaar”; beginjaar verschuiven, nullen weglaten en een constante optellen zijn uitgesloten. Deze jaarlijkse percentages krijgen geen interval van de andere begin/eindmaat.

De oude zichtbare begin/eindverandering, venstervergelijking en onzekerheidsparagraaf zijn vervangen. De exacte kliktekst is “Meer informatie over de betrouwbaarheidsmarge rondom de TRIM-lijn”. Daarachter blijven de lange maat, beide perioden, jaarindices, uitval, brongegevens en downloads beschikbaar. De gevraagde algemene zin over 156 soorten en proefmarges is verwijderd. De uitleg onderscheidt de jaarbanden van de eigen perioden van de gebrugde hoofdgrafiek. Er is nog geen formeel interval rond die hele hoofdgrafiek vrijgegeven.

De gecontroleerde CSV’s bevatten 32 lange uitkomsten met 2.000 beoordeelde trekkingen en 124 met 500. Alle 312 afzonderlijke perioden en alle 10.608 jaarposities gebruiken 500. De tabellen tonen beoordeelde en geldige trekkingen afzonderlijk. Bij Dodaars bijvoorbeeld: lange maat 2.000/2.000, periode 1958–1983 500/500 en periode 1984–2025 499/500. Er ontbreken dus geen 1.500 trekkingen uit die periodebeoordeling: de uitbreiding naar 2.000 betrof uitsluitend de lange maat voor de 32 geselecteerde soorten.

De lokale website gebruikt dezelfde eenvoudige weergave via `?view=simple`; Shiny gebruikt dezelfde HTML met `data-presentation="simple"`. In Shiny staan de bestaande modelwaarschuwingen, tabellen en downloads achter “Berekeningen en downloads”. De bestaande bewaking op bron, kavels, soorten en jaren blijft gelden. De productiehandleidingen voor leden worden hierdoor niet geraakt; de technische lokale beheerinstructie in VWG_M is bijgewerkt.

Gecontroleerd: zes Python-controles voor de inventaris, bandvoorwaarden en jaarlijkse berekening; JavaScript-contracten voor soortnamen, meerdere soorten, nulwaarden, ontbrekende jaren en expliciete trekkingsaantallen; beide bestaande R-presentatiecontracten; Shiny-rendercontrole inclusief weigering bij een andere selectie; zes gerichte websitecontroles. De Shiny-controle gebruikt een minimale testcontext zonder nieuwe TRIM-berekeningen; haar bestaande min/max-waarschuwingen over de lege basis zijn geen fout in de koppeling. De browser toont de jaarlijkse percentages, gesloten toelichting en juiste aantallen na uitklappen; de titel “Hoe ontwikkelen Dodaars, Fuut en Tapuit zich?” is gecontroleerd. Geen nieuwe bootstrap uitgevoerd en niets op de VPS gepubliceerd.


### Vaste integrale releasevoorbereiding — 4 november 2026

Ton heeft expliciet vastgelegd dat na iedere bewerking de noodzakelijke voorbereiding voor één latere integrale actualisering wordt meegenomen: officiële 2026-gegevens, bootstrap en alle overige wijzigingen tegelijk voor website, dashboard en Shiny. Deze afspraak staat in beide repo-AGENTS en in het gebruikersgeheugen. Zij verleent geen publicatieakkoord.

De gedeelde generator accepteert nu `--period-source` voor de zelfstandige 2.000-beoordeling naast de ongewijzigde lange maat. Hij weigert een andere broncontext, formele CI-waarden, een onvolledige inventaris en ongefundeerde banden. Het HTML-blok en manifest behouden beide component-runidentiteiten en invoerhashes. De aantallen zijn per uitkomst zichtbaar; er staat geen vaste 500-tekst meer bij perioden en jaarindices. Alle drie bestaande consumenten krijgen dezelfde bijgewerkte HTML, inclusief alle 156 soorten en hun uitvalstatus.

Met `--website-root` bindt het kandidaatmanifest de broncode van de drie consumenten met SHA-256. De bouw controleert hun bestaande koppeling vóór vervanging van de uitvoer. Het manifest bevat één gedeelde payload, de werkelijke gegevensgrens 2025, de beoogde releasegrens 2026 en expliciete nog te passeren releasepoorten. Zo wordt een nieuwe analyse-uitvoer niet als los bestand naast de releaseketen achtergelaten. Voor iedere volgende wijziging: kandidaat opnieuw bouwen, code- en gegevenshashes vergelijken, alle drie consumenten toetsen en de presentatiematrix/CMS-lijst zo nodig actualiseren.

Voor de eenmalige VPS-actualisering blijven de bestaande poorten gelden: officiële 2026-levering valideren; verse bronproducten en passende bootstrapuitvoer maken; vrijgave per schatter vaststellen; database, CMS, figuren, dashboard, Shiny en hun bron-/jaaridentiteiten gezamenlijk controleren; vervolgens pas expliciet publicatieakkoord. De diagnostische 2025-kandidaat mag niet als 2026-uitvoer worden hernoemd. Deze poorten beschermen de gezamenlijke release; zij worden niet op basis van een nieuwe versie of groter aantal trekkingen overgeslagen.

De nieuwe gekoppelde kandidaat is gecontroleerd met acht Pythonchecks, JavaScriptcontracten, de bestaande R-presentatiecontracten, Shiny-render/afwijkende-selectieproef en zes websitechecks. De browser bevestigt bij Dodaars de lange maat 2.000/2.000, de eigen preperiode 2.000/2.000 en de niet-uitbreidbare postperiode 499/500. De drie consumenten zijn in hetzelfde manifest gebonden en de canonieke bewaarkopie is bytegelijk. De onafhankelijke eindreview en alle 62 Wordpagina’s zijn akkoord. De 2026-releasepoorten in het manifest blijven expliciet open; er is niets op de VPS gepubliceerd.


## Integrale lokale releaseproef van 4 november

De aanvullende actieve manifestkoppeling, expliciete eindjaarcontrole en gezamenlijke activering/herstel zijn beschreven in [de proefnotitie](TRIM_INTEGRALE_RELEASE_HERSTELPROEF_20261104.md). Die notitie onderscheidt de bestaande 156-soortenuitvoer over 1958–2025, de werkelijk uitgevoerde lokale controles, de nog benodigde officiële 2026-uitvoer en de afzonderlijke Linux/gatewaykoppeling. De bestaande preview blijft beschikbaar. `MEIJENDEL_BOOTSTRAP_RELEASE=1` plus `MEIJENDEL_RELEASE_MANIFEST` activeert de gedeelde releaselezer; het manifest controleert bron, jaren, status en hashes voor alle drie consumenten. Een lokale proef is geen publicatieakkoord of bewijs van een VPS-installatie.


### Ecologische hoofdindex tot en met 2026

Gebruik bij de gezamenlijke actualisering het kandidaatmanifest uit de
T7-proef `trim-bmp-2026-aantalsindex-2000-20261119`. Het bindt de
aantalsindex aan de SQL-bron, de analysecontext, de 621 jaarwaarden, de
18 groepsperioden en de 156 soortregels. De twee analyseperioden
1958–1983 en 1984–2026 hebben elk hun eigen referentie van vijf jaar.

Website, dashboard en Shiny horen dezelfde hoofdindex en richtingstatus
te gebruiken. Controleer bij aansluiting de 18 groep-periodecombinaties,
de 621 jaarwaarden, alle 156 soorten en de zichtbare redenen voor
onvoldoende steun bij zes groepsperioden. De 95%-bootstrappercentielen
staan als diagnostische waarden in het proefproduct. Voor bestaande
formele intervalvelden blijft afzonderlijke vrijgave van deze
groepsschatter nodig. De consumententoets en uitvoer naar productie
volgen binnen de gezamenlijke releaseprocedure.


### Gezamenlijke lokale consumententoets aantalsindex — 19 november 2026

De geregistreerde T7-proef `trim-bmp-2026-aantalsindex-consumententoets-20261119`
bevat het gedeelde HTML-bestand, het manifest en de Chrome-toets.
`scripts/build_aantalsindex_preview.py` controleert de vier bestandshashes
in het aantalsindexmanifest en gebruikt de bestaande groep- en soorten-ID’s.

- De website serveert het bestand via de bestaande
  `/soorten/bootstrap-preview.asp` met de previewvlag en lokale toegang.
- Het dashboard opent dezelfde weergave op 127.0.0.1 via
  `bmp_meijendel_index.html?aantalsindexPreview=1`. De HTML wordt onder
  `outputs/aantalsindex-preview/bootstrap.html` aangeboden.
- Shiny toont het tabblad **Aantalsindex** met
  `MEIJENDEL_AANTALSINDEX_PRESENTATION` op de gedeelde uitvoermap,
  `MEIJENDEL_BOOTSTRAP_PREVIEW=1` en
  `MEIJENDEL_BIND_HOST=127.0.0.1`. De SQL-manifesthash moet gelijk zijn aan
  de bronhash van de groepsproef. De lokale soortpreview gebruikt zijn
  eigen instelling.

In Chrome zijn de 621 jaarwaarden, alle 18 groepsperioden en alle 156
soortregels vergeleken. Alle negen groepen hebben beide perioden.
Bijeneter blijft vindbaar, ook zonder betrouwbare trend. Bij de zes
onvoldoende ondersteunde groepsperioden staan per periode de uitkomst van
de vijf kaveltoetsen en, waar van toepassing, het bootstrapbereik dat nul
bevat of de omslag bij het weglaten van één soort. De site en het dashboard
leveren dezelfde HTML-bytes. Shiny toont dezelfde inhoud via het tabblad.
De bestaande dashboardcontracttest is ook geslaagd. De Shiny-observer
voor de laadstatus start voortaan op een element dat in de documentkop
al beschikbaar is. Daarmee verdween de JavaScript-fout bij het openen.

De website is getoetst via de lokale previewroute zonder databasepool.
De gewone publieke groepspagina’s en formele intervalvelden horen bij de
latere gezamenlijke releaseproef. De lokale previewtoets geeft bewijs voor
deze bron en weergave.


### Gewone ecologische groepspagina’s — lokale proef

De gewone FastAPI-routes en Jinja-templates van VWG_M, commit
`43a8da28d6d3a6761b28676086ccac2a519122c9`, zijn gestart op 127.0.0.1 met
`vwg_bootstrap_2026_candidate` in alleen-lezenmodus. Een tijdelijke
template-uitbreiding op T7 voegt de gehashte aantalsindex toe boven de
bestaande grafiek. De oorspronkelijke CMS-tekst, grafiek en navigatie
blijven beschikbaar. Een host buiten loopback krijgt die uitbreiding
niet.

Chrome heeft de negen gewone ecologische groepspagina’s doorlopen.
De bron heeft negen ecologische groepen en 18 groepsperioden.
Bosranden, boomgroepen en bos toont code 700 en code 800 als twee
keuzes. Bebouwing en Overige situaties delen code 900. Beide perioden
per groep zijn geopend. De 621 jaarwaarden komen overeen met de
gevalideerde kandidaat. Alle 156 soorten zijn op iedere getoetste
pagina doorzoekbaar. Alle zes redenen voor onvoldoende steun komen
woordelijk overeen met de gezamenlijke previewtoets.

De proef staat in `trim-bmp-2026-groepspagina-intervaltoets-20261119`
op T7. `groepspaginatoets.json` geeft de getoetste routes.
`intervaltoets-18.csv` bevat het besluit per groepsperiode.
Formele intervallen zijn op de groepspagina’s niet geactiveerd.
De reguliere toepassing van de tijdelijke template-uitbreiding hoort
bij de gezamenlijke 2026-release en is nog niet ingevoerd.


### Dekkingstoets groepsintervallen

Het hashgebonden `intervalbesluit.json` in de T7-proef
`trim-bmp-2026-intervaldekking-12-20261119` bevestigt de diagnostische
status van de aantalsindexpercentielen. Code 900 in 1984–2026 haalt
de gekozen modelgebonden drempel voor het eindinterval in drie
simulatiescenario’s. De overige elf getoetste groepsperioden en alle
volledige jaarreeksen halen die gezamenlijke drempel niet.
De vrijgavevelden voor formele eind- en jaarintervallen blijven leeg.
De kernselectie, groepsindeling, alle 156 zichtbare soorten en de
verklaring bij zes groepsperioden blijven gelijk in de gedeelde
2026-weergave. Zie het [draaiboek](TRIM_BOOTSTRAP_2026_RUNBOOK.md).


### Websiteactualisering tot aan deploy

De aantalsindex is opgenomen in de echte gewone ecologische groepsroutes
van VWG_M. De website toont de gezamenlijke bron boven de bestaande
CMS-tekst en grafieken. Het Dashboard opent die bron bij **Groepen**,
Shiny via **Aantalsindex**. De hashgebonden `group_index` in het bestaande
integrale manifest verbindt de drie applicaties. De reguliere
soortenoverzichten blijven beschikbaar. Een afzonderlijk diagnostisch
soortbootstrapbestand is optioneel bij deze groepsactualisering.

Chrome heeft de negen website-URL’s getoetst. Ze tonen samen 18
groepsperioden en 621 jaarwaarden, met de volledige doorzoekbare lijst
van 156 soorten op elke pagina. De zes toetsredenen zijn vergeleken
met de voorgaande validatie. De actieve lokale release-ingangen van
website, Dashboard en Shiny leveren bytegelijk hetzelfde groepsbestand.
Leden en externe gebruikers hebben dezelfde uitleg in de Word-,
HTML- en PDF-versie van hun handleiding, inclusief de PDF die als
e-mailbijlage dient. Neem de PDF’s op in de release.

De geregistreerde proef `trim-bmp-2026-website-actualisering-20261119`
bevat het lokale pakket en de gecontroleerde bronverwijzingen. Het pakket
gebruikt de bestaande 2026-export, cache en opnieuw uit die cache
afgeleide browserdata. Bij productie behoudt de gateway de op dat moment
actieve websiteobjecten uit zijn eigen herstelkopie. De lokale kandidaten
staan in modus `local_rehearsal`. De productieovergang loopt na akkoord
via schone hoofdtakken en de bestaande beheerde gateway, met de
gecontroleerde runtime die `group_index` in het manifest herkent.
De Sovon-hercontrole voor M4-5 en M105 blijft op de afgesproken
januarilijst. Er worden geen formele groepsintervallen geactiveerd.


### Presentatie van vogelgroepen — 19 november 2026

Het gedeelde HTML-bestand opent op 1984–2026. Bij Watervogels staat de
hoge beginwaarde in de gevalideerde kandidaat op 1984 (269,54). De grafiek
van 1984–2026 toont daarom bij alle negen ecologische groepen 1985–2026.
De jaarwaardentabel en de eerste vijf referentiejaren behouden 1984. De
grafiek over 1958–1983 loopt door tot en met 1983. Beide uitklapblokken
openen gesloten. De website toont Dichtheid per km² bij iedere
groepspagina met dichtheidsgrafieken.

De aantalsindex gebruikt 621 jaarwaarden uit 1958–2026 en 18 beoordelingen
uit de kandidaat met 2.000 kaveltrekkingen. De dichtheids-CSV uit release
2026-11-19.1 bevat 2.924 jaarwaarden voor 43 reeksen over 1958–2025.
De vernieuwde dichtheids-CSV bevat 2.967 jaarwaarden over 1958–2026.
Alle 43 reeksen omvatten elk 69 jaar. De website en het dashboard
gebruiken de 2026-bron en dezelfde groepslidmaatschappen voor dichtheid.
Daarmee tellen bij ecologische en functionele dichtheidsgrafieken ook
groepsleden mee waarvoor geen afzonderlijke TRIM-reeks beschikbaar is.
Het dashboard volgt bij geregistreerde teloppervlakte de bestaande
dichtheidsberekening met nul als de groep geen territoriumregels heeft.
De soortenlijst onder de dichtheidsgrafiek volgt dezelfde selectie.
De afzonderlijke TRIM/GAM-uitvoer behoudt de oorspronkelijke jaardekking.
Een aantalsindex voor habitat-, functionele en lijstgroepen vraagt
berekening en toetsing met de eigen groepsindeling.

De lokale kandidaat en de Chrome-controle staan in de T7-proef
`vogelgroeppresentatie-20261119`. Het script `runtime/controle-dichtheid.cjs`
vergelijkt alle 2.967 jaarwaarden cijfer voor cijfer met de bestaande
dashboardberekening op de 2026-browserbron. Het resultaat staat in
`outputs/dichtheid-verificatie.json`. De R-releasecontrole verwacht
het doeljaar uit `MEIJENDEL_ANALYSIS_END_YEAR` voor alle reeksen.
Release 2026-11-19.2 publiceerde deze weergave op website, dashboard en
Shiny via de lichte gateway. Het archief bevatte 17 gewijzigde bestanden
en was 581.821 bytes groot. De VPS hergebruikte 1.219 bestanden, waaronder
de bestaande SQL-export en Shiny-cache. Op productie zijn alle 43
dichtheidsgrafieken met 69 jaarpunten over 1958–2026 gecontroleerd.
In Chrome openden de negen ecologische groepspagina’s met 1984–2026
als standaard. De grafiek werd getekend en de uitklapbediening werkte.
Het bewijs staat in `outputs/presentatie-via-gateway` van dezelfde
T7-proef.

## Lokaal TRIM-dashboard tot en met 2026 — 20 november 2026

De bevroren 2026-bron is gelezen uit de hashgecontroleerde Shiny-cache.
De bestaande TRIM-generator is met eindjaar 2026 uitgevoerd, inclusief
de op 19 november 2026 door Ton bevestigde analytische toelating van
M4-5 en M105 Hertenkamp. M4-5 leverde in 2026 116 modelcellen met 143
territoria en 77 getelde nullen. M105 leverde 89 modelcellen met 49
territoria en 69 getelde nullen. De officiële Avimap-status wordt begin
januari 2027 opnieuw gecontroleerd.

In de lokale presentatie over 1958–2026 zijn alle 156 vogelcategorieën
kiesbaar. Voor 129 categorieën is een TRIM-index voor 2026 schatbaar.
Zeven categorieën hebben alleen een bruikbare reeks vóór 1984 en twintig
hebben geen schatbare indexreeks. De soortkaart vermeldt het werkelijke
modelbereik en toont uitval expliciet. Een ontbrekende jaarwaarde laat
een gat in de TRIM-lijn. Voor Slechtvalk staan de zeven geschatte
jaarindices over 2020–2026 alle op 100; R signaleert bij de beschrijvende
loglineaire samenvatting een nagenoeg perfecte fit.

De Chrome-toets omvat 44 groepsweergaven met samen 88 volledige en
robuuste varianten. 86 varianten hebben een schatting voor 2026.
Bij Viseters ontbreekt de robuuste groepsindicator, zowel binair als
gewogen. De landelijke GAM-bron loopt van 1990 tot en met 2024.
Formele bootstrapbanden zijn afwezig. De bestaande modelintervallen van
gewone TRIM-periodes en beschrijvende GAM-banden worden onder hun eigen
naam getoond. De lokale dashboardkopie en controlebestanden staan in de
geregistreerde T7-proef trim-dashboard-2026-20261120. VPS-publicatie is
een afzonderlijk besluit.


## TRIM voor dashboardgroepen

Het dashboard krijgt de afzonderlijke groeps-TRIM uit `trim_groepen` in
`bmp_meijendel_data.json`. De browsergenerator berekent de reeks uit
dezelfde gecontroleerde SQL-gebonden cache als de overige dashboarddata.
Gebruik voor `browser_root` de opnieuw gegenereerde JSON met haar manifest.
De grafiek steunt op twee aparte TRIM-modellen op BMP-territoriumtotalen
per kavel en jaar, met de bestaande oppervlaktecorrectie en Natura
2000-selectie. De bestaande beschrijvende TRIM-MSI-brug schaalt het tweede
model met de verhouding tussen de gemiddelde indices in 1981–1983 en
1984–1986. De doorlopende reeks is 100 in het eerste geschatte jaar en heeft geen intervalvrijgave.

De browserdataset bevat ook per groep een doorlopende GAM op de logaritme
van haar beschikbare jaarindices uit 1958–2026. Het dashboard toont de GAM op 1990 = 100
met haar eigen beschrijvende band. Voor de landelijke lijn vanaf 1990
is een TRIM-fit op landelijke BMP-A-territoriumtotalen per telgebied
en jaar nodig. De bestaande landelijke bestanden zijn MSI's op basis
van soortindices en voeden alleen de TRIM-MSI-weergave.


### Soorten en TRIM per groep

Dezelfde browserdataset bevat `soorten_groepen` met per groep en jaar het aantal
unieke BMP-soorten met een positief territorium. Dezelfde jaarregel bevat
de bijbehorende soorten-ID’s per kavelbereik voor de uitklapbare lijst.
De lijn gebruikt de
vaste historische kavelset vanaf 1958. Het totaal vanaf 1973 is de unie
van de soorten uit alle kavels binnen de analysescope, inclusief de
historische kavelset. Gebruik bij de release de browserdataset en het
manifest uit dezelfde gecontroleerde cache.
De groepscode verwijst naar de lijst, het habitattype, de ecologische of
functionele groep. Bij functionele groepen bepaalt binair lidmaatschap
welke soorten meetellen. De TRIM-fit gebruikt de geaccepteerde
BMP-territoriumtotalen van de groepsleden per kavel en jaar. Als de data
een periodefit of brug niet dragen, toont het dashboard de reden.

### Lokale actualisering van de Natura 2000-vogelgroepen op 9 december 2026

De export van de levende database `Meijendel` bevat 335 basistabellen en
28 views. De gecontroleerde export heeft SHA-256
`99886b6416a1a7d61f77a75655c69270cbf8df31b712becb58adc0bc16783df9`.
De 162.146 regels in `territoria` lopen van 1958 tot en met 2026.
`soorten_habitattypen` bevat 248 koppelingen van 119 soorten aan 23
habitattypen en subtypen. De twee tabellen met exacte Sovon-stippen en hun
bronversies blijven volgens het bestaande exportcontract in de lokale database.

De website gebruikt de herberekende bestanden in `groepen_grafieken`.
De dichtheden en soortenlijsten zijn opnieuw afgeleid uit de export.
Voor de groeps-MSI zijn de soortindices over 1958–2026 hergebruikt.
Hun invoer is vergeleken met de voorgaande gevalideerde cache en was gelijk.
Het dashboard gebruikt de nieuwe browserdataset met dezelfde SQL-hash.
Die bevat naast de actuele groepsindeling ook herberekende soortentellingen,
TRIM-indices en GAM-reeksen. Voor elk van de zeven zichtbare habitatgroepen
zijn de 69 jaarlijkse dichtheden vergeleken met de dashboardbron.

De export, cache, browserdataset met manifest en het controlebewijs staan
in de geregistreerde T7-werkmap `meijendel-habitat-export-2026-12-09`.
Gebruik deze gekoppelde bestanden bij de integrale releasevoorbereiding.
De bestaande voorwaarden voor officiële 2026-bronvalidatie en vrijgave
per schatter blijven van toepassing.
