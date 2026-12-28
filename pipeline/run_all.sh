#!/usr/bin/env bash
# Michigan Time Machine - Delton region data pipeline (open sources only).
# Cached raw pulls are reused; pass --force to fetch_osm.py to refetch OSM.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 pipeline/fetch_osm.py "$@"
python3 pipeline/fetch_ms.py
python3 pipeline/fetch_dem.py
python3 pipeline/fetch_naip.py   # partial OK: NAIPPlus 504s, resumes from cache
python3 pipeline/build_manifest.py
python3 pipeline/validate.py
