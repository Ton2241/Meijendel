#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
ROOT='/Volumes/T7 Data/Home_Ton/Meijendel data/Landbedekking'
RUN="${1:?Geef een nieuwe mapnaam voor de LGN2020-vergelijkingsinvoer}"
WORK_ROOT="$ROOT/werkbestanden/$RUN"
OUTPUT="$ROOT/Resultaten/$RUN"
SOURCE="$ROOT/bronnen/lansu-modelinvoer-2020-2026-11-13/downloads"
LGN="$ROOT/Resultaten/lansu-modelinvoer-2020-2026-11-13/outputs/LGN2020/LGN2020.tif"
AHN_ROOT="${2:-/Volumes/T7 Data/Home_Ton/Proefomgevingen/broedvogel-vegetatie-power-archief-20261107/runs/20261012T081631Z-ahn-harmonized-3a43bb218f8a}"
PYTHON="${MEIJENDEL_AHN_PYTHON:-/Users/ton/Documents/GitHub/Meijendel/.venv_ahn/bin/python}"

[[ "$RUN" =~ ^lansu-modelinvoer-2020-[a-zA-Z0-9-]+$ ]]
test "$(/usr/sbin/diskutil info '/Volumes/T7 Data' | awk -F': *' '/Mount Point:/ {print $2}')" = '/Volumes/T7 Data'
test "$(cd "$ROOT/werkbestanden" && pwd -P)" = "$ROOT/werkbestanden"
test "$(cd "$ROOT/Resultaten" && pwd -P)" = "$ROOT/Resultaten"
mkdir "$WORK_ROOT" "$OUTPUT"
mkdir "$WORK_ROOT/tmp"

PLOTS="$WORK_ROOT/pilotplots.gpkg"
ogr2ogr -f GPKG "$PLOTS" \
  "$REPO_DIR/Plots_2025/avimap_252_diversen__gebieden.shp" \
  -where "naam IN ('Meijendel k 13s','Meijendel k 13','Meijendel k 14','Meijendel k 15','Meijendel k 16')" \
  -nln pilotplots -overwrite

TMPDIR="$WORK_ROOT/tmp" "$PYTHON" \
  "$REPO_DIR/analyses/broedvogel_vegetatie_power/scripts/lansu_modelinvoer.py" \
  --plots "$PLOTS" \
  --rgb "$SOURCE/RGB_30EZ1_2020.tiff" \
  --rgb "$SOURCE/RGB_30GN1_2020.tiff" \
  --cir "$SOURCE/CIR_30EZ1_2020.tiff" \
  --cir "$SOURCE/CIR_30GN1_2020.tiff" \
  --dsm "$AHN_ROOT/AHN4_KM_DSM05_tiles/mosaic.vrt" \
  --dtm "$AHN_ROOT/AHN4_KM_DTM05_tiles/mosaic.vrt" \
  --lgn "$LGN" \
  --output "$OUTPUT/lansu_modelinvoer_2020_m13s_m16_lgn.tif" \
  --mask-output "$OUTPUT/lansu_modelinvoer_2020_m13s_m16_lgn_mask.tif" \
  --manifest "$OUTPUT/lansu_modelinvoer_2020_m13s_m16_lgn_manifest.json"

"$PYTHON" \
  "$REPO_DIR/analyses/broedvogel_vegetatie_power/scripts/controleer_lansu_modelinvoer.py" \
  --stack "$OUTPUT/lansu_modelinvoer_2020_m13s_m16_lgn.tif" \
  --plots "$PLOTS" \
  --output "$OUTPUT/lansu_modelinvoer_2020_m13s_m16_lgn_controle.json"
