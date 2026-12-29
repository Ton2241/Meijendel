# TODO

## Bootstrapkandidaat voor de release 2026

De lokale technische vervolgcontrole is afgerond. Websitekoppelingen zijn in een afzonderlijke proefdatabase beschikbaar, de gewone PyMySQL-connector werkt, de drie meeuwenfoto’s zijn teruggezet en de volledige dashboardroute is bekeken. De Shiny/dashboard-pariteit op de bewaarde bron 1958–2025 is groen. Alle 156 soorten blijven ook zonder trend kiesbaar. De actuele acht websiteobjecten en foto’s zijn uitsluitend op de VPS gelezen. De lokale BMP-invoer 2026, SQL-export en Shiny-cache zijn gereed. De aantalsindex staat sinds release 2026-11-19.1 op productie. De Sovon-hercontrole van twee kavels en formele intervalvrijgave staan open. Zie [de volledige aansluitnotitie](docs/TRIM_RELEASE_2026_AANSLUITING.md).

## Nu open

### Jaarverslag Vogelwerkgroep Meijendel 2026

- [ ] **Wintervogeltellingen.** Jans eerste concept is op 22 november 2026 ontvangen. Hij wil de decembertelling afwachten en vraagt het voorlopige stuk nog niet in te leveren. Ton controleert op **19 december 2026 om 09.00 uur** of de definitieve decemberaanvulling is ontvangen of wanneer die volgt. De definitieve bijdrage wordt vóór het jaareinde verwacht; op de controledatum is zij nog niet te laat. De herinnering staat in iCloud **Agenda**. Ton bepaalt de vervolgactie; geen automatisch rappel.
- [ ] **Atlasbloktellingen.** Verwerk Andrés op 23 november 2026 ontvangen en door Ton aanvaarde bijdrage in het definitieve jaarverslag. Ton heeft toegezegd de tweede en derde zin om te wisselen. Deze verwerking hoort bij de afronding begin januari 2027; voor deze jaarverslagbijdrage staat geen ontvangstcontrole of rappel aan André meer open.
- [ ] **Begin januari 2027.** Ton verwerkt de bijdragen, rondt de jaarverslagtekst af en stuurt die aan Amy.

### Rode-Lijstbericht 457 na de Sovon-publicatie

- [ ] Ton geeft expliciet akkoord op de exacte concepttekst voor Rode-Lijstbericht 457 op vwg-m.nl. Codex publiceert daarna met behoud van de oorspronkelijke datum en positie en vergelijkt de openbare tekst met de kandidaat. De gecorrigeerde BMP-gegevens 2024–2026 draaien sinds 20 november in productie onder release 2026-11-20.3. Het gecontroleerde concept en de oorspronkelijke tekst staan op T7 onder sovon-bmp-aanvullende-correctie-20261120. Datum na tekstackoord.

### Nieuwe Avimap-oppervlakten voor kavel 65 en 66

- Ton en Codex verwerken bij de eerstvolgende gezamenlijke gegevensactualisering (datum te bepalen) de officiële RD New-export van 20 november 2026 voor project 252 in de oppervlaktenketen. Controleer de 144 regels voor kavel 65 en 66 over 1984–2055 tegen de nieuwe waarden en volg de bestaande validatie van SQL-export, dashboard en Shiny. Voor een aparte VPS-publicatie van gegevens geldt afzonderlijk akkoord.

### Landelijke TRIM bij Groepen → Alles

- [ ] Codex berekent de landelijke vergelijking vanaf 1990 zodra bruikbare
  landelijke BMP-A-totalen per telgebied en jaar beschikbaar zijn, inclusief
  dekking en telstatus. Fit TRIM op de som per telgebied en jaar en toon de
  GAM naast Meijendel op 1990 = 100. Datum afhankelijk van de bronbeschikbaarheid.
  De bestaande landelijke MSI blijft bij TRIM-MSI.

### BMP 2026 — invoer en hercontrole

- [x] Aantalsindex als hoofdindex voor de negen bestaande ecologische
  groepen gekozen en gevalideerd met 2.000 kaveltrekkingen. Alle 36.000
  groepsperiodetrekkingen zijn volledig. Bij 12 van de 18 groepsperioden
  is de richting ondersteund. Alle 156 soorten blijven zichtbaar.
- [x] Dezelfde aantalsindex lokaal in website, dashboard en Shiny getoetst.
  Alle 621 jaarwaarden en 156 soorten komen overeen. Bij de zes
  groepsperioden zonder ondersteunde richting staan de toetsredenen.
- [x] Gewone ecologische groepspagina’s lokaal getoetst met hun bestaande
  CMS-tekst en grafieken. Negen URL’s tonen 18 groepsperioden en houden
  het overzicht met alle 156 soorten zichtbaar.
- [x] Ruimtelijke en deelnamegevoeligheid van het eindinterval voor
  vogels van bebouwing/overige (1984–2026) getoetst. De 73,7–81,0%
  dekking haalt de gekozen drempel in geen scenario. Formele
  groepsintervallen blijven uit.
- [x] Aantalsindex in de gewone websitegroepspagina’s, Dashboard en
  Shiny aangesloten en lokaal in één pakket getoetst. De negen
  groepen, alle 156 soorten en de zes toetsredenen zijn zichtbaar.
- [ ] **Begin januari 2027:** controleer de Sovon-jaarstatus 2026 van M4-5
  en M105 Hertenkamp opnieuw in Avimap. Leg de uitkomst per kavel vast en
  beoordeel bij afkeuring of gewijzigde bronwaarden welke 2026-regels in
  `territoria` en welke afgeleide resultaten moeten worden herzien.

### SOVON-BMP jaar-voor-jaarvergelijking

- 1984 is vergeleken met de levende kerntabellen. Alle 230 bezoeken en 562
  niet-meeuwpositieven waren gelijk; 860 letterlijke SOVON-nullencellen zijn
  als `territoria = 0` toegevoegd. Zes meeuwenverschillen zijn niet ingevoerd,
  omdat `meeuwen_literatuur` leidend blijft. Achttien lege cellen en de 49 lege
  M35-cellen zijn niet als nul behandeld. De overbodige kopietabellen en views
  zijn verwijderd; vijf tabellen met uitsluitend vergelijkingsmetadata blijven.
- 1985 is vergeleken en verwerkt. Alle 323 bezoeken en 855 positieve
  niet-meeuwresultaten waren gelijk. Van 1.386 letterlijke SOVON-nullen zijn
  1.385 aan `territoria` toegevoegd; M4-5/Zilvermeeuw bleef 55 uit
  `meeuwen_literatuur`. De drie besloten tellerkoppelingen voor M35 en M16s
  zijn toegevoegd. Lege cellen zijn niet ingevoerd.
- 1986 is vergeleken en verwerkt. Alle 305 bezoeken en 919 positieve
  niet-meeuwresultaten zijn gelijk. Van 1.422 letterlijke SOVON-nullen zijn
  1.417 aan `territoria` toegevoegd; vijf meeuwennullen en zes positieve
  meeuwenwaarden zijn wegens `meeuwen_literatuur` niet ingevoerd. De 2.645
  lege cellen zijn geen nullen. De 927 geaggregeerde niet-bruikbare
  vermeldingen zijn niet tot individuele bronregels te herleiden en daarom niet
  als formeel afgekeurd gereconstrueerd. Voor M66 HGC ontbreekt in download en database een
  tellercode; `plot_jaar_teller` blijft daar leeg.
- 1987 is vergeleken en verwerkt. Alle 328 ontvangen bezoeken en 1.081
  positieve niet-meeuwresultaten zijn gelijk. Alle 1.788 letterlijke
  SOVON-nullen waren niet-conflicterend en zijn aan `territoria` toegevoegd.
  Zeven positieve meeuwenwaarden zijn wegens `meeuwen_literatuur` niet
  ingevoerd. De 2.116 lege cellen zijn geen nullen. De 1.091 geaggregeerde
  niet-bruikbare vermeldingen zijn niet als formeel afgekeurd gereconstrueerd.
  M66 HGC blijft zonder tellercode. M8 heeft wel resultaten maar geen
  bezoekregels in download of database; het jaarverslag bevestigt twaalf
  bezoeken. Die verslagbezoeken zijn niet als SOVON-data gereconstrueerd.
- De jaren 1988-2004 zijn eveneens vergeleken en verwerkt. In `territoria` zijn
  samen 30.458 letterlijke, niet-conflicterende SOVON-nullen toegevoegd. Alle
  5.141 in-scope downloadbezoeken stonden al veld voor veld gelijk in
  `dagbezoeken_bmp`; er is geen bezoek toegevoegd of gewijzigd. De Horsten is
  vanaf 1996 volledig genegeerd omdat dit plot niet tot Meijendel behoort.
  Bestaande Meijendelregels die geen positieve of nulwaarde in de download
  hebben, zijn ongemoeid gelaten: 1.309 `jrvslg_m`-regels en 70
  `meeuwen_literatuur`-regels uit 1984-2004.
- Controlejaar 2005 is afgerond. De 111 bezoeken en 1.156 positieve
  vogelwaarden waren gelijk; 1.999 letterlijke nullen zijn toegevoegd en
  1.766 lege cellen niet. De puntenlaag bevat nul features. In `daz_bmp_*`
  staan 81 aanvullende positieve SOVON-regels met 284 dieren op 46 bezoeken.
  Daaronder staan de twee afwijkende Konijnwaarden naast het historische
  NDFF-auditspoor; SOVON is voor gecombineerd gebruik leidend.
- Controlejaar 2006 is afgerond. De 172
  bezoeken en 1.069 positieve vogelwaarden waren gelijk; 1.865 letterlijke
  nullen zijn toegevoegd en 1.987 lege cellen niet. De puntenlaag bevat nul
  features. In `daz_bmp_*` zijn 123 aanvullende positieve SOVON-regels met
  523 dieren op 72 bezoeken toegevoegd. De acht afwijkende SOVON-waarden staan
  naast het NDFF-auditspoor en zijn voor gecombineerd gebruik leidend.
- Controlejaar 2007 is afgerond. Alle 172
  bezoeken en 1.166 positieve vogelwaarden zijn gelijk. De 1.924 letterlijke
  nullen zijn toegevoegd; 1.831 lege cellen niet. Van 249 positieve
  zoogdierregels waren 101 al gelijk. Alle 148 aanvullende SOVON-regels staan
  nu met 692 dieren op 84 bezoeken in `daz_bmp_*`; de elf afwijkende
  bezoektotalen staan naast het historische NDFF-auditspoor en SOVON is voor
  gecombineerd gebruik leidend. SOVON vermeldt voor M6 ten onrechte teller
  `JASQ00`; het verslag
  en de database bevestigen `ALNK00`, zodat `plot_jaar_teller` ongewijzigd is.
- De jaren 2008-2022 zijn jaar voor jaar vergeleken en verwerkt. De 6.306
  ontvangen bezoeken staan al in `dagbezoeken_bmp`; alleen 154
  bezoekopmerkingen verschillen door afsluitende spaties of regeleinden en zijn
  niet gewijzigd. In `territoria` zijn 37.213 letterlijke,
  niet-conflicterende SOVON-nullen toegevoegd. Lege downloadcellen zijn niet
  ingevoerd en bestaande Meijendelwaarden die alleen in de database staan zijn
  behouden. De 81 positieve downloadwaarden uit 2022 voor M105, M71 en M36
  staan al met exact dezelfde aantallen onder `jrvslg_m` en zijn daarom niet
  als tweede SOVON-kopie toegevoegd. Onder `sovon-bmp-jaarbestanden-v1` staan
  voor 2008-2022 3.929 aanvullende positieve zoogdierregels op 2.334 bezoeken;
  alle bronwaarden zijn na invoer gelijk aan de download en er zijn geen
  zoogdiernullen afgeleid.
- De jaren 2023-2025 zijn jaar voor jaar vergeleken en verwerkt. De 1.367
  in-scope downloadbezoeken staan al in `dagbezoeken_bmp`; 24 verschillen
  betreffen uitsluitend afsluitende witruimte in bezoekopmerkingen. In
  `territoria` zijn 8.012 nieuwe regels met letterlijke SOVON-nullen toegevoegd
  en is M53/Zwarte Kraai 2023 van één naar nul gecorrigeerd. Het bijbehorende
  territoriumpunt blijft als brongegeven behouden: aantal 1, broedcode 2 en
  `inplot = 0`. In 2024 heeft M75 een volledig lege matrix tegenover 27
  positieve databasewaarden; in 2025 geldt hetzelfde voor M51. Die bestaande
  waarden zijn ongemoeid gelaten. M84s 2025 heeft bezoeken maar eveneens een
  volledig lege matrix; daaruit is niets afgeleid. Voor 2023-2025 zijn 1.171
  positieve zoogdierregels op 886 bezoeken toegevoegd. M75 is voor 2024 op
  basis van het jaarverslag aan Patricia van Veen gekoppeld via de bestaande
  code `ANBN01`. Voor M51 2025 blijft de teller leeg, omdat geen lokaal
  jaarverslag 2025 beschikbaar is en de exportcode niet zelfstandig leidend is.
- Afgerond op 3 oktober 2026: alle 55 Meijendel-plots zijn op sovon.nl voor
  1984-2025 gecontroleerd. De 25 plotjaren met bezoeken of records en een
  oranje-rode status staan als `formeel_afgekeurd` in `sovon_bmp_plotjaar`.
  De twaalf volledig lege combinaties bevatten ook in alle jaarbestanden geen
  telling en zijn niet als plotjaar vastgelegd. M8/2019 is groen en met 19
  positieve regels en 114 territoria hersteld. Voor vijf afgekeurde plotjaren
  zijn 373 regels met 756 territoria verwijderd. De afgeleide dump, het
  exportmanifest en de lokale Shiny-cache zijn daarna opnieuw opgebouwd en
  gevalideerd onder SQL-hash
  `57dea9216785c7c743ff2b7f6dfb06bf8af4bd7c74928b6d7560e7698ab69b83`.
- Algemeen uitvoeringsbesluit vanaf 3 oktober 2026: alle werkelijk aanvullende
  SOVON-gegevens mogen in de bestaande Meijendel-kerntabellen worden
  toegevoegd. Bestaande Meijendelgegevens blijven staan wanneer zij in de
  download ontbreken. Een jaarverslagteller mag worden toegevoegd wanneer
  kavel en waarnemer ondubbelzinnig zijn en een bestaande code beschikbaar is.
  Een aanwezige regel uit `meeuwen_literatuur` blijft voor meeuwen leidend; De
  Horsten wordt volledig genegeerd. Daarnaast worden niet-conflicterende
  letterlijke SOVON-nullen zonder nieuwe jaarbeslissing opgenomen; niet tot
  individuele bronregels herleidbare aggregaatvermeldingen worden niet als
  formeel afgekeurd gereconstrueerd; en een tellerveld blijft leeg wanneer
  download, database én jaarverslag geen bruikbare telleridentificatie geven.
  Nieuwe conflictsoorten of een nieuw gegevensmodel blijven een afzonderlijk
  besluit vragen.
- Besloten op 3 oktober 2026: `territoria` bevat alleen werkelijk door de bron
  geleverde territoriumwaarden. Voor SOVON worden dus wel letterlijke
  nulcellen ingevoerd, maar nooit nullen die uit de officiële soortenlijst,
  protocolvoorwaarden of een ontbrekende matrixregel zijn afgeleid. De 2.338
  ontbrekende combinaties van centraal gekoppelde officiële lijstsoorten en de
  225 ontbrekende combinaties van nog niet centraal gekoppelde lijstnamen
  blijven daarom buiten `territoria`.

### Verplichte centrale ingang voor alle soortwaarnemingen

- Op 29 september 2026 lokaal uitgevoerd: alle oorspronkelijke soortwaarnemingen,
  afgeleide meetregels, echte nullen en historische versies zijn via het centrale
  register bereikbaar. Alle 127 beoordeelde routes slagen; oorspronkelijke
  gegevens en 16 viewuitkomsten zijn behouden. Volledige back-up, terugdraaien,
  onafhankelijk schema-/gegevensherstel en levende nacontrole zijn bewezen.
  Iedere volgende wijziging moet vóór en na uitvoering door de volledige
  controlepoort; 267 rijtriggers beschermen bestaande routes tijdens invoer.
  Geen VPS-publicatie. Uitvoering en bewijs staan uitsluitend in
  `docs/database/TAXONREGISTER.md`.

### Vijf externe bronnen: lokaal ontvlochten

- Op 29 september 2026 zijn ENDURE, STOWA Limnodata, Naturalis Botany,
  Naturalis Coleoptera en NMR Vlinders elk onder een herkenbare eigen
  tabelprefix geplaatst. Het gaat samen om vijf datasets, 7.557 events,
  17.606 resultaten en 5.942 overlapbeoordelingen uit 1875–2025.
  De resterende LVD-bron is aansluitend hernoemd naar `lvd_*`; er zijn
  geen fysieke `externe_ecologie_*`-tabellen meer.
  De bronwaarden, taxonroutes en 16 bestaande views zijn gelijk gebleven;
  rollback en onafhankelijk herstel zijn bewezen. Geen VPS-publicatie.
- Nog open voor een latere nieuwe levering: bronversies en nieuwe eventlocaties
  expliciet ondersteunen en toetsen voordat import wordt toegelaten. De
  huidige bronbewuste aanvulling staat alleen bestaande geregistreerde
  versies en bestaande toegelaten events toe.

### Volledige PQ-opslag uitsluitend onder pq_*

- Bindend besluit van 29 september 2026 vastgelegd in
  `../VWG_Project/workflow.md`, sectie `Alle PQ-gegevens uitsluitend in pq_*`.
  De resterende fysieke migratie en aanpassing van imports zijn **nog open**;
  de eerdere PQ/LVD-deelmigratie hieronder blijft afgerond binnen haar
  toenmalige selectie. Geen VPS-publicatie.
- De actuele restselectie en het bronoverstijgende doelmodel zijn op
  8 november 2026 alleen-lezen vastgesteld op de levende lokale database;
  zie `docs/database/TAXONREGISTER.md`, sectie `Restselectie en doelmodel`.
  Het gaat voor de huidige openbare NDFF-poort om 90.992
  uitsluitend op protocol geblokkeerde bronregels uit 1981–2025 en
  1.621.660 geversioneerde PQ-beoordelingen. Volgens het besluit van
  8 november blijven de volledige bronregels op hun huidige bronplek;
  hun PQ-besluit gaat naar `pq_*`. Een concrete PQ-opname wordt alleen
  na bronbewijs onder `pq_*` opgeslagen. De beveiligde poort bevat 162 exacte koppelingen
  uit 1994–2023 en 163 niet beoordeelbare records uit 1957–2022.
  De resterende 2.793 LVD-events uit 1959–2015 zijn niet als geheel
  PQ; twee nabijheidsgevallen vragen afzonderlijk bronbewijs.
  De fysieke verplaatsing, aangepaste import-/leesroutes en
  herstelproef zijn nog niet uitgevoerd.
- De alleen-lezen controle van 8 november is vastgelegd in
  [het taxonregister](docs/database/TAXONREGISTER.md#restselectie-en-doelmodel--levende-database-8-november-2026).
  Voor de 90.992 openbare NDFF-IDs uit 1981–2025 verwezen 27 overige
  foreign-keykolommen niet naar deze selectie. Algemene protocol-, ruimte-
  en soortgroepkoppelingen verwezen er wel naar. Behoud daarom register-ID
  en bestaande bronrelaties. Controleer de afhankelijkheden opnieuw voor
  uitvoering. Het besluit van 8 november laat de volledige bronregels op
  hun bronplek en verplaatst de PQ-beoordeling naar `pq_*`.
- Soortgroeptabellen: sinds het aangescherpte besluit van 8 november komen
  alleen gegevens uit bruikbare herhaalde meetreeksen in aanmerking. Gebruik
  eerst een bestaande passende soortgroeptabel; de hoofdnaam is de
  soortgroep, bijvoorbeeld `zoogdieren`. Nieuwe ondersteunende
  `soortnaam_*`-tabellen vereisen afzonderlijke goedkeuring. De eerdere
  algemene verplaatsingsopdracht voor de 749.834 openbare NDFF-bronregels
  uit 1700–2025 is vervallen. De eerdere alleen-lezen groepsnulmeting
  blijft auditinformatie, geen migratieselectie. Het script
  `gis/scripts/migrate_ndff_soortgroepen.py` bevat nu uitsluitend een
  lezende bron- en reeksinventarisatie; de generator voor 24 volledige
  soortgroeptabellen is verwijderd. Op 8 november leverden de toenmalige
  reeksbesluiten geen kandidaat voor fysieke verplaatsing op. De later
  uitdrukkelijk opgedragen verhuizing van vlinders en libellen staat hieronder
  bij De Vlinderstichting en heropent geen algemene verplaatsing. Bepaal per
  bestaande herhaalde
  meetreeks afzonderlijk of zij bruikbaar is en nog buiten een passende
  soortgroeptabel staat; behoud bronwaarden, meetstructuur en taxonroute.
  De eerste concrete verplaatsing is op 8 november lokaal uitgevoerd:
  BMP-niet-vogels uit 2005–2025 staan in `zoogdieren`, `amfibieen`,
  `reptielen`, `dagvlinders` en `vliesvleugeligen`. De oude trendrijen zijn
  na bron- en afnemerpariteit verwijderd. De 2026-reeks blijft open tot de
  formele BMP-aanvaarding en een afzonderlijk beoordeelde invoerroute.
- Bepaal de volledige verplaatsingsselectie, niet alleen de tabellen met
  `pq` in hun naam. Onderzoek NDFF-bronregels en hun PQ-poort, resterende
  LVD-opnamen, metadata, JSON-bronvelden, overlap-/kwaliteitsbesluiten,
  foreign keys, niet-afgedwongen verwijzingen en bestaande afnemers.
  Bewaar bewezen en vermoedelijke PQ-bronopnamen met verschillende status
  binnen dezelfde PQ-familie; houd niet-PQ-vegetatie inhoudelijk apart.
- Ontwerp de bronoverstijgende opname- en resultaatroute binnen de bestaande
  PQ-familie. Leg de concrete selectie, veldmapping, bronidentiteiten,
  versies, vervangingsrelaties en bewaarbeperkingen in het bestaande
  `docs/database/TAXONREGISTER.md` vast. Iedere taxonregel krijgt een
  bestaande of gecontroleerd nieuwe centrale bronkoppeling. Geen losse
  gegevensbestanden als eindoplossing en geen nieuwe taxoncatalogus.
- Pas de aanvoer- en leesroutes samen aan. Een volgende NDFF-, LVD- of
  provinciale levering moet PQ-data rechtstreeks naar `pq_*` routeren en
  mag verplaatste rijen niet in `ndff_*`, `lvd_*` of opnieuw aangemaakte
  `externe_ecologie_*`-tabellen terugmaken.
  Een vervanging bewaart de eerdere bronversie binnen `pq_*` zonder dubbel
  meetellen. Beveiligde, onvervaagde brondata worden niet openbaar gemaakt.
- Beproef migratie, herhaling, onderbreking, transactioneel terugdraaien en
  volledig herstel op een gecontroleerde lokale databasekopie. Vergelijk
  alle bronvelden en verwijzingen en de bestaande website-, dashboard- en
  Shiny-uitkomsten. Migreer daarna lokaal en verwijder uitsluitend de
  aantoonbaar volledig overgedragen inhoud op de oude plek.
- Rond pas af na databasebrede controle: geen PQ-meetgegevens of
  PQ-specifieke bron-, koppel- en beoordelingsgegevens buiten `pq_*`, geen
  resterende onbesliste PQ-kandidaten buiten de familie, geen verweesde
  relaties of ontbrekende centrale taxonkoppelingen, geen ongewenste
  dubbelingen en geen herinvoer via bestaande imports. Werk bij daadwerkelijke
  bronverplaatsing beide versies van het bronregister onmiddellijk bij.

### Naamgeving en bronoverstijgende meetstructuren

- Weergavenaam op 29 september 2026 lokaal uitgevoerd: alle 11.659 centrale
  vermeldingen hebben een gevulde, unieke presentatienaam. Oorspronkelijke
  taxoncellen en alle 24.561 bronkoppelingen zijn identiek gebleven, evenals
  de 252 overige tabellen en 16 viewuitkomsten. Migratieproef, rollback,
  herstel van tussenstanden, volledige herstelproef en levende nacontrole
  zijn geslaagd. Nieuwe imports vullen en toetsen de naam verplicht via
  `prepare_registry_import()`; de database weigert lege en dubbele labels.
  Alle 28 GIS-testbestanden slagen; geen verweesde register-, PQ- of
  Vangblik-verwijzingen. De eigen proefdatabase is verwijderd en de
  herstelback-up blijft bewaard.
  Canonieke afspraak,
  afgesproken namen en controlebewijs: `docs/database/TAXONREGISTER.md`,
  sectie `Weergavenaam voor alle taxa`. Geen VPS-publicatie.

- Centrale taxonopschoning op 29 september 2026 lokaal afgerond. Na de
  eerste 2.156 fusies zijn nog 1.762 dubbele rijen samengebracht; nu 11.659
  centrale vermeldingen en 24.561 bronkoppelingen, inclusief 6.121 volledig
  bewaarde oorspronkelijke taxoncontexten. Alle 751 eerder overgebleven
  naamgroepen zijn beoordeeld. De zeven resterende paren met dezelfde naam
  hebben een verschillende taxonomische of determinatiebetekenis; hun
  afzonderlijke behoud is per paar onderbouwd. Ook auteurs-, rang-, spelling-
  en conditievarianten zijn gecontroleerd. Alle bestaande koppelingnummers
  en 31.160 oude IDs/UUIDs blijven bruikbaar. Proef, rollback, late fout,
  herhaling, volledige herstelproef en levende nacontrole zijn geslaagd;
  251 overige tabellen en 16 viewuitkomsten zijn identiek. Alle 21.710
  geteste bestaande bronidentiteiten vinden dezelfde koppeling terug.
  De importpoort blokkeert herinvoer van onbesliste naamvarianten. Geen
  VPS-publicatie. Gebruik ook voortaan de vaste importpoort, geen losse
  root-SQL of unieke index op wetenschappelijke naam. Canoniek overzicht en bewijs:
  `docs/database/TAXONREGISTER.md`.

- Gerichte taxonfusie lokaal uitgevoerd op 28 september 2026: vijf Naturalis-
  naamregistraties van Rhantus frontalis en Haliplus ruficollis zijn tot twee
  centrale rijen teruggebracht. Alle bronkoppeling-IDs en oorspronkelijke
  cellen zijn behouden; drie oude IDs/UUIDs blijven oplosbaar via technische
  aliassen. Stand: 15.577 taxa, 18.437 oorspronkelijke bronbesluiten plus
  drie aliassen, 27 groepen. Volledige back-up, rollback, opzettelijke fout,
  volledige herstelproef en levende nacontrole zijn geslaagd. Alle 251
  overige tabellen en 16 viewuitkomsten zijn gelijk gebleven. Geen VPS-
  publicatie. De overige 1.812 gelijknamige groepen zijn kandidaatdubbelen,
  geen verwijderlijst. Beoordeel hun bronconcepten voordat een volgende
  fusie wordt toegestaan; Glaucium flavum bleef in die eerste selectie
  gescheiden en is op 29 september wel samengebracht. Zie
  `docs/database/TAXONREGISTER.md` voor selectie en bewijs.

- PQ-migratie opgedragen op 27 september 2026, taakbranch
  `codex/pq-integratie`. **Afgerond en gepubliceerd op 28 september om
  15:33 CEST** vanaf `829eebda2d3f4eb66acef0b10b1d1039bcf1963f`.
  Onderstaand verloop bewaart ook de eerdere herstelpoging.
  Eén uitvoering: broncontrole en behoudsback-up;
  veld-/beoordelingsmapping; bronoverstijgende PQ-structuur en centrale
  taxonverwijzing; geïsoleerde migratie- en herstelproef; gelijke bestaande
  applicatie-uitkomsten; lokale invoer; gecontroleerde publicatie; documentatie
  en verwijdering van aantoonbaar overgedragen gegevens op hun oude plek.
  De opruiming omvat geen gegevens die niet zijn overgedragen en geen
  oorspronkelijke leveringsbestanden of herstelback-ups.
  De lokale migratie is uitgevoerd en gecontroleerd. De publicatie naar de
  VPS gebruikt de nieuwe export en de bijgewerkte beveiligde
  releasecontrole; beide helperinstallaties zijn inmiddels uitgevoerd.
  De eerste helperinstallatie is op 28 september uitgevoerd. De laatste
  publicatiecontrole ontdekte dat dumpimport de opgeheven catalogus op de
  VPS zou laten staan. De aanvullende begrensde verwijdering is met echte
  MySQL-proeven getest. De gecorrigeerde helper is op 28 september om
  10:03 CEST geïnstalleerd; de gecontroleerde publicatie is daarna gestart
  vanaf main-commit `750bc105cb8d7617ec81386c3dfca732af39b793`.
  Deze publicatiepoging is afgebroken: de PQ-behoudscontroles en verwijdering
  van de oude catalogus slaagden, maar het totale productietabelaantal week
  af van het exportmanifest. Automatisch herstel uit de vooraf gemaakte
  VPS-back-up is geslaagd; Shiny gebruikt de vorige cache en de volledige
  multi-hostrooktest is groen. Beide productiecommits zijn ongewijzigd.
  Geen nieuwe poging voordat het feitelijke
  productieschema is verklaard en vooraf op afwijkingen wordt gecontroleerd.
  De oude export telt 240 basistabellen, de nieuwe 254; hun naamlijsten
  verschillen alleen door de bedoelde toevoegingen en de oude PQ-catalogus.
  De herstelde VPS bevat 243 basistabellen en 19 views, tegenover 240 en 13
  in de oorspronkelijke export. De back-upinventaris en websitecode bewijzen
  dat `website_species_mapping`, `website_plot_mapping` en zes bijbehorende
  views productie-eigen websitekoppelingen zijn. Deze moeten behouden blijven;
  een vergelijking van het totale tabelaantal zonder die laag is onjuist.
  Het door Ton aangeleverde schema-overzicht identificeert de derde tabel
  als `vogelstand_1924`. Deze historische vogelcontext blijft eveneens
  onaangetast. De releasehelper vergelijkt nu de exacte namen en typen met
  export plus negen benoemde productie-eigen objecten, vóór en na import.
  Een controlehash bewaakt bovendien hun tabelinhoud en definities.
  De echte MySQL-proeven voor verwisselde, ontbrekende en extra objecten,
  onjuiste typen en gewijzigde inhoud/schema slagen. Ton heeft de bijgewerkte
  helper op 28 september om 14:29 CEST via de vaste sudo-installer geïnstalleerd
  (SHA-256 `50ff9bd85d5ca9e6955b86b98a7b577f481568b89bec64c19f32e585d2c285f0`).
  De uitvoering vanaf main `829eebd` om 14:31 CEST is tijdens de lokale
  voorcontrole onderbroken: de vergelijkingsstap gebruikte nog de tussencache
  van de vorige export en ging opnieuw SQL inlezen. Productie bleef ongewijzigd.
  Om 14:54 CEST is opnieuw gestart met expliciete SQL-/cachemanifestpaden en
  `MEIJENDEL_REQUIRE_PREBUILT_CACHE=1`; de juiste cache is vooraf geladen en
  gevalideerd in 0,11 seconde. Deze publicatie is om 15:33 CEST geslaagd:
  PQ-behoudscontroles, catalogusverwijdering, exacte schema-inventaris,
  ongewijzigde negen productie-eigen objecten, `SQL_CACHE=TRUE`, Shiny en
  publieke soortselectie zijn groen. Productie bevat 257 basistabellen en
  22 views. Bewijs: `outputs/pq-integratie/productie_20260928_cachevast.log`.
  De MySQL-image-update volgt afzonderlijk na vernieuwde back-upcontrole.
  De levende database hoeft niet opnieuw te worden gemigreerd.
  Alleen-lezen toegang tot de PQ-/LVD-bronbestanden op de T7 is op
  27 september expliciet toegestaan en gebruikt. De SHA-256 van de
  provinciale levering en het LVD-archief komen overeen met de database.
  Beide provinciale Excelversies, de kolomdefinities en de LVD-archiefvelden
  zijn gecontroleerd. De LVD-levering heeft geen vaste PQ-identificatie;
  bij de 3.437 geïmporteerde opnamen uit 1959–2015 ontbreken bovendien
  aanvullende vermeldingen in de reference-extensie van dit archief.
  De volledige vergelijking geeft 654 mogelijke opnameparen uit 1981–2015,
  waarvan 20 met letterlijk gelijke namen en bedekkingscodes. Bij vier van
  die 20 verschillen de percentages. Dit zijn nog geen bewezen identieke
  opnamen. Bewijs en herhaalbare opdracht staan in het bronregister.
  Alle 53.122 provinciale regels uit 1981–2025 verwijzen nu rechtstreeks
  naar 714 centrale bronkoppelingen. Alle oorspronkelijke velden zijn
  identiek gebleven. De afzonderlijke catalogus `pq_vegetatie_taxon` is
  verwijderd nadat alle 714 bronvermeldingen volledig in het register waren
  gecontroleerd. De historische lokale codes blijven als bronwaarden staan.
  Ton heeft daarna expliciet toegestaan dat ook vermoedelijke PQ-bronopnamen
  onder pq_* worden bewaard, herkenbaar als vermoedelijke koppeling, met
  behoud van alle bronwaarden en zonder zelfstandig meetellen.
  De 644 LVD-opnamen met 16.627 resultaten uit 1981–2015 staan nu onder
  `pq_*`, met 652 vermoedelijke opnamekoppelingen en alle 32.657 bestaande
  overlapbesluiten. Zij tellen niet zelfstandig mee. De oorspronkelijke
  rijen zijn pas na vergelijking van iedere broncel verwijderd.
  Alle 245 niet-gerelateerde basistabellen zijn gelijk gebleven, evenals
  alle oorspronkelijke provinciale meetvelden en de 513 publieke PQ-
  plotjaren. Volledige herstelproef, transactionele terugdraaiproef,
  analysequerypariteit en onafhankelijke codecontrole zijn geslaagd.
  Bewijs: `outputs/pq-integratie/live_20260927/result.json`; model en
  herstelwijze: `docs/database/TAXONREGISTER.md`.

- Vóór iedere volgende import: pas de vaste importafspraak in
  `docs/database/TAXONREGISTER.md` toe. Controleer en pas zo nodig het
  importscript aan voor gebruik van het centrale register; geen nieuwe
  brongebonden taxoncatalogus. Los naam- of identiteitstwijfel op vóór
  definitieve invoer en beproef de koppeling en het terugdraaien.

- De afzonderlijke MySQL-image-update is op 28 september 2026 afgerond,
  na expliciet akkoord en sudo-invoer door Ton in het standaard macOS
  Terminal-venster. De zes HIGH-bevindingen in `libxml2` zijn verholpen;
  onafhankelijke scans van actieve MySQL, actieve Shiny en Shiny-rollback
  melden nul HIGH/CRITICAL. MySQL blijft 9.7.1 met UID/GID 1999 en dezelfde
  datamap. De 257 basistabellen, 22 views en gepubliceerde PQ-export blijven
  behouden. Website-rooktest op drie domeinen, Shiny-bereikbaarheid, definitieve
  back-upchecksum en volledige tijdelijke MySQL-herstelproef zijn groen.
  De vorige MySQL-image en tijdelijke taakartefacten zijn verwijderd; twee
  actieve containers en drie verklaarde images resteren, zonder buildcache.
  Release `2026-09-28.2` in `../VWG_Project/RELEASE_MANIFEST.yml` bevat de
  exacte image, productiecommits en herstelgegevens. De NAS-kopie en
  beschermde snapshot van vóór de update zijn gecontroleerd; een NAS-kopie
  van de nieuwe VPS-back-up is nog niet bevestigd. Geen lokale gegevens
  of NAS-instellingen zijn gewijzigd; documentatie is geen nieuwe deploy.

- De registeraanvulling van 27 september 2026 is na een terugdraaiproef
  opgeslagen: 27 groepen, 15.580 naamgebruiken en referenties en 18.437
  bronbesluiten, waarvan 18.350 actief. In totaal 2.509 ontbrekende groepen
  zijn ingevuld en alle 87 PQ-naamteksten uit 1981–2025 zijn onderbouwd met
  Floranld_2020. De naamcontrole bij GBIF is uitgevoerd; 1.819 bronregistraties
  zijn via 917 gedeelde naamreferenties vindbaar verbonden.
  De veilige aanvulling is afgerond. Op dat moment bleven 278 bronregistraties
  zonder primaire groep; dit is de historische stand vóór centralisatie.
  De actuele centrale aantallen staan in `docs/MEIJENDEL_BRONREGISTER.md`.
  Een naamtreffer bewijst geen conceptgelijkheid; die bevestigen of afnemers
  omschakelen hoort niet bij deze toevoegende registerstap. De twee bronvermeldingen
  zonder doel blijven behouden: Naturalis-`Indet.` benoemt geen taxon;
  bij Toendrarietgans moet de herkomst van lokale code 1582 worden vastgesteld.
  Zie `docs/database/TAXONREGISTER.md` voor afbakening, bronperioden en bewijs.

- Bij de eerste centrale LVD-invoer bleven rang en de 122 ondeugdelijke
  auteursvelden leeg. Die oorspronkelijke waarden blijven in de broncontext
  behouden; afzonderlijk onderbouwde aanvullingen in het centrale register
  veranderen de aangeleverde brongegevens niet.
  De oorspronkelijke LVD-import schreef bij 81.310 resultaten (1959–2015)
  taxonomische status in `taxonrang`. Bij de 16.627 verplaatste regels heet
  dit veld nu `taxonomische_status_aangeleverd`; de bronwaarde is behouden.
  Bij de 64.683 niet-verplaatste regels blijft de oude veldnaam staan en
  mag die waarde niet als rang worden gebruikt. De historische bulkimport
  is na de PQ-migratie geblokkeerd tegen onbedoelde herinvoer.

- Structuurstap van 27 september 2026 uitgevoerd: `taxon_groepen`, `taxa` en
  `taxa_bronkoppeling` zijn rechtstreeks in de lokale levende database aangemaakt
  en eerst gevuld met 27 groepen, 263 voorlopige vogelnaamgebruiken en
  263 kandidaat-bronkoppelingen; de aanvullende stand staat hierboven. Zie
  [`docs/database/TAXONREGISTER.md`](docs/database/TAXONREGISTER.md).
  De beschikbare externe naamreferenties zijn nu toevoegend verbonden.
  Historische conceptgelijkheid is daarmee niet vastgesteld. Niet automatisch op naam bevestigen;
  aggregaten, hybriden en operationele eenheden afzonderlijk houden.
  Pas na een volgend besluit koppelingen als bevestigd vastleggen of
  afnemers op het register aansluiten.
- Ontwerpbeoordeling van 26 september 2026 staat in
  [`docs/database/MEIJENDEL_TABELINVENTARIS.md`](docs/database/MEIJENDEL_TABELINVENTARIS.md).
  Herschreven naar 26 soortgroepprefixen, zoals `libellen_*`, ongeacht bron.
  Het eerdere voorstel van 149 loutere hernoemingen vervalt. De bijlage
  inventariseert nog steeds alle 163 fysieke tabellen. Dit is historische
  context, geen actuele opdracht om alle bronwaarnemingen te verplaatsen.
  Vogels blijven onaangetast; website, dashboard en Shiny moeten goed blijven functioneren.
- De verdere hernoeming en gegevensmigratie uit dit voorstel moeten nog worden
  besloten en beproefd, met uitzondering van de hierboven uitgevoerde
  PQ-integratie. Bestaande besluiten over `ndff_soorten`, fysieke soortgroepindexen,
  provinciale PQ en primaire SOVON/AVIMAP blijven gelden.
- Werk alleen voor een aangetoond bruikbare herhaalde meetreeks en na een
  afzonderlijk migratiebesluit op een databasekopie de bestemming in een
  bestaande passende soortgroeptabel uit. Nieuwe ondersteunende
  `soortnaam_*`-tabellen vereisen afzonderlijke goedkeuring. Behoud
  bronkoppeling, imports en regressiecontroles.
  De PQ-integratie met vermoedelijke LVD-bronvarianten is afzonderlijk uitgevoerd. Behoud
  bron-ID's en bewijs van reconstructie; voorkom dubbel getelde metingen.
- Behoud van `pq_*` en `vangblik*` is geaccordeerd, onder de voorwaarde dat
  verspreide PQ-gegevens uit andere bronnen in de PQ-tabellen samenkomen;
  PQ-resultaten worden niet verdeeld over soortgroeptabellen. Werk daarvoor
  brongebonden locatie-/opname-ID's, leveringsversies, overlap en conflicten
  uit; behoud bestaande interne ID's en toets het doorwerken naar Shiny en
  website bij iedere inhoudelijke aanvulling. Maak Vangblik vanuit de
  betreffende soortgroepen herkenbaar met koppelingen, zonder vangstkopieën.

### Meijendel_bronnen

- Lokale scheiding afgerond op 24 september 2026: 488 duinvalleiopnamen,
  204 historische vogelregels en de jachtspinmatrix met 28 niet-herleidbare
  locaties staan niet langer in de analytische database. De afzonderlijke
  bron-database bevat daarnaast 522 actuele Zotero-verwijzingen.
- Productiedeploy en release-registratie volgen pas na merge naar schone,
  actuele `main`-branches en volledige VPS-preflight.
- Verwijder eventuele bestaande documenten uit de literatuurcategorie van het
  productieledenarchief pas nadat ieder bestand op titel of expliciete mapping
  aan een Zotero-item is gekoppeld en de SHA-256 na de dry-run ongewijzigd is.
- Een contextdataset wordt alleen naar `Meijendel` gepromoveerd na een apart
  besluit en bewijs dat iedere waarneming daadwerkelijk in Meijendel ligt en
  een beschikbare of betrouwbaar herleidbare locatie heeft.

### Ruimtelijke afbakening Meijendel

- Afgerond op 24 september 2026: geversioneerde projectgrens, het uit officieel
  gebied 97 afgeleide Natura 2000-deel van Meijendel en de bestaande
  SOVON-plotlaag zijn als drie onafhankelijke lagen vastgelegd. In versie
  `2026-09-24.3` loopt de zuidgrens via Landscheidingsweg, Van Alkemadelaan en
  Zwolsestraat en is de geografische weg-/kustgrens plaatselijk verruimd zodat
  alle 55 SOVON-kavels volledig binnen het basisgebied liggen. Berkheide ten
  noorden van De Wassenaarse Slag blijft uit de Meijendel-laag verwijderd.
  Regelversie `meijendel-ruimtelijke-poort-v3` classificeert dezelfde 1.649.085
  bronrecords of meeteenheden opnieuw zonder de brondata te wijzigen. Ten
  opzichte van v2 worden 41 BMP-punten, één winterdagwaarneming, 137 openbare
  NDFF-records en alle 2.535 voorheen grensrakende territoriumregels toegelaten;
  265 NDFF-records verschuiven van buiten naar ruimtelijk dubbelzinnig.
  Versies 1 en 2 blijven beschikbaar als auditspoor.

### Toelatingsaudit externe ecologische bronlagen

- Toets de bestaande externe bronlagen reproduceerbaar aan de regel dat iedere
  opgenomen waarneming aantoonbaar binnen Meijendel moet liggen en een bekende
  of betrouwbaar herleidbare locatie moet hebben. Verwijder of verplaats niets
  voordat per bron de gevolgen en aantallen zijn vastgesteld en afzonderlijk
  zijn besloten.
- Eerste audit op 24 september 2026:
  - twee vangblikvangsten uit 1959 hebben geen bestaand event en daardoor geen
    locatie; zij staan al als verweesd en uitgesloten geregistreerd;
  - 91.726 van 810.830 openbare NDFF-records liggen volgens
    `ndff-protocolkwaliteit-v1` geheel buiten de geversioneerde SOVON-plotlaag;
    23.061 raken één plot slechts gedeeltelijk en 330.189 raken meerdere plots;
  - 2.524 van 600.959 BMP-dagwaarnemingen uit 2009-2025 en 38 van 19.960
    primaire SOVON-niet-vogelregels uit 2009-2024 liggen met hun punt buiten
    alle 55 geversioneerde SOVON-plots;
  - 671 van 2.007 provinciale PQ-opnamen uit 1981-2025, samen goed voor 17.040
    taxonregels, liggen met hun punt buiten alle 55 geversioneerde SOVON-plots;
  - de 488 duinvalleiopnamen uit 2001, 2008 en 2018 hebben stabiele plotcodes en
    een benoemd deelgebied, maar nog geen coördinaten of geometrie in de bron;
  - `vogelstand_1924` bevat 204 historische soort-/tekstregels en geen
    gestructureerde locatie per regel. Behandel deze tabel als historische
    context en niet als genormaliseerde waarnemingslaag.
  Deze tellingen zijn een audituitkomst, geen verwijderbesluit. Stel eerst vast
  of de geversioneerde SOVON-plotlaag ook voor iedere bron de bedoelde
  Meijendelbegrenzing is.
- De tweede audit gebruikt daarom de nieuwe projectgrens in plaats van de
  SOVON-laag als toelatingspoort. Van de 810.830 NDFF-records liggen er 591.651
  geheel binnen, raken 146.320 de grens en liggen 72.859 erbuiten. Van de
  600.959 BMP-punten liggen 597.888 binnen en 3.071 buiten; voor de 19.960
  primaire SOVON-niet-vogelpunten zijn dat 19.945 en 15. Van de 2.007
  provinciale PQ-opnamen liggen 1.363 binnen en 644 buiten. Alle 37.770
  vangblikevents liggen binnen. Van de 71.155 territoriumregels horen er 66.697
  bij een volledig binnenliggend plot en 4.458 bij een plot dat de projectgrens
  kruist. Deze classificatie is nog geen verwijderbesluit.
- **Nog uitvoeren:** breng de life-database in overeenstemming met de regel dat
  alleen aantoonbaar in Meijendel gelokaliseerde waarnemingen worden opgenomen.
  Regelversie `meijendel-ruimtelijke-poort-v3` bevat nog 72.053 records die
  aantoonbaar buiten het basisgebied liggen: 70.427 openbare NDFF-records uit
  1900-2025, 968 BMP-dagwaarnemingen uit 2009-2025, 644 provinciale PQ-opnamen
  uit 1981-2025 en 14 primaire SOVON-bijvangsten uit 2009-2024. Daarnaast raken
  146.466 NDFF-polygonen alleen de grens, zodat aanwezigheid binnen Meijendel
  niet vaststaat. Alle territoriumplots liggen nu volledig binnen. Voor 488
  duinvalleiopnamen ontbreekt nog een geometrie; 204 regels uit 1924 blijven
  uitsluitend historische context. Beoordeel dit eerst per bron. Verplaats
  aantoonbare buitenliggers en niet-oplosbare dubbelzinnige records daarna naar
  staging; laat records alleen in de life-database wanneer aanvullende
  locatiegegevens de ligging binnen Meijendel aantonen. Verwijder of verplaats
  vóór die bronaudit nog niets.
- Houd de openbare jachtspinmatrix 1969-1970 buiten de database zolang de 28
  genummerde locaties niet geografisch kunnen worden herleid. Onderzoek alleen
  nog of de oorspronkelijke publicatie, bijlagen of een Leids archief een
  betrouwbare locatievertaling bevatten.

### GBIF-vangblikken Meijendel 1953-1960

- Afgerond op 28 september 2026: de 60.560 vangstregels met 99.652 individuen
  zijn lokaal gekoppeld aan de bestaande 275 centrale bronkoppelingen.
  `vangblik_soorten` en de oude verwijskolom zijn na volledige bronveldcontrole
  verwijderd. Events, locaties, bronwaarden en kwaliteitsvlaggen zijn behouden;
  kandidaatstatussen en analysebesluiten zijn niet veranderd. Volledige proef,
  terugdraaien en herstel uit back-up zijn geslaagd. Bewijs en herstelroute:
  `docs/database/TAXONREGISTER.md`. Geen VPS-publicatie; bestaande SQL-export
  en caches zijn niet vervangen. De onderstaande bronvragen blijven gelden.
- Bevestig bij de bronhouder waarom versie 1.7 in EML en GBIF CC BY-NC 4.0
  vermeldt terwijl het datapaper CC0 noemt; hanteer tot die tijd CC BY-NC 4.0.
- Vraag correctie of duiding voor de twee occurrences onder ontbrekend event
  `Meij-05August1959pf207`.
- Stel per taxon vast over welke jaren de oorspronkelijke soortmap volledig is
  voordat een leeg sampling event als nulwaarneming wordt gebruikt.
- De volledige bronreeks is op 10 september 2026 in afzonderlijke tabellen
  geïmporteerd en alle events zijn aan de geversioneerde SOVON-plots gekoppeld.
  Laat de analyseblokkades staan totdat bovenstaande bronvragen zijn opgelost.

### NDFF ticket 58679 - beveiligde levering

- De kwaliteitsmetadata is lokaal geïmplementeerd als
  `ndff_protocol`, `ndff_protocol_mapping`, `ndff_protocol_gebruik`,
  `ndff_open_ruimtelijke_beoordeling` en `ndff_analysebesluit`. Regelversie
  `ndff-protocolkwaliteit-v1` dekt alle 54 protocolwaarden, alle 810.830
  openbare records en zowel de openbare als beveiligde protocolteksten. De
  huidige analysebesluiten laten uitsluitend positieve verspreidingscontext
  toe na ruimtelijke en PQ-toets; trend- en effectgebruik blijft geblokkeerd.
- De recordkoppeling is afgerond: alle 810.830 openbare en 14.573 beveiligde
  records hebben precies één `protocol_id`. Expliciete codes en expliciete losse
  waarnemingen zijn afzonderlijk gelabeld; geen lege waarde is als `LOS`
  geïnterpreteerd. Dit verandert de analysebesluiten niet.
- Dagvlinderprotocol `03.201` is lokaal herbouwd als
  `ndff-vlinderroute-v2`. Routetype, doelsoort, doelbereik en nulbewijs zijn
  toegevoegd. De routefamilie met 87 bezoeken in 16 jaren en uitsluitend Groot
  dikkopje is soortgericht; 2.871 nullen voor andere taxa en 924 nullen bij 28 eensoortbezoeken zonder route zijn
  verwijderd. V1 is niet bewaard. Alle elf routefamilies hebben nu een
  waarschijnlijke officiële identificatie. Familie 7 is gekoppeld aan
  Voorlinden 1764; twee noordelijke geometrieën blijven zichtbaar als
  ruimtelijke uitbijter. Controle aan de hand van oorspronkelijke route-ID's
  blijft wenselijk, maar blokkeert de huidige, duidelijk gelabelde analyse niet.
- De `03.201`-vliesvleugelreeks is afzonderlijk gereconstrueerd als
  `ndff-vliesvleugelroute-v1`: 217 bezoeken en zes *Bombus*-taxa. Behoud de
  365 positieve combinaties, maar gebruik de 937 afgeleide soortnullen niet.
  Bouw versie 2 met de deelnamevlag en het determinatieniveau (`op soort` of
  `hommel onbekend`) voordat nul- of trendgebruik wordt toegestaan.
- Vraag bij een eventuele rijkere centrale NDFF-levering eerst alleen om de
  native Vlinderstichting-sleutels en context die na deze documentanalyse nog
  ontbreken: route-/telpuntnummer, routetype en doelsoort, sectienummer,
  bezoek-ID, bezoekweer en -tellers, deelnamevlaggen, routewijzigingen en voor
  nachtvlinders val-, lamp- en binnen/buiten-gegevens. Benader De
  Vlinderstichting pas als NDFF deze concrete velden niet kan leveren.
- De vier afgeleide dagvlindertabellen horen in `Meijendel`. Controleer met
  `--audit-vlinders` dat geen oude `ndff_vlinder_*`-tabellen in
  `Meijendel_ndff_secure` achterblijven. Pas deze opslagregel ook op iedere
  volgende NEM-reconstructie toe.
- De reconstructies van `07.201`, `10.201`, `01.201`, `17.208`, `17.204`,
  `11.202`, `11.201`, `12.204` en `02.202` zijn afgerond. `11.202` omvat 21
  kilometerhokken, 161 bezoeken en een matrix voor zes typische
  zeereeppaddenstoelen. De 742 niet-meldingen zijn onder `ndff-zeereep-v2`
  geen echte nullen zolang de feitelijke tellerscope ontbreekt.
  `17.209` is als positieve sectietelling geclassificeerd, maar kan zonder
  route- en sectie-ID's niet tot native bezoeken of nullen worden
  gereconstrueerd. DAZ-BMP bevat 1.475 bevestigde bezoeken en 7.552 echte
  doelsoortnullen; de 11 mogelijke overlapsignalen met `17.209` blijven zonder
  oorspronkelijke route-/sectiesleutel onbeslist. Ga nu verder met de volgende
  NEM-reeks op basis van omvang en reconstrueerbaarheid. Ken pas nullen toe
  nadat per protocol meeteenheid, bevestigd bezoek en doelsoortenbereik
  vaststaan.
- De Zoogdiervereniging-handleidingen zijn op 15 september 2026 gecontroleerd.
  `17.201` is op soortniveau gecorrigeerd; vraag later alleen nog om de
  oorspronkelijke object-, geteld/niet-geteld- en start-/stopcontext wanneer
  een lokale wintertrend werkelijk prioriteit krijgt. Voor `17.202`, `17.207`
  en `17.210` is geen brede vervolgvraag nodig zolang de kleine positieve
  reeksen niet voor trendanalyse worden geselecteerd.
- De officiële Staatsbosbeheer- en BIJ12-documentatie is op 15 september 2026
  gecontroleerd en in Zotero onder `Meetnetten - Staatsbosbeheer` vastgelegd.
  Protocol `12.015` omvat 1.083 records en is voor beide aangetroffen
  soortgroepen doelsoortafhankelijk gemaakt: zonder de opdrachtgebonden
  karteerlijst en begrenzing is alleen positieve voorkomensinformatie (`V`)
  toegestaan. Protocol `12.205` blijft afzonderlijk als SNL-context behandeld;
  deze controle verandert de bestaande overlapstatussen niet.
- De officiële ANEMOON-HabSlak-handleidingen zijn op 15 september 2026
  gecontroleerd en in Zotero onder `Meetnetten - Stichting ANEMOON`
  (`BPU2U3KE`) vastgelegd. Gebruik `ndff-habslak-v2`: positieve
  datum-geometrieclusters blijven bruikbaar, maar alle 66 hok-jaren zijn qua
  bemonsteringsvolledigheid niet beoordeelbaar en leveren geen nullen op. Positieve verspreidingsanalyse blijft mogelijk. Ton heeft op 19 november
  2026 besloten het informatieverzoek aan ANEMOON na een onbeantwoord rappel
  niet langer op te volgen; er staat geen nieuwe uitvraag open. Zie het
  [bronregister](docs/MEIJENDEL_BRONREGISTER.md), sectie 5.
- De officiële BLWG-handleidingen zijn in Zotero onder parentitem
  `Meetnetten - BLWG` (`8E3TCBHW`) opgeslagen.
- `02.202` bevat onder `ndff-korstmos-v2` twaalf proefvlakken en 32 bezoeken.
  Gebruik de 960 bezoek-taxonregels voor presentie/occupancy en behandel de twee
  FFV-bedekkingsklassen alleen ordinaal. Bij twaalf bezoeken zijn twee
  onafhankelijke tellingen aantoonbaar; bij twintig bezoeken is een tweede
  telling niet aantoonbaar in de export. Vraag alleen waarnemer- of lijst-ID's
  als later waarnemerspecifieke detectieanalyse prioriteit krijgt; dit blokkeert
  de gecombineerde plotanalyse niet.
- `02.204` bevat onder `ndff-mos-v2` zeven volledige
  kilometerhokinventarisaties en 777 inventarisatie-taxonregels. Gebruik de 423
  echte nullen alleen op kilometerhokniveau. Behandel de 21 tijdclusters niet
  als onafhankelijke bezoeken en leid geen plotnullen of lokale tijdtrend af.
  Protocolcode `02.204` onderbouwt de minimale inspanning en habitatdekking.
  Vraag niet alsnog om bezoekduur of waarnemer om dit opnieuw te bewijzen; vraag
  alleen een oorspronkelijke lijst-ID als een latere bronaudit die echt nodig
  maakt.
- `12.001` bevat onder `ndff-florbase-v1` 118 aannemelijk volledige
  kilometerhok-jaarlijsten en 65 fragmenten. Gebruik de 101.126 matrixregels
  voorlopig voor verspreidings- en inventarisatievergelijkingen; de 81.721
  nullen blijven expliciet afhankelijk van de ≥50-taxa-aanname. FLORON heeft
  op 6 oktober 2026 bevestigd dat jaar plus kilometerhok de fijnste beschikbare
  teleenheid is en dat de gevraagde lijst-, bezoek-, volledigheids- en
  niet-detectiegegevens niet worden bewaard. Sluit deze bronvraag daarom; een
  nieuwe aanvraag bij FLORON kan deze nullen niet verder valideren.
- `12.204` bevat onder `ndff-hns-v2` 23 aannemelijk volledige
  inventarisaties en drie fragmenten. Gebruik de 16.169
  inventarisatie-taxonregels voorlopig voor verspreidings-/occupancyanalyse;
  de 11.730 nullen zijn afgeleid en niet als nulregel geleverd. FLORON heeft
  bevestigd dat kalenderdag plus kilometerhok de beschikbare teleenheid is en
  dat één telling één, twee of drie niet afzonderlijk leverbare lijsten kan
  bevatten. V2 is op 7 oktober 2026 gebouwd en gecontroleerd: de begindatum is
  de teldatum, `periode_stop` levert geen extra velddag en de status beschrijft
  uitsluitend één of meerdere teldagen in hetzelfde hokjaar. Recordselectie,
  doelbereik, positieve combinaties en 11.730 afgeleide nullen zijn gelijk aan
  v1; v1 blijft als auditspoor bewaard. Vraag FLORON niet opnieuw om
  persoonsgegevens, lijst- of waarnemercodes.
- `12.211` bevat 79 in het FLORON-rapport bevestigde routejaren met 4.945
  nullen en 45 alleen uit NDFF afgeleide routejaren met 2.862 nullen. FLORON
  beheert alleen de software; Dunea beheert de brongegevens. De gerichte lokale
  controle van reposities, documenten, iCloud-downloads en Zotero op 7 oktober
  2026 vond geen primaire Dunea-export. Vraag Dunea daarom, wanneer deze
  validatie prioriteit krijgt, alleen om de bestaande volledige
  LMF-A-export waarmee de 45 routejaren, routeversies en methodewijzigingen
  kunnen worden bevestigd.
- `17.002` bevat onder `ndff-braakbal-v1` 37 openbare
  geometrie-jaaraggregaten en 226 positieve taxonregels. Gebruik die alleen
  voor regionale positieve samenstelling en indicatieve verandering in
  registraties. De 18 sommen van minimaal 150 blijven partij-onbekend; leid
  geen nullen, bezoeken of SOVON-plotkoppelingen af. Alleen oorspronkelijke
  partij- en nest-ID's van de Zoogdiervereniging kunnen dit later verbeteren;
  deze validatie blokkeert het voorlopige regionale gebruik niet.
- `102.002` bevat onder `ndff-tuintelling-v1` drie afgeleide
  tuinvakfamilies, 125 telperioden en 1.645 periode-soortgroep-taxonregels.
  Gebruik de 1.337 voorlopige nullen alleen binnen de 213 positief bevestigde
  soortgroeptellingen en het lokale doelbereik van 33 taxa. Gebruik deze reeks
  uitsluitend als regionale tuincontext: geen record ligt eenduidig in een
  Meijendel-SOVON-plot. Oorspronkelijke tuin-, telling- en gekozen-
  soortgroep-ID's kunnen later bij Jaarrond Tuintelling/Sovon worden
  gevalideerd, maar blokkeren dit voorlopige regionale gebruik niet.
- `102.005` bevat onder `ndff-liveatlas-v1` 64 afgeleide bezoeken, 87
  bezoek-soortgroepcombinaties en 169 uitsluitend positieve taxonuitkomsten.
  Gebruik de 12 eenduidig aan één SOVON-plot gekoppelde bezoeken alleen met de
  melding dat route, oorspronkelijk bezoek-ID en complete-lijststatus niet zijn
  meegeleverd. Leid voor geen enkel bezoek nullen af. Vraag Sovon later alleen
  om de oorspronkelijke bezoek-ID's, routes en de complete-lijstvlag per
  soortgroep; deze validatie blokkeert positieve verspreidingscontext en
  indicatieve vergelijking van geregistreerde aantallen niet.
- `102.007` bevat onder `ndff-kwartiertelling-v1` 17 afgeleide
  telintervallen, 18 interval-soortgroepcombinaties en 49 uitsluitend positieve
  taxonuitkomsten. Gebruik de 14 eenduidig aan één SOVON-plot gekoppelde
  intervallen met de melding dat route, oorspronkelijk tel-ID en het onderscheid
  tussen complete lijst en soortgerichte telling ontbreken. Leid geen nullen
  af. Vraag De Vlinderstichting later alleen om de oorspronkelijke tel-ID's,
  routes en lijsttypevlag; dit blokkeert positieve verspreidingscontext en
  indicatieve vergelijking van geregistreerde aantallen niet.
- `11.201` bevat na onderdrukking van 473 parallelle presentieregels 509
  canonieke positieve resultaten, drie vaste meetpunten en 110 bevestigde
  bezoeken. Gebruik de 2.934 bezoek-taxonregels en 977 jaarlijkse maxima via
  `ndff-bospaddenstoel-v1`; vul geen geheel negatieve bezoeken aan. De vraag
  aan NMV/Paddenstoelenonderzoek Nederland van 23 september 2026 is op
  6 november beantwoord: aanvullende gegevens kunnen alleen via de NDFF worden
  gedeeld. De publieke bezoekpagina van NDFF Verspreidingsatlas vereist
  inloggen; de ontvangen FFV-export heeft geen oorspronkelijke formulier- of
  bezoekcode. De gerichte vraag of meetpunt-, formulier-, bezoek- en
  gevolgde-soortgegevens voor `11.201` en `11.202` beschikbaar en exporteerbaar
  zijn, is op 6 november 2026 per e-mail aan NDFF verzonden. Wacht op antwoord;
  herhaal geen brede brondata-uitvraag. Dit blokkeert het voorlopige
  gebruik niet.
- Afgerond op 13 september 2026: de volledige SOVON/AVIMAP-download van project
  252 is gehasht en gecontroleerd. De 19.960 primaire niet-vogelregels, 4.364
  bijbehorende bezoeken en 35 taxa staan onder `sovon_avimap_*` in `Meijendel`.
  De nieuwe primaire DAZ-matrix bevat 4.354 bevestigde bezoeken, 6.859 positieve
  doelsoort-uitkomsten en 23.619 echte nullen. `sovon-avimap-daz-v1` is leidend
  boven de tijdelijke `ndff-daz-bmp-v1`-reconstructie. Van de 10.670
  NDFF-DAZ-regels worden er 2.654 exact en 1.917 met een zichtbaar telconflict
  door SOVON vervangen; 6.099 blijven alleen als secundaire NDFF-bron bestaan.
  Bezoeken zonder zoogdierregel blijven buiten de DAZ-matrix omdat de export
  geen afzonderlijke deelnamevlag bevat. De vogelafwijkingen zijn alleen
  gerapporteerd en niet in de database gecorrigeerd.
- Afgerond op 13 september 2026: de vogeltabellen zijn tot en met 2025 uit de
  primaire SOVON-download aangevuld met 303.867 waarnemingen, 7.228 bezoeken en
  260 territoriumresultaten. Rechtstreeks overeenkomende bronregels zijn
  gecorrigeerd; 2.521 bestaande territoriumregels zonder exportregel, waaronder
  handmatige aanvullingen, zijn behouden. Een herhaalde synchronisatie gaf nul
  toevoegingen en nul correcties.
- Behandel `12.202` niet als nieuw reconstructietraject naast de provinciale
  PQ-reeks: de provincie blijft de gezaghebbende bron.
- Afgerond op 13 september 2026: de resterende NEM-batch `03.203`, `11.204`,
  `13.201` en `17.207` staat in dertien openbare `Meijendel.ndff_*`-tabellen en
  is reproduceerbaar controleerbaar met `--audit-resterende-nem`. Alle 633
  bronrecords zijn gekoppeld; er zijn geen echte nullen afgeleid. `12.202` is
  door een vaste auditpoort buiten een afzonderlijke NDFF-reconstructie
  gehouden.

- Ontvangst is afgerond: het ongewijzigde GeoPackage, de standaardcitatie en de
  groene ontvangst-/analysemanifesten staan onder
  `/Volumes/T7 Data/Home_Ton/Meijendel data/NDFF/secure/ticket_58679`.
- De afgescheiden lokale bronregistratie is afgerond in
  `Meijendel_ndff_secure`: 14.573 records en 158 taxa. Van deze records zijn
  8.494 uitsluitend voor positieve verspreidingscontext toegelaten; 1.274 zijn
  gelabeld als wachtend op volledige brondata en blijven buiten trendanalyse.
  De beveiligde import heeft de bestaande life-tabellen niet gewijzigd. De
  openbare FFV- en GBIF-bronnen zijn later wel in nieuwe brontabellen van
  `Meijendel` opgenomen; vogel- en provinciale PQ-tabellen bleven ongewijzigd.
- De open koppeling via `Identiteit = SHA-256(obs_uri)` en de koppeling aan de
  55 geversioneerde SOVON-plots zijn uitgevoerd. Behoud de afgeleide
  recordstatussen en forceer geen plot bij `multiple`, `outside` of
  `single_deels`.
- Beoordeel per soortgroep welke van de 8.494 voorlopige
  verspreidingskandidaten wetenschappelijk nuttig genoeg zijn voor verdere
  analyse; zij zijn niet trendklaar.
- Baseer de latere aanvullende validatie niet uitsluitend op de 1.274 kandidaten uit
  de beveiligde 191-soortenlevering. Over de volledige canonieke laag zijn
  66.125 unieke records kandidaat voor minstens één gebruikstype buiten `V`.
  Behandel de oude 1.274 uitsluitend als beveiligde deelsom.
- Voer de vervolgstappen in deze vaste volgorde uit:
  1. verbeter eerst de Meijendel-database op basis van de reeds ontvangen
     openbare en beveiligde NDFF-velden, het NDFF-woordenboek en de overige
     officiële documentatie;
  2. bepaal daarna per protocol en entiteit precies welke informatie nog
     ontbreekt en vraag uitsluitend die informatie gericht aan NDFF;
  3. beoordeel pas na het NDFF-antwoord of een nieuwe, minimale vraag aan een
     of meer bronhouders noodzakelijk is.
- Afgerond op 14 september 2026: de reeds geleverde, niet-ruimtelijke metadata
  uit ticket 58679 is gekoppeld aan 14.420 openbare records in
  `Meijendel.ndff_open_leveringsverrijking`. De live-audit telt 14.420 unieke
  koppelingen, nul verweesde sleutels en nul ongeldige aantalsintervallen.
- Vraag NDFF in de volgende stap uitsluitend gericht:
  1. welke dataset-, onderzoek-, opname-, bezoek- of sessie-entiteiten voor de
     betreffende waarnemingen bestaan en exporteerbaar zijn;
  2. hoe de verkorte velden `sessionid`, `datm_dkkng` en `opp_dkkng` precies
     moeten worden gelezen en waarom ze in ticket 58679 nul of leeg zijn;
  3. waarom de exacte leveringsgeometrie bij 1.828 gekoppelde records afwijkt
     terwijl de openbare vlag `vervaagd=0` is;
  4. of hetzelfde rijkere, niet-ruimtelijke gegevensmodel voor alle relevante
     niet-vogelwaarnemingen uit 1950-2025 kan worden geleverd.
  Vraag niet opnieuw naar informatie die al in het openbare NDFF-woordenboek
  of de ontvangen bestanden staat.
- Volg de opnieuw verzonden verzoeken per ontvanger onder
  [Open informatieverzoeken](#open-informatieverzoeken). De ingetrokken
  verzoeken van 13 september 2026 zijn afgesloten.

- Als na het NDFF-antwoord toch broninformatie nodig blijft, bepaal dan per
  protocol de kleinst noodzakelijke opvraag. Vraag alleen om de concrete
  sleutels of velden die niet uit de database, de NDFF-leveringen of officiële
  documentatie kunnen worden afgeleid. Mogelijke onderdelen zijn stabiele
  telobject-ID's en geometrieversies, uitgevoerde bezoeken, complete resultaten
  waaruit niet-detecties kunnen worden afgeleid, gegevens die
  protocolgeldigheid bepalen en methodewijzigingen. Vraag geplande of
  uitgevallen bezoeken, apparatuur en andere metadata alleen wanneer het
  gekozen analysemodel die werkelijk nodig heeft.
- Leg de gereconstrueerde native surveystructuur vast en koppel die daarna geversioneerd
  aan SOVON-plots. Splits routes of gebieden niet over plots zonder
  sectiegeometrie én sectie-inspanning. Houd per protocol een eigen
  reconstructieversie en onzekerheidsstatus bij.
- Onderzoek de herkomst van de 163 PQ-risicorecords met status
  `niet_beoordeelbaar`; de 162 exacte PQ-dubbels blijven uitgesloten als
  zelfstandige NDFF-evidentie. Behandel de provinciale PQ-reeks in de
  life-database altijd als oorspronkelijke, gezaghebbende bron en NDFF-PQ
  uitsluitend als secundaire QA-bron; gebruik NDFF-PQ nooit als aanvulling of
  vervanging, ongeacht de overlapstatus.
- Voeg aan iedere latere NDFF-analyse een verplichte controletabel toe met
  aantallen per PQ-status, uitgesloten records en beslisregelversie. Alleen
  `onafhankelijk` en `niet_van_toepassing` mogen alleen zelfstandig meetellen
  als het record geen PQ-bronrecord is.
- Behoud uitsluitend de beveiligde levering en drie veilige views afgescheiden
  in `Meijendel_ndff_secure`; openbare bronregistraties horen in `Meijendel`.
  Het localhost-only Shiny-login-path is ingericht en getest; verleen geen
  bredere rechten op het beveiligde schema.
- De veilige hotspotanalyse per SOVON-plot en vijf tijdvakken is lokaal
  uitgevoerd. Beoordeel de zes meerbronnen-signalen in 2015-2025 inhoudelijk op
  karakteristieke duinsoorten en koppel pas daarna een geversioneerde beheerlaag.
  Houd iedere ecologische kaart gekoppeld aan de brondekkingskaart en gebruik
  NDFF-verandering uitsluitend als registratiecontext, niet als trend.

### Wintertellingen — geparkeerde vervolgstappen

- Punt 7 (geparkeerd): laat de technische indeling `water_wetland` versus
  `overige_vogels` en de ecologische interpretatie van de 220 soorten door een
  soortenexpert nalopen voordat deze indeling opnieuw voor analyse of presentatie
  wordt gebruikt. De indeling is geen dashboardfilter meer en beïnvloedt de
  geldigheid van nullen niet.
- Punt 8 (geparkeerd): vergelijk gevalideerde lokale soortindices met passende
  landelijke Sovon-reeksen en werk pas daarna verklaringen of een publieksartikel
  bij. Bouw tot die beoordeling geen samengestelde wintervogelindicator en voer
  geen causale beheer-, recreatie-, habitat- of klimaatanalyse uit.

### Functionele vogelgroepen — fase E afgerond

Fase C is technisch afgerond: 954 classificaties voor alle 159
territoriumhoudende broedvogels, binaire en gewogen
lidmaatschappen, soortgebonden rationale/provenance, strikte en inclusieve
drempelvarianten en leave-one-species-out-minimumstatus zijn vastgelegd.

- De zes soortenlijsten, inclusief Zaadeters, zijn inhoudelijk geaccordeerd en lokaal aangesloten op
  dashboard, Shiny en website-output. Legacy blijft daarnaast beschikbaar.
- Houd luchtfoerageerders uitsluitend exploratief en vermeld bij de
  bodem-insectengroep altijd de drempelgevoeligheid.
- Voer bij iedere wijziging van traits, groepsregels of TRIM-soortselectie de
  binaire, gewogen, leave-one-species-out- en beide paritychecks opnieuw uit.
- De productiepublicatie is uitgevoerd via de verplichte Meijendel- en
  VWG_M-preflights; vervolgwijzigingen blijven dezelfde release- en
  paritycontroles doorlopen.
- Behoud `F-Mud`, de zeven afwijkende soortnamen en de dubbele legacytypering als
  zichtbare legacykwaliteitsissues; corrigeer ze alleen gecontroleerd en zonder
  historische data stilzwijgend te herschrijven.

- De vijf nieuwe soortenlijsten en beide wegingen zijn lokaal uitgewerkt in
  [Functionele vogelgroepen](docs/FUNCTIONELE_VOGELGROEPEN_UITBREIDING.md).
  De drie clusters, dichtheden en TRIM-uitvoer over 1958–2025 zijn getest.
  Publicatie van de samenhangende wijziging in Meijendel en VWG_M wacht op
  afzonderlijk akkoord. Viseters blijft in TRIM exploratief. De brugbare
  selectie telt vier soorten en krijgt de status geen groepsindicator.

### TRIM-bootstrap — voorbereid; productie wacht op complete cijfers 2026

- De nieuwe 50-herhalingenpilot over alle 156 soorten uit 1958–2025 is
  afgerond. Zie `trim/bootstrap/pilot_2025_50_20261102/README.md` en
  `PER_SOORT.md`: binnen de 70 oorspronkelijke lange trends halen 48
  soorten 50/50, 4 halen 48–49/50 en 18 blijven onder 48/50.
  Alle 86 soorten zonder oorspronkelijke lange trend blijven zichtbaar.
- Afgerond op 3 november: de 45 nulperioden voor 40 soorten uit 1958–2025
  zijn beveiligd en de vier-soortenvergelijking is uitgevoerd. De oorspronkelijke
  jaarindices blijven behouden. Zie `trim/bootstrap/zero_policy_20261103/README.md`.
- Afgerond: de aanvullende proef met willekeurige kaveleffecten, dezelfde
  vier soorten en 50 trekkingen over 1958–2025. Alleen Koolmees haalt A–D;
  volledige testdekking is voor alle vier bereikt. Zie
  `trim/bootstrap/random_kavel_20261103/README.md`.
- Afgerond: vaste begin/eindmaat en aparte intervaldiagnostiek op alle 156
  soorten over 1958–2025 met dezelfde 50 trekkingen. 33 soorten zijn
  kandidaat voor 500-intervalvalidatie; twee alleen voor uitvalonderzoek.
  De overige 121 blijven met reden zichtbaar. Zie
  `trim/bootstrap/endpoint_all_2025_50_20261103/README.md`.
- Afgerond: 500-validatie voor alle 156 soorten. 28 hebben 500/500
  uitkomsten; negen schatbare baselines kennen uitval. Geen definitieve
  marges vrijgegeven. Zie `trim/bootstrap/endpoint_2025_500_20261103/README.md`.
- Afgerond: controle op relevante vensterjaren en herbeoordeling van dezelfde
  500 trekkingen voor alle 156 soorten. 32 complete soorten, vijf met uitval,
  119 zonder vaste lange baseline. Zie
  `trim/bootstrap/endpoint_2025_500_window_check_20261103/README.md`.
- Afgerond: 2.000-validatie voor 32 soorten met bron 1958–2025: 29 volledig,
  vier numeriek stabiel bij beide controles en drie met uitval. Voor alle
  156 soorten zijn ook eigen perioden en jaarindices op 500 beoordeeld.
  Zie `trim/bootstrap/species_2025_2000_20261103/README.md`.
- Voor gebruik als formele onzekerheidsmarge resteert dekkingstoetsing en
  beoordeling van bronsteun, venster- en modelgevoeligheid. Geen automatische
  vervolgtrekkingen of formele vrijgave. De 2026-productieroute blijft apart.
- Groepsbootstrap is in deze soortenpilot niet uitgevoerd. De gezamenlijke
  uitval en vaste samenstelling vragen een afzonderlijke beoordeling;
  de eerdere groepspilot en haar beperkingen blijven historisch bewaard.

- Maak na ontvangst en inhoudelijke validatie van broedseizoen 2026 een verse
  dump en analysecache rechtstreeks uit de levende lokale MySQL-database. De
  dump van 8 oktober 2026 bevat wel de gevalideerde vogelcache 1958–2025, maar
  mist de later vereiste tabel `maatregel_plot_jaar_registratie` en kan daarom
  de volledige dashboard-/Shiny-regressie niet meer dragen.
- Herijk dan aantallen, de 52-clusterlineage, de primaire 33-plotbrugset, de
  strikte 20-plotset, de huidige 68 formele soortkandidaten, de huidige 33 vaste
  groepssoorten en alle groepsdefinities. Deze aantallen gelden voor 1958–2025
  en worden niet automatisch op 1958–2026 overgenomen.
- Draai na dat methodische besluit en de herijking eerst opnieuw 50
  pilotreplicaties. Start 500 alleen wanneer iedere beoogde formele schatter in
  die pilot minimaal 95% berekenbaar is én de nulrand-/intervalbehandeling
  en gezamenlijke groepsuitval zijn beoordeeld.
- Draai daarna lokaal minimaal 2.000 replicaties over 1958–2026; verhoog alleen
  tot maximaal 5.000 wanneer de intervalstabiliteitsregel dat vraagt. Gebruik
  NAS of VPS pas na een afzonderlijke read-only capaciteitsproef en expliciet
  akkoord. Productiegezondheid en normale NAS-taken gaan altijd voor.
- Activeer de canonieke onzekerheids-CSV's pas wanneer minimaal 95% van de
  replicaties per gepubliceerde schatter geldig is, de bron- en codehashes
  overeenkomen en alle pariteits- en presentatietests groen zijn. Vraag daarna
  afzonderlijk akkoord voor VPS-publicatie.

- Archiefmodule afronden: aparte uploadpagina, `.doc`-support, PDF-/documentindexering, full-text search, categoriepagina's, uploadrechten vanaf bestuurslidniveau en duidelijke foutafhandeling.
- Verifiëren dat archiefdocumenten doorzoekbaar zijn na upload en na herindexering.
- Archiefupload testen met grote bestanden tot 100 MB.
- Nieuws/CMS na de wijzigingen van 2026-06-30 nog handmatig end-to-end testen met ingelogde redacteur: concept maken, afbeelding uploaden, preview controleren, publiceren, en resultaat controleren op startpagina, `/nieuws/index.asp` en detailpagina.
- Leden/contentbeheer na de wijzigingen van 2026-06-30 handmatig end-to-end testen met een gewoon niveau-1 telleraccount: ledenpagina met actuele kavels/routes controleren, Contentbeheer openen, alleen `Kavels` zien, alleen eigen kavel(s) zien, kaveltekst wijzigen/publiceren en publieke kavelpagina controleren.
- Ingelogde CMS-test uitvoeren voor `Contentbeheer > Vaste Pagina's > Groepen > Vogelrichtlijn`: concept opslaan, preview controleren, publiceren en publieke pagina controleren.
- Mobiel/tablet visueel controleren of de kopknoppen `Beschrijving`, `Voorkomen` en `Kenmerken` bruikbaar blijven bij lange soortnamen.

## Productie en beheer

- De automatische lokale Shiny-cachebouw, deterministische dump, afgesloten
  gatewaylog, hervatting, timeouts en rollbackstatus zijn op 21 september 2026
  via schone `main` geactiveerd. Productiecommit
  `891ca4e9bd51a2d9bfd825a733c79bb61473b4ee` meldde `SQL_CACHE=TRUE`; publieke
  rooktest, gatewayopruiming en verse bare-metalback-up waren groen.
- Container-CVE's blijven wekelijks monitoren. De remediatie van 18 augustus
  2026 is afgerond: beide MySQL-images en de minimale Shiny-runtime zijn 0
  `CRITICAL`/0 `HIGH`. Blijf nieuwe kandidaten vóór activering exact scannen en
  doorloop opnieuw de geïsoleerde test, preflight en rooktest.
- Bij elke functionele wijziging `handleiding_beheer.md` en auditlogging bijwerken waar relevant.
- Bij verzoeken om wijzigingen aan `app.vwg-m.nl` of de VPS-site: lokaal aanpassen, committen, naar de VPS deployen en productie verifiëren.
- Bij brede deploys controleren dat `app/static/uploads/cms` op de VPS behouden blijft; dit is runtime-uploaddata en mag niet door een schone rsync worden verwijderd.
- Na iedere toekomstige Caddy- of DNS-wijziging de configuratie en volledige
  multi-hostrooktest voor `www.vwg-m.nl`, `vwg-m.nl` en `app.vwg-m.nl`
  opnieuw valideren. De DNS-cutover zelf is afgerond.
- NAS-pullscript later bijwerken als de NAS-kopie expliciet de nieuwe canonieke SQL-check moet afdwingen.
- De restoreprocedure is op 5 september 2026 volledig groen getest op een lege,
  tijdelijke externe VPS. Herhaal dit voortaan periodiek en na materiële
  wijzigingen aan back-upformaat, databaseversies of herstelcode.
- De geteste herstelverbeteringen zijn op 5 september via de normale
  VWG_M-productiepreflight uitgerold als commit
  `0377210908cf70f38dcbacbc50a3d13b1a2ecde8`. Alle 754 tests en acht
  finance-integratietests slaagden zonder skips; de aansluitende verse
  bare-metalback-up is 2.743.074.285 bytes groot en heeft SHA-256
  `7d66ad014fd12d7be74d0fc517be009380bf28c9b550aa3acbd58fdbeb47f133`.
  De handmatig gestarte NAS-pull is daarna inclusief forced read-only
  sleutelproef, checksum en volledige inhoudscontrole groen afgerond; alleen de
  bekende niet-blokkerende lokale `pg_restore`-versiewaarschuwing bleef staan.
- Archief/OCR-service en timer pas als productie-actief beschouwen nadat installatie, rechten, logging en herindexering op de VPS expliciet zijn gecontroleerd.

## Datamigratie

- Legacy-pagina's gefaseerd per pagina omzetten naar bewerkbare CMS-pagina's.
- Postgres verder leidend maken voor leden, kavels, routes en tellerkoppelingen vanaf 2026.
- Historische kavel-/tellerdata uit `meijendel.sql` en lokale MySQL blijven controleren tegen Postgres; gebruik in `VWG_M` eerst `website/vwg-m-linux-app/scripts/check_teller_migration_readiness.py`.
- Kavelbezetting via de website-CSV lokaal verwerken met `scripts/apply_website_kavelbezetting.py`; gebruik voor lopende jaren eerst de diff-route en pas `apply`/`diff-apply` uitvoeren nadat de CSV en het SQL-plan zijn gecontroleerd.

## Kwaliteit

- Smoke-tests blijven uitbreiden voor ledenroutes, archief, CMS, dashboard, SQL, Shiny en host-aliases.
- Voorkom dat dashboard, Shiny of grafiekoutputs divergeren van dezelfde dashboardbron.
- Rond wijzigingen af met relevante verificatie en commit ze daarna standaard in Git.

## Open informatieverzoeken

Registreer bij verzending elk uitgaand Meijendel-informatieverzoek per persoon
of organisatie, met onderwerp, datum en open actie. Zet een persoonlijke
herinnering na 28 dagen in iCloud **Agenda**, of op de
met Ton afgesproken datum. Controleer op die datum de verzonden mail, reacties
en leveringen. Werk bij een vervolgbericht de bestaande taak en herinnering
bij. Verwijder afgeronde opvolging uit deze lijst. Ton beslist over verzending
van rappels.

Stand 17 december 2026. Ontvangen en verzonden Thunderbird-mail, inclusief het afzonderlijke archief 2026, is gecontroleerd over 1 oktober–17 december. Geen rappels verstuurd. De beoordeling van de verstreken controles was gepland voor **18 december 2026 om 09.00 uur** in iCloud **Agenda**. Leg de uitkomst per onderwerp vast zodra die bekend is. Telefoongesprekken zijn niet uit mail af te leiden.

| Persoon of organisatie | Laatste uitgaande mail | Open opvolging |
| --- | --- | --- |
| Zodion Zoogdieronderzoek Nederland / Petra Verburg | 16 november | **18 december 2026 om 09.00 uur**, gezamenlijke opvolgbeoordeling. Mailcontrole 17 december: geen inhoudelijk antwoord na de automatische afwezigheid van 16 november gevonden. Het verzoek is niet urgent. De belherinnering stond in iCloud op 7 december om 11.00 uur, niet meer op 30 november; de antwoordcontrole was 14 december om 09.00 uur. Stel met Ton vast of telefonisch contact plaatsvond en bepaal daarna de vervolgstap; geen automatisch rappel. |
| RAVON / Rolf van Leeningen | 7 oktober | **18 december 2026 om 09.00 uur**, gezamenlijke opvolgbeoordeling. Rolf zoekt gegevens uit verschillende bronnen; Ton meldde op 7 oktober dat er geen harde deadline is. Na dat antwoord en Tons reactie is bij de mailcontrole van 17 december geen verdere reactie of levering gevonden. De controle van 7 december is hiermee uitgevoerd; Ton bepaalt of verdere opvolging zinvol is. |
| Staatsbosbeheer / Alex Zuijdervliet | 12 november | **18 december 2026 om 09.00 uur**, gezamenlijke opvolgbeoordeling. Alex meldde op 12 november dat een collega pas in december naar de florakartering 2002–2008 kon kijken; Ton accepteerde dit. Bij de mailcontrole van 17 december geen latere reactie of levering gevonden. De reactiecontrole van 10 december is uitgevoerd; geen levering als toegezegd op een specifieke dag aanmerken. |
| Haags Gemeentearchief / Michael Mellema | 2 december; eerder antwoord 24 november | **4 januari 2027 om 09.15 uur.** Controleer beide vragen: inzage in twintig inventarisnummers uit archief 0395-01 en de op 2 december gevraagde inmeetkaarten, veldschetsen of nummerlijsten van permanente vegetatieproefvlakken uit 1952–1953, of een verwijzing naar de archiefhouder. Michael gaf op 24 november nog geen inzagetermijn en adviseerde begin 2027 contact. Mailcontrole 17 december: geen later antwoord of levering gevonden. iCloud bevat beide vragen; Ton bepaalt de vervolgstap. |
| Sovon / Lara Marx en Vincent de Boer | 2 december: nadere afstemming met Michiel; eerder dank aan Vincent op 1 december | **18 december 2026 om 09.00 uur**, gezamenlijke opvolgbeoordeling. De mailcontrole voor het verstreken moment van 4 december om 10.25 uur is op 17 december uitgevoerd. Vincent bevestigde de BMP-grenzen in watervogelinvoer al op 1 december; Ton bedankte en informeerde tellers. Ton zag op 2 december nog een extra lijn bij watervogels, niet bij BMP; dikke lijnen niet gereproduceerd op iPad. Michiel gebruikt iPhone 15 en bevestigde op 3 december geen effect op registraties. Geen latere oplossing of bevestigde download 2025/2026 aangetroffen. Vergelijk eerst beschikbare grenzen/afbeeldingen en controleer de download voordat een extern vervolg wordt voorgesteld. Geen rappel. |

## Externe ecologiebronnen na fase 1 en 2

- [x] **De Vlinderstichting — antwoord Gerdien Bos over libellenprotocol
  `07.001`, 20 november 2026.** De NDFF-export bevat 4.960 positieve
  waarnemingsregels uit 1950–2008 met EIS-bron-ID. De Vlinderstichting
  heeft geen aanvullende bronadministratie. De export maakt het onderscheid
  tussen losse waarnemingen en inventarisaties niet mogelijk. De opvolging
  is afgerond en de agendaherinnering van 25 november is verwijderd.
- [x] **De Vlinderstichting — ruimtelijke en eerste trendtoets, 16 november
  2026.** De routekaart en 8.714 dagvlinderjaarcijfers zijn vergeleken met de
  actuele Meijendel-grens en de elf NDFF-routefamilies. Elf van de zeventien
  telobjecten liggen binnen het basisgebied; negen zijn kandidaten voor
  routegebonden trends tot en met 2025. Zie het
  [bronregister](docs/MEIJENDEL_BRONREGISTER.md).
- [x] **De Vlinderstichting — geselecteerde kaartlocaties, 17 november 2026.**
  De 11 door Ton gekozen dagvlinderlocaties en 11 libellenlocaties staan nu
  met 218 primaire RD-kaartcomponenten in `Meijendel.vlinders_dag_*` en
  `libellen_*`. Pan van Persijn (230) en alle andere niet-geselecteerde
  locaties zijn uitgesloten. De vier oorspronkelijke bestanden zijn ongewijzigd
  op T7 bewaard. De locatie-import telt niet als extra waarneming; afzonderlijke
  NDFF-regels zijn nog niet aan de primaire telobjecten gekoppeld.
- [x] **De Vlinderstichting — jaargegevens voor de 22 geolokaliseerde objecten,
  17 november 2026.** In de levende database staan voor elf dagvlinderobjecten
  195 routejaren met 3.020 bezoeken en 7.409 oorspronkelijke
  soortcodejaarcijfers (waaronder 2.710 expliciete jaarlijkse nullen). `ntell`
  staat per soortcodejaar; 2026 is voorlopig. Voor elf libellenobjecten staan
  69 locatiejaren met 628 bezoeken, zonder soortresultaten of nullen. De andere
  CSV toont bij die libellenjaren een vlindertotaal van nul, ook wanneer er
  bezoeken waren. Alle andere 23 objecten zijn buiten de levende database
  gebleven. De geïmporteerde rijen zijn regel voor regel met de selectie uit
  Toves CSV's vergeleken. Op dat importmoment waren afzonderlijke
  NDFF-waarnemingen nog niet aan deze primaire jaarcijfers gekoppeld.
- [x] **Openbare NDFF-vlinders en -libellen fysiek onder de soortgroep,
  17 november 2026.** De 225.065 dag-, nacht- en microvlinderrecords zijn
  naar `vlinders_waarneming` verhuisd en de 32.325 libellenrecords naar
  `libellen_waarneming`, zonder tweede biologische kopie. De stabiele
  NDFF-identiteit, bestaande beoordelingen en afscherming van 61 beveiligde
  vlindertegenhangers zijn behouden. Koppelingen met primaire routejaren
  hebben een afzonderlijke bewijsstatus; Voorlinden-familie 7 (2.219 records)
  is aannemelijk gekoppeld aan de historische route 1764, maar heeft geen
  Tove-routejaar. De overige 492.444 NDFF-records blijven in
  `ndff_open_waarneming`; samen zijn 810.830 openbare records bereikbaar.
  De oude ID-indexen zijn pas na pariteits- en afnemercontrole verwijderd.
  Een zware SQL-export, cachebouw en VPS-publicatie vallen buiten deze taak.
- [ ] **Primaire taxongroep voor 28 reeds aanwezige NDFF-regels beoordelen.**
  Het gaat om acht korstmos/schimmelnamen met dubbel bronlabel; zij zijn via
  het centrale taxonregister bereikbaar, maar hebben nog geen gekozen
  `taxon_groepen`-indeling. De groepsinventarisatie toont ze afzonderlijk,
  zodat zij in de tussentijd niet uit aantallen verdwijnen. De migratie van
  vlinders en libellen heeft deze situatie niet veroorzaakt.
- [x] **De Vlinderstichting — weergavenaam van route 638, 17 november 2026.**
  De 19 lijnstukken liggen in Kijfhoek en Bierlap, niet in Hertenkamp M105.
  Gebruik op kaarten en bij ruimtelijke analyses ‘Bierlap – dagvlinderroute
  638’; behoud ‘Hertenkamp (Meijendel)’ uitsluitend als oorspronkelijke
  bronnaam. Code 4439 blijft de afzonderlijke telling van Groot dikkopje.
  De naamcorrectie is op 17 november om 16.25 uur al aan Tove gemeld.
  Stuur hierover geen tweede bericht.
- [ ] **De Vlinderstichting / Tove — antwoord op de reeds verzonden dankmail.**
  Ton bedankte Tove op **17 november 2026 om 16.25 uur**, meldde de
  naamcorrectie van route 638 en vroeg naar Voorlindenroute 1764 en de
  betekenis van het nuljaarcijfer voor Groot dikkopje op route 4439 in 2025
  (één bezoek, 33 exemplaren). Deze vragen hoeven niet opnieuw te worden
  opgesteld. De oorspronkelijke vierbestandenlevering van 16 november is
  afgehandeld. Bij de mailcontrole van 17 december is geen later antwoord
  of aanvullende soortspecifieke nachtvlinder-/libellenlevering gevonden.
  **18 december 2026 om 09.00 uur:** beoordeel met Ton de verdere opvolging
  tijdens het gezamenlijke iCloud-controlepunt; geen automatisch rappel.
- [ ] **De Vlinderstichting — resterende toetsen vóór formele soorttrends en
  NDFF-recordkoppeling.**
  Bevestig voor Vallei Meijendel en Bierlap dat de slechts als punten getoonde
  telobjecten daadwerkelijk geheel binnen het basisgebied zijn gevolgd.
  De soortidentiteit van alle 57 codes is eenduidig vastgesteld via 36
  basiscodes en 36 Nederlandse namen; de koppeltabel staat op T7. Voor de
  17 soorten met meerdere codes blijft de precieze betekenis van iedere
  codevariant open. Analyseer voorlopig per broncode en tel de 2.745
  telobject-jaar-soortcombinaties met parallelle codes niet automatisch op.
  Zoek pas bij een analyse die één soortjaarcijfer vereist naar een
  aantoonbare codebetekenis; leg dan de kleinste resterende vraag voor.
  Beoordeel de 426 jaarcijferregels met één of twee relevante tellingen op
  de negen Meijendel-trendkandidaten, bevestig de routemapping met NDFF
  voor de aannemelijke gevallen en leg het voorkomen van dubbeltelling vast.
  Controleer gebruiksrechten vóór extern gebruik. Lege combinaties zijn
  onbekend; neem 2026 pas op na bevestiging dat dit teljaar definitief is.
  De op 16 november aangekondigde navraag naar soortspecifieke nachtvlinder-
  en libellengegevens is nog niet door een aanvullende levering beantwoord
  in de op 17 december gecontroleerde mail; zie het opvolgpunt hierboven.

- [ ] **Dunea — historische luchtfoto’s en vegetatiekaarten bespreken bij de gezamenlijke bijeenkomst van de drie vogelwerkgroepen.**
  Maarten Werink antwoordde op **17 december 2026 om 11.27 uur** op het
  verzoek van 26 oktober. Amy van Nobelen staat in cc. Hij stelt voor te
  wachten op de voorgenomen samenwerking in analyse van vogeldata door de
  drie werkgroepen. Geen levering, concrete leverdatum of expliciete
  toezegging van toegang; ook geen expliciete afwijzing.
  De reactiecontrole van 10 december is hiermee afgehandeld.
  Bespreek bij de nog te plannen gezamenlijke bijeenkomst de toegang tot
  de bestaande foto- en kaartbestanden en een concrete vervolgstap.
  De dagelijkse Codex-opvolging bewaakt bekendwording van de datum en brengt
  dit antwoord opnieuw onder Tons aandacht bij de planning, een week vóór
  de bijeenkomst en op de dag zelf. Het voorbereidende overleg van
  11 januari is niet automatisch die gezamenlijke bijeenkomst.
  De iCloud-controle van 17 december vond nog geen gezamenlijke afspraak;
  zodra die bekend is, blijft dit een expliciet agendapunt.
  Geen nieuw verzoek of rappel versturen.
- [ ] **Provincie Zuid-Holland — originele luchtfoto’s van Meijendel.**
  **18 december 2026 om 09.00 uur**, gezamenlijke opvolgbeoordeling in iCloud.
  Het verzoek aan Team Geo-informatie van 15 november betreft heel Meijendel
  in 2003 en eventuele andere beschikbare jaren. Mailcontrole 17 december:
  alleen de ontvangstbevestiging van 15 november gevonden, geen inhoudelijk
  antwoord of levering. De eerdere ToDo-datum 30 november liep achter op
  de naar 15 december om 11.00 uur verplaatste iCloud-controle; die
  mailcontrole is nu uitgevoerd. Ton bepaalt de vervolgstap; niets versturen.
  Leg bij levering dekking, bronbestanden en gebruiksrechten vast.
- [ ] **Lansu model 1 — lokale toets.** Eva leverde het originele zevenbandscheckpoint, de drie tegelverdelingen en de documentatie op 17 december 2026. Het informatieverzoek is beantwoord. De voorbewerking is vergeleken met vijf bruikbare openbare referentie-uitsneden en het LGN2019-masker is gecontroleerd. De L1-run voor 2020 is op 18 december 2026 uitgevoerd op M13s, M13, M14, M15 en M16. De directe vergelijking met Eva’s openbare 2020-kaart is afgerond: 99,28% dezelfde klasse op 94,40% van de proefdekking. Gebruik voor de pilot haar bestaande veldtoets als onderbouwing van het model. De uitbreiding naar alle 53 Natura 2000-kavels is gereed. Van de punten die ook op Eva’s kaart afleesbaar zijn, heeft 99,11% dezelfde klasse. De modelkaarten voor 2022, 2023 en 2025 zijn berekend, inclusief registratie van hergebruik van AHN5 en controle van de opnamedata per kavel. 2020 is definitief als reproductiekaart. De 2024-kaart en tweede 2025-hoogtevariant zijn berekend. De blinde eindtoets voor 2022–2025 is voorbereid met 468 vakken in 53 kavels. De onafhankelijke kaartvergelijking 2022 geeft 53,91% overeenstemming op 764,02 ha. De indicatieve beeldcontrole van 16 vakken per jaar is uitgevoerd. De PQ-koppeling (224 opnamen, 10 indicatieve kandidaten) en de numerieke RGB/CIR- en hoogtecontrole van alle 468 vakken per jaar zijn uitgevoerd. Alle 1.872 RGB/CIR-beeldparen zijn door Codex beoordeeld. De brede herkenning is overwegend goed bij voldoende dekking, maar de hoogteproxy wijst op verwarring tussen gras, struweel en zand; alle 26 herkenbare watervakken per jaar missen minimaal 80% modeldekking. Dekkingsdiagnose en bijtrainingsproef over alle vier jaren afgerond: ontbrekende hoogte verklaart vrijwel alle wateruitval; met origineel L1 en aangepast invoerherstel 33/36 waterreferenties herkend. Op 386 ruimtelijk gescheiden proxytoetsen stijgt de overeenkomst na bijtraining van 356 naar 365, maar de indicatieve 2020-behoudtoets daalt van 86,22% naar 84,18%. Vier gebiedskaarten met hoogteherstel berekend: elk 1.637,80 ha; 100/104 waterreferenties correct. Tweede bijtraining verbetert gras maar verslechtert struweel en loofbomen op de 2020-toets; kandidaat niet toegepast. Uitgebreide referentieproef: 224 PQ-opnamen onderzocht, vier strenge proxylabels; 1.250 homogene Sandra-vakken. Textuurmodel 233/256 tegenover L1 189/256; L1-bijtraining 194 naar 201 op 249 gedekte 2022-vakken. Geen afzonderlijke klassevalidatie voor 2024/2025 en geen visueel bevestigde brede veranderingen in het toetsbare panel. Vier 10m-textuurkaarten berekend en vergeleken met L1. Gras beter herkenbaar, bomen vooral in 2024 slechter; meer fijne klassewisselingen in 2024–2025. Combinatie gras-bomen op 1.542,04 ha geeft 639/696 proxyovereenkomsten tegenover L1 571/696 en textuur 563/696, en minder klassewisselingen. Kavelonzekerheid voor 1.272 klasse-jaarcombinaties en 954 klasse-periodecombinaties berekend; 28 richtingen robuust binnen modelbereik. Gerichte visuele toets 54 vakken, drie indicatieve vegetatietoenames, vier onbeslist door afwijkend 2025-beeldproduct. 2025-diagnose bevestigt wolken/nevel in actuele PDOK-zomerlaag. Voorzorgsmasker 54,29 ha, gemeenschappelijke dekking 52,61 ha geraakt; klassewisseling 235,42 naar 217,63 ha. Bladrijke alternatieve bronfoto’s van 13 mei 2025 gevonden en gedownload (drie RGB/CIR-paren); indicatieve dekking van alle vijf wolkenzones. Orthorectificatie en herberekening zes getroffen kavels gereed; 63,09 ha voorzorgsgebied volledig vervangen, 32,08 ha klassewijziging. Brede beeldtoets 32/33 vergelijkbare vakken; onafhankelijke zevenklasse- en veranderingstoets blijft open. Tijdreeks 2020–2025 berekend op 1.526,34 ha na uitsluiting extra nevelgebied M10-12-76. Waterafname en boomtoename richtingvast binnen modelbereik; 40 gerichte beeldparen, 63 PQ-herhaalparen en vier hoogtevarianten onderzocht. Geen klasse temporeel definitief vrijgegeven. Integrale vrijgave voor alle categorieën per jaar afgesproken. Hoogteharmonisatie en vier nieuwe zes-landschapsklassemodellen getoetst, 46 kaartvarianten; hoogtebron veroorzaakt grote classificatieverschillen en geen integraal betere variant aangetoond. Meerjarige proef 28 december: herberekend AHN4/5 verkregen (128 tegels), 240 beelden beoordeeld, 18 optische kandidaatkaarten 2016–2025. Integrale validatie blijft open. Houtstructuurproef: 60 houtige proxylabels, ruimtelijke context, objectsegmentatie, zesklassekaarten, temporele stabilisering en historische RGB/grijsproef uitgevoerd. Echte houttoenames worden bij sterke stabilisering gemist; geen integrale vrijgave. Voorjaars-RGB 2022–2025, acht extra PQ-trainingslabels en vier modellen getoetst op 242 gescheiden Sandra-vakken. Beste combinatie 218/242, gelijk aan zomer plus hoogte. Geen integrale verbetering; naaldboomoppervlakte blijft instabiel. Kroonreferentieproef: 47 LGN-kandidaten, 29 behouden, 80 trainings- en 36 toetsvoorbeelden uit 2020–2024; optisch 17 naar 20/36, voorjaarssplitsing 15/16 op vier locaties, jaaruitlaat 11/16. Gebiedsoppervlakten blijven modelafhankelijk; geen vrijgave. Beeldharmonisatie op 15 stabiele proxytrainingslocaties en temporele remming getoetst, 60 kaarten. Geen integrale verbetering; sterke remming mist houttoenames. Twaalf nieuwe geblindeerde locaties voor beoordeling voorbereid; eerste drie reacties op twee locaties verwerkt (één indicatieve loofboomreferentie, één gemengde locatie met plaatsingsonzekerheid). Tien locaties wachten nog op beoordeling. De PDOK-overzichtstoets 2016–2026 toont alleen in 2025 duidelijke wolken boven de duinen. De vier kaarten blijven voorlopig. Database-invoer is uitgesteld. De levering en proefbestanden staan op T7 onder Meijendel data/Landbedekking.
- [ ] **Lansu model 1 — bladrijke luchtfoto’s 2026.** Controleer bij PDOK
  en Beeldmateriaal Nederland of de definitieve zomerproducten op 25 cm
  voor zowel RGB als CIR over alle 55 Meijendel-kavels zijn gepubliceerd.
  Stand 15 november 2026: PDOK vermeldt voor de zomer alleen Quick Ortho
  RGB, zonder definitieve 25 cm RGB- of CIR-laag. Op T7 staan twee
  bladloze 2026-uitsneden. Bewaar bij beschikbaarheid de twee
  definitieve beeldproducten per opnamejaar met opnamedata, bron en SHA-256.
- Wacht de door Provincie Zuid-Holland en CBS gecontroleerde versie van het
  vegetatiemeetnet af. Ingrid de Vries verwachtte de nieuwe levering met
  niet meer actieve PQ's rond eind 2026; dit is geen bevestigde leverdatum.
  Ton controleert op **4 januari 2027 om 09.00 uur** of Ingrid heeft gereageerd
  of geleverd, samen met de habitatkaart T1. De herinnering staat in iCloud
  **Agenda**.
  Vergelijk haar na ontvangst met de huidige provinciale reeks van 254 PQ's,
  2.007 opnamen en 53.122 taxonregels uit 1981–2025, vooral op PQ-identiteit,
  opnamejaren, coördinaten, soortnamen en bedekking. Pas daarna besluiten over
  vervanging en herberekening; vraag NDFF nu niet om een tweede PQ-bronversie.
- Ontvang de gevalideerde habitatkaart T1 voor Meijendel zodra de provincie
  haar kan delen. Ingrid acht december 2026 mogelijk; de kaart is nog niet
  geleverd. Controleer dan eerst versie, begrenzing en aansluiting op T0.
  Ton controleert dit op **4 januari 2027 om 09.00 uur**, samen met het
  vegetatiemeetnet (iCloud **Agenda**). Beoordeel dan met Ton of een korte
  herinnering passend is als na december geen bericht of levering is ontvangen.
- Georeferenceer de 18 EIS-bijenproefvlakken pas wanneer een betrouwbare
  digitale begrenzing of voldoende controlepunten beschikbaar zijn; importeer
  daarna de gecontroleerde soortenmatrices uit 2019, 2021 en 2023.
- Zoek een betrouwbare digitale vertaling van Pan 17.1, Pan 26.1.1, K10, G15
  en G21 voordat de aquatische soortenresultaten uit 1974–1975 naar
  `Meijendel` worden gepromoveerd.
- Koppel de GBIF-biometrie niet aan VRS Meijendel op basis van `NL19`; daarvoor
  is een record- of stationsleutel naar Trektellen-site 403 nodig.
- Zoek voor de 41 droge-duinvegetatieplots de oorspronkelijke plotcodes,
  coördinaten en opnametabellen. De publicatiekaart en LVD-selectie zijn daarvoor
  onvoldoende.
  Stephan Hennekens (WUR) antwoordde op **7 december 2026** op Tons
  webformulier van 4 december en verwees naar Maarten Werink/Dunea.
  Zijn verwijzing is geen bevestiging van daadwerkelijke beschikbaarheid.
  **14 januari 2027 om 09.00 uur:** beoordeel eerst bestaande lokale bronnen,
  de archiefvraag van 2 december en de Dunea-correspondentie; bepaal daarna
  met Ton of een gerichte vervolgstap nodig is. De bestaande iCloud-afspraak
  is hiervoor gecorrigeerd. Geen WUR-rappel; geen nieuw verzoek versturen.
  Zie [het bronregister](docs/MEIJENDEL_BRONREGISTER.md) voor de kandidaatbronnen en de uitgevoerde historische koppelcontroles van 6–18 december 2026.
- Behandel 13.169 LVD-resultaten met exacte of waarschijnlijke provinciale
  PQ-overlap niet als onafhankelijke tweede waarneming. Mogelijke NDFF-overlap
  blijft zichtbaar, maar vormt zonder gedeelde bron-ID geen automatische
  ontdubbeling.


### Afgeronde verdieping op 2 november 2026

De uitvoerafronding in `rtrim::totals()` beïnvloedt de brug; de modelinvoer
wordt niet afgerond. Bij Witte Kwikstaart resteert met ongeronde totalen
8,21% modelverschil; bij Veldleeuwerik blijven sterke imputatie- en
plotgevoeligheid. De exacte kans op verlies van alle positieve
navensterplots voor Witte Kwikstaart is 4,3182%. De 47/50 toont niet aan
dat een grotere run onder 95% blijft, maar de nulrand kan niet worden
weggelaten uit de onzekerheidsverdeling. De 95%-geldigheidsgrens alleen
is daarom geen voldoende publicatiecriterium. Geen productiefunctie of
selectie gewijzigd. Vervolg: ongeronde totalen met een regressietest
aansluiten en een expliciete brug-/intervalpoort voor onvoldoende
kalibratie-informatie uitwerken; incidentele soorten zichtbaar behouden.
Bewijs: `trim/bootstrap/bridge_zero_20261102/sensitivity/README.md`.


### 2 november 2026 — langere brugvensters afgerond

Voor de 33 onderzochte soorten zijn drie, vijf, zeven en tien jaar
vergeleken. Vijf jaar (1979–1983/1986–1990) is de aanbevolen volgende
kandidaat, met drie jaar als referentie; geen nieuwe standaard is
geactiveerd. Bij Witte Kwikstaart daalt de nulvensterkans van 4,318%
naar 1,519%; Veldleeuwerik blijft imputatie-/plotgevoelig. Zeven en tien
jaar veroorzaken nieuwe uitval in het jaarlijkse hulpmodel.

De 33 zijn geen algemene beperking voor de bootstrap per soort. Nog
nodig: ongeronde uitlezing, vensterconfiguratie en uitval/randbehandeling;
beoordeling van het volledige soortenbestand; voor de afgesproken
2026-run definitieve bronvalidatie/import plus verse gevalideerde
bronbasis; daarna reproduceerbaarheidsproef, 50-pilot en zo verantwoord
500 en minimaal 2.000. De drie overgenomen afspraken staan in
`DECISIONS.md`. Bewijs en volledige startvoorwaarden staan in
`trim/bootstrap/bridge_zero_20261102/long_windows/README.md`.


Aanvullende conclusie bij de venstervergelijking: de verlaging van de kans op een volledig nulvenster geldt voor de expliciete venstermethode. Het huidige jaarlijkse hulpmodel vereist positieve informatie in ieder afzonderlijk jaar. Voor Witte Kwikstaart blijft in 1986 één dragende bronplot over; bij het vijfjaarsvenster heeft Veldleeuwerik hetzelfde probleem in 1989. De uitvalkans van het jaarlijkse hulpmodel is voor beide soorten daardoor minstens 36,256% onder het bestaande trekkingsontwerp. Alleen langere vensters instellen is dus geen oplossing voor die jaarmodellen. De aanbevolen volgende proef is de afzonderlijke venstermethode met vijf jaar, niet het zonder meer vervangen van drie door vijf in de huidige standaard.


## 2 november 2026 — soortenpilot met gegevens tot en met 2025 afgerond

De ontwikkelpilot met de historische cache 1958–2025 is afgerond voor alle 156 soorten, met 50 gezamenlijke gestratificeerde trekkingen van 52 kavelgeschiedenissen en één lokale worker. De experimentele vijfjaarsbrug 1979–1983/1986–1990 is vergeleken met de driejaarsbrug 1981–1983/1986–1988. Van de 70 soorten met een oorspronkelijke lange trend hebben er 48 een berekenbare uitkomst in alle 50 herhalingen, 4 in 48 of 49 en 18 in minder dan 48. De overige 86 soorten blijven zichtbaar met afzonderlijke modelperioden en uitvalredenen. Veldleeuwerik haalt 31/50 bij vijf jaar en 31/50 bij drie jaar; Witte Kwikstaart 49/50 en 48/50. Een berekenbare brug voorkomt niet dat een nuljaar in de hoofdindex de gekozen logaritmische lange trend blokkeert. Vijftig herhalingen en spreiding over alleen eindige uitkomsten leveren geen formele 95%-marge. Er is geen groepsselectie of nieuwe productiestandaard vastgesteld. De resultaten en beperkingen per soort staan in trim/bootstrap/pilot_2025_50_20261102/README.md, PER_SOORT.md en per_soort.csv. Geen 500/2.000-run of publicatie; de definitieve 2026-route blijft afhankelijk van gevalideerde 2026-gegevens.


## 2 november 2026 — nuljaren in de soortindex beoordeeld

In de historische ontwikkelbron 1958–2025 bevatten 45 van de 228 geslaagde periodemodellen echte nuljaartotalen: 21 vóór 1984 en 24 vanaf 1984, verdeeld over veertig soorten. De gebruikte rtrim-versie 2.3.1 behandelt zulke totalen in overall() bij de logberekening feitelijk als één; de huidige contractfunctie geeft deze 45 overall-trenduitkomsten toch het etiket formeel. Een gecontroleerde schaalproef bevestigt dat de berekende relatieve helling daardoor van de rekeneenheid kan afhangen. Deze 45 trenduitkomsten vragen herbeoordeling; de tellingen, periodemodellen en jaarindices zijn daarmee niet automatisch ongeldig. Echte nullen blijven behouden en ontbrekende waarden blijven apart. Een nulvriendelijke, verkennende samenvatting van dezelfde 50 trekkingen maakt binnen de 70 oorspronkelijke lange trends meer soorten volledig berekenbaar (60 in plaats van 48), maar verandert de trendmaat; dit is geen gekozen vervanger. Advies: eerst de nulbehandeling bij de 45 overall-uitkomsten beveiligen, daarna een gerichte inhoudelijke vergelijking van een passend telmodel en een nulvriendelijke samenvatting uitvoeren. Geen model-, gegevens-, uitvoerstatus- of publicatiewijziging is hiermee uitgevoerd. Details en controles: trim/bootstrap/pilot_2025_50_20261102/main_index_zeros/README.md.


## 3 november 2026 — nuljarenbeleid uitgevoerd vóór invoer van 2026

Voor de historische ontwikkelbron 1958–2025 is de gedeelde overall-berekening beveiligd tegen de impliciete nul→één-vervanging. Van de 228 geslaagde periodemodellen behouden 183 formele inferentie; 45 perioden voor 40 soorten krijgen nuljaartotaal_herbeoordelen zonder helling, interval, p-waarde of trendklasse. Dezelfde correctie is aangebracht in de twee historische hoofdtrendtabellen. Tellingen, beide jaarindexbestanden, modelkeuzen, brugfactoren en soortselecties zijn behouden. Veldleeuwerik, Torenvalk, Tapuit en Koolmees zijn vergeleken met dezelfde 50 trekkingen en directe telmodellen met lineaire tijd en een beperkte tijdsspline. De lineaire telmodellen leveren respectievelijk 50, 49, 50 en 50 berekenbare uitkomsten; de spline 50, 49, 48 en 50. Twee niet volledig geoptimaliseerde Tapuit-berekeningen zijn afgekeurd. De trendpercentages verschillen per rekenwijze en de toets met achtergehouden jaarblokken heeft in geen van de acht soort-perioden volledige dekking. Er is daarom geen algemene vervanger of geforceerde positieve jaarindex ingesteld. De 2026-cijfers, MySQL, dump/cache, dashboard en VPS zijn niet gewijzigd. Een algemene 500/2.000-run is niet gestart; de methodische vraag wordt niet door meer herhalingen opgelost. Uitvoering, controles en figuren staan in trim/bootstrap/zero_policy_20261103/README.md.


## 3 november 2026 — vier-soortenproef met gedeelde kavelinformatie

Voor de bewaarde Meijendel-ontwikkelbron 1958–2025 zijn Veldleeuwerik, Torenvalk, Tapuit en Koolmees onderzocht met 52 kavelclusters en exact dezelfde 50 gestratificeerde trekkingen. De criteria zijn vóór de modelberekeningen afzonderlijk vastgelegd in commit c3fc5dfb. Een quasi-Poisson-model met tijdsspline en willekeurige kaveleffecten behoudt alle getelde nullen en levert voor alle vier soorten een volledige toets met achtergehouden jaarblokken. Berekenbare lange trends: respectievelijk 50/50, 49/50, 45/50 en 50/50. Alleen Koolmees haalt alle criteria voor berekenbaarheid, testdekking, voorspelkwaliteit en gevoeligheid. Veldleeuwerik en Torenvalk falen op voorspelkwaliteit en tijdsvorm/dekking; Tapuit op berekenbaarheid en kaveldekking. De driejaarsbrug blijft bij alle vier binnen de gekozen marge. Vijftig trekkingen leveren geen formele 95%-intervallen; onbekende kaveljaren blijven modelverwachtingen. Dit is geen vrijgave voor alle 156 soorten of vervanging van de hoofdindex. De bronstatussen voor Meijendel, Meijendel_bronnen en overige kandidaatbronnen veranderen niet. Geen 2026-invoer, database-, cache- of productiewijziging. Uitwerking: trim/bootstrap/random_kavel_20261103/README.md.


## 3 november 2026 — nulvriendelijke helling en begin/eindverandering vergeleken

Voor vier soorten uit de bewaarde Meijendel-ontwikkelbron 1958–2025 zijn de bestaande nulvriendelijke indexhelling en begin/eindverandering vergeleken met exact dezelfde 50 trekkingen van 52 kavelclusters. De criteria en vaste vensters 1958–1962/2021–2025 zijn vooraf gecommit als 58a093ba. Veldleeuwerik, Torenvalk, Tapuit en Koolmees leveren respectievelijk 50/50, 49/50, 50/50 en 50/50 berekenbare uitkomsten. De nulvriendelijke uitgangshellingen zijn −4,57%, −2,75%, −4,13% en +2,29% per jaar; de netto begin/eindveranderingen −93,02%, −90,72%, −99,65% en +710,67%. Vooral Tapuit en Koolmees laten zien dat de twee maten verschillende grootheden samenvatten. Bij Veldleeuwerik geeft trekking 11 een tegengestelde richting tussen beide maten; Torenvalk-trekking 28 blijft zonder schatbare brug. Drie- en zevenjaarsvensters geven dezelfde uitgangsrichting, met variatie in omvang. De vergelijking tussen 17 historische kavels en het volledige netwerk verandert de kavelpopulatie en is daarom geen zelfstandige afkeurtest. Advies: beschrijf de lange verandering met vaste begin/eindvensters naast de volledige jaarreeks en afzonderlijke perioden; geen nieuwe algemene methode ingesteld. Vijftig trekkingen leveren geen formele 95%-marges. Geen vogeltelmodel opnieuw geschat en geen wijziging van brondata, database, 2026, cache of productie. De overige bronstatussen in Meijendel, Meijendel_bronnen en kandidaatbronnen blijven gelijk. Bewijs: trim/bootstrap/index_summary_20261103/README.md.


## 3 november 2026 — alle 156 soorten beoordeeld voor de begin/eindmaat

De gekozen begin/eindmaat vergelijkt de gemiddelde index van 1958–1962 met 2021–2025 in de bewaarde Meijendel-ontwikkelbron 1958–2025. Alle 156 soorten en dezelfde 50 trekkingen van 52 kavelgeschiedenissen zijn verwerkt. Criteria en poorten zijn vooraf gecommit als b2d45c6a. Er zijn 37 schatbare uitgangsveranderingen: 33 soorten halen 50/50 geldige uitkomsten en zijn kandidaat voor een 500-intervalvalidatie; Torenvalk en Witte Kwikstaart halen 49/50 en krijgen alleen uitvalonderzoek; Wintertaling 35/50 en Ransuil 34/50 blijven geblokkeerd door bruguitval. Bij 45 andere soorten ontbreken beginindexjaren in de bestaande modeljaarselectie, bij 11 een schatbare brug; bij 63 zijn niet beide benodigde perioden schatbaar (42 hebben één periode, 21 geen). Dit betekent geen verwijdering van soorten of ontbrekende brontellingen. Vijf kandidaten hebben hoogstens één positieve eindvensterkavel; bij zes soorten wisselt de richting tussen drie-, vijf- en zevenjaarsvensters. De aparte 2025-intervalroute weigert banden uit alleen eindige subsets en schijnzekere constante verdelingen. Alle formele 95%-kolommen blijven leeg; een 500-validatie is nog niet uitgevoerd en bewijst geen intervaldekking. Jaarindices, afzonderlijke perioden, bronstatussen van overige gegevens in Meijendel/Meijendel_bronnen en kandidaatbronnen blijven behouden. Geen nieuwe modellen, bruggen, database-, cache-, 2026- of productiewijziging. Alle soortresultaten en beperkingen staan in trim/bootstrap/endpoint_all_2025_50_20261103/README.md en PER_SOORT.md.


## 3 november 2026 — 500-validatie van de vaste begin/eindmaat

Alle 156 soorten uit de bewaarde Meijendel-ontwikkelbron 1958–2025 zijn verwerkt met 500 gestratificeerde trekkingen van 52 kavelgeschiedenissen. De primaire maat blijft de indexverandering tussen gemiddeld 1958–1962 en 2021–2025, met dezelfde experimentele vijfjaarsbrug. De criteria zijn vooraf vastgelegd in commit 936915e9. Er zijn 28 soorten met 500/500 geldige uitkomsten, negen met een schatbare baseline en uitval, en 119 zonder schatbare baseline voor deze vaste lange maat. Alle soorten blijven zichtbaar. Vijf van de eerdere 33 complete kandidaten tonen nu uitval. Negen soort-trekkinggevallen missen twaalf modelindexjaren 1984/1985 doordat na het filteren van volledig nulgetelde kavels geen modelcellen voor die jaren overblijven; de getelde nullen staan wel in de bron. Deze jaren liggen buiten doel- en brugvensters, maar de afgesproken volledigheidspoort blijft toegepast. Bij 375→500 voldoen drie soorten aan de grensstabiliteitsregel; bij beide opeenvolgende controles geen. Een 2.000-vervolgvalidatie is volgens de rekenpoort mogelijk voor 28 soorten, maar vóór een algemene run wordt een afzonderlijke beoordeling van de 1984/1985-volledigheidseis geadviseerd. Nulgrens, schaarse bronsteun en venstergevoeligheid blijven beperkingen. Geen formele 95%-marges vrijgegeven en geen 2.000-run gestart. De batchtijd was circa 3 uur en 6 minuten, met nul batchfouten en één lokale worker. Geen database-, export/cache-, 2026- of productiewijziging. Overige bronstatussen in Meijendel, Meijendel_bronnen en kandidaatbronnen blijven gelijk. Bewijs: trim/bootstrap/endpoint_2025_500_20261103/README.md en PER_SOORT.md.


## 3 november 2026 — 500 herbeoordeeld op gebruikte vensterjaren

Voor de bewaarde Meijendel-ontwikkelbron 1958–2025 zijn alle 156 soorten herbeoordeeld met dezelfde 500 trekkingen van 52 kavelgeschiedenissen. Criteria vooraf gecommit: f238f144. De controle vereist complete, eindige niet-negatieve indices in begin-, eind- en vijfjaarsbrugvensters, plus twee bruikbare periodemodellen en een positieve brug. Overige indexjaarproblemen blijven afzonderlijk zichtbaar en blokkeren deze maat niet. Negen soort-trekkinggevallen met twaalf ontbrekende indexjaren 1984/1985 worden zo bruikbaar zonder indices aan te vullen. Er zijn nu 32 soorten met 500/500 geldige niet-constante uitkomsten (voorheen 28), vijf met een schatbare baseline en uitval, en 119 zonder schatbare baseline voor de vaste lange maat. Dodaars, Slobeend, Kuifeend en Rietgors worden kandidaat; Veldleeuwerik haalt 497/500, Wintertaling 333/500 en houdt samen met Torenvalk, Ransuil en Witte Kwikstaart uitval. Alle eerder geldige waarden, baselines en drawhashes blijven gelijk. Bij 375→500 voldoen 3 van de 32 kandidaten aan de grensstabiliteitsregel, bij beide opeenvolgende controles 0. Advies: een afgebakende 2.000-validatie kan voor deze 32 soorten; voor de overige 124 lost meer trekken de blokkade niet op. Nulgrens, beperkte bronsteun, venstergevoeligheid, model-/brugaannamen en onbekende 95%-dekking blijven beperkingen. Geen formele marges of jaarlijkse/periode-intervallen vrijgegeven. Geen nieuwe modelfits, trekkingen, 2026-invoer, database-, export/cache- of productiewijziging. Overige bronnen in Meijendel, Meijendel_bronnen en kandidaatbronnen zijn opnieuw op wijziging getoetst; hun toelating en status blijven gelijk. Bewijs: trim/bootstrap/endpoint_2025_500_window_check_20261103/README.md, PER_SOORT.md en vergelijkingstabellen.


## 3 november 2026 — 2.000-validatie en eigen periode- en jaarindexbeoordeling

Voor alle 156 soorten uit de bewaarde Meijendel-ontwikkelbron 1958–2025 is de onzekerheidsbeoordeling vastgelegd. Criteria vooraf:e7f68940. Voor 32 soorten zijn de bestaande 500 trekkingen met 1500 uitgebreid tot 2000, met dezelfde 52 kavelclusters; 29 hebben 2000/2000 geldige niet-constante uitkomsten, 4 halen beide grensstabiliteitscontroles en 3 hebben uitval zonder band. Voor de overige 124 blijft de lange beoordeling op 500 staan: vijf met uitval en 119 zonder lange baseline. Alle 156 hebben daarnaast een zelfstandige beoordeling met 500 trekkingen voor 312 afzonderlijke perioden en 10608 kalenderposities. Binnen de 119 hebben 56 soorten twee,42 één en 21 geen bruikbaar baselinemodel; 149 eigen periodeveranderingen zijn schatbaar; 73 daarvan en 2420 jaarindices krijgen een volledige diagnostische band. Jaarindices gebruiken een vast referentiejaar per eigen modelperiode; ontbrekend of nul referentiejaar blijft ongedefinieerd, vaste 100 en constante verdelingen krijgen geen schijnmarge. 22670 succesvolle postperiodemodellen zijn alleen hersteld omdat bruguitval hun zelfstandige index in de opgeslagen uitvoer had gewist; dezelfde trekkingen/modeljaren/configuraties en periodehellingen zijn gecontroleerd. Eerste 500 en beschermde bronuitvoer blijven behouden. Eigen periodeveranderingen zijn netto tussen eerste/laatste vijf bevroren modeljaren, geen jaarlijkse overall-trend. Jaarbanden zijn puntgewijs. Alle banden blijven diagnostisch; geen formele 95%-vrijgave. Beperkte bronsteun, vensterkeuze, model-/brugaannamen en onbekende dekking blijven per soort vermeld. Geen 2026-invoer, database-, dump/cache- of productiewijziging; overige bronnen in Meijendel,Meijendel_bronnen en kandidaatbronnen behouden hun status. Bewijs:trim/bootstrap/species_2025_2000_20261103/README.md,PER_SOORT.md en soort-/periode-/jaarCSV’s.


## 4 november 2026 — zelfstandige perioden en jaarindices uitgebreid

Alle 156 soorten uit de bewaarde ontwikkelbron 1958–2025 blijven zichtbaar: 312 perioden en 10.608 kalenderposities. Van 89 soorten zijn 141 zelfstandige perioden van 500 tot 2.000 trekkingen uitgebreid; de overige 171 perioden van alle soorten behouden de oorspronkelijke 500-beoordeling. Na uitbreiding hebben 134 van de 141 perioden een volledige niet-constante diagnostische band, waarvan 14 beide stabiliteitscontroles halen. Bij de jaarindices zijn 4365 diagnostische banden beschikbaar, waarvan 222 beide controles halen. Er gingen 258 eerdere periode-/jaarbanden verloren door uitval of een niet bruikbare verdeling; deze worden niet met succesvolle subsets gerepareerd. Er kwamen 0 diagnostische jaar-/periodebanden bij.

Voorafcriteria: `32123615`. De oorspronkelijke 500 matrices zijn exact behouden; 300 nieuwe batches met IDs 501–2000 zijn gecontroleerd. Alle bandgrenzen en stabiliteitsvlaggen zijn onafhankelijk nagerekend. Geen formele 95%-vrijgave, gelijktijdige jaarband of nieuwe lange-trendmarge. Bronsteun, referentiejaarproblemen, modelaanvulling en uitval blijven per soort vermeld. Zie `trim/bootstrap/periods_2025_2000_20261104/README.md`, `PER_SOORT.md` en de volledige CSV’s.

De nieuwe uitvoer is aangesloten op hetzelfde lokale bootstrapblok voor website, dashboard en Shiny. De kandidaat bindt component-runidentiteiten, broncontext en checksums van invoer en consumenten. Tons vaste afspraak over integrale voorbereiding voor één latere 2026-actualisering is in beide repo-AGENTS en geheugen vastgelegd. Officiële 2026-validatie, verse bronproducten, schattergebonden intervalvrijgave, gezamenlijke releasecontroles en expliciet publicatieakkoord blijven poorten. Geen database-, export/cache-, groeps- of VPS-wijziging.


## 5 november 2026 — T7-controle TRIM-startscripts

Afgerond: de drie opgegeven TRIM-startscripts controleren vóór uitvoermapaanmaak
mount en fysiek pad via `scripts/check_trim_t7_output.py`. De worker begrenst
ook het doorgestuurde batchdoel en weigert een onbekende backend vóór aanmaak.
De regressies staan in `scripts/test_trim_t7_output.py`. Historische uitvoer,
brondata, databases en productie zijn niet opnieuw opgebouwd of gewijzigd.
Het proefregister op T7 bewaart het testbewijs; de registerplicht blijft onderdeel
van de voorbereiding van iedere nieuwe proef. Zie de README-sectie T7-uitvoer.


## 5 november 2026 — aanvullende T7-scriptcontrole

Afgerond: overige lokale R-proefingangen, native releaseproeven, lokale
proefpakketten, GIS-proefschema's en tijdelijke bouw-/testopslag zijn aan de
projectbrede T7-controle gekoppeld. Proefdatabasecreatie stopt vóór mutatie
wanneer de echte datamap buiten T7 ligt. Historische resultaten en canonieke
brondata zijn niet herberekend. Scope, tests en de concrete beperking van lokale
Docker Desktop-imagebouw: `../VWG_Project/T7_SCRIPTCONTROLE.md`.
