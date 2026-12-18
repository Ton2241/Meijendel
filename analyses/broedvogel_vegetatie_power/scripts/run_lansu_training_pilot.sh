#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
ROOT='/Volumes/T7 Data/Home_Ton/Meijendel data/Landbedekking'
WORK_ROOT="$ROOT/werkbestanden/lansu-zelftraining-2026-11-23"
DATASET_ROOT="$WORK_ROOT/runtime/data/data"
OUTPUT="$ROOT/Resultaten/${1:?Geef een nieuwe mapnaam voor de trainingsproef}"
SAMPLE_NAME="${2:-01CZ2_2020_17_4.tiff}"
PYTHON="$WORK_ROOT/runtime/venv/bin/python"
SCRIPT="$REPO_DIR/analyses/broedvogel_vegetatie_power/scripts/lansu_training_pilot.py"
TEST="$REPO_DIR/analyses/broedvogel_vegetatie_power/scripts/test_lansu_training_pilot.py"

[[ "$1" =~ ^lansu-zelftraining-[a-zA-Z0-9-]+$ ]]
test "$(/usr/sbin/diskutil info '/Volumes/T7 Data' | awk -F': *' '/Mount Point:/ {print $2}')" = '/Volumes/T7 Data'
test "$(cd "$ROOT/Resultaten" && pwd -P)" = "$ROOT/Resultaten"
test "$(cd "$WORK_ROOT/tmp" && pwd -P)" = "$WORK_ROOT/tmp"
mkdir "$OUTPUT"
export TMPDIR="$WORK_ROOT/tmp" PYTHONDONTWRITEBYTECODE=1

if [[ ! -x "$PYTHON" ]]; then
  echo "Trainingsruntime ontbreekt: $PYTHON" >&2
  exit 1
fi

"$PYTHON" -m pip check
"$PYTHON" "$TEST"
"$PYTHON" "$SCRIPT" audit "$DATASET_ROOT" --inspect-rasters \
  --output "$OUTPUT/trainingsdata_audit.json"
"$PYTHON" "$SCRIPT" smoke --device auto \
  --output "$OUTPUT/synthetische_smoke.json"
"$PYTHON" "$SCRIPT" dataset-smoke "$DATASET_ROOT" --name "$SAMPLE_NAME" \
  --device auto --input-size 316 \
  --output "$OUTPUT/trainingsdata_smoke.json"
"$PYTHON" -m pip freeze > "$OUTPUT/python_packages.txt"
