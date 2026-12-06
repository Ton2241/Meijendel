# Status Meijendel

Stand van de documentatie op 6 december 2026.

## Gegevens en bronnen

De levende lokale MySQL-database `Meijendel` is de schrijfbron. De gevalideerde
export heet `meijendel.sql`, ook op de VPS. `Meijendel_bronnen` bevat afzonderlijk
de contextgegevens en literatuurcatalogus. Het [bronregister](docs/MEIJENDEL_BRONREGISTER.md)
legt per bron vast welke gegevens aanwezig zijn en onder welke voorwaarden
ze bruikbaar zijn.

Voor soortinformatie en waarnemingen is het taxonregister de centrale ingang.
PQ-gegevens horen in de tabellen `pq_*`. De resterende migratie en borging bij
nieuwe import staan in de [ToDo](TODO.md). De [architectuur](ARCHITECTURE.md)
beschrijft de koppelingen.

## BMP, TRIM en wintertellingen

- De openbare aantalsindex is gepubliceerd. Voor de BMP-gegevens over
  2024–2026 geldt de gecorrigeerde Sovon-publicatie van 20 november. De geplande
  hercontrole van de Sovon-jaarstatus 2026 en de verwerking van de officiële
  Avimap-oppervlakten voor kavel 65 en 66 staan in de [ToDo](TODO.md).
- De zelfstandige periodebootstrap op de bewaarde bron 1958–2025 is lokaal
  beoordeeld. De uitkomsten blijven diagnostisch. Formele intervalvrijgave
  volgt pas na de vastgelegde validatie. Zie de [aansluitnotitie](docs/TRIM_RELEASE_2026_AANSLUITING.md)
  en de [resultaten per soort](trim/bootstrap/periods_2025_2000_20261104/PER_SOORT.md).
- Voor wintertellingen beschrijft de [methodenotitie](MDs/wintertellingen_pilot.md)
  de selectie, telregels en kwaliteitsklassen voor 2000/01–2024/25.
  De resterende winteranalyse staat in de [ToDo](TODO.md).

## Dashboard, Shiny en productie

Dashboard en Shiny gebruiken de inhoudsgebonden Meijendel-export en cache.
Voor gegevenspublicatie gelden de [deployprocedure](deploy/README_DEPLOY.md)
en de afspraken in [VWG_Project](../VWG_Project/START_HERE.md). De
[centrale VPS-productiestatus](../VWG_Project/VPS_PRODUCTIESTATUS.md)
en het [releasemanifest](../VWG_Project/RELEASE_MANIFEST.yml)
zijn leidend voor de actuele versies, productiecommits en terugvalmiddelen.
De [lokale versiecontrole](scripts/check_mysql_version.sh) legt de vereiste
MySQL-versie vast. Website- en CMS-status staan in [VWG_M](../VWG_M/Status.md).

## Historisch bewijs

De uitgevoerde TRIM-proeven van 2–4 november 2026 staan in de betreffende
proefnotities over het [nuljarenbeleid](trim/bootstrap/zero_policy_20261103/README.md),
de [kavelproef](trim/bootstrap/random_kavel_20261103/README.md), de
[begin/eindmaat](trim/bootstrap/endpoint_all_2025_50_20261103/README.md)
en in de [aansluitnotitie](docs/TRIM_RELEASE_2026_AANSLUITING.md).
Oude runtime- en restore-momentopnamen zijn terug te vinden in de
[centrale productiestatus](../VWG_Project/VPS_PRODUCTIESTATUS.md) en de
[volledige vorige statusversie](https://github.com/Ton2241/Meijendel/blob/7ce0bd6dfa2a8846033380ee532cc73320b9e2e2/STATUS.md).
