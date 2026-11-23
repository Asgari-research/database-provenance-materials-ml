#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 1 ]; then echo "Usage: bash scripts/full_recompute.sh /path/to/raw-data [output-root]" >&2; exit 2; fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA_ROOT="$1"
OUTPUT_ROOT="${2:-$ROOT/runs/publication_recompute}"
python "$ROOT/database_imprint_pipeline.py" --data-root "$DATA_ROOT" --output-root "$OUTPUT_ROOT" --save-mode thorough --ram-mode light --comprehensive-level publication --random-seed 42 --n-jobs 1 --export-pdf
