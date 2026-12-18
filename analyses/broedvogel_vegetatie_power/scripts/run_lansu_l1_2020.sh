#!/usr/bin/env bash
set -euo pipefail
umask 077
scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root='/Volumes/T7 Data/Home_Ton/Meijendel data/Landbedekking'
trial="${1:-lansu-L1-2020-20261218}"
[[ "$trial" =~ ^lansu-L1-2020-[0-9]{8}(-[a-z0-9]+)?$ ]]
work="$root/werkbestanden/$trial"
results="$root/Resultaten/$trial"
prepared="$root/Resultaten/lansu-modelinvoer-2020-2026-11-13/outputs"
geo="${MEIJENDEL_AHN_PYTHON:-/Users/ton/Documents/GitHub/Meijendel/.venv_ahn/bin/python}"
model="$root/werkbestanden/lansu-zelftraining-2026-11-23/runtime/venv/bin/python"
test "$(/usr/sbin/diskutil info '/Volumes/T7 Data' | awk -F': *' '/Mount Point:/ {print $2}')" = '/Volumes/T7 Data'
test "$(cd "$root/werkbestanden" && pwd -P)" = "$root/werkbestanden"
test "$(cd "$root/Resultaten" && pwd -P)" = "$root/Resultaten"
test ! -L "$work" && test ! -L "$results"
mkdir -p "$work/tmp" "$results"
test "$(cd "$work/tmp" && pwd -P)" = "$work/tmp"
export TMPDIR="$work/tmp" PYTHONDONTWRITEBYTECODE=1
[[ ! -e "$results/kaveloppervlakten.csv" ]]
if [[ ! -e "$work/lgn2019-audit.json" ]]; then
    "$geo" "$scripts/lansu_lgn_mask.py" \
      --raster "$root/bronnen/LGN2019-WENR/LGN2019_WCS_kleuren.tif" \
      --sld "$prepared/LGN2020/LGN2020.sld" --year 2019 \
      --mask "$work/lgn2019-masker.tif" --distance "$work/lgn2019-afstand.npy" \
      --audit "$work/lgn2019-audit.json"
fi
if [[ ! -s "$work/proefkavels.geojson" ]]; then
    ogr2ogr -f GeoJSON "$work/proefkavels.geojson" "$prepared/pilotplots.gpkg" pilotplots
fi
"$model" "$scripts/lansu_l1_2020.py" \
  --checkpoint "$root/bronnen/Eva-Lansu-L1-2026-12-17/weights/unet_L1_RGB_I_DEM_CH_DIST-lowest_loss_00000704" \
  --mask "$work/lgn2019-masker.tif" --distance "$work/lgn2019-afstand.npy" \
  --plots "$work/proefkavels.geojson" \
  --rgb-cir "$root/bronnen/lansu-modelinvoer-2020-2026-11-13/downloads" \
  --ahn '/Volumes/T7 Data/Home_Ton/Meijendel data/Habitat/Hoogte_AHN/2020' \
  --output "$results" --device "${LANSU_DEVICE:-mps}" --block "${LANSU_BLOCK:-640}"
gdalbuildvrt -srcnodata 255 -vrtnodata 255 "$results/L1_2020_vijf_kavels.vrt" "$results"/L1_2020_30*.tif
