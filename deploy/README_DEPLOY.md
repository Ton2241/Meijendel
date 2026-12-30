# Deploy naar VPS

Lees vóór VPS-werk `../docs/vps_productie.md` en de gedeelde canonieke
momentopname in
`/Users/ton/Documents/GitHub/VWG_Project/VPS_PRODUCTIESTATUS.md`.

## Verplichte veilige productielijn

Werk op een taakgerichte branch, maar deploy uitsluitend vanaf `main`. De wijziging moet vóór deploy zijn getest, naar `main` gemerged en gepusht. Lokaal `main` moet schoon zijn en exact gelijklopen met `origin/main`; rechtstreeks deployen vanaf een feature- of fixbranch is verboden.

Het deployscript moet vóór iedere productieaanpassing afdwingen:

- de actieve branch is `main` en de werkboom is schoon;
- lokaal `main` is exact gelijk aan `origin/main`;
- de op de VPS geregistreerde Meijendel-productiecommit bestaat en is een voorouder van de nieuwe commit;
- een exclusieve VPS-deploy-lock voorkomt gelijktijdige of overlappende deploys;
- een dry-run en expliciet manifest tonen alle samenhangende SQL-, R-, Shiny-, dashboard- en CSV-bestanden;
- de huidige productiecontrole is uitgevoerd en afwijkingen zijn verklaard.

Na een Shiny-imagebuild mag herbouwbare Docker-buildcache ontstaan. De log- en
kwetsbaarheidmonitor rapporteert de omvang, ongebruikte images/containers en
trialdatamappen afzonderlijk. Zij verwijdert niets zelf en mag de actieve
MySQL-9.7.1-datamap of de bewust behouden MySQL-9.5-rollback nooit als cache
behandelen.

De toegestane eindsituatie bestaat uit de actieve containers
`meijendel-mysql` en `shiny_meijendel`. Na fase 1B zijn tijdelijk twee exact
aangewezen gestopte rollbacks toegestaan:
`meijendel-mysql-971-uid999-rollback-20260820` voor directe terugkeer en
`meijendel-mysql-95-rollback-20260813T104315Z` voor de oudere versierollback.
Beoordeel hun retentie afzonderlijk; fase 1B verwijdert ze niet. De canonieke
imagetags zijn `vwgm-mysql:9.7.1`, `vwgm-mysql:9.7.1-uid999-rollback`,
`vwgm-mysql:9.5.0-rollback` en
`vwgm-shiny:latest`. Kandidaat-, test-, `previous`- en mislukte containers,
redundante tags, ongebruikte images en herbouwbare taakcache horen na groene
activering niet in de eindsituatie. Controleer exacte targets en mounts en ruim
de tijdens de taak gemaakte artefacten als afsluitstap van dezelfde taak op.
Verwijder een bestaande rollbackcontainer of -datamap alleen na afzonderlijke
expliciete beoordeling.

Voer vóór iedere MySQL-imagewisseling of Shiny-imagebuild en opnieuw op de
kandidaat vóór activering de vaste containercontrole uit:

```sh
cd /Users/ton/Documents/GitHub/VWG_Project
scripts/vulnerability_audit_vps.sh --containers-only
scripts/vulnerability_audit_vps.sh --containers-only --image sha256:VOLLEDIGE_IMAGE_ID
```

De scan gebruikt exacte image-ID's en rapporteert `HIGH` en `CRITICAL` met de
beschikbare fix. Zij past geen image of container aan. Een noodzakelijke fix
wordt afzonderlijk gebouwd, getest en uitsluitend via deze veilige
productielijn geactiveerd.

Een MySQL-image-update is infrastructuuronderhoud en publiceert geen nieuwere
Meijendel-data. De helper bindt de imagebouw voor herleidbaarheid aan de
actuele `main`-commit, maar controleert vóór en na de wijziging dat
`/srv/vwgm/deploy-state/Meijendel.commit` exact ongewijzigd blijft. Alleen een
afzonderlijke, volledig gecontroleerde datadeploy mag die productiestatus
bijwerken.

Deploy bij voorkeur naar een release-directory per commit en activeer die atomisch. Waar dit voor gedeelde Meijendel-data nog niet mogelijk is, moet het manifest volledig zijn en moeten tijdelijke bestanden pas na succesvolle validatie atomisch naar hun definitieve pad worden verplaatst. Deploy geen los gedeeld kernbestand vanuit een andere branch.

Na deploy wacht het script met begrensde retries op Shiny en dashboard, controleert checksums, containerstatus, HTTP-routes en relevante grafiekinhoud, en registreert pas daarna de nieuwe productiecommit. Herstelmodus is alleen toegestaan met expliciete bevestiging wanneer productie al defect is; ancestrycontrole, lock, manifest en volledige groene nacontrole blijven verplicht.

Iedere rsync-verwijdering blokkeert `--apply` standaard. Alleen na expliciete beoordeling kan een deploy met verwijderingen worden gestart met `--apply --yes --allow-delete`. Lokale metadata zoals `.DS_Store` wordt altijd uitgesloten.

## Release-manifest afronden

Een geslaagde deploy en groene nacontrole zijn nog niet het einde van de release. Werk daarna het centrale bestand `/Users/ton/Documents/GitHub/VWG_Project/RELEASE_MANIFEST.yml` bij:

1. lees `/srv/vwgm/deploy-state/VWG_M.commit` en `/srv/vwgm/deploy-state/Meijendel.commit`;
2. controleer dat beide commits voorouders zijn van de respectieve `origin/main`;
3. voeg een nieuwe, onveranderlijke release toe met exact één commit per repository;
4. pas `current_release` aan;
5. valideer YAML en commit/push/merge de wijziging naar `VWG_Project/main`.

Als alleen Meijendel wijzigde, blijft de geregistreerde VWG_M-commit ongewijzigd in de nieuwe release. Een productiedeploy is administratief niet afgerond zolang deze manifeststap ontbreekt.

Als het huidige deployscript een van deze controles nog niet technisch afdwingt, moet die beveiliging eerst worden geïmplementeerd en getest. Voer tot die tijd geen nieuwe productiedeploy uit.



## Uitvoeren

Voor de volledige standaardroutine: database dumpen, afgeleide bestanden opnieuw genereren en daarna deployen:

```sh
cd /Users/ton/Documents/GitHub/Meijendel
MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/update_en_deploy_meijendel.sh
```

Dit script genereert en controleert de lokale output, maar deployt niet meer in dezelfde run. Commit en push de gegenereerde bestanden, merge naar `main` en voer daarna vanaf een schone, actuele `main` eerst de deploy-preflight en vervolgens de bevestigde deploy uit.

Voor alleen deployen van al bijgewerkte lokale bestanden:

```sh
cd /Users/ton/Documents/GitHub/Meijendel
MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/deploy_meijendel_vps.sh
MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/deploy_meijendel_vps.sh --apply --yes
```

Dit ecologische releasepad verwerkt uitsluitend de database `Meijendel`, de
Shiny-cache en de afgeleide dashboards. Een data-only Zotero-update gebruikt
dit script nooit. Gebruik daarvoor het afzonderlijke bronpad, eveneens eerst
als preflight en pas na beoordeling als bevestigde release:

```sh
./deploy/deploy_meijendel_bronnen_vps.sh
./deploy/deploy_meijendel_bronnen_vps.sh --apply --yes
```

De gewone VPS-gebruiker heeft bewust geen rechtstreekse Docker-toegang. Het
deployscript gebruikt daarom uitsluitend de gesloten, hashgebonden actie
`vwgm-admin meijendel-release`: eerst een read-only preflight, daarna bij
`--apply --yes` een databaseback-up, import, inhoudscontrole, Shiny-herstart en
eindcontrole. De root-helper accepteert alleen `preflight` of `apply` plus de
exacte 40-tekencommit. Bij een fout vanaf de database-import wordt de zojuist
gemaakte back-up automatisch teruggezet. Installeer of actualiseer deze actie
via `VWG_Project/scripts/install_vwgm_admin_gateway_vps.sh`; voeg de gebruiker
niet opnieuw toe aan de Docker-groep.

Volledige database-imports beginnen in dezelfde MySQL-sessie met
`SET SESSION sql_log_bin=0`. Daardoor veroorzaakt een vervangende import van de
canonieke iMac-database geen tweede gegevenskopie in de VPS-binlogs; normale
productiewijzigingen blijven wel gelogd. MySQL-containerstarts leggen daarnaast
drie dagen binlogretentie en 512 MiB redo-capaciteit vast.

De eenmalige opslagcorrectie loopt uitsluitend via de gesloten gatewayactie
`vwgm-admin mysql-storage-maintenance verify|apply`. `verify` controleert de
actuele bare-metalback-up, checksum, volledige restorecheck, MySQL 9.7.1,
afwezigheid van replicatie. `apply` stelt de twee runtimewaarden persistent
in en gebruikt `PURGE BINARY LOGS TO` tot het actuele binlog. De vier logische
reserves en beide SQL-kopieën blijven bewaard omdat de inventarisatie geen
betrouwbare, directe gelijkheid aantoonde. De helper verwijdert daarom geen
bestanden en voert geen algemene Docker-opruiming uit.

De lokale runner laat de gatewayuitvoer eerst met modus `0700/0600` landen
onder `/srv/vwgm/deploy-state/gateway-jobs/<operation-id>` en haalt log en
exitstatus pas na voltooiing apart op. `preflight` is standaard begrensd
op 300 seconden (toegestaan 60–900), `apply` op 10.800 seconden
(1.800–14.400) en de TERM→KILL-nalooptijd op 3.600 seconden (600–7.200).
Bij een verbroken verbinding blijven kandidaat en `production.lock` staan.
Haal voor de gemelde 32-teken-operatie-id de uitkomst van dezelfde gatewayjob
op met `GATEWAY_OPERATION_ID=<id>` via `run_gateway_job_vps.sh`; de runner
vraagt dan uitsluitend de bestaande job op. Controleer haar eindstatus en
de productiestand voordat de beheerder de lock en kandidaat vrijgeeft. Timeout na begonnen
import is alleen hersteld als de log zowel `ROLLBACK|` als
`ROLLBACK_STATUS=ready` bevat. Normaal geeft het deployscript de lock pas
vrij na de volledige nacontrole en de registratie van de productiecommit.

De generatie- en archiveringsscripts maken daarnaast een afzonderlijke dump
`meijendel_bronnen.sql`. Die bevat niet-geolokaliseerbare contextdatasets en de
Zotero-literatuurcatalogus. De bron-only release heeft een eigen kandidaat,
back-up, rollback en statusbestand, maar deelt de globale productielock met de
ecologische release. Zij leest, kopieert of herstart geen Shiny- of ecologische
onderdelen. Op de VPS staat de bron-dump alleen als bestand met modus `0600`
onder `/srv/vwgm/data`; er is geen symlink naar web- of Shiny-paden. De
websitegebruiker krijgt uitsluitend `SELECT` op `v_bron_catalogus`,
`v_literatuur_overzicht` en `v_contextdataset_overzicht`, nooit op de ruwe
brontabellen of het hele schema.

### Eerste bron-only productiegang na integratie

Voer dit uitsluitend uit vanaf schone, actuele `main`-checkouts. Eerst wordt de
nieuwe gesloten gateway gecontroleerd en geïnstalleerd:

```sh
VWG_Project/scripts/install_vwgm_admin_gateway_vps.sh
VWG_Project/scripts/install_vwgm_admin_gateway_vps.sh --apply --yes
```

Daarna volgt alleen de bronpreflight. Die herstelt de dump lokaal in een
tijdelijke database, controleert manifest en hashes en toont een rsync-dry-run:

```sh
Meijendel/deploy/deploy_meijendel_bronnen_vps.sh
```

Beoordeel die uitvoer en vraag daarna een afzonderlijke productiegoedkeuring.
Pas na dat nieuwe besluit mag de bronrelease worden uitgevoerd:

```sh
Meijendel/deploy/deploy_meijendel_bronnen_vps.sh --apply --yes
```

De bronrelease schrijft haar status atomair naar
`/srv/vwgm/deploy-state/Meijendel_bronnen.release` en bewaart de voorafgaande
database onder `/srv/vwgm/backups/meijendel-bronnen-mysql/`. Zij importeert de
ecologische database niet en herstart geen Shiny-container. Registreer de
release daarna afzonderlijk in het centrale releasemanifest. Geen van deze
productiecommando's hoort bij de implementatie of lokale verificatie zelf.

Eerste, eenmalige inrichting nadat de werkelijk draaiende productiecommit is vastgesteld en in `main` is geïntegreerd:

```sh
./deploy/deploy_meijendel_vps.sh --initialize-state VOLLEDIGE_GIT_COMMIT --yes
```

Voor het opnieuw installeren van de Caddy-configuratie voor `app.vwg-m.nl`:

```sh
cd /Users/ton/Documents/GitHub/Meijendel
./deploy/deploy_caddy_vps.sh
./deploy/deploy_caddy_vps.sh --apply --yes
```

### Shiny-imageonderhoud

Bij actief VPS-wachtrijbeleid gebruik je de afzonderlijk goedgekeurde fasen
`shiny-prepare` en `shiny-activate` van de
[beheerde imageonderhoudsroute](../../VWG_Project/workflow.md#imageonderhoud-op-de-vps).
De uitvoerder bindt de activering aan de exacte productiekandidaat en zijn
bewijs, controleert de actieve release en herstelketen en behoudt de exacte
vorige container bij een geslaagde wissel. De wijzigende fase draait in een
zelfstandige VPS-systemd-taak. Volg het duurzame eindbewijs via de starter;
bij verbindingsverlies gebruik je de getoonde `--resume TERMINALMAP`-aanroep.
Start dezelfde fase pas opnieuw nadat de bestaande taak en het verbruikte
akkoord zijn beoordeeld. De onderstaande klassieke
uitvoercommando’s zijn uitsluitend van toepassing zonder actief wachtrijbeleid.

Begin in een geïsoleerde Linux-Docker-proefomgeving op T7. Bouw een
`linux/amd64`-kandidaat vanaf de vastgelegde broncommit en controleer
voor de actuele Ubuntu 24.04-reparaties minimaal `apt` en
`libapt-pkg6.0t64` op `2.8.4ubuntu0.1`, `libbrotli1` op
`1.1.0-2ubuntu0.1`, `libc-bin`, `libc6` en `locales` op
`2.39-0ubuntu8.13` en `login` en `passwd` op `1:4.13+dfsg1-4ubuntu3.4`. Leg de versies, de lockcontrole, de HTTP-rooktest en
de scan op dezelfde exacte image-ID vast. Een lokale test met proefdata
leidt bij een apart goedgekeurde VPS-actualisering naar de onderstaande
kandidaatroute en de uitgebreidere localhost-rooktest.

Voor het herbouwen van het Shiny-image geldt dezelfde tweestapswerkwijze:

```sh
./deploy/rebuild_shiny_image_vps.sh
./deploy/rebuild_shiny_image_vps.sh --candidate-only
./deploy/rebuild_shiny_image_vps.sh --candidate-only --apply --yes
./deploy/rebuild_shiny_image_vps.sh --activate-candidate=<volledige-commit> \
  --candidate-image=sha256:<volledige-image-id>
./deploy/rebuild_shiny_image_vps.sh --activate-candidate=<volledige-commit> \
  --candidate-image=sha256:<volledige-image-id> --apply --yes
./deploy/rebuild_shiny_image_vps.sh --apply --yes
```

Gebruik `--candidate-only --apply --yes` voor de verplichte afzonderlijke
productiekandidaat. Deze route vraagt één zichtbare sudo-authenticatie, bouwt
cachevrij op de VPS, scant de exacte image-ID, test packages, runtimebibliotheken,
eerste load, cachehergebruik en Shiny/dashboardpariteit op localhostpoort 3839,
en schrijft een aan commit en image-ID gekoppelde CycloneDX-SBOM en scanbewijs
onder `/srv/vwgm/shiny/evidence/`. De actieve container, `vwgm-shiny:latest` en
het Meijendel-statebestand blijven ongewijzigd. De kandidaattag blijft alleen
staan in afwachting van het afzonderlijke activeringsbesluit; verwijderen of
activeren volgt als eigen gecontroleerde stap, nooit via een algemene prune.
Gebruik voor een al bewezen kandidaat uitsluitend `--activate-candidate` met
de volledige kandidaatcommit en `--candidate-image` met het exacte image-ID.
Deze route valideert de checksums en het kandidaatmanifest opnieuw, blokkeert
als image-, lock- of pakketdefinities intussen zijn gewijzigd en herhaalt scan,
isolatietest en volledige rooktest. De vorige actieve image blijft na een
groene wissel onder één expliciete `vwgm-shiny:rollback-*`-tag beschikbaar;
verwijdering daarvan is een latere, afzonderlijk beoordeelde handeling.

Bereid een kandidaat eerst volledig lokaal voor:

```sh
scripts/build_shiny_image_local.sh
scripts/test_shiny_reproducibility.sh --image vwgm-shiny:phase8-local
```

De lokale build gebruikt standaard `--pull --no-cache`, activeert niets en
maakt naast de kandidaattag een CycloneDX-SBOM. `renv.lock` is canoniek voor
R 4.6.1 en gebruikt uitsluitend de vaste P3M-snapshot
`https://p3m.dev/cran/__linux__/noble/2026-08-18`. Builder en runtime moeten
exact dezelfde 191 lockpackages bevatten; niet-vergrendelde sitepackages
blokkeren de build.

De Shiny-basisimage staat in `deploy/shiny_image/Dockerfile` vast op een
multi-platformdigest. De Dockerfile is multi-stage: de builder bevat de
compilers, headers en `*-dev`-pakketten; de uiteindelijke runtime bevat alleen
de expliciete uitvoerbibliotheken en de gekopieerde R-packages. Beide
site-libraries worden vóór restore of kopiëren geleegd, zodat packages uit de
basisimage de lock niet ongemerkt aanvullen. De
definitietest blokkeert onder meer `linux-libc-dev`, compilers en ontwikkel-
packages in de runtime.

`rebuild_shiny_image_vps.sh` maakt bij beveiligingsonderhoud eerst een
kandidaat met `--pull --no-cache`, scant de exacte resulterende image-ID en
start hem op een
afwijkende localhostpoort met dezelfde read-only mounts. Activeer hem pas na de
package-, ontbrekende-library-, cache- en readinesscontroles. Een kandidaat
met een `CRITICAL`- of `HIGH`-bevinding wordt niet geactiveerd. Bij een fout
na het begin van de wissel zet het script de vorige exacte image-ID automatisch
terug. Houd de vorige image-ID alleen tijdens
de gecontroleerde activering en directe rollbackperiode beschikbaar. Leg het
bewijs daarna vast in scanuitvoer en het release-manifest en verwijder de oude
container, tag en image als zij niet de expliciet aangewezen rollback zijn.

De versievaste MySQL-afgeleiden staan in `deploy/mysql_image/`. Zij werken
Oracle Linux-pakketten bij, maar schakelen de MySQL-repositories tijdens die
update uit. Daardoor blijven server en clients exact 9.7.1 respectievelijk
9.5.0. De niet gebruikte `mysql-shell` wordt verwijderd. `gosu` 1.19 wordt
vanaf commit `6456aaa0f3c854d199d0f037f068eb97515b7513` opnieuw gebouwd met de
digestvaste Go 1.26.9-builder en functioneel getest.

Voor iedere MySQL-kandidaat geldt:

1. bouw vanaf de passende Dockerfile en leg de volledige image-ID vast;
2. scan die ID met `VWG_Project/scripts/vulnerability_audit_vps.sh --image`;
3. test 9.7.1 via een verse logische dump/import, exacte rijtellingen en
   `CHECK TABLE ... EXTENDED` op een afwijkende localhostpoort;
4. test 9.5.0 tegen een tijdelijke fysieke kopie van uitsluitend zijn eigen,
   gestopte 9.5-datamap;
5. voer de wissel onder `/srv/vwgm/deploy-state/production.lock` uit, behoud de
   vorige containers en image-ID's uitsluitend gedurende activering en directe
   rollbackcontrole en draai readiness en de volledige rooktest;
6. wijzig de herstelimage-ID en het centrale release-manifest mee.

De begrensde image-only beveiligingsupdate gebruikt uitsluitend:

```sh
deploy/rebuild_mysql_image_vps.sh
deploy/rebuild_mysql_image_vps.sh --apply --yes
deploy/rebuild_mysql_image_vps.sh --finalize --yes
```

De helper bouwt zonder cache terwijl de MySQL-repositories uitgeschakeld
blijven, scant de exacte kandidaat-ID, voert een logische proefimport met
object-, rij-, schema-, rechten- en `CHECK TABLE EXTENDED`-vergelijking uit en
valideert vóór en na de wissel een volledige herstelback-up. De actieve
UID/GID-1999-datamap blijft ongewijzigd. Na groene rooktest en eindscan blijft
de vorige container gestopt en exact benoemd als rollback, met dezelfde
datamap en een eigen rollbacktag. Verwijder die rollback pas in een
afzonderlijke, expliciet goedgekeurde onderhoudsstap met `--finalize --yes`;
die route herhaalt scan, isolatie-, rook- en back-upcontroles en verwijdert
uitsluitend de ene aangetroffen MySQL-rollback. Een algemene Docker-prune is
verboden.

De duurzame UID-scheiding wordt uitsluitend uitgevoerd met:

```sh
deploy/migrate_mysql_uid_vps.sh
deploy/migrate_mysql_uid_vps.sh --apply --yes
```

Dit script migreert logisch naar een verse UID/GID-1999-datamap, scant de
exacte kandidaat-ID, vergelijkt objecten/rijtellingen/schema/settings/grants,
controleert alle basistabellen en rolt automatisch terug zolang back-up,
Caddy-isolatie, smoke en productie-state niet volledig groen zijn.

Na een groene wissel worden alle in deze taak gemaakte kandidaten en de niet als
rollback aangewezen vorige containers, tags en images exact verwijderd. Toon
daarna `docker ps -a`, `docker images`, `docker system df`, de exacte image-scan,
back-upstatus en de volledige rooktest. Een volgende taak mag niet beginnen met
onverklaarde tijdelijke Docker-artefacten.

Een 9.7-datamap mag nooit met 9.5 worden gestart. Kandidaatdatamappen en
testcontainers zijn tijdelijk; actieve en rollbackdatamappen worden niet
opgeruimd als onderdeel van imageonderhoud.

Als het script geen uitvoerrechten heeft:

```sh
chmod +x /Users/ton/Documents/GitHub/Meijendel/deploy/update_en_deploy_meijendel.sh
chmod +x /Users/ton/Documents/GitHub/Meijendel/deploy/deploy_meijendel_vps.sh
chmod +x /Users/ton/Documents/GitHub/Meijendel/deploy/deploy_caddy_vps.sh
```

Daarna opnieuw:

```sh
cd /Users/ton/Documents/GitHub/Meijendel
MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/deploy_meijendel_vps.sh
```

## Controle na afloop

Het script toont aan het einde zelf:

- checksums van de SQL op Shiny en `www`
- containerstatus via `docker ps`
- SQL-cache-status, bijvoorbeeld `SQL cache: from_cache=TRUE ...`

Handmatig controleren kan met:

```sh
ssh -i ~/.ssh/vwgm_spectraip_ed25519 ton@45.87.43.90
docker ps
curl -I http://127.0.0.1:3838/
```

## Wat wordt bijgewerkt

Het script uploadt alleen gewijzigde bestanden met `rsync --checksum` en werkt deze VPS-onderdelen bij:

- canonieke SQL met de veilige koppeltabel `tellers` (`id`, `tellercode`) en zonder historische `pwa_*`-objecten: `/srv/vwgm/data/meijendel.sql`
- exportmanifest `/srv/vwgm/data/meijendel.sql.manifest`;
- vooraf lokaal gebouwde inhoudsgebonden Shiny-cache plus actief cachemanifest
  onder `/srv/vwgm/shiny/shiny_meijendel/app_cache/`;
- compatibiliteitspaden voor Shiny, dashboard en FastAPI zijn symlinks naar de canonieke SQL:
  - `/srv/vwgm/shiny/meijendel.sql`
  - `/srv/vwgm/www/meijendel.sql`
  - `/srv/vwgm/vwg-m-linux-app/data/meijendel.sql`
- Shiny-app: `/srv/vwgm/shiny/shiny_meijendel/`
- gedeelde R-code: `/srv/vwgm/shiny/R/`
- HTML-dashboard: `/srv/vwgm/www/bmp_meijendel_index.html`
- compacte, aan dezelfde SQL-hash gebonden browserdataset:
  `/srv/vwgm/www/bmp_meijendel_data.json` met
  `/srv/vwgm/www/bmp_meijendel_data.json.manifest`;
- browserloader: `/srv/vwgm/www/bmp_meijendel_data_loader.js`; het dashboard
  haalt `meijendel.sql` niet meer in de browser op en ontleedt die dump daar
  ook niet meer;
- dashboard-outputmappen:
  - `/srv/vwgm/www/output_ecologische_groepen/`
  - `/srv/vwgm/www/trim/soorten/` (137 hoofdsoorten over 1958–2025, inclusief formele periodetrends)
  - `/srv/vwgm/www/trim/sandra/` (110 bruikbare Sandra-modelreeksen over 1997–2022 en beschrijvende groepsuitvoer)
  - `/srv/vwgm/www/trim_msi_evg/`
  - `/srv/vwgm/www/wintertellingen/` (alle canonieke wintersoorten, protocolmatrix, gevalideerde indices, beschrijvende reeksen, dekking en besluitstatus)
- vooraf gegenereerde websitegrafieken voor Groepen:
  - `/srv/vwgm/www/groepen_grafieken/gam_dashboard_groepen.csv`
  - `/srv/vwgm/www/groepen_grafieken/groep_soorten.csv`
  - `/srv/vwgm/www/groepen_grafieken/groep_dichtheid.csv`

Daarna voert het script op de VPS uit:

- een gedateerde back-up van de bestaande MySQL-database `meijendel` onder `/srv/vwgm/backups/meijendel-mysql/`;
- import van de gefilterde canonieke SQL in container `meijendel-mysql`, gevolgd door controles op de PQ-tabellen, publieke vegetatieview en historische geometrie; bij import- of validatiefout wordt de zojuist gemaakte databaseback-up automatisch hersteld;
- Shiny `app_cache` behouden en schrijfbaar mounten; alleen de actieve en
  direct voorafgaande inhoudsgebonden cache bewaren
- Shiny-container `shiny_meijendel` na vervanging van de canonieke SQL geforceerd
  opnieuw aanmaken, zodat de bind mount altijd de actuele SQL-inode gebruikt
- Shiny HTTP-endpoint controleren
- vóór import de kandidaatcache zonder netwerk en met read-only mounts laden,
  na start exact `SQL_CACHE=TRUE` eisen en nooit op de VPS een cache bouwen

Het script maakt geen automatische backup op de VPS.

De ledenadministratie/PWA wordt niet meer naar de VPS gedeployed en hoort op productie niet te draaien.
`www.vwg-m.nl` bevat voor productie Meijendel:

- startpagina/app-home
- dashboard `bmp_meijendel_index.html` met bijbehorende outputbestanden
- Shiny-app onder `/shiny_meijendel/`

Daarnaast zijn er op dezelfde VPS proefroutes voor het nabouwen van de VWG-site:

- statische proefsite onder `/proef-vwg-m/` vanuit `/srv/vwgm/vwg-m-proef/public`
- publieke VWG-M website onder `/` via `127.0.0.1:8091`
- tijdelijke proefalias onder `/proef-vwg-m-app/` via `127.0.0.1:8091`

De normale Meijendel-deploy raakt `/srv/vwgm/vwg-m-proef/` niet aan.

Toegang tot dashboard, Shiny, SQL en dashboard-output loopt op `www.vwg-m.nl`
via Caddy `forward_auth` naar de VWG-M ledenlogin. De voormalige hoofdhost
`app.vwg-m.nl` verwijst ieder pad permanent met HTTP 308 naar hetzelfde pad op
`www.vwg-m.nl`. Er is geen PWA-login, magic-link-login of
ledenadministratie-API op productie.

## Grafieken op de VWG-site

Alle grafieken op `app.vwg-m.nl` moeten qua cijfers en opmaak gelijk blijven aan de dashboardgrafieken. Gebruik daarom geen losse webberekening en parse `meijendel.sql` niet per request. De FastAPI/Jinja-site leest vooraf gegenereerde CSV-output:

```sh
/srv/vwgm/www/groepen_grafieken/gam_dashboard_groepen.csv
/srv/vwgm/www/groepen_grafieken/groep_soorten.csv
/srv/vwgm/www/groepen_grafieken/groep_dichtheid.csv
```

`groep_dichtheid.csv` bevat per `chart_id` de dashboardgelijke dichtheidsreeks: territoria per jaar gedeeld door het Meijendel-oppervlak in dat jaar. Deze CSV is leidend voor de groepsgrafieken op de FastAPI/Jinja-site. `groep_soorten.csv` bevat per `chart_id` de soortnamen die voor de grafiek zijn gebruikt en wordt onder de grafiek op de groepspagina getoond. `gam_dashboard_groepen.csv` blijft beschikbaar als historische/analytische output voor TRIM-GAM, maar wordt niet meer gebruikt voor de groepsgrafieken op de website. De productie-CSV bevat dit voor de ecologische groepen, Rode/Oranjelijstgroepen en Natura 2000-habitatgroepen. De SVG-route is:

```sh
/groepen/grafiek/{chart_id}.svg
```

Voor ecologische groepen gebruikt de CSV direct de dashboardbestanden in `trim_msi_evg/`. Voor Rode/Oranje en habitatgroepen volgt de CSV-generator dezelfde dashboardlogica: de Meijendel-lijn wordt opgebouwd uit de TRIM-soortindexbestanden in `trim/soorten/`, habitatsoorten komen uit `soorten_habitattypen` in `meijendel.sql`, en de landelijke lijn wordt gewogen samengesteld uit `gam_voorspellingen_landelijk_msi_groepen.csv`. Er is dus geen aparte website-GAM of habitat-fallback meer.

De CSV wordt in de standaardroutine gegenereerd door:

```sh
Rscript R/build_groepen_grafieken_dashboard_csv.R meijendel.sql groepen_grafieken
```

Daarna uploadt `deploy/deploy_meijendel_vps.sh` de map `groepen_grafieken/` naar `/srv/vwgm/www/groepen_grafieken/`.

## Caddy en toegang

De Caddy-configuratie staat in de repo als template:

```sh
deploy/caddy/Caddyfile.template
```

De actuele productieconfiguratie in de leidende repository `VWG_M` beschermt
de analyseroutes van `www.vwg-m.nl`; `app.vwg-m.nl` verwijst met HTTP 308 door
naar de overeenkomstige `www`-route:

- startpagina `/`
- dashboard `/bmp_meijendel_index.html`
- SQL-data `/Meijendel.sql` en `/meijendel.sql`
- Shiny-app `/shiny_meijendel/`
- dashboard-outputmappen
- publieke website `/`
- tijdelijke proefroutes `/proef-vwg-m/` en `/proef-vwg-m-app/`

De publieke website op `app.vwg-m.nl` gebruikt geen algemene Basic Auth meer. Het dashboard, de dashboard-outputbestanden, Shiny en de SQL-dump blijven afgeschermd via `forward_auth` naar de VWG-M ledenlogin.

Secrets, sessiesleutels, wachtwoorden en eventuele oude Basic Auth-hashes staan bewust niet in de repo. De oude include `/etc/caddy/vwg_basic_auth.caddy` kan op de server blijven staan voor rollback, maar de actuele template importeert deze niet meer. Noteer geheime waarden alleen in een password manager of server-side secret store; niet in Git.

`deploy/deploy_caddy_vps.sh`:

- genereert bij elke run een nieuwe sessie-secret
- valideert en installeert de publieke Caddy-config
- uploadt een tijdelijke Caddyfile
- valideert de config met `caddy validate`
- maakt een backup van `/etc/caddy/Caddyfile`
- herlaadt Caddy
- controleert dat directe toegang zonder sessie `401` geeft en met sessie `200`

Een normale Meijendel-deploy via `deploy/deploy_meijendel_vps.sh` overschrijft Caddy niet. Gebruik `deploy/deploy_caddy_vps.sh` alleen bij nieuwe VPS-inrichting of bij bewuste wijziging van de Caddy-routes/authenticatie.

Zowel de Caddy-deploy als de Shiny-image-rebuild gebruikt dezelfde geregistreerde Meijendel-productiecommit en globale VPS-deploy-lock. Zonder `--apply --yes` voeren deze scripts alleen validatie, manifest/dry-run en huidige productiecontrole uit.

## Voorwaarden

Voer het script uit vanaf de lokale iMac waarop deze repo staat.

Benodigd:

- SSH-key: `~/.ssh/vwgm_spectraip_ed25519`
- toegang tot VPS: `ton@45.87.43.90`
- lokale MySQL bereikbaar op `127.0.0.1:3306`; het dump-script gebruikt `mysqldump --no-defaults` om conflicterende opties uit `~/.my.cnf` te negeren
- lokale MySQL-server, `mysql`, `mysqldump` en de productiecontainer draaien exact op MySQL 9.7.4; de preflight blokkeert iedere versieafwijking
- login-path `meijendel_root` is lokaal beschikbaar voor de niet-interactieve versiecontrole; overschrijven kan alleen via `MEIJENDEL_MYSQL_LOGIN_PATH`
- de versiecontrole gebruikt de tools uit `PATH` en valt bij de officiële macOS-pakketinstallatie terug op `/usr/local/mysql/bin`
- de dump wordt gemaakt met kolomnamen in `INSERT`-regels (`--complete-insert`), omdat de R-scripts die kolomnamen gebruiken bij het inlezen
- `--skip-dump-date` en een vaste eindmarkering maken de dump reproduceerbaar,
  zodat ongewijzigde SQL-inhoud niet onnodig een nieuwe cachebouw veroorzaakt
- GTID-restore-informatie wordt bewust niet meegenomen (`--set-gtid-purged=OFF`) en de dump gebruikt `--single-transaction`
- de tabel `tellers` wordt meegenomen en mag uitsluitend `id` en `tellercode` bevatten; de preflight blokkeert ieder uitgebreider schema
- lokaal SQL-bestand: `meijendel.sql` in de repo-root; op de VPS wordt dit uitsluitend geplaatst als `/srv/vwgm/data/meijendel.sql`
- lokale cachebouw is eenmalig per gewijzigde SQL-hash of parser-versie. De
  meting van 21 september 2026 voor 2.758.897.731 bytes duurde 1.418 seconden
  en piekte op 2.851.733.504 bytes resident geheugen; de cache van 219.585 bytes
  werd bij de direct volgende identieke export aantoonbaar hergebruikt
- NAS en VPS hebben geen rekenrol in deze cachebouw
- op de VPS bestaande Docker/Compose-config onder `/srv/vwgm`

## Configuratie overschrijven

Standaard gebruikt het script:

```sh
VPS=ton@45.87.43.90
SSH_KEY=~/.ssh/vwgm_spectraip_ed25519
REMOTE_BASE=/srv/vwgm
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_DATABASE=meijendel
```

Deze waarden kunnen tijdelijk worden overschreven:

```sh
VPS=ton@andere-host SSH_KEY=~/.ssh/andere_key MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/deploy_meijendel_vps.sh
MYSQL_PORT=3307 MEIJENDEL_ANALYSIS_END_YEAR=2026 ./deploy/update_en_deploy_meijendel.sh
```

## Integrale website/dashboard/Shiny-kandidaat

Zie `../docs/TRIM_INTEGRALE_RELEASE_HERSTELPROEF_20261104.md` voor het lokale pakketcontract, de native praktijkproef en de productiegrenzen. `deploy/integral_release.py build|verify` heeft geen netwerk- of VPS-acties. `scripts/rehearse_integral_release.py` werkt alleen met geïsoleerde lokale proefdatabases. De native adapter is geen productiehostadapter. De bestaande gesloten gateway blijft verplicht. De concrete Linux-binding is lokaal aangesloten en getest; installatie en werkelijke VPS-proef volgen volgens `../docs/TRIM_INTEGRALE_LINUX_GATEWAY_20261104.md`.

De gewone generatie- en deployroute vereist nu expliciet `MEIJENDEL_ANALYSIS_END_YEAR` of `MEIJENDEL_RELEASE_MANIFEST`; een ontbrekend eindjaar blokkeert vóór export/SSH. Kies 2026 pas nadat die officiële bron is gevalideerd. Voor een lokale 2025-proef is de waarde 2025. De voorbeelden hierboven zijn instructies voor een toekomstige vrijgegeven 2026-release, geen opdracht die nu is uitgevoerd.

## MySQL 9.7.4: beveiligingsrebuild zonder versie-upgrade (21 november 2026)

### MySQL 9.7.4-imageverversing

Bij actief VPS-wachtrijbeleid gebruik je `mysql-activate` van de
[beheerde imageonderhoudsroute](../../VWG_Project/workflow.md#imageonderhoud-op-de-vps).
De helper aanvaardt de beheerde uitvoering uitsluitend met het exacte
ondertekende akkoord, de productielock en het monitorslot. Gebruik de
uitlezende productievoorcontrole vóór akkoord. De wijzigende actie draait
in een zelfstandige VPS-systemd-taak met root-only log en eindbewijs. Bij
verbroken SSH gebruik je de hervataanroep uit de starter; controleer de
bestaande taak, de actieve container, de back-up en het verbruikte akkoord
voordat je over een nieuwe uitvoering beslist. De logische proefimport
begint pas nadat de definitieve MySQL-server via TCP reageert en de
geauthenticeerde versiequery 9.7.4 teruggeeft. De tijdelijke lokale
initialisatiesocket kan daardoor niet te vroeg als gereed worden beschouwd. De klassieke
rechtstreekse uitvoerroute blijft geblokkeerd bij actief wachtrijbeleid.

Neem het bewijs uit de afzonderlijke Linux-amd64-proef op T7 mee naar het
productievenster. Controleer of de actieve versie nog 9.7.4 is. De
synthetische SQL-proef toont start, import, query en herstart aan. De
productieroute valideert daarnaast een logische proefimport tegen de
daadwerkelijke databestanddelen, inclusief objecten, rijen en rechten.

Gebruik voor een actuele 9.7.4→9.7.4-imageverversing uitsluitend:

```sh
deploy/rebuild_mysql_974_security_vps.sh
deploy/rebuild_mysql_974_security_vps.sh --apply --yes
```

De eerste opdracht is preflight en wijzigt niets. De tweede vraagt sudo in het
standaard macOS Terminal-venster, bouwt een verse kandidaat uit
`Dockerfile.9.7.4`, scant de exacte image en voert pas daarna een geïsoleerde
logische proefimport uit. De kandidaat blijft MySQL 9.7.4 met UID/GID 1999,
moet 0 HIGH/0 CRITICAL scannen en bevat minimaal sqlite-libs
3.34.1-12.el9_9, openssl en openssl-libs 3.5.10-1.0.1.el9_9, zstd en
libzstd 1.5.5-1.el9_9.1, libxml2 2.9.13-18.el9_9.2, glibc, glibc-common
en glibc-minimal-langpack 2.34-290.0.1.el9_9.3, curl en libcurl
7.76.1-44.el9_9.1 en krb5-libs 1.21.1-10.0.1.el9_9.2.

Alle MySQL-clientaanroepen in de rebuild en validator lezen root- en
leescredentials uitsluitend via een tijdelijke FD3-clientconfiguratie. Het
wachtwoord staat niet in de procesargumenten.

De actieve datamount wordt direct uit de gebonden productiecontainer gelezen;
er is geen datamapmigratie. De bestaande validator vergelijkt bron en doel als
9.7.4→9.7.4. Een mislukte wissel herstelt automatisch de exact oude container,
image en naam. Na succes blijven alleen de nieuwe actieve image en exact één
gedocumenteerde rollback staan. De Meijendel-datarelease verandert niet.

Verwijder die rollback pas na een nieuwe aantoonbaar groene 01:15 VPS-back-up,
03:00 forced-read-only NAS-pull, 05:00 immutable snapshot en herstelcontrole:

```sh
deploy/rebuild_mysql_974_security_vps.sh --finalize --yes
```

Finalisatie verwijdert uitsluitend de exact aangetroffen gestopte MySQL-
rollback en voert daarna opnieuw scan, isolatie, rooktest, back-up en
herstelcontrole uit. De route gebruikt geen Docker-prune en blokkeert wanneer
de beheerde VPS-wachtrij verplicht is maar deze actie daar nog niet beschikbaar
is.

`rebuild_mysql_image_vps.sh`, `prepare_mysql_974_vps.sh` en
`switch_mysql_974_vps.sh` zijn historische 9.7.1-routes. Gebruik ze niet voor
dit 9.7.4-beveiligingsonderhoud.

## MySQL 9.7.4: afzonderlijke kandidaatvoorbereiding (22 oktober 2026)

`deploy/prepare_mysql_974_vps.sh` bereidt uitsluitend de versie-upgradeproef voor.
De oude `rebuild_mysql_image_vps.sh` blijft voor een 9.7.1-imagerebuild;
gebruik hem niet voor een versie-upgrade op de bestaande productiedatamap.

Vanaf schone, met origin gesynchroniseerde main:

```sh
deploy/prepare_mysql_974_vps.sh
deploy/prepare_mysql_974_vps.sh --apply --yes
```

De tweede opdracht vraagt sudo in het standaard macOS Terminal-venster.
De gebruiker bevestigt eerst dat de prompt zichtbaar is. Houd het venster open.
De rootstap verifieert de drie bronbestanden na sudo en voert uitsluitend
besloten root-owned kopieën uit. De normale productieguard en het exclusieve
productieslot blijven verplicht; de Meijendel-datarelease verandert niet.

De Dockerfile pint MySQL9.7.4 en Go1.26.10 per officiële digest, behoudt
UID/GID1999 en redo512MiB, verwijdert mysql-shell en ververst OS-pakketten.
De exacte kandidaat moet 0HIGH/0CRITICAL hebben. Een nieuwe logische dump
van de bestaande VPS-database wordt geïmporteerd in een aparte datamap, in
 een proefcontainer zonder netwerk of gepubliceerde poorten. De validator
controleert expliciet bron9.7.1/doel9.7.4, objecttypen, schema, exacte
rijtellingen, instellingen, SELECT-rechten en CHECK TABLE EXTENDED.
Bestaande aanroepers van de validator blijven standaard9.7.1/9.7.1 vereisen.

Geslaagde kandidaten blijven gestopt staan met een besloten manifest onder
`/srv/vwgm/mysql974-candidate-<12hex>/`. Doel: productiewissel voorbereiden;
uiterlijk23oktober opnieuw beoordelen. Een mislukte voorbereiding stopt alleen
haar eigen proefcontainer en behoudt haar exacte artefacten voor diagnose.
Een apart gecontroleerde vervolgactie ruimt die artefacten op of gebruikt
het bewezen kandidaatimage en een bij de wissel opnieuw gecontroleerde dump.
Een productiewissel en de iMac-upgrade worden hiermee niet uitgevoerd.
De oude productiedatamap mag nooit door MySQL9.7.4 worden geopend: behoud
haar met de9.7.1-image als samenhangende terugvalroute.

Ook de iMac wordt in deze onderhoudsronde voorbereid op9.7.4. Daar moeten
alle vijf gebruikersschema's en de accounts/rechten behouden blijven. De
levende iMac-database blijft de schrijfbron; maak geen datarelease of zware
export naar de VPS als onderdeel van dit runtimeonderhoud. Pas de canonieke
versieguard pas gecontroleerd aan wanneer beide installaties zijn beproefd.

### Gecontroleerde runtimewissel 9.7.1 → 9.7.4 (22 oktober 2026)

Na beoordeling van het kandidaatmanifest volgt `deploy/switch_mysql_974_vps.sh`
(eerst zonder argumenten; toepassen met `--apply --yes` in het gewone zichtbare
macOS Terminal-venster). Dit is een afgebakende onderhoudsrelease. De lokale
iMac-installatie, websitecode en Meijendel-datarelease worden hiermee niet
omgeschakeld. Voor de iMac blijft een afzonderlijke gecontroleerde stap nodig.

De wrapper eist schone actuele `main` voor Meijendel, VWG_M en VWG_Project,
controleert de geregistreerde productievoorouders en neemt het bestaande
exclusieve directoryslot. De rootbootstrap verifieert de exacte bestandshashes
voordat hij de root-owned kopie uitvoert. De vier noodzakelijke uitvoerbestanden
zijn de omschakelhelper, bestaande back-upsoftware, bestaande herstelsoftware en
bestaande containeraudit; hun broncommits en hashes staan in `sources.json`.

De helper accepteert uitsluitend kandidaatimage `c58c7a7ee443…`, bronimage
`787656985cc0…` en het afzonderlijke kandidaatpad uit manifest47d133641833.
Het proefbewijs verloopt op23oktober2026 en mag maximaal24uur geleden zijn.
Na een tijdelijke schrijfblokkade vergelijkt hij de volledige nieuwe brondump
met de dump van de kandidaatproef. Alleen de afsluitende tijdstempelregel wordt
buiten de hash gelaten. Een gewijzigde veldwaarde blokkeert de omschakeling,
ook als schema en rijtellingen gelijk zijn gebleven. Daarna volgen opnieuw
305objecten,282tabelcontroles, schema-, instellingen- en SELECT-rechtencontrole.
Credentials lopen via de bestaande FD3-client uit de geteste back-upsoftware.

De oude container gaat gestopt, met autorestart uit, naar
`meijendel-mysql-971-rollback-20261022`; zijn oude datamap blijft behouden.
De nieuwe productiecontainer krijgt uitsluitend de aparte9.7.4-datamap,
loopbackpoort3307, UID/GID1999, redo512MiB en binlogretentie3dagen.
Alle rooktests, exact0HIGH/0CRITICAL voor de actieve images, een nieuwe volledige
back-up en proefherstel moeten slagen vóór de onderhoudsregistratie wordt
bevestigd. De bekende HIGH in de expliciete oude rollback blijft zichtbaar.

Noodzakelijke9.7.4-compatibiliteit wordt in dezelfde onderhoudsrelease uit de
geteste actuele supportrepos geïnstalleerd: back-uphelper plus herstelkopie,
containeraudit voor de admingateway en voor de bestaande securitymonitor.
Dit is geen volledige monitorrelease. Bestaande code, ondersteuning en bewijs
staan afgeschermd in `/srv/vwgm/mysql974-switch-20261022/`; de afzonderlijke
bronregistraties zijn `deploy-state/mysql974-support.json` en, uitsluitend na
groene nacontrole, `deploy-state/mysql-runtime.json`. App/data-statebestanden
blijven ongewijzigd. Na succes hoort een onderhoudsvermelding met de werkelijk
geregistreerde componentcommits in het centrale releaseoverzicht.

Fouten binnen de omschakeling herstellen de werkelijke oorspronkelijke
container-ID, naam, restartbeleid en beide schrijfblokkadevariabelen. Dat geldt
ook wanneer Docker een rename uitvoerde maar de bevestiging verloren ging.
Een teruggedraaid werkmanifest krijgt status `rolled-back`. Bij onbekende
SSH-uitkomst blijven slot en stagingmap staan totdat het rootproces aantoonbaar
is beëindigd; verwijder zo'n slot niet zonder proces- en toestandscontrole.
Na succesvolle VPS-wissel volgen NAS-overdracht/snapshotcontrole en de iMac-stap.
De kandidaat-/terugvaldata worden door deze procedure niet gewist.

Uitgebreide tabelcontroles hebben een afzonderlijke begrensde timeout van
1800seconden; gewone queries houden60seconden. De zware
`ndff_open_waarneming`-controle overschreed op22oktober de eerdere algemene
60secondenlimiet vóór de eigenlijke containerwissel. Die poging is afgebroken,
de kandidaat is gestopt en de oude productiecontainer bleef actief.
Herhaalde pogingen gebruiken uitsluitend een nieuwe broncommitgebonden werkmap;
de eerder mislukte werkmap en haar diagnosemateriaal blijven behouden. Iedere
poging verifieert opnieuw dat de bron geen schrijfblokkade heeft, gebruikt het
productieslot en voert alle bestaande gegevens- en terugvalcontroles uit.

Op22oktober slaagden alle305objectcontroles en282uitgebreide tabelcontroles.
De daaropvolgende HTTP-rooktest was onjuist: de bestaande app-host verwijst
met308 naar de www-host;401hoort bij de afgeschermde www-route. De automatische
terugval herstelde de oorspronkelijke9.7.1-container en liet beide datamappen
behouden. De gecorrigeerde controle toetst nu www401 én exact de app308-locatie.

Na deze aantoonbare terugval kan dezelfde wrapper met
`--apply --yes --retry-rolled-back` de ontbrekende kandidaatcontainer opnieuw
aanmaken. Dit vereist het rootbeheerde `rolled-back`-verslag van precies
`/srv/vwgm/mysql974-switch-7a7dc02c8b18/manifest.json`, met de beoordeelde oude
en nieuwe image-ID’s. Alle bron-, backup-, lock- en schijfruimtegates gelden
eerst. Heraanmaak doet uitsluitend `docker create` met de bestaande aparte
9.7.4-datamap, zonder netwerk of poort en met de kandidaatlimieten. Pas daarna
volgen opnieuw de brondumpvergelijking en alle305/282inhoudelijke controles.
Een gewone start zonder deze expliciete herstelvlag mag de ontbrekende
kandidaat niet automatisch aanmaken. Geen oude werkmap of datamap wordt gewist.

Na de vroege Docker-identiteitsblokkade volgt eerst
`deploy/switch_mysql_974_vps.sh --check-only --retry-rolled-back` in het
zichtbare macOS Terminal-venster. Ook deze controle vereist sudo voor de
beschermde bewijsbestanden. Zij gebruikt uitsluitend gestructureerde
containerinventaris: namen met volledige64hex-ID’s uit een geslaagde
`docker container ls --all --no-trunc --format`-opdracht. Foutteksten worden
niet gebruikt om afwezigheid te concluderen; een daemon- of formaatfout blokkeert.

De controlemodus verifieert actuele9.7.1-bron, beide schrijfblokkades uit,
bronmount/restartbeleid, beoordeeld kandidaatmanifest, verse back-up en
schijfruimte, rootbeheerd terugvalbewijs, kandidaatimage en datamap-UID/GID,
HTTP-routes en Caddy-isolatie. Hij maakt tijdelijk staging en een productieslot
aan, maar keert terug vóór kandidaatcreatie, supportinstallatie, databasewrites,
schrijfblokkades of herstarts. `--check-only` en `--apply` sluiten elkaar uit.
Pas na een geslaagde feitelijke VPS-controle volgt een afzonderlijke
productiepoging. De volledige kandidaat-/gegevenscontrole en nieuwe back-up
blijven onderdeel van die latere omschakeling.

## Lokale iMac: gecontroleerde Oracle-upgrade naar MySQL 9.7.4

De lokale iMac is de schrijfbron. Deze stap publiceert geen gegevens op de VPS.
Gebruik `deploy/switch_mysql_974_imac.py` uitsluitend voor de beoordeelde
9.7.1 → 9.7.4-proef van 22 oktober 2026. Eerst moet de eigen onderhoudsmap
volledig gecontroleerd buiten Documenten/iCloud staan, onder
`/Users/ton/VWG-maintenance/2026-10-22/mysql-upgrade-work`.
Het oorspronkelijke proefmanifest blijft historisch bewijs; het
verplaatsingsbewijs legt het nieuwe pad vast. Er komen geen dumps of datamappen
in Git.

Start eerst zonder argumenten voor pakket-, bron-, account- en proefcontrole.
Alleen `--apply --yes` vraagt in het standaard macOS Terminal-venster om
zichtbare sudo-authenticatie. Ton bevestigt eerst dat de prompt zichtbaar is
en voert daarna zelf het wachtwoord in. Geen wachtwoorden in de chat.

De helper blokkeert bij gewijzigd bronmateriaal, accounts, installaties of
onbekende doeldata. Na tijdelijke schrijfstop vergelijkt hij een verse volledige
logische dump met de geteste proefdump. Alleen de afsluitende dumptijd en de
bekende serverversieregel 9.7.1/9.7.4 worden voor vergelijking genormaliseerd.
Vervolgens wordt de oorspronkelijke service gestopt, het officiële
Oracle-pakket geverifieerd geïnstalleerd en uitsluitend de afzonderlijk geteste
datamap onder de nieuwe versie geplaatst. De oude datamap blijft intact.

De nieuwe server start voor nacontrole eerst met super-read-only. Volledige
SQL-inhoud, accounts/rechten, 724 objecten en 668 uitgebreide tabelcontroles
moeten slagen voordat een herstart schrijven toestaat. Redo-capaciteit blijft
512 MiB. Tot aan de schrijfbare vrijgave kan een fout na het stoppen
de oorspronkelijke symlink en launchd-plist herstellen en 9.7.1 met zijn eigen
datamap starten, uitsluitend wanneer de oude programma’s nog aanwezig zijn.
Het Oracle-pakket kan die programma’s verwijderen; de oude datamap alleen
is dan geen direct uitvoerbare terugval. Bij ontbrekende oude programma’s
stopt de helper en bewaart beide datamappen voor gericht herstel. Zodra een schrijfbare start is geprobeerd, kunnen
nieuwe gegevens zijn ontvangen: een latere fout stopt de nieuwe server en
behoudt diens data voor gericht herstel. Er volgt dan geen automatische
terugval op de eerdere gegevenskopie. Een fout
vóór het stoppen heft alleen de tijdelijke schrijfstop op. De helper probeert
nooit een nieuwere datamap met de oude binary te openen.

De versieguard wordt pas aangepast nadat zowel iMac als VPS aantoonbaar op
9.7.4 werken. Een gedeeltelijk mislukte installatie laat nieuwe bestanden
bewust staan voor diagnose; beoordeel die exact vóór een volgende poging.


### Herstel van de gedeeltelijk geïnstalleerde iMac-toestand van 22 oktober

De eerste wissel stopte na installatie en verplaatsing van de geteste datamap.
Het Oracle-pakket verwijderde de 9.7.1-programma’s. Een controle gebruikte nog
de oude client; de daaropvolgende terugval kon de verdwenen server niet starten.
De centrale symlink kreeg daarbij door umask 077 een ontoegankelijke modus.
De herstelroute gebruikt expliciet de aanwezige 9.7.4-client en herstelt alleen
de symlink naar modus 0777; de private datamappen blijven private.

Gebruik de normale installatieopdracht in deze toestand niet opnieuw.
De gerichte herstelvoorcontrole (zonder sudo of systeemwijziging) is:

```sh
python3 deploy/switch_mysql_974_imac.py --recover-installed \
  --source-frozen /Users/ton/VWG-maintenance/2026-10-22/source-frozen-165512.sql.gz
```

De controle vereist geen draaiende server/andere installer/helper, de getekende
9.7.4-programma’s, afzonderlijke echte datamappen, het oorspronkelijke proefbewijs
en volledige gelijkheid van de besloten bevroren bronkopie met de proefdump.
Rootstatus kan pas na zichtbare authenticatie worden gecontroleerd.

Uitsluitend na afzonderlijk akkoord voor deze herstelactie, met zichtbare
sudo-authenticatie in het standaard macOS Terminal-venster, mag dezelfde
opdracht `--apply --yes` krijgen. Hij installeert geen pakket opnieuw.
De root-owned oorspronkelijke launchd-plist moet exact overeenkomen met de
beoordeelde configuratie. De oude launchd-job wordt verwijderd en afwezigheid
van de job en server gecontroleerd vóór de symlink naar 9.7.4 wordt hersteld.
Daarna volgen dezelfde read-only start, volledige SQL-/accountvergelijking,
724 objecten en 668 tabelcontroles en pas daarna de schrijfbare start.

Een fout in deze herstelmodus stopt de nieuwe service en bewaart beide
gegevensmappen; hij activeert nooit automatisch de eerdere gegevenskopie.
Het runtimebewijs vermeldt expliciet of oude programma’s nog beschikbaar zijn.
In de geconstateerde toestand ontbreken die: de oude data zijn behouden,
maar terugval vereist eerst herstel van de juiste 9.7.1-programma’s.
Vóór een volgende vendorinstallatie moet daarom ook de programma-installatie
apart worden veiliggesteld. Er is in deze taak nog geen herstelactie uitgevoerd
op basis van alleen de geslaagde unit-tests.

## SQL-bestandsnaam: uitsluitend meijendel.sql

Besluit Ton, 5 november 2026: de vaste nieuwe bestandsnaam is meijendel.sql,
met meijendel.sql.manifest. Dit geldt voor de werkexport, nieuwe releasepakketten,
Linux-runtime en de actieve VPS-bestanden. De databasenaam Meijendel verandert niet.
Oude pakketten en herstelsets met Meijendel.sql blijven byte-identiek bewaard;
lezers accepteren die vastgelegde naam als historische terugval. De oude URL
/Meijendel.sql blijft beveiligd bruikbaar. Compatibiliteitsnamen zijn verwijzingen,
geen tweede export. Bij twee verschillende fysieke actieve dumps: stoppen en beide
beoordelen; niet automatisch overschrijven.

De gesloten beheerroute houdt voorlopig de oude namen voor tijdelijke
Meijendel.sql.candidate-COMMIT-bestanden als compatibel overdrachtsprotocol.
Dat verandert de canonieke actieve naam niet en maakt geen tweede SQL-kopie.
Installeer bij de eerstvolgende afzonderlijk goedgekeurde VPS-actualisering eerst
de bijgewerkte beheerroute vanuit de schone Meijendel-mainwerkboom, in het standaard macOS Terminal-venster:

```bash
MEIJENDEL_DIR="$PWD" VWG_M_DIR="/Users/ton/Documents/GitHub/VWG_M" \
  /Users/ton/Documents/GitHub/VWG_Project/scripts/install_vwgm_admin_gateway_vps.sh --apply --yes
```

De nieuwe Linux-startinstructie
neemt deze installatie mee met --install-gateway. Deze lokale naamgevingswijziging
voert die installatie of een VPS-actualisering niet zelf uit.

Test met bestaande fixtures en hoofdlettergevoelige tijdelijke opslag. Maak geen
nieuwe database-export of cache om alleen de bestandsnaam aan te passen. Bouw een
nieuwe Linux-proefbundel op T7 na de definitieve broncommits; wijzig geen eerder
vastgelegd pakket of receipt. Nieuwe proeven blijven afzonderlijk goedkeuringsplichtig.

### Meijendel via de gedeelde VPS-wachtrij

Stel het pakket samen met `deploy/integral_gateway_client.py`. Stel
`VWG_MANAGED_DEPLOY_TARGET` en `VWG_MANAGED_DEPLOY_SSH_KEY` in voor het
afgeschermde deployaccount. Het getekende wachtrijakkoord voor
`meijendel-deploy` moet de SHA-256 van dit archief bevatten.

`deploy/integral_gateway_client.py --prepared BESTAND --stage receive`
stuurt uitsluitend het archief naar de vaste SSH-ingang. Onder
`production.lock` controleert de VPS het akkoord vóór het lezen en vlak vóór
verzegeling. Daarna kan de client in `managed-preflight.json` de
geregistreerde commits en het ontvangen archief terugvinden. De host eist het
exacte byte-aantal, de SHA-256, de kandidaatcommit en de complete
bestandsinventaris. Een afgebroken overdracht laat geen bruikbaar pakket achter.
De ontvangst duurt maximaal tien minuten, accepteert hoogstens 16 GiB
gecomprimeerd en houdt de vereiste vrije opslag aan. De eerder gebruikte
integrale inbox accepteert via de standaard preflight geen nieuw pakket
wanneer het wachtrijbeleid actief is.

`deploy/integral_gateway_client.py --prepared BESTAND --stage apply --yes`
is de afzonderlijke publicatieaanroep. De client controleert bij ontvangst en
apply of beide gemelde productiecommits voorouders zijn van de bijbehorende
kandidaten. De host vergelijkt beide productiecommits opnieuw onder dezelfde
lock, controleert het verzegelde pakket en verbruikt het akkoord pas voor
apply. Ontvangst en verzegeling veranderen de actieve release niet.

Bij een onbevestigde fout nadat de wijzigende fase is gestart, houdt de host
de lock vast. Beoordeel dan het integrale journaal, de actieve release en beide
statusbestanden via de afzonderlijke noodtoegang. Een afgebroken SSH-sessie
geeft geen toestemming om opnieuw toe te passen. Bij actief beleid stopt
de klassieke schrijfroute en vraagt afzonderlijk herstel om de beheerroute.


### Opslagruimte voor de integrale gateway

De klassieke client controleert de vrije ruimte vóór `rsync`. Hij gebruikt
de uitgepakte archiefgrootte, vijfmaal de SQL-omvang, 8 GiB reserve en beide
tijdelijke gecomprimeerde archiefkopieën op het gedeelde bestandssysteem.
De bestaande ondergrens van 28 GiB blijft gelden. De gateway controleert
bij uitpakken opnieuw. De ingestelde productiereserve blijft behouden.

Na een geslaagde klassieke apply verwijdert de client de inboxkopie als de
actieve release, productiecommits en SHA-256 overeenkomen met het
geverifieerde archief op T7. Als alleen deze opruiming wacht, kan
`--stage cleanup-inbox --yes` met hetzelfde `prepared.json` opnieuw worden
uitgevoerd zolang die release actief is. De beheerde ontvangst gebruikt
tijdelijke opslag zonder klassieke inboxkopie.

Directe terugvalsets gebruiken `mysql.sql.gz` met twee checksums. Oude sets
met `mysql.sql` blijven leesbaar. Houd een gatewayversie die beide formaten
kent beschikbaar zolang er gecomprimeerde terugvalsets zijn.

### Lichte presentatie-uitrol

De [projectstandaard voor presentatie- en codewijzigingen](../../VWG_Project/workflow.md#standaard-lichte-gatewaydeploy)
is de lichte gatewayroute. Gebruik deze als de gevalideerde MySQL-export, Shiny-cache,
CMS-migraties, browserdata en runtimeafhankelijkheden dezelfde hashes hebben
als de actieve integrale release. De kandidaat bevat het volledige manifest.
Het transportarchief bevat de gewijzigde bestanden en de hash van het
actieve basismanifest. De gateway weigert verschillen buiten de toegestane
presentatiepaden.

Lees het actieve manifest alleen-lezen via de bestaande VPS-toegang. Gebruik
de goedgekeurde kandidaatuitvoer en de schone hoofdtakken met:

```bash
python3 deploy/integral_gateway_client.py --stage prepare-presentation \
  --prepared GEVALIDEERDE_KANDIDAAT/prepared.json --base-manifest ACTIEF_RELEASE_JSON \
  --output NIEUWE_T7_MAP --project-root /Users/ton/Documents/GitHub/VWG_Project
```

De bestaande preflight en apply verwerken het kleine pakket. De preflight
controleert de basisrelease, de exacte gewijzigde bestanden en het volledige
samengestelde manifest. De gateway koppelt ongewijzigde bestanden op dezelfde
VPS-schijf. Website en Shiny krijgen de nieuwe releasebinding en het dashboard
volgt de huidige release. De gateway controleert de drie afnemers en publieke
routes vóór registratie van de commits. Een mislukte wissel herstelt de
vorige release. Bij onbevestigd herstel blijft het productieslot bezet.

Voor een vernieuwde TRIM-dashboardweergave kan het recept de T7-map
`dashboard_trim_root` (de gecontroleerde www-map) en het bewijsbestand
`dashboard_trim_evidence` (bestandverschillen en hashes tegen de actieve
release) meegeven. De gateway accepteert alleen vervanging van de 19
bekende TRIM- en MSI-CSV’s. De landelijke reeks, formele
bootstrapbestanden, SQL-export, browserdataset en runtimebinding vallen
buiten deze uitbreiding.

### Websitecomponent met PostgreSQL-migraties

Gebruik de VWG_M-componentbouwer om de goedgekeurde modulecommit te
vergelijken met het actieve website-manifest. Neem die exacte commit in de
geschiedenis van `origin/main` op. De gatewayclient controleert haar
voorouderschap en gebruikt de hash van het afzonderlijke pakket. De overige
wijzigingen op `main` gaan daardoor niet mee.

Maak uit het lokale componentarchief een beheerd ontvangstbewijs met
`integral_gateway_client.py --stage prepare-component --prepared PAKKET.tar
--base-manifest ACTIEF_RELEASE_JSON --output NIEUWE_T7_MAP --project-root
/Users/ton/Documents/GitHub/VWG_Project`. Gebruik daarna de bestaande beheerde
`receive`- en `apply`-fasen met het nieuwe `prepared.json` en een akkoord op
de pakkethash. Gebruik de root-beheerde migratiecatalogus voor de exacte
SHA-256 van iedere nieuwe SQL-migratie. Bij ontvangst en activering toetst de
VPS haar volgnummer en hash opnieuw aan de actuele database en releasebasis.

De gateway maakt een nieuwe releasebinding met dezelfde ecologische
bestanden en hergebruikt de bestaande SQL-export op schijf. Voor een
PostgreSQL-migratie sluit zij webverkeer van buiten de VPS tijdelijk af,
pauzeert zij website en achtergrondtaken en maakt zij een lokale
PostgreSQL-terugval. Nieuwe migraties en de regels in
`app.schema_migrations` vormen één transactie. Versieregistratie volgt na de
rooktest. Bij een fout vóór vrijgave controleert zij de herstelde website,
gegevens en databaserechten voordat zij het verkeer en de timers hervat.
Bij onbevestigd herstel blijft de productielock staan. Terugval op een
databasekopie na vrijgave vraagt een apart herstelbesluit, want er kunnen
inmiddels nieuwe gegevens zijn geschreven.

De uitvoerder en de checksum voor de automatische opruimer moeten bij
productie-installatie bij dezelfde versie horen. Ook de migratiecatalogus
moet de hashes van de aangeboden migraties bevatten. Het transport en het
akkoord voor een websitecomponent gebruiken het bestaande beheerpad.
