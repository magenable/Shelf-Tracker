#!/usr/bin/env bash
# Weekly loop: audit Hot 20 -> score -> report. For cron or manual use.
set -euo pipefail
cd "$(dirname "$0")"

python audit.py --scope hot20
python score.py --latest
python weekly_report.py --notes "${NOTES:-none provided}"
