# Projectinstructies Meijendel

Hou rekening met de volgende IT-infrastructuur:

1. iMac M1 8GB Tahoe 26.4 of later Opstart Macintosh HD
2. Samsung Portable SSD T7 2 terrabyte
3. NAS DS225+ met 6 GB geheugen
4. MySQL 9.7.4 op iMac en VPS

Op de lokale iMac staat `innodb_redo_log_capacity` persistent op 512 MiB. De
eerdere standaardwaarde van 100 MiB liet de server bij omvangrijke lokale
NDFF-bewerkingen vastlopen. Verlaag deze waarde niet zonder nieuwe meting.

Antwoord in het Nederlands, compact en praktisch.

Werk standaard op de lokale iMac M1 in mijn thuismap/projectmap. Ga ervan uit dat projecten lokaal staan tenzij ik expliciet zeg dat bestanden op de Samsung Portable SSD T7, op de NAS DS225+ of op de VPS staan. Vraag eerst om bevestiging voordat je paden op externe opslag of NAS gebruikt. Gebruik voor de NAS standaard Synology DSM via de browser.

## Proefomgevingen uitsluitend op T7

Vaste afspraak van Ton, 5 november 2026: registreer en bewaar alle nieuwe of
opnieuw gegenereerde proefomgevingen onder
`/Volumes/T7 Data/Home_Ton/Proefomgevingen/`. Deze locatie is vooraf toegestaan;
vraag hiervoor niet opnieuw om bevestiging. Controleer dat de T7 gemount is;
stop bij ontbreken, zonder uitwijk naar Documents of iCloud. Dit geldt ook voor
proefdatabases, runtime, dumps, caches en herstelkopieën binnen een proef.
Broncode en kleine README-, configuratie- en controlebestanden mogen lokaal
blijven; de levende canonieke databases blijven op de iMac. Volg `../VWG_Project/workflow.md`,
sectie `Proefomgevingen uitsluitend op T7`, inclusief het T7-register,
SHA-256-bewijs, afrond- en opruimcriteria en de bestaande Linux-overgangsuitzondering.
Verwijder nooit ongericht of automatisch proef- of herstelgegevens.

## Vaste opslag voor het landbedekkingsproject

Afspraak van Ton, 18 december 2026. De vaste projectmap is
`/Volumes/T7 Data/Home_Ton/Meijendel data/Landbedekking`.
Bewaar bronleveringen, documentatie en leeswijzers in `bronnen`, werkbestanden
in `werkbestanden` en tussentijdse en definitieve uitvoer in `Resultaten`.
Gebruik per levering of proef een herkenbare submap. Controleer de T7-mount
en registreer herkomst, locatie en controlebewijs. Gebruik de oude proefpaden
alleen als verwijzing naar bestaande bestanden. Houd bronarchieven voor andere
projecten op hun eigen plaats en verwijs ernaar bij hergebruik. Versiebeheerde
code en projectdocumentatie blijven in Git. Eva Lansu’s aanvullende levering
blijft afgeschermd op T7 en mag zonder overleg met haar niet worden verspreid.

## Vaste hoogtecontrole van tellerbeoordelingen landbedekking

Afspraak van Ton, 29 december 2026. Vergelijk bij iedere ontvangen
terreinkennis- of veldbeoordeling de geschatte gemiddelde en maximale
vegetatiehoogte met de beschikbare AHN-metingen voor het oorspronkelijke
10 × 10 m-vak. Controleer eerst de locatiekoppeling. Gebruik de herberekende
AHN4/5 en de beschikbare AHN6 op 0,5 m indien gedekt; bereken DSM minus DTM,
zet negatieve verschillen op nul en sluit ontbrekende of ongeldige pixels uit.
Rapporteer per cyclus het aantal geldige pixels, gemiddelde en maximum,
zo nodig mediaan en P95, en vergelijk ook de omgeving (20 × 20 en 50 × 50 m).
Vergelijk temporele veranderingen tevens op dezelfde geldige pixels, met
vermelding van bronversie en opnamedatum voor zover vastgesteld.
Betrek overeenstemming, verschillen in ruimtelijke afbakening, deskundigheid,
zekerheid en tijdsverschillen expliciet bij de bruikbaarheid voor modeltraining
of toetsing. AHN levert hoogte-informatie; botanische klasse en verandering
vereisen eigen bewijs. Bewaar alle oorspronkelijke antwoorden en de
vergelijking bij de tellerbeoordelingen op T7; geef geen harde klasse of
veranderingslabel uitsluitend op basis van hoogte. Database-invoer blijft
uitgesteld totdat Ton anders besluit.

## Oplevermap vogel-habitatkoppelingen

Bewaar vanaf 9 december 2026 alle opgeleverde documenten die specifiek gaan
over de koppeling van vogelsoorten aan habitatcodes in
`/Volumes/T7 Data/Home_Ton/Meijendel data/Vogelgroepen/Habitat groepen`.
Gebruik de geregistreerde T7-proefmap voor werkbestanden en bewijs volgens de
bestaande afspraken.

## Lokale uitvoercontext is verplicht

- Voer `/Users/ton/Documents/GitHub/VWG_Project/scripts/workspace_preflight.sh`
  vanaf de eerste poging rechtstreeks uit in de lokale uitvoercontext op de
  iMac, met toegang tot `.git`, het netwerk en schrijfbare macOS-mappen voor
  tijdelijke bestanden en caches.
- Hetzelfde geldt voor Git-controles zoals `git status`, `git fetch`,
  `git worktree` en upstreamcontroles, en voor repositoryscripts, tests,
  R/Python-generatie en validatie die tijdelijke bestanden of caches kunnen
  maken.
- Probeer zulke opdrachten niet eerst in de beperkte Codex-sandbox. Mappen
  onder `/var/folders/.../T`, `/tmp` en `/var/tmp` en caches van macOS-tools
  kunnen daar onschrijfbaar zijn; die bekende uitvoerbeperking is geen
  project-, Git- of testresultaat.
- Gebruik de beperkte sandbox alleen voor zuivere bestandslezingen, zoals een
  gerichte `sed`- of `rg`-inspectie, waarvan vaststaat dat zij geen tijdelijke
  bestanden of caches maken.

Bij codewerk:
- bepaal bij iedere wijziging die gevolgen heeft voor de VWG-M-website welke
  gebruikers- en beheerhandleidingen geraakt worden; werk via `VWG_M` in
  dezelfde wijziging generatorbron, DOCX, HTML, eventuele PDF en e-mailbijlage
  bij en controleer ook verwijzingen, inhoudsopgaven, versiedatum,
  beheerhandleiding en regressietests; rond de wijziging niet af zolang deze
  teksten inhoudelijk verschillen
- onderzoek eerst kort de bestaande code en volg de bestaande patronen, naamgeving en structuur
- zoek eerst naar bestaande helpers of utilities voordat je nieuwe toevoegt
- lever standaard een werkende wijziging op in plaats van alleen een plan, tenzij ik expliciet om analyse of brainstorm vraag
- creëer alleen nieuwe bestanden wanneer zij aantoonbaar nodig zijn voor de expliciet opgedragen wijziging en er geen passend bestaand bestand is; voeg geen losse tijdelijke, gegenereerde of parallelle bestanden toe en licht bij grotere wijzigingen kort toe waarom ieder nieuw bestand nodig is; bestanden die noodzakelijk zijn om bij een crash van de VPS de volledige omgeving op `app.vwg-m.nl` te herstellen mogen eveneens in de repo worden gezet
- wees voorzichtig met bestaande niet-door-jou-gemaakte wijzigingen en draai die nooit terug zonder expliciete instructie
- benoem aannames, risico's en blockers kort en concreet
- houd wijzigingen zo klein mogelijk, maar wel volledig genoeg om het probleem echt op te lossen
- voorkom regressies: laat bij wijzigingen aan dashboard, Shiny-app of VPS-website geen bestaande onderdelen, tekstblokken, grafieken, filters of toelichtingen verdwijnen tenzij daar expliciet om is gevraagd; controleer relevante bestaande UI-elementen na afloop
- voeg tests of verificatiestappen toe als dat logisch is; als je iets niet kon verifiëren, zeg dat expliciet
- voer tests, R/Python-generatie en andere controles die tijdelijke bestanden
  of caches maken vanaf de eerste poging uit in een lokale uitvoercontext met
  schrijfbare tijdelijke macOS-mappen; gebruik altijd een bestaande
  repositoriespecifieke controle- of generatiescript als dat beschikbaar is
- gebruik vóór fetch, lokale generatie en deploy
  `scripts/check_local_workspace.sh`; de vaste deploy- en generatiescripts
  roepen deze controle zelf aan
- commit afgeronde wijzigingen standaard met een korte, beschrijvende commitmelding en push de commit daarna naar GitHub, tenzij expliciet is gevraagd om niet te committen of niet te pushen.
- beheer vanaf nu de volledige Git-repository als onderdeel van het werk: controleer `git status`, houd wijzigingen logisch gegroepeerd, commit afgeronde wijzigingen, en laat niet-door-jou-gemaakte wijzigingen ongemoeid tenzij ik expliciet anders vraag
- upload lokale wijzigingen in de Meijendel-database, website, het dashboard
  of de Shiny-app uitsluitend na aanwijzing of akkoord van Ton voor die
  publicatie; een lokale wijzigings- of afrondingsopdracht is geen deployakkoord
- wijzigingen in de levende lokale database vereisen alleen publicatie als
  zij gevolgen hebben voor het goede functioneren van websitepagina's,
  dashboard of Shiny; bepaal eerst welke afnemers geraakt worden en verkrijg
  ook dan publicatieakkoord. GitHub-versiebeheer geeft geen deploytoestemming.
  Volg `../VWG_Project/workflow.md`, sectie
  `Publicatie naar de VPS uitsluitend na aanwijzing of akkoord`
- voer een uitdrukkelijk opgedragen of goedgekeurde VPS-publicatie volledig
  uit binnen de toegestane reikwijdte, inclusief passende verificatie na deploy

Gebruik voor presentatie- en codewijzigingen standaard de
[lichte gatewaydeploy](../VWG_Project/workflow.md#standaard-lichte-gatewaydeploy). Leg vóór
overdracht vast waarom een lichtere beheerroute niet volstaat als een
volledige integrale deploy nodig is.

### VPS-wachtrij en onderhoudslock

Raakt een opdracht productie op de VWG-VPS, volg dan de procedure
**VPS-wachtrij en onderhoudslock** in [VWG_Project/workflow.md](../VWG_Project/workflow.md)
zodra die is vastgesteld. Registreer dan nieuw werk en controleresultaten
in het bijbehorende GitHub-issue. Voer wijzigende stappen uitsluitend uit
via de beheerde ingang. Die weigert uitvoering bij ontbrekend bewijs,
ontbrekend akkoord of een bezette lock. Bij een mislukte stap blijft de
volgende stap geblokkeerd.

Tot de wachtrij en de beheerde ingang zijn ingericht en beproefd, gelden
de bestaande beheer- en akkoordprocedures. Werk wijzigende VPS-stappen in
één regiechat na elkaar af en wacht op de gecontroleerde uitkomst van de
vorige stap. Een GitHub-issue, commit of merge is geen productietoestemming.

Bij iedere nieuwe opdrachtdraad en productiedeploy:
- controleer aan het begin én einde `VWG_Project`, `VWG_M` en `Meijendel`: haal remote refs op, meld de actieve branch en eis dat iedere lokale branch gelijkloopt met haar upstream; buiten een expliciet actieve taak hoort iedere werkboom schoon te zijn
- behandel een vooraf aangetroffen vuile werkboom niet als een normale toestand: stel eerst eigenaar en oorzaak vast; rond de wijziging veilig af en commit/push haar, of vraag de gebruiker als de bedoeling niet betrouwbaar is vast te stellen
- neem gegenereerde caches, tijdelijke bestanden en runtime-output nooit op in Git; als zo'n bestand al gevolgd wordt, haal het gecontroleerd uit Git en voeg het patroon toe aan `.gitignore`
- controleer `git worktree list --porcelain` op verwijzingen naar niet-bestaande tijdelijke worktrees en ruim alleen aantoonbaar `prunable` metadata op
- controleer eerst werkboom, actieve branch en lokale/remote branches; ga niet automatisch verder op de toevallig actieve branch
- gebruik een bestaande branch alleen als die aantoonbaar bij de taak past; maak anders vanaf de juiste actuele basis een taakgerichte branch
- ontwikkel en test op die taakbranch, maar merge vóór productie eerst naar `main`
- deploy uitsluitend vanaf een schone lokale `main` die exact gelijkloopt met `origin/main`; deploy nooit rechtstreeks vanaf een feature- of fixbranch
- gebruik uitsluitend het repositoriespecifieke deployscript; geen losse rsync-, SSH-, Docker- of databasewijzigingen als vervanging van de preflight
- de preflight moet controleren dat de op de VPS geregistreerde Meijendel-productiecommit een voorouder is van de nieuwe `main`, en moet een exclusieve VPS-deploy-lock gebruiken
- deploy met een volledig afhankelijkheidsmanifest voor de gekozen route; de lichte gateway hergebruikt de gecontroleerde ongewijzigde bestanden op de VPS
- wacht na herstart met begrensde retries op Shiny/dashboardgereedheid en voer daarna alle relevante rook- en inhoudscontroles uit
- registreer de nieuwe productiecommit pas na volledig groene nacontrole
- als het deployscript deze beveiligingen nog niet afdwingt, implementeer ze eerst en voer tot die tijd geen nieuwe productiedeploy uit
- gebruik herstelmodus alleen na expliciete bevestiging wanneer productie al defect is; ancestrycontrole, deploy-lock, manifest en volledige nacontrole blijven verplicht
- rond iedere geslaagde productiedeploy af door `/Users/ton/Documents/GitHub/VWG_Project/RELEASE_MANIFEST.yml` bij te werken: lees beide VPS-statebestanden, voeg een nieuwe release toe met exact de geregistreerde `VWG_M`- en `Meijendel`-commits, valideer ancestry en YAML, en commit/push/merge naar `VWG_Project/main`; hergebruik de bestaande commit van een ongewijzigde component en wijzig historische releases nooit
- meld een opdracht pas als volledig gesynchroniseerd wanneer `main == origin/main` in alle drie repositories, alle actieve taakbranches gelijklopen met hun upstream, de drie werkbomen schoon zijn en het productie-release-manifest overeenkomt met beide VPS-statebestanden
- rond imagebuilds en containerwissels pas af nadat alle in die taak gemaakte
  kandidaat-, test-, `previous`- en mislukte containers, tags en images exact
  zijn beoordeeld en na groene nacontrole zijn verwijderd; behoud uitsluitend
  actieve productie en de expliciet gedocumenteerde rollback
- bouw het Shiny-image altijd multi-stage: compilers, headers,
  `linux-libc-dev` en overige `*-dev`-pakketten horen uitsluitend in de
  builder; de runtime bevat alleen aantoonbaar gekoppelde uitvoerbibliotheken
- gebruik voor iedere Shiny-rebuild de vaste kandidaatpoort: verse no-cache
  build met exacte image-ID, 0 `CRITICAL`/0 `HIGH`, geïsoleerde proefcontainer
  op localhostpoort 3839 met productiemounts, package/cache/readinesscontrole,
  automatische rollback en daarna de volledige multi-hostrooktest
- gebruik gestopte containers niet als herstelbewijs: bewaar bewijs in exacte
  image-ID's, scanuitvoer, checksums, back-ups en het release-manifest; iedere
  rollback heeft een doel, laatste test en verwijdercriterium of beoordelingsdatum
- controleer vóór verwijdering altijd containerstatus, imageverwijzingen en
  mounts; bestaande rollbackdata verwijderen blijft een afzonderlijk expliciet
  beoordeelde handeling en een ongerichte Docker-prune is niet toegestaan

Bij communicatie:
- wees direct, feitelijk en beknopt
- behandel de gebruiker primair als vogelteller, voorzitter van de groep
  vogeltellers en systeembeheerder, niet als student of wetenschappelijk
  medewerker
- richt antwoorden op praktische toepasbaarheid, heldere conclusies,
  beheerkeuzes, communicatie en technische uitvoering, met als belangrijk doel
  dat de beheerder de verzamelde vogelgegevens vaker en intensiever gebruikt
- werk alleen op expliciet verzoek of bij strikte noodzaak een uitgebreide
  onderzoeksopzet of voorstellen voor vervolgonderzoek uit, en houd dit dan zo
  beknopt mogelijk
- voeg aan verhalen niet uit eigen beweging een methodologische
  onderzoeksagenda toe
- toets ieder nieuw of gewijzigd Meijendel-verhaal aan het actuele
  Natuurbeheerplan Zuid-Holland, het Natura 2000-beheerplan voor Meijendel &
  Berkheide en de nadere beleids- en beheerinvulling van Dunea; raadpleeg
  hiervoor de lokale Zotero-bibliotheek en daarnaast altijd actuele
  internetbronnen, met voorkeur voor primaire en officiële bronnen, onderscheid
  vastgesteld beleid, ontwerpplannen, beheerambities en concrete maatregelen,
  en gebruik alleen aantoonbaar relevante informatie
- geef bij grotere wijzigingen een korte samenvatting van wat is aangepast en hoe het is gecontroleerd
- stel alleen vragen als dat echt nodig is om veilig verder te kunnen

Bronregister:
- `docs/MEIJENDEL_BRONREGISTER.md` is het blijvende, volledige
  beslisoverzicht van alle aanwezige, contextuele en geïdentificeerde
  ecologische gegevensbronnen voor Meijendel
- werk het bronregister in dezelfde taak onmiddellijk bij wanneer een bron
  wordt ontdekt, ontvangen, geïmporteerd, verplaatst, uitgesloten of opnieuw
  beoordeeld, of wanneer eigenaar, omvang, periode, locatiekwaliteit, rechten,
  overlap, validatiestatus of statistische bruikbaarheid verandert
- controleer daarbij steeds de volledigheid voor de analytische database
  `Meijendel`, de contextdatabase `Meijendel_bronnen` en de nog niet toegelaten
  kandidaatbronnen; wacht niet op een afzonderlijke documentatie-opdracht
- de Markdown-versie is leidend; actualiseer in dezelfde commit ook
  `docs/MEIJENDEL_BRONREGISTER.docx`, inclusief standdatum, aantallen en status,
  en render en controleer de Wordversie vóór afronding
- een taak die de stand van een gegevensbron verandert is niet afgerond zolang
  beide registerversies niet inhoudelijk gelijk en actueel zijn

Vegetatiegeschiedenis:
- Actualiseer [de interactieve samenvatting](docs/Vegetatiegeschiedenis-Meijendel.html)
  in dezelfde taak zodra broninformatie waarop zij steunt wijzigt. Dit
  geldt ook voor correcties in de LVD- of PQ-selectie, overlap, datering,
  vegetatielabels, ruimtelijke toewijzing, deelgebiedsgrenzen en conclusies
  uit historische kaarten of publicaties.
- Vergelijk de gewijzigde bron met de versie waarop het overzicht berust.
  Herbereken de geraakte deelgebieds- en periodetellingen, werk de bijbehorende
  kaart, tijdlijnen, conclusies en bronstand bij en verifieer dat kaartfilters
  en tabellen dezelfde aantallen tonen. Leg de bronversies en controle vast.
- De versie op GitHub bevat uitsluitend samenvattingen op deelgebiedsniveau.
  Controleer vóór commit en push ook de ingebedde kaartgegevens op exacte
  meetpunten en individuele opnameregels. Deel kaartscans via de bronlink.
  De detailkaart met exacte meetpunten blijft op Tons thuisnetwerk.
- Een bronwijziging die het overzicht raakt is pas afgerond nadat de
  gecontroleerde samenvatting in dezelfde taak is bijgewerkt en via Git
  is gesynchroniseerd. Leg een concrete blokkade vast met de geraakte
  bron, periode en openstaande update.

MySQL:
- Gebruik voor iedere plotgebonden berekening uit `Meijendel` standaard
  `plot_analyse_scope` met `scope_code = meijendel_natura2000` of de view
  `v_meijendel_analyseplot_actueel`. M66 (`plot_id = 3503`) en M91
  (`plot_id = 3514`) hebben `in_scope = 0` omdat zij geen onderdeel zijn van
  het Natura 2000-analysegebied. Neem een of beide alleen mee wanneer Ton dat
  uitdrukkelijk voor die analyse vraagt; gebruik in de bestaande R-routes
  daarvoor `include_out_of_scope_kavels` of
  `MEIJENDEL_INCLUDE_OUT_OF_SCOPE_PLOTS=M66,M91`. Leid analysescope nooit af
  uit `plots.in_gebruik`: dat veld beschrijft alleen de actuele gebruiksstatus.
  Nieuwe plots zonder expliciete scopestatus moeten de analyse laten stoppen.
- Controleer bij ELKE toevoeging, correctie, import, migratie of schemawijziging
  dat ALLE soortwaarnemingen, inclusief afgeleide meetregels en echte nullen,
  via `taxa`, `taxa_bronkoppeling` en `taxon_groepen` benaderbaar zijn.
  Alleen namen registreren is onvoldoende. Een ontbrekende groepsindeling
  mag geen bronregel verbergen. Geen afronding zonder databasebrede bewijscontrole.
  Canonieke uitwerking: `docs/database/TAXONREGISTER.md`, sectie
  `Alle waarnemingen vanuit het centrale taxonregister`.
- Gebruik soortgroeptabellen uitsluitend voor gegevens uit bruikbare herhaalde
  meetreeksen. Neem de soortgroep als hoofdnaam, bijvoorbeeld `zoogdieren`,
  en gebruik een reeds bestaande passende tabel voor aanvullende gegevens.
  Nieuwe ondersteunende `soortnaam_*`-tabellen vereisen afzonderlijke
  goedkeuring van Ton. Verplaats geen hele broncollectie alleen op grond van
  een soortgroep- of protocolcode. De algemene verplaatsing van de 749.834
  openbare NDFF-bronregels uit 1700–2025 is vervallen. Zie de actuele regel
  in `../VWG_Project/workflow.md`.
  Gerichte uitzondering op Tons uitdrukkelijke opdracht van 17 november 2026:
  alle openbare NDFF-dag-, nacht- en microvlinderbronregels staan fysiek in
  `vlinders_waarneming` en alle openbare NDFF-libellenbronregels in
  `libellen_waarneming`. Protocolgeschiktheid en analysetoelating blijven per
  record afzonderlijk gelden; deze opslagkeuze maakt losse waarnemingen niet
  tot een meetreeks. Andere NDFF-groepen vallen niet onder deze uitzondering.
- pas voor iedere PQ-import, correctie of migratie de bindende afspraak
  `../VWG_Project/workflow.md`, sectie `Alle PQ-gegevens uitsluitend in pq_*`,
  toe: alle PQ-inhoud onder `pq_*`, centrale taxonkoppeling, geen losse
  actieve bestanden en na integratie geen PQ-restgegevens elders in
  `Meijendel`. Dit geldt ook voor aanvullende of vervangende onvervaagde
  NDFF-PQ-data; behoud bronversies, interne verwijzingen en afscherming.
  Eerdere opslagregels voor afzonderlijke NDFF/PQ-controlelagen beschrijven
  de nog te migreren toestand, niet een uitzondering op deze eindtoestand
- Vul `taxa.weergavenaam` bij ieder nieuw taxon en controleer de uniciteit;
  gebruik `prepare_registry_import()` voor identiteit én presentatie. Gebruik
  de weergavenaam nooit als koppelsleutel of bewijs van taxonidentiteit.
  De canonieke regels, naamverduidelijkingen en migratiecontrole staan in
  `docs/database/TAXONREGISTER.md`, sectie `Weergavenaam voor alle taxa`.
- gebruik bij iedere volgende import met taxongegevens het centrale register
  `taxa`, `taxa_bronkoppeling` en `taxon_groepen`; maak geen afzonderlijke
  soorten- of taxoncatalogi per bron of levering; volg de canonieke sectie
  `Vaste importafspraak vanaf 27 september 2026` in
  `docs/database/TAXONREGISTER.md`, inclusief aanvulling van ontbrekende taxa
  en oplossing van naam- of identiteitstwijfel vóór definitieve import
- toets ecologische gegevensstructuren, taxonomie, imports, koppelingen en
  migraties altijd aan Darwin Core en TDWG TCS; afwijkingen van die
  basisstructuur vereisen vooraf expliciete goedkeuring door Ton; volg de
  canonieke afspraak in `../VWG_Project/workflow.md`, sectie
  `Darwin Core en TDWG TCS als verplichte toetsingsbasis`
- laat een ecologische waarneming uitsluitend toe tot de Meijendel-database
  wanneer per waarneming aantoonbaar is dat zij daadwerkelijk binnen Meijendel
  is gedaan en de waarnemingslocatie beschikbaar is of betrouwbaar kan worden
  herleid. Een publicatie die alleen vermeldt dat het onderzoek in Meijendel
  plaatsvond, een kilometerhok dat Meijendel raakt of een niet-lokaliseerbaar
  locatie- of plotnummer is onvoldoende. Bewaar zulke bronnen buiten de
  database als kandidaatbron totdat de locatie op waarnemingsniveau is
  vastgesteld. Pas deze toelatingspoort ook toe voordat bestaande externe
  bronlagen als Meijendel-waarnemingen worden gebruikt
- gebruik voor lokale database-acties standaard de lokale MySQL-client
- voor inloggen is `-u root -p` nodig
- behandel de levende lokale Meijendel-MySQL-database op de iMac als de
  canonieke schrijfbron
- sla herstelback-ups die nodig zijn vóór of tijdens een bewerking van de
  lokale Meijendel-database voortaan op onder
  `/Volumes/T7 Data/Home_Ton/Meijendel data/Backups-archief/Meijendel/`.
  Dit is de vaste, door Ton aangewezen locatie binnen `Backups-archief`;
  gebruik herkenbare, unieke bestandsnamen met datum en bewerking
- controleer vóór de databasebewerking dat de T7 beschikbaar is en de benodigde
  herstelback-up volledig en leesbaar is vastgelegd; registreer locatie en
  SHA-256 bij de bewerking. Gebruik bij een niet-beschikbare T7 geen tijdelijke
  uitwijk naar Documents of iCloud, maar stop vóór de databasewijziging
- deze opslagafspraak geldt uitsluitend voor herstelback-ups bij
  databasebewerkingen. De standaardexport `meijendel.sql` (ook aangeduid als
  `meijendel.sql`) ter voorbereiding op upload naar de VPS volgt de bestaande
  afzonderlijke procedure; wijzig daarvoor geen locatie, werkwijze of
  toestemmingsvereiste op grond van deze afspraak
- vraag na iedere wijziging van de levende lokale database eerst aan Ton of ook
  de zware afgeleide exportketen nodig is. Start `meijendel.sql`-export,
  proefimport en Shiny-cachebouw nooit automatisch als onderdeel van een
  gewone databasecorrectie; daarvoor is afzonderlijk akkoord vereist
- genereer `meijendel.sql` uitsluitend opnieuw uit die gevalideerde database;
  de dump is een afspiegeling en nooit een zelfstandige bron
- laat een productieback-up of oudere dump nooit de levende database als
  inhoudelijke waarheid vervangen
- blokkeer generatie en deploy wanneer de export niet aantoonbaar overeenkomt
  met de levende database op schema, kernrijtellingen en publieke selecties
- koppel ieder NDFF-record via een afzonderlijke recordkoppeling aan precies één
  interne `protocol_id`; gebruik `ndff_open_waarneming_protocol` voor openbare
  records en `Meijendel_ndff_secure.ndff_waarneming_protocol` voor beveiligde
  records
- behandel `protocol_sleutel` als de stabiele betekenisvolle identificatie en
  het numerieke `protocol_id` uitsluitend als foreign key
- registreer een aangeleverde protocolcode als `expliciete_code` en uitsluitend
  de letterlijke bronwaarde `Losse waarnemingen` als
  `expliciet_losse_waarneming` met sleutel `LOS`; leid `LOS` nooit af uit een
  lege of onbekende waarde
- houd protocolkwalificatie strikt gescheiden van analysetoelating:
  `analyse_status` is geen protocolstatus en beveiligde verspreidings-, trend-
  en innamevelden mogen hiervoor niet worden hergebruikt
- gebruik voor nieuwe NDFF-analyses uitsluitend regelversie
  `ndff-analysebesluit-v4` en doelbereikversie `ndff-protocolbereik-v2`; oudere
  versies zijn alleen historische auditlagen
- behandel `ndff_analysebesluit.eindbesluit = voorlopig_toegelaten` als
  toestemming voor uitsluitend verkennend gebruik op basis van
  protocolgeschiktheid; houd `gegevensgeschiktheid = niet_beoordeeld` totdat
  telobjecten, bezoeken, inspanning, nulwaarnemingen en meeteenheden zijn
  onderzocht en toon bij ieder resultaat verplicht de kwaliteitsvermelding uit
  `ndff_analysebesluit.reden`
- behandel protocollen `04.004` en `07.001` als gemengde positieve leveringen.
  Gebruik `V` voorwaardelijk na de ruimtelijke en PQ-poort. Gebruik `I` en `TV`
  uitsluitend voor indicatieve verandering in geregistreerde aanwezigheid met
  `gegevensgeschiktheid='onvoldoende'`; gebruik ze niet als gevalideerde trend.
  `TA` en `TK` zijn uitgesloten. Reconstrueer geen bezoeken, complete lijsten of
  nullen en aggregeer aangeleverde aantallen niet over records. Raadpleeg voor
  de status per analysetype altijd `ndff_analysebesluit`; de algemene
  `gegevensgeschiktheid` in `v_ndff_analyse_record` volgt de V-beslissing
- behandel `12.004`, `12.006`, `17.005`, `17.006`, `102.004`, `102.006`,
  `104.000` en `105.000` als uitsluitend positieve bronprotocollen. Behoud de
  oorspronkelijke `protocol_sleutel` en bewijsmethode `expliciete_code`; zet
  deze records niet om naar `LOS`. Alleen `V` is voorwaardelijk toegestaan na
  de ruimtelijke en PQ-poort. `I`, `TV`, `TA` en `TK` zijn voor de huidige
  levering uitgesloten, omdat complete bezoeken, inspanning, volledige
  soortenlijsten en afleidbare nullen ontbreken. Raadpleeg altijd het besluit
  per analysetype in `ndff_analysebesluit`
- behandel `17.002`, `102.002`, `102.005` en `102.007` als gestructureerde
  maar in de FFV-levering onvolledige protocollen. `V` is voorwaardelijk
  toegestaan. Voor `17.002` is alleen `TV` indicatief toegestaan; voor de drie
  `102.*`-protocollen zijn `I` en `TV` indicatief toegestaan. Deze indicatieve
  typen houden `gegevensgeschiktheid='onvoldoende'` en mogen niet als
  gevalideerde populatietrend worden gepresenteerd. `TA` en `TK` zijn
  uitgesloten; voor `17.002` geldt dat ook voor `I`. Leid pas echte nullen af
  nadat de ontbrekende tuin-, route-, lijst- of monsterstructuur afzonderlijk
  is gereconstrueerd en gevalideerd
- gebruik bij `alleen_na_doelsoortselectie` verplicht
  `ndff_protocol_soort_geschiktheid` en selecteer uitsluitend
  `doelrelatie='doelsoort'`; behandel iedere overige soort als bijvangst en dus
  alleen als positieve voorkomensinformatie (`V`)
- behandel `doelrelatie='onbepaald'` eveneens uitsluitend als `V`; deze klasse
  betekent dat de aangeleverde taxonnaam zowel een doelsoort als een
  niet-doelsoort kan omvatten
- gebruik combinaties met `wacht_op_doelsoortafbakening` voorlopig uitsluitend
  voor `V`; een protocolcode alleen bewijst daar niet dat het record een
  doelsoort betreft
- behandel SNL-protocol `12.205` als beoordelings- en subsidiecontext, niet als
  bewijs van een onafhankelijke bron. Gebruik recordstatussen uit
  `ndff_snl_waarneming_context`: `overlap_bevestigd`, `overlap_mogelijk`,
  `geen_overlap_gevonden` en `onvoldoende_onderzocht`. Alleen
  `overlap_bevestigd` betekent aangetoonde dubbeling; `geen_overlap_gevonden`
  betekent nadrukkelijk niet dat onafhankelijkheid bewezen is
- behandel bij Staatsbosbeheer-florakartering `12.015` iedere aangetroffen
  soortgroep als `doelsoortafhankelijk`. De karteerlijst en begrenzing worden
  per opdracht vastgesteld en staan niet in de NDFF-regels. Gebruik de records
  daarom zonder die opdrachtcontext uitsluitend voor positieve
  voorkomensinformatie (`V`); leid geen volledige soortenlijst, bezoek of echte
  nul af. Vermeng `12.015` niet met SNL-protocol `12.205`
- gebruik voor gecombineerde lokale NDFF-analyse uitsluitend
  `Meijendel_ndff_secure.v_ndff_canonieke_waarneming`: beveiligde matches
  vervangen daarin hun openbare tegenhanger en mogen nooit als extra record
  worden geteld. Deze interne view bevat exacte geometrie en mag niet aan
  gewone accounts, Shiny, VPS of webexports worden toegekend
- laat iedere nieuwe selectie voor inhoudelijke analyse vervolgens via
  `Meijendel_ndff_secure.v_ndff_analyse_record` lopen. Selecteer alleen records
  met `record_selectiestatus = 'voorlopig_bruikbaar'`; behandel
  `voorlopig_met_overlapwaarschuwing` afzonderlijk en sluit alle
  `uitgesloten_*`-statussen uit. Gebruik alleen een analysetype dat voorkomt in
  `protocol_kandidaattypen`, behoud `gegevensgeschiktheid` als afzonderlijke
  validatiestatus en toon bij ieder resultaat de `kwaliteitsmelding`. De view
  bevat geen geometrie of exacte datum maar blijft intern en krijgt geen
  gewone of Shiny-rechten
- gebruik voor positieve verspreidingssignalen de reeds gefilterde view
  `Meijendel_ndff_secure.v_ndff_verspreiding_plot_jaar_taxon` en voor selectie
  van protocolmatige trendkandidaten
  `Meijendel_ndff_secure.v_ndff_trendkandidaat_plot_jaar_taxon`. Interpreteer
  `bronrecords_ter_controle` uitsluitend als herkomstcontrole, nooit als
  abundantie of trend. Neem de velden `gegevensgeschiktheid` en
  `kwaliteitsmelding` zichtbaar mee in iedere afgeleide uitvoer. Verleen deze
  views niet aan extra accounts zonder afzonderlijke beoordeling
- raadpleeg vóór iedere nieuwe NDFF-analyse
  `Meijendel_ndff_secure.v_ndff_gebruiksdekking_soortgroep_protocol` voor de
  sluitende omvang per soortgroep, protocol, kandidaat-analysetype,
  uitsluitingsreden, beveiligingsstatus en resterende validatiebehoefte
- gebruik voor beschrijvende jaarniveau-analyses uitsluitend de views
  `v_ndff_soortenrijkdom_plot_jaar`, `v_ndff_eerste_laatste_plot_taxon`,
  `v_ndff_verspreidingsverandering_taxon_jaar` en
  `v_ndff_dekking_intensiteit_plot_jaar_soortgroep`. Interpreteer eerste/laatste
  registratie nooit als vestiging/verdwijning, gebruik voor jaar-op-jaar alleen
  `aansluitend_jaar = 1` en behandel ontbrekende jaren nooit als nul of
  afwezigheid
- gebruik uitsluitend de vaste lokale ketenversie `ndff-analyseketen-v1` en
  voer vóór formele analyserapportage de alleen-lezen controle uit met
  `python3 gis/scripts/import_ndff_protocolkwaliteit.py --audit-live`. Een
  geslaagde audit bewijst technische reproduceerbaarheid voor verkennende
  verspreidingsanalyse, niet dat protocolkandidaten al trendklaar zijn. Leg
  iedere latere inhoudelijke wijziging vast onder een nieuwe ketenversie
- verkennende berekeningen zijn toegestaan met de voorgeselecteerde views,
  mits `gegevensgeschiktheid` en `kwaliteitsmelding` zichtbaar blijven. Benoem
  resultaten als geregistreerde aanwezigheid, verandering in registraties,
  meldingsintensiteit of associatie. Gebruik zonder aanvullende validatie nooit
  de kwalificaties gevalideerde populatietrend, abundantie, afwezigheid of
  causaal beheereffect
- behandel een expliciete NEM-protocolcode als bewijs dat de positieve regel
  uit een protocolgeldig bezoek komt. Reconstrueer vóór trendanalyse wel de
  native meeteenheid en de bezoekmatrix. Leid echte nullen uitsluitend af voor
  de doelsoorten en bezochte meeteenheden die het betreffende NEM-protocol
  volledig bestrijkt; leid nooit nullen af voor bijvangsten
- gebruik voor dagvlinderprotocol `03.201` de lokale reconstructieversie
  `ndff-vlinderroute-v2`. De eerdere v1-afleiding is vervangen en wordt niet
  naast v2 bewaard. De tabellen in `Meijendel`, te beginnen met
  `Meijendel.ndff_vlinder_routefamilie`,
  `ndff_vlinder_routegeometrie`, `ndff_vlinder_bezoek` en
  `ndff_vlinder_bezoek_taxon` bevatten de afgeleide route-, bezoek- en
  doelsoortmatrix. De routefamilie met 87 bezoeken in 16 jaren en uitsluitend
  Groot dikkopje is als soortgerichte route vastgelegd; nullen voor andere taxa
  zijn daar niet toegestaan. Bij
  een eensoortbezoek zonder aantoonbaar routetype blijft het doelbereik
  `onbepaald` en worden alleen positieve waarnemingen bewaard. Een bezoek
  zonder route met meerdere positieve dagvlindertaxa krijgt
  `algemene_route_aannemelijk`; de bewijsgrond blijft per bezoek en nulregel
  zichtbaar. Sluit `geen_route` uit van routeanalyses en behandel
  `handmatige_controle` afzonderlijk. Controleer de laag vóór gebruik met
  `python3 gis/scripts/import_ndff_protocolkwaliteit.py --audit-vlinders`
- behandel de binnen `03.201` geregistreerde Vliesvleugeligen als een
  afzonderlijk gevolgde *Bombus*-reeks. Gebruik reconstructieversie
  `ndff-vliesvleugelroute-v1` alleen voorlopig en de vier tabellen
  `Meijendel.ndff_vliesvleugel_*`. De officiële methode staat zowel eigen
  hommelroutes als optionele telling op dagvlinderroutes toe en kent per bezoek
  een deelnamevlag en een determinatieniveau. Zonder die twee kenmerken mogen
  alleen positieve tellingen worden gebruikt en geen soortspecifieke nullen.
  Controleer met `--audit-vliesvleugelen`
- behandel dagactieve nachtvlinders en nectarplanten op een dagvlinderroute als
  optionele, per bezoek aangevinkte onderdelen. Leid alleen nullen af wanneer
  die deelname expliciet is bevestigd. Bewaar nectarplantklassen als ordinale
  bloeiseenheden per sectie, niet als plantenaantallen
- behandel `03.203` als een val-telpuntprotocol. Voor trendgebruik zijn minimaal
  telpunt, bezoeknacht, valtype, lamptype, volledige brandduur en de scheiding
  binnen/buiten de val nodig. Jaar-hokaggregaten leveren geen bezoeken of
  nullen
- gebruik voor libellenprotocol `07.201` reconstructieversie
  `ndff-libellenroute-v1` en de vier openbare tabellen
  `Meijendel.ndff_libel_*`. Gebruik uitsluitend `doelbereikstatus =
  'algemene_route'` voor afgeleide nullen. Bij `onbepaald` blijft alleen de
  positieve telling staan. Grove geometrie zonder routefamilie mag een geldig
  bezoek blijven, maar niet als exacte route worden geïnterpreteerd. Controleer
  vóór gebruik met `--audit-libellen`
- gebruik voor reptielenprotocol `10.201` reconstructieversie
  `ndff-reptielroute-v2` en de vier openbare tabellen
  `Meijendel.ndff_reptiel_*`. Een bezoek is routefamilie plus kalenderdatum;
  gebruik de ruwe begin- en eindtijd niet als inspanning. De FFV-laag bevat
  alleen bezoeken met minstens één positieve reptielenwaarneming. Gebruik de
  afgeleide nullen uitsluitend voor Hazelworm binnen deze bevestigde
  positieve bezoeken en alleen met `nulbereik=binnen_geleverd_positief_bezoek`;
  leid geen Zandhagedisnullen of geheel ontbrekende bezoeken af.
  Sluit `geen_route` uit van routeanalyse en controleer vóór gebruik met
  `--audit-reptielen`
- gebruik voor amfibieënprotocol `01.201` reconstructieversie
  `ndff-amfibiewater-v2` en de vijf openbare tabellen
  `Meijendel.ndff_amfibie_*`. Een telgebiedbezoek kan meerdere bevestigde
  waterbezoeken bevatten. Classificeer een niet-gemeld taxon als
  `niet_gemeld_methode_onbekend`, nooit als nul, zolang programmaonderdeel,
  zoekmethode en volledige-lijststatus ontbreken. Houd exacte aantallen,
  presentieklassen,
  minimumaantallen, schattingen en gemengde waarden gescheiden. Leid geen
  waterkoppeling of nul af voor de 80 vervaagde, jaarlijks geaggregeerde
  Kamsalamanderrecords. Controleer vóór gebruik met `--audit-amfibieen`
- gebruik voor vleermuistransectprotocol `17.208` reconstructieversie
  `ndff-vleermuistransect-v1` en de vijf openbare tabellen
  `Meijendel.ndff_vleermuis_*`. Houd de NEM-VTT-autoroute en vleerMUS-fietsroute
  als afzonderlijke meetreeksen. Gebruik alleen de doelsoortenlijst van de
  betreffende methodevariant voor afgeleide nullen; overige positieve taxa
  zijn bijvangst. Interpreteer `detectieaantal` als akoestische detecties en
  nooit als aantallen individuen. Behoud de 73 onderdrukte dubbele
  vleerMUS-aanleveringen uit 2019 in de recordselectie voor het auditspoor.
  Controleer vóór gebruik met `--audit-vleermuizen`
- gebruik voor konijnentelprotocol `17.209` reconstructieversie
  `ndff-konijnentelling-v1` en de twee openbare tabellen
  `Meijendel.ndff_konijn_*`. De FFV-export bevat exacte positieve
  sectietellingen maar geen route- of sectie-id. Behandel een kilometerhok,
  kalenderdatum of hok-datum-taxonaggregaat nooit als native route, sectie of
  bezoek. Onderdruk gelijke telwaarden niet als dubbel en leid geen nul af.
  Sluit de 11 als `mogelijke_overlap_17_204` gemarkeerde regels niet zonder
  aanvullende bronkoppeling samen met DAZ-BMP in één telling. Controleer vóór
  gebruik met `--audit-konijnen`
- behandel wintertelprotocol `17.201` als een gemengd protocolbereik. De
  actuele NEM-handleiding onderscheidt soorten waarvoor het wintermeetnet in
  beginsel geschikt is van overige aangetroffen vleermuizen. In
  `ndff-protocolbereik-v2` zijn 3.786 records doelsoort
  (`V,TA`), 124 records bijvangst (`V`) en 50 records
  `Plecotus auritus/austriacus` onbepaald (`V`). De gezamenlijke categorie
  `Myotis mystacinus/brandtii` is een geldige NEM-telcategorie en blijft
  doelsoort. Leid uit de NDFF-regels geen objectbezoeken of nullen af zolang
  object-id, geteld/niet-geteld-status en start-/stopcontext ontbreken
- behandel zoldertellingen `17.202`, otter/bever `17.207` en
  meervleermuis-uitvliegtellingen `17.210` voorlopig alleen binnen hun reeds
  vastgelegde positieve recordcontext. De zeven zolderrecords bevatten geen
  eenduidige trenddoelsoort, de drie otterrecords bewijzen geen uitgevoerd
  sporenmeetnet en de vijf meervleermuisrecords missen bezoekdatum en
  volledigheidsstatus. Leid daaruit geen aanvullende nullen af
- gebruik voor DAZ-BMP-protocol `17.204` reconstructieversie
  `ndff-daz-bmp-v1` en de vier openbare tabellen
  `Meijendel.daz_bmp_*`. Dit zijn zoogdierregistraties door het deel van
  de BMP-vogeltellers dat aan DAZ deelnam; het zijn geen vogelwaarnemingen.
  Beschouw een BMP-bezoek alleen als deelnemend wanneer minstens één
  17.204-record eenduidig op datum en SOVON-plot aan dat bezoek is gekoppeld.
  De 7.552 eerder voor de zeven DAZ-doelsoorten afgeleide nulregels zijn door
  Ton op 8 november 2026 als historische, expliciet als afgeleid gemarkeerde
  nullen voor de nieuwe niet-vogelreeks aanvaard. Hun bronstatus blijft
  onderscheidbaar van primaire SOVON-waarden. Een meervoudig koppelbaar record
  van hetzelfde taxon blijft afzonderlijk herkenbaar. Controleer met
  `--audit-daz-bmp`
- gebruik vanaf 13 september 2026 voor DAZ-BMP primair de originele
  SOVON/AVIMAP-laag `sovon_avimap_*` met regelversie
  `sovon-avimap-daz-v1`. `ndff-daz-bmp-v1` blijft alleen een historische,
  secundaire reconstructie. Tel een `17.204`-NDFF-record niet mee wanneer
  `sovon_avimap_ndff_daz_koppeling.koppelstatus` begint met
  `sovon_vervangt_ndff`; bij `sovon_vervangt_ndff_telconflict` blijft SOVON
  leidend en moet het conflict worden vermeld. Volgens Tons besluit van
  8 november 2026 geldt voor elk BMP-bezoek met ten minste één niet-vogelregel
  een afgeleide nul voor iedere andere soort op de vastgelegde niet-vogelsoortenlijst;
  dit geldt ook voor de aanvullende SOVON-bezoektotalen 2005–2025. Gebruik
  hiervoor de centrale taxonidentiteit en tel overlappende bronvormen eenmaal.
  Behandel `lopend_jaar=1` als onvolledige
  jaardekking. Wijzig vogelgegevens uit deze export nooit zonder een afzonderlijk
  besluit van de eigenaar; rapporteer afwijkingen eerst. Controleer met
  `--audit-sovon-avimap`

- Leg iedere aanwezige of nieuwe reeks die verantwoord voor trendanalyses
  bruikbaar is vast in de passende soortgroeptabel. Voor reeds aanwezige
  gegevens is dit een gecontroleerde fysieke verplaatsing, geen tweede kopie.
  Hergebruik bestaande bezoeken en centrale taxonroutes; behoud bronwaarden en
  verwijzingen. Verwijder de eerdere opslag pas na volledige pariteits- en
  afnemercontrole. PQ en vogels behouden hun afgesproken eigen inrichting.
- synchroniseer de vogelregels uit dezelfde primaire SOVON/AVIMAP-download
  uitsluitend met `--sync-sovon-avimap-vogels` en afsluitjaar 2025. Voeg
  ontbrekende bron-ID's, bezoeken en territoriumresultaten toe en corrigeer
  bestaande regels alleen wanneer dezelfde bron-ID of dezelfde
  plot-soort-jaarcombinatie in de download staat. Verwijder nooit handmatige of
  andere bestaande regels omdat zij in deze export ontbreken. Controleer met
  `--audit-sovon-avimap-vogels`
- gebruik voor zeereeppaddenstoelenprotocol `11.202` reconstructieversie
  `ndff-zeereep-v2` en de drie openbare tabellen `Meijendel.ndff_zeereep_*`.
  De native meeteenheid is het RD-kilometerhok en een bezoek is hok plus
  kalenderdatum. Gebruik alleen onvervaagde records voor de bezoekmatrix.
  Behandel een niet gemelde typische doelsoort als
  `niet_gemeld_tellerscope_onbekend`, nooit als echte nul: de NMV-handleiding
  staat telling van één of enkele bekende soorten toe en de NDFF-export bevat
  de feitelijke tellerscope niet. Behoud
  NMV-aantalsklassen als vindplaatsklassen; tel ze nooit op als aantallen
  vruchtlichamen. Markeer bezoeken buiten oktober-december en vermeld bij
  analyse dat bezoektijd en waarnemersbekwaamheid nog niet uit de NDFF-export
  zijn gevalideerd. Controleer vóór gebruik met
  `--audit-zeereeppaddenstoelen`
- gebruik voor het historische bospaddenstoelenprotocol `11.201`
  reconstructieversie `ndff-bospaddenstoel-v1` en de zeven openbare tabellen
  `Meijendel.ndff_bospaddenstoel_*`. Gebruik de recordselectie om 473 parallelle
  presentieregels niet naast hun exacte vruchtlichaamtelling mee te tellen.
  Leid bezoeknullen alleen af voor telsoorten die op hetzelfde vaste meetpunt
  ooit positief zijn gemeld; dit is het conservatief aantoonbare minimum van het
  oorspronkelijke doelbereik. Een nul betreft vruchtlichamen op één bezoek,
  niet afwezigheid van mycelium of geschiktheid van de habitat. Gebruik voor een
  jaar het hoogste dagtotaal uit `ndff_bospaddenstoel_jaar_taxon`, nooit de som
  van bezoeken, en vul geen volledig negatieve ontbrekende bezoeken aan. Houd
  `11.201` gescheiden van `11.204` en controleer vóór gebruik met
  `--audit-bospaddenstoelen`
- gebruik voor Het Nieuwe Strepen-protocol `12.204` reconstructieversie
  `ndff-hns-v2` en de vijf openbare tabellen `Meijendel.hns_*`. V1 blijft
  uitsluitend als historisch auditspoor bewaard. Behandel
  de 1.145 verschillende bronintervallen niet als bezoeken. Leid echte nullen
  uitsluitend af binnen de 23 als `volledige_lijst_aannemelijk`
  geclassificeerde datum/ruimteclusters en het daaruit aantoonbare lokale
  doelbereik. Kleine fragmenten en vervaagde jaarregels blijven uitsluitend
  positieve verspreidingsinformatie. FLORON heeft op 6 oktober 2026 bevestigd
  dat kalenderdag plus kilometerhok de beschikbare teleenheid is. Behandel de
  begindatum als teldatum en een latere `periode_stop` niet als bewijs voor een
  extra velddag. Binnen één dag-hoktelling kunnen één, twee of drie
  oorspronkelijke lijsten liggen; gebruik die zonder lijst-ID nooit als
  afzonderlijke waarnemersherhalingen. Beschouw tellingen op verschillende
  kalenderdagen wel als verschillende dag-hoktellingen. Interpreteer de
  v2-status `meerdere_teldagen_in_hokjaar` uitsluitend als kalenderherhaling,
  niet als bewijs voor onafhankelijke waarnemers. Tel
  aantallen of dubbele vindplaatsen nooit als plantenabundantie en controleer
  vóór gebruik met `--audit-hns`
- gebruik voor korstmossenprotocol `02.202` reconstructieversie
  `ndff-korstmos-v2` en de vijf openbare tabellen `Meijendel.korstmossen_*`.
  De primaire BLWG-levering bevat 384 regels, 44 waarnemersformulieren en
  twaalf plots in 2000–2025. Leid in de openbare laag uitsluitend nullen af
  voor de 24 daar gevolgde niet-gevoelige taxa op de vier vaste plots en hun
  24 plot-jaarbezoeken; de huidige matrix bevat 356 zulke nullen. De twintig
  vervaagde *Usnea articulata*-regels en exacte locaties blijven beschermd.
  De acht eenmalige plotbezoeken zijn uitsluitend positieve aanwezigheid;
  zes taxa komen alleen daar voor en mogen niet als nul op de vaste plots
  verschijnen. Behoud parallelle positieve regels als afzonderlijke
  waarnemertellingen. `registratiestatus` beschrijft alleen wat de NDFF-export
  liet zien; de primaire `kopid` is leidend zodra de bron apart is ingepast.
  Koppel bij 154 openbare regels met dezelfde plot-datum-soortcombinatie geen
  willekeurige NDFF-identiteit aan een bronformulier. Gebruik de twee
  FFV-bedekkingsklassen alleen ordinaal en controleer met `--audit-korstmossen`.
- gebruik voor mossenprotocol `02.204` reconstructieversie `ndff-mos-v2` en de
  vijf openbare tabellen `Meijendel.mossen_*`. De native meeteenheid is het
  kilometerhok. De 21 NDFF-bronperioden zijn voorlopig geclusterd tot zeven
  hokinventarisaties, maar BLWG meldde op 8 oktober 2026 dat hiervoor, voor
  zover bekend, geen oorspronkelijke kopgegevens worden bijgehouden. De
  ontvangen regels blijven daarom positieve aanwezigheid; de afgeleide laag
  bevat nul echte nullen. De protocolcode bewijst de voorgeschreven methode,
  niet de volledigheid van een specifiek ontvangen soortenlijst. Verdeel
  hokuitkomsten niet over geraakte SOVON-plots en leid geen lokale tijdtrend af.
  Gebruik de BLWG-klassen slechts ordinaal en houd presentiewaarden en
  abundantieconflicten apart. Het ene vervaagde record blijft beschermd.
  Controleer vóór gebruik met `--audit-mossen`
- gebruik voor FLORBASE-protocol `12.001` reconstructieversie
  `ndff-florbase-v1` en de vier openbare tabellen
  `Meijendel.florbase_*`. Groepeer per werkelijk RD-kilometerhok en jaar.
  Behandel alleen hok-jaren met minimaal 50 geregistreerde taxa als
  `volledige_lijst_aannemelijk`; dit is een voorlopige reconstructieregel en
  geen officiële FLORON-norm. Leid uitsluitend daar
  `protocolnul_onder_volledigheidsaanname` af. Houd kleinere lijsten als
  positieve fragmenten, aggregeer aantalsinformatie niet, verdeel geen
  hokuitkomsten over SOVON-plots. FLORON heeft op 6 oktober 2026 bevestigd dat
  jaar plus kilometerhok de fijnste beschikbare teleenheid is, dat voor 2011
  alleen soort, jaar, kilometerhok en waarnemer werden opgeslagen en dat
  expliciete niet-detecties niet worden opgeslagen. Toon daarom altijd dat de
  nullen uitsluitend op de lokale ≥50-taxa-aanname berusten; vraag FLORON niet
  opnieuw om lijst-ID, volledigheidsvlag, bezoekduur, checklistversie of
  nulregels. Kopieer de 213
  vervaagde records niet naar de openbare afgeleide tabellen en controleer vóór
  gebruik met `--audit-florbase`
- gebruik voor LMF-A-protocol `12.211` reconstructieversie `ndff-lmfa-v1` en
  de vijf openbare tabellen `Meijendel.lmfa_*`. Behandel één
  kilometerhok en jaar als één bezoek aan de vaste Dunea-looproute. Leid echte
  nullen alleen af voor de 75 soorten uit Tabel 4 van het officiële
  FLORON-rapport. Tel uitsluitend exacte groeiplaatsaantallen op; behoud één
  reeds geaggregeerde FLORON-klasse en zet combinaties van meerdere klassen of
  gemengde meetwijzen op `waargenomen_aggregatie_onzeker`. Imputeer ontbrekende
  meetronden nooit met een eerder of later jaar. Bewaar exacte gevoelige
  geometrie uitsluitend in de beveiligde bronlaag. FLORON heeft op 6 oktober
  2026 bevestigd dat Dunea de brongegevens beheert en FLORON alleen de software
  levert. Behandel de 79 in het rapport bevestigde routejaren sterker dan de 45
  uitsluitend uit NDFF afgeleide routejaren; valideer die laatste zo nodig
  rechtstreeks met een bestaande Dunea-export. De lokale controle van
  reposities, documenten, iCloud-downloads en Zotero op 7 oktober 2026 vond
  zo'n primaire export niet. Herhaal die brede lokale zoekactie niet zonder
  nieuwe aanwijzing; de resterende leemte ligt bij Dunea. Controleer vóór gebruik met
  `--audit-lmfa`
- gebruik `uri` of `identity` uit de NDFF-export als stabiele
  waarnemingssleutel voor FLORON-records. Vraag FLORON niet om een tweede
  sleutel op waarnemingsniveau
- behandel `12.002`, `12.003`, `12.209` en `12.211` als
  doelsoortafhankelijke FLORON-protocollen. Leid buiten een expliciet
  doelsoorten- en bezoekbereik geen nullen af. De enkele Nectarindextelling
  ondersteunt positieve informatie, maar geen lokale tijdtrend
- gebruik voor HabSlak-protocol `04.006` reconstructieversie
  `ndff-habslak-v2` en uitsluitend de vier openbare tabellen
  `Meijendel.ndff_habslak_*`. Groepeer onvervaagde records per kalenderdatum en
  openbare geometrie; bewaar verschillende telonderwerpen afzonderlijk en tel
  ze niet op. Behandel begeleidende soorten alleen als positieve waarneming.
  Behandel de datum-geometrieclusters niet als bewezen vaste HabSlak-
  monitoringslocaties. De soortprotocollen uit 2014 vereisen locatie-ID's,
  voorgeschreven monsters of sublocaties en 10x10-km-doelbereik; die ontbreken
  in de NDFF-export. Leid daarom geen bemonsteringsvolledigheid of nul af.
  Kopieer geen exacte beveiligde vindplaats naar de openbare afgeleide tabellen
  en controleer vóór gebruik met `--audit-habslak`
- gebruik voor braakbalprotocol `17.002` reconstructieversie
  `ndff-braakbal-v1` en uitsluitend de drie openbare tabellen
  `Meijendel.ndff_braakbal_*`. Groepeer de positieve bronregels per jaar en
  openbare geometrie, maar noem dit geen partij of bezoek. Van de 389 regels
  zijn er 387 tot 10 x 10 km vervaagd; oorspronkelijke partij- en nest-ID's
  ontbreken. Ook wanneer de opgetelde prooisom minimaal 150 is, betekent dit
  daarom uitsluitend `som_minimaal_150_partij_onbekend`. Leid geen echte
  nullen of SOVON-plotkoppelingen af en gebruik aantallen niet als lokale
  abundantie. Gebruik de laag alleen voor positieve regionale samenstelling en
  indicatieve verandering in registraties; controleer haar met
  `--audit-braakballen`
- gebruik voor Jaarrond Tuintelling `102.002` reconstructieversie
  `ndff-tuintelling-v1` en uitsluitend de zes openbare tabellen
  `Meijendel.ndff_tuintelling_*`. Behandel de drie uit zes geometrieversies
  afgeleide tuinvakfamilies niet als oorspronkelijke tuin-ID's. Een positieve
  regel bewijst dat de betreffende soortgroep in die telperiode is geteld.
  Leid alleen binnen zo'n bevestigde soortgroep en uitsluitend voor de 33 in
  deze lokale levering aangetroffen taxa
  `protocolnul_binnen_lokaal_doelbereik` af. Presenteer deze nullen nooit als
  volledig landelijk doelbereik. Alle 309 bronrecords vallen buiten een
  eenduidig Meijendel-SOVON-plot; gebruik de reconstructie dus alleen als
  regionale tuincontext en nooit als lokale Meijendelreeks. De levering loopt
  van 2015 tot maart 2022 en bevat geen telling na de vernieuwing van juli
  2022. Controleer vóór gebruik met `--audit-tuintellingen`
- gebruik voor LiveAtlas `102.005` reconstructieversie `ndff-liveatlas-v1`
  en uitsluitend de vier openbare tabellen `Meijendel.ndff_liveatlas_*`.
  Gelijke begin- en eindtijd vormen een afgeleid bezoek, maar niet een bewezen
  oorspronkelijk bezoek-ID. Behandel de 128 openbare recordgeometrieën nooit
  als de gelopen route. De FFV-levering bevat evenmin de complete-lijststatus
  per soortgroep; leid daarom geen nulwaarnemingen af. Gebruik alleen de 169
  positieve bezoek-soortgroep-taxonuitkomsten voor verspreidingscontext,
  bezoekintensiteit en indicatieve verandering. Alleen de 12 bezoeken waarvan
  alle bronregels volledig binnen hetzelfde SOVON-plot liggen hebben een
  eenduidige bezoekniveau-plotkoppeling. Controleer vóór gebruik met
  `--audit-liveatlas`
- gebruik voor Kwartiertellingen `102.007` reconstructieversie
  `ndff-kwartiertelling-v1` en uitsluitend de vier openbare tabellen
  `Meijendel.ndff_kwartiertelling_*`. Gelijke begin- en eindtijd vormen een
  afgeleid telinterval, niet een bewezen oorspronkelijk tel-ID. Behandel de 87
  openbare recordgeometrieën niet als looproute. Omdat de levering een complete
  soortenlijst niet onderscheidt van een soortgerichte telling, mogen geen
  nullen worden afgeleid. Bewaar intervallen boven 15 minuten met status
  `bronafwijking_boven_15_minuten`; sluit ze niet stilzwijgend uit. Gebruik de
  49 positieve taxonuitkomsten voor verspreidingscontext, telintervalcontext
  en indicatieve verandering. Alleen de 14 intervallen waarvan alle bronregels
  volledig binnen hetzelfde SOVON-plot liggen hebben een eenduidige
  intervalniveau-plotkoppeling. Controleer met `--audit-kwartiertellingen`
- gebruik voor de resterende NEM-batch de versies `ndff-nachtvlinder-v1`,
  `ndff-bospaddenstoel-verspreiding-v1`, `ndff-poldervis-v2` en
  `ndff-otter-bever-v1` en uitsluitend de openbare tabellen
  `Meijendel.ndff_nachtvlinder_*`,
  `Meijendel.ndff_bospaddenstoel_verspreiding_*`,
  `Meijendel.ndff_poldervis_*` en `Meijendel.ndff_otter_bever_*`. Leid voor
  `03.203`, `11.204` en `17.207` geen nullen af. Leg bij `13.201` een ontbrekende
  lokale doelsoort alleen vast als `doelsoort_niet_gemeld` met nulregel
  `geen_nul_doelmethode_onbekend`; dit is onbekend en geen echte nul. Noem
  geaggregeerde positieve telwaarden geregistreerde aantallen, niet abundantie.
  Controleer de vier reeksen samen met `--audit-resterende-nem`
- gebruik voor RAVON Natura 2000-protocol `13.202` uitsluitend
  `ndff-ravon-n2000-v1` en `Meijendel.ndff_ravon_n2000_*`. De 67 positieve
  records zijn doelsoort of bijvangst; de 25 geometrieën zijn slechts
  monsterlocatieproxy's. Leid geen bezoeken, inspanning of nullen af en
  controleer met `--audit-ravon-n2000`
- gebruik voor actuele beslisregels uitsluitend
  `Meijendel.v_ndff_analysebesluit_actueel`; meng oudere regelversies niet in
  een analyse
- reconstrueer protocol `12.202` niet als afzonderlijke NDFF-meetreeks. De
  provinciale PQ-tabellen zijn gezaghebbend; NDFF-PQ blijft uitsluitend
  secundaire overlap- en herkomstcontrole
- sla alle openbare NDFF-brondata en alle daaruit afgeleide tabellen standaard
  op in `Meijendel`. `Meijendel_ndff_secure` is een zeer hoge uitzondering en
  bevat uitsluitend afzonderlijke waarnemingen waarvan de openbare NDFF-locatie
  daadwerkelijk is vervaagd, met de bijbehorende onvervaagde leveringsdetails.
  Iedere nieuwe tabel, view of gegevensklasse in dit beveiligde schema vereist
  voorafgaande uitdrukkelijke toestemming van de eigenaar
- interpreteer NEM-protocolkwaliteit niet als toestemming om willekeurige
  positieve NDFF-regels rechtstreeks aan TRIM te voeren. TRIM krijgt pas een
  matrix nadat meeteenheid, bezoeken, doelsoorten, tellingen en geldige echte
  nullen protocolconform zijn gereconstrueerd
- pas voor openbare NDFF-records altijd `ndff_open_pq_koppeling` met
  regelversie `ndff-open-pq-poort-v2` toe. Records met protocol `12.007` uit
  1952-1980 hebben classificatie `historische_vegetatiecontext`: gebruik ze
  uitsluitend als positieve context (`V`), nooit als gevalideerde PQ-trendreeks
  of bron van nullen. Andere records met `12.007` of `12.202` zijn secundaire
  PQ-controlebron en mogen niet naast de provinciale PQ-reeks meetellen; leid
  PQ-status nooit uitsluitend uit de bronhouder af
- laat bijvangst en `algemene_bron` nooit een niet-V-analysetype erven van het
  bijbehorende protocol

GIS / R-spatial:
- gebruik voor ruimtelijke toelating tot de life-database de actuele laag
  `v_meijendel_basisgebied_actueel`; gebruik Natura 2000 niet als vervanging
  van deze projectgrens en SOVON-plots uitsluitend als monitoringdekking. Het
  actuele basisgebied is de geografische weg-/kustgrens verenigd met alle 55
  actuele SOVON-kavels, zodat ieder volledig kavel binnen de toelatingsgrens ligt
- behandel een bronpolygoon die de projectgrens alleen raakt als
  `ruimtelijk_dubbelzinnig`: de intersectie is geen bewijs dat de soort binnen
  Meijendel is aangetroffen
- raadpleeg bij gecombineerde analyses eerst
  `meijendel_waarneming_ruimtelijke_status` met regelversie
  `meijendel-ruimtelijke-poort-v3`; verander de brongeometrie niet om een record
  alsnog binnen de grens te laten vallen
- ga ervan uit dat de lokale iMac native Apple Silicon draait: `uname -m` = `arm64` en R `R.version$arch` = `aarch64`
- gebruik geen Intel/Rosetta-R, oude Intel-builds of oude QGIS-bundels als basis voor nieuw spatial werk
- ga ervan uit dat Homebrew en de spatial libraries `gdal`, `geos`, `proj`, `sqlite`, `udunits`, `netcdf` en `cmake` lokaal beschikbaar zijn
- gebruik voor R-spatial standaard actuele Apple Silicon R/RStudio met o.a. `sf`, `terra`, `stars`, `exactextractr`, `tmap`, `leaflet`, `mapview`, `osmdata`, `tidyverse`, `DBI`, `RPostgres` en `duckdb`
- verifieer spatial wijzigingen waar logisch met een kleine `sf`-test (`st_read(system.file("shape/nc.shp", package="sf"))`) en/of `terra`-test (`rast(nrows=100, ncols=100)`)
- werk script-based en reproduceerbaar; vermijd handmatige QGIS -> Excel -> R workflows en analyses buiten scripts
- gebruik GeoPackage (`.gpkg`) als standaard vectorformaat; vermijd shapefiles als hoofdformaat vanwege kolomnaam-, encoding- en meerbestandsproblemen
- overweeg PostGIS als volgende stap voor centrale ruimtelijke opslag en queries; koppel waar relevant met MySQL, Shiny/PWA en Leaflet
- hanteer voor nieuw GIS-werk bij voorkeur deze projectstructuur: `GIS/data_raw/`, `GIS/data_processed/`, `GIS/rasters/`, `GIS/vectors/`, `GIS/scripts/`, `GIS/outputs/`, `GIS/maps/`, `GIS/shiny/`, `GIS/database/`
- relevante Meijendel-toepassingen zijn o.a. AHN-rasters, stikstofkaarten, beheerpolygonen, afstand tot paden, spatial joins met territoria, NDFF/SOVON-import, plotgewogen indices en interactieve kaarten

VPS / app.vwg-m.nl:
- `app.vwg-m.nl` bevat op productie alleen het dashboard en de Shiny-app
- alle grafieken op `app.vwg-m.nl` moeten qua cijfers en opmaak exact overeenkomen met de grafieken in het dashboard; gebruik daarom dezelfde brondata, berekeningslogica, schaal, labels, legenda, kleuren en onzekerheidsweergave
- de ledenadministratie/PWA staat niet meer op de VPS; containers `leden_pwa_web` en `leden_pwa_mysql` horen daar niet te draaien
- toegang tot dashboard, SQL, Shiny en dashboard-output op `app.vwg-m.nl` loopt via Caddy `forward_auth` naar de VWG-M ledenlogin; er is geen PWA-login of magic-link-login op productie
- bij vragen over toegang tot `app.vwg-m.nl`: kijk eerst naar de Caddy `forward_auth`-configuratie en de routes voor dashboard en Shiny, niet naar de verlaten PWA


## Integrale voorbereiding op de 2026-actualisering

Vaste afspraak van Ton, 4 november 2026: verwerk na iedere bewerking in dezelfde taak ook de noodzakelijke voorbereiding om de officiële 2026-gegevens, bootstrapuitkomsten en overige wijzigingen integraal via één gecontroleerde actualisering op de VPS op te nemen, voor website, dashboard en Shiny. Houd de betrokken bronproducten, gedeelde uitvoer, consumenten, manifesten, release-instructies en relevante controles samen actueel. Een nieuwe analyse-uitvoer mag niet los blijven staan van de lokale releaseketen. Bewaak bron, jaren, selectie, versies en checksums; behoud alle soorten en hun uitvalstatus. Officiële bronvalidatie en schattergebonden intervalvrijgave blijven releasepoorten. Deze afspraak verleent geen VPS-publicatieakkoord.
