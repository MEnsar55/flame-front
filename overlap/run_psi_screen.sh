#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
Z="${1:-../psi/EXP_1_35_Plif.zip}"
python archive_metadata.py "$Z" plif_record_audit.json
for pair in FL144:16 FL174:25 FL218:4; do
  fl="${pair%:*}"; exp="${pair#*:}"
  python candidate_check.py "$Z" --run "$exp" --fl "$fl" --near-reference-ids 1 --controls 120:127 --output "${fl}_EXP${exp}_targeted_screen.csv"
done
python summarize_screen.py
