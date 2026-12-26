# Voorbereiding Lansu-modeltoets 2020


## Gebiedsrun 2020

Gebruik `lansu_l1_2020.py --gebied` voor de 53 kavels uit de actuele
SOVON-grenslevering en de Natura 2000-selectie. De invoer-GeoJSON is RD New
met per object `naam`, `kavel` en de SOVON-identiteit. De standaardrunner gebruikt de bestaande selectie van vijf proefkavels.

Voor de gebiedsrun komen `--rgb-cir` en `--ahn` uit de vaste T7-bronnen
`Habitat/Luchtfoto’s/2020` en `Habitat/Hoogte_AHN/2020`. De vijf
kaartbladen zijn 30DN2, 30EZ1, 30EZ2, 30GN1 en 30GN2. Gebruik de
uitgebreide LGN2019 WCS-uitsnede op het RD-rooster van 5 m met begrenzing
78000,457000,89000,469000 en voer die in via `lansu_lgn_mask.py`.
De modelvensters zijn ongewijzigd. De nominale AHN-kaartbladgrenzen bepalen
welk kaartblad de overlappende randcellen van GeoTiles uitvoert.

Het kaartproduct met de kavel-CSV en vergelijking met de openbare
2020-kaart staat in `Landbedekking/Resultaten/lansu-L1-2020-gebied-20261218`.

## Vervolgserie 2022, 2023 en 2025

Geef bij de gebiedsrun ook `--jaar 2022`, `--jaar 2023` of
`--jaar 2025` mee. De checkpoint, LGN2019, afstand tot zee,
kavelgeometrie, bandschalen en normalisatiewaarden komen uit dezelfde
keten als de gebiedsrun 2020. In 2022 en 2023 gebruikt de runner de
oorspronkelijke GeoTiles RGB/CIR per jaar en dezelfde vijf AHN5-paren uit
`Habitat/Hoogte_AHN/2022-2023`. In 2025 gebruikt de runner de twee
PDOK-mozaïeken op 25 cm en een AHN6 DSM/DTM-paar. Bouw daarvoor in de
geregistreerde proefmap `ahn6-R.vrt` en `ahn6-M.vrt` uit de oorspronkelijke
kilometerbladen uit `Habitat/Hoogte_AHN/2025-2026`, met nodata −9999, en
geef deze map mee aan `--ahn`. De 2025-pixels worden op de roosters van de
oorspronkelijke kaartbladen gelezen. Een directe vergelijking van
controlevensters met de bron bevestigt dat de pixels bij deze stap
gelijk blijven. De oppervlakte-CSV bewaart ontbrekende foto-invoer,
hoogte-invoer en buiten-LGN afzonderlijk.

De vergelijkingsresultaten in
`Landbedekking/Resultaten/lansu-L1-vervolgserie-20261218` gebruiken
per jaarpaar het snijvlak van geldige modeluitvoer. Bewaar de datum en
versie van zowel de foto's als de hoogtebron per kavel. Een verschuiving
van modelklasse is voorlopig een signaal voor beeldcontrole. Eva's
model is alleen getraind en getoetst op beelden uit 2020.

## Uitgevoerde L1-proef van 18 december 2026

Eva leverde epoch 704 van haar zevenbandsmodel. De run met dit checkpoint
staat op T7 onder `Meijendel data/Landbedekking/Resultaten/lansu-L1-2020-20261218`.
De uitvoer bevat acht rasters, een gezamenlijk QGIS-raster, oppervlakten per
kavel en band- en dekkingscontroles. De vijf kavels beslaan 183,00 ha, waarvan
179,35 ha is geclassificeerd. Onafhankelijke lokale validatie staat open.

Gebruik `bash analyses/broedvogel_vegetatie_power/scripts/run_lansu_l1_2020.sh lansu-L1-2020-YYYYMMDD`
met een nieuwe proefnaam. De runner leest uit `bronnen`, werkt in
`werkbestanden` en schrijft naar `Resultaten`. De oorspronkelijke
reconstructie met LGN2020 hieronder is de vergelijkingsvariant. De L1-run
gebruikt de officiële LGN2019-kaartdienst op 5 m. Uit de klasse-informatie
zijn het masker en de afstand tot zout water gereconstrueerd. De twee
AHN4-banden waren op alle gemeenschappelijke pixels van vijf openbare
referentiekwarten identiek. Eva’s originele afstandsmatrix en de LGN-deeltegels
ontbreken in de levering. RGB, NIR, afstand en maskerranden vertonen gemeten
verschillen. Het lokale leesmij-bestand legt ze vast.

## Uitkomst

De lokale modelinvoer is voorbereid voor vijf aaneengesloten buitenduinplots:
M13s, M13, M14, M15 en M16. Het product bevat 25 volledige modeltegels en de
zeven banden uit de gepubliceerde configuratie van Lansu et al.: rood, groen,
blauw, nabij-infrarood, DSM, kroonhoogte en afstand tot zee. De invoer is nog
geen habitatkaart. De openbare trainingsset en code zijn inmiddels technisch
beproefd, maar de officiële gegevenssplits en modelgewichten ontbreken.
Classificatie begint pas wanneer passende gewichten de technische controle
doorstaan of nadat een afzonderlijk gevalideerd model opnieuw is getraind.

De grote bron- en rasterbestanden staan in de geregistreerde T7-werkmap
`/Volumes/T7 Data/Home_Ton/Proefomgevingen/lansu-modelinvoer-2020-2026-11-13`.
Git bevat alleen de reproduceerbare scripts en deze beslisbeschrijving. Er is
niets naar de levende database, Shiny of de VPS geschreven.

## Pilotselectie

De vijf plots zijn ruimtelijk aaneengesloten en beslaan samen de overgang van
open en lage duinvegetatie naar struweel, met in M14-M16 ook water. De
onafhankelijke kaart van Schmidt-Tauscher, Hager en Van der Hagen uit 2022
laat daardoor in een compact gebied alle voor de eerste toets belangrijke
structuren zien. M66 en M91 vallen vanzelfsprekend buiten de selectie.

| Plot | Open zand | Lage vegetatie | Struik | Bomen en bos | Water |
|---|---:|---:|---:|---:|---:|
| M13s | 5,5% | 51,0% | 36,8% | 6,4% | 0,1% |
| M13 | 11,2% | 59,2% | 24,5% | 4,8% | 0,0% |
| M14 | 7,5% | 42,5% | 24,3% | 10,1% | 11,3% |
| M15 | 15,0% | 51,9% | 21,7% | 3,8% | 4,8% |
| M16 | 19,2% | 34,9% | 21,7% | 10,6% | 9,9% |

De percentages zijn uitsluitend gebruikt om de pilot gevarieerd te kiezen.
Zij zijn geen training of validatie van het Lansu-model.

## Bronnen en voorbewerking

De RGB- en CIR-orthofoto's uit 2020 zijn als originele GeoTIFFs van GeoTiles
opgehaald. Voor de pilot zijn kaartbladen `30EZ1` en `30GN1` nodig. Beide zijn
25 centimeter en staan onder CC BY 4.0. Band 1 van CIR levert nabij-infrarood.

AHN4 levert DSM en DTM op 50 centimeter uit de al gecontroleerde historische
AHN-run van 12 oktober 2026. De waarden zijn met nearest-neighbour op het
25-centimeterrooster gezet. Het modelcontract gebruikt DSM en DSM minus DTM
in centimeters. Binnen de vijf plots bevat DSM voor 93,4% bronwaarden; voor
kroonhoogte is zowel DSM als DTM voor 91,9% aanwezig. De resterende pixels,
vooral water, zijn in de modelinvoer nul. Dat is noodzakelijk omdat de
gepubliceerde datalader iedere pixel normaliseert en geen afzonderlijk
nodatamasker toepast. De oorspronkelijke dekkingsfracties blijven in het
manifest staan.

LGN2020 is op 13 november 2026 van het LGN-team ontvangen. Het landelijke
GeoTIFF heeft 5-meterpixels, EPSG:28992 en een CC BY 4.0-licentie. De
supplementaire tabel S3 van Lansu et al. is eveneens vastgelegd. Daaruit zijn
zonder interpretatieve tussenstap de 25 opgenomen landgebruiksklassen en het
uitsluitingsmasker gereconstrueerd; zout water is klasse 17. De modelband
afstand tot zee is nu rechtstreeks uit deze zoutwaterpixels afgeleid en met
nearest-neighbour naar 25 centimeter gebracht.

Binnen de vijf pilotplots is 98,0% van het oppervlak volgens tabel S3
onderdeel van het studiegebied. De resterende 2,0% bestaat vrijwel geheel uit
wegen en spoorwegen. Vergeleken met de voorlopige BRT-hoogwaterlijn is de
LGN-afstand gemiddeld 11,9 meter kleiner. Het mediane absolute verschil is
13 meter, het 95e percentiel 56 meter en de correlatie 0,997. De BRT-laag was
dus een goede technische benadering, maar wordt voor modelinferentie niet
meer gebruikt.

De supplementaire bijlage noemt `LGN19` met referentiejaar 2019; ontvangen is
LGN2020. De officiële productbeschrijving vermeldt dat LGN2020 LGN2019
actualiseert zonder de natuurclassificatie opnieuw uit te voeren. Voor deze
pilot is LGN2020 daarom passend. Voor exacte reproductie wordt bij ontvangst
van het checkpoint nog gecontroleerd welke LGN-versie bij de gewichten hoort.

## Rastercontract en controle

Het definitieve voorbereidingsraster
`lansu_modelinvoer_2020_m13s_m16_lgn.tif` heeft EPSG:28992, een
resolutie van 25 centimeter en 10.240 bij 10.240 pixels. De begrenzing is
uitgelijnd op 25 modeltegels van 2.048 bij 2.048 pixels. Het GeoTIFF is
305 MB en gebruikt de vaste bandvolgorde uit de configuratie. Alle zeven
banden zijn binnen de vijf pilotplots volledig numeriek gevuld. Het manifest
en het afzonderlijke controlerapport bevatten bronpaden, SHA256-hashes,
bandvolgorde, normalisatiewaarden, klassevolgorde en dekking.

De code bewaakt daarnaast het checkpointcontract. Het ontvangen bestand moet
een eerste convolutie met zeven invoerkanalen en een laatste convolutie met
zeven uitvoerklassen bevatten. De klassevolgorde is `Bare_sand`, `Shrubs`,
`Fresh_water`, `Grass`, `Broadl_trees`, `Needl_trees`, `Other`. Een checkpoint
dat hiervan afwijkt wordt niet uitgevoerd.

## Vervolg na ontvangst van de gewichten

Eerst wordt het checkpoint met `controleer_lansu_checkpoint.py` gelezen en
gehasht. De controle stopt wanneer de eerste of laatste convolutie niet zeven
kanalen bevat. Daarna worden ook de modelvariant en sleutelnamen, de vaste
band- en klassevolgorde, de normalisatiewaarden en de verwachte uitvoervorm
van 1.860 bij 1.860 pixels per invoertegel van 2.048 bij 2.048 pixels vergeleken
met de ontvangen modeldocumentatie. Als Eva Lansu een referentievoorspelling of
controlesom meelevert, moet onze lokale uitvoer daarmee overeenkomen. Ook
wordt vastgesteld of de gewichten met LGN2019 of LGN2020 zijn gebruikt. Pas
daarna volgt inferentie op exact deze 25 tegels. De voorspelling wordt
alleen binnen de vijf pilotplots beoordeeld en vergeleken met de kaart van
2022 en de AHN4-hoogteklassen. Omdat 2022 niet onafhankelijk is van het
beeldmateriaal waarmee die kaart is gemaakt, blijft daarnaast een beperkte
handmatige validatieset nodig. Pas wanneer klassefouten en ruimtelijke
patronen aanvaardbaar zijn, wordt besloten over opschaling naar de overige
Natura 2000-plots en andere beeldjaren.

## Zelf trainen zonder ontvangen gewichten

De volledige openbare Zenodo-set is op 23 november 2026 gecontroleerd. Zij
bevat 440 zevenbands beelden van 2.048 bij 2.048 pixels en 440 gelijknamige
maskers; alle paren zijn compleet. Het bronarchief van 6.552.447.633 bytes
stemt overeen met de gepubliceerde MD5. Op de iMac is de gepubliceerde U-net
met Apple MPS opgebouwd en heeft één echte uitsnede met vier habitatklassen
een volledige trainingsstap doorlopen. De gewichten veranderden. Code,
bestandsindeling, compressie, normalisatie en rekenroute zijn dus technisch
compatibel.

Dit is geen getraind habitatmodel. In de levering ontbreken de door de code
verwachte bestanden `training.csv`, `validation.csv` en `test.csv`. Daardoor
is onbekend welke tegels de auteurs voor training, afstelling en onafhankelijke
toetsing gebruikten. Volledige hertraining zonder die indeling zou een nieuw
modelonderzoek zijn, met een ruimtelijk gescheiden gegevensindeling, passende
GPU en eigen validatie in Meijendel. De kortste route blijft daarom ontvangst
van de oorspronkelijke gewichten. Als die uitblijven, is hertraining wel een
uitvoerbare tweede route, maar niet op grond van deze technische proef alleen.

Brondata, runtime en bewijs staan uitsluitend op T7 in
`Proefomgevingen/lansu-zelftraining-2026-11-23`. De reproduceerbare code staat
in de repository. Er is niets aan de levende database, Shiny of de VPS
gewijzigd.

## Vrijgaveproef 2024 en tweede hoogtevariant 2025

De definitieve reproductiekaart voor 2020 blijft het ijkpunt. De
gebiedsrunner accepteert `--jaar 2024` met AHN5 uit winter 2022/23.
Gebruik voor de tweede 2025-variant `--fotogrammetrisch-dsm` met een
VRT van het fotogrammetrische DSM uit 2025. De bronpunten op 20 cm
worden per RD-cel van 50 cm tot het maximum samengevat, analoog aan
AHN5/6. De AHN6-DTM blijft hetzelfde als in de eerste variant. Alle
andere modelinvoer blijft gelijk. Bewaar de vergelijking per kavel op
de gezamenlijke geldige dekking.

De blinde referentietoets voor 2022–2025 gebruikt de gepaarde vakken
in `Landbedekking/werkbestanden/lansu-vrijgaveproef-20261220/onafhankelijke-toets`.
De modelvarianten blijven voorlopig tot hun afzonderlijke beoordeling.
