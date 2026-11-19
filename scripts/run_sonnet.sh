#!/usr/bin/env bash
# Part 0 Sonnet 5.5 pages: the same stages and page counts as the Qwen and Gemma notebooks.
#
# Usage, from the repo root (needs ANTHROPIC_API_KEY in .env):
#   scripts/run_sonnet.sh 50      stage 50:  batch 1, first 50 briefs
#   scripts/run_sonnet.sh 60      stage 60:  batch 1, first 60 briefs (the v5 pilot)
#   scripts/run_sonnet.sh 150     stage 150: batch 1, first 150 briefs, plus batch 2 on the same 150 (repeat check)
#   scripts/run_sonnet.sh full    full run:  batch 1 and batch 2, all 449 briefs each (898 pages in all)
#
# CONFIG picks the config, default configs/sonnet.yaml. The v5 round: CONFIG=configs/sonnet_v5.yaml scripts/run_sonnet.sh 60
# (pages land in data/outputs/sonnet_v5/). Stage 60 is not one of the nested stages 50, 150, full: use it for the pilot only.
#
# Stages nest, as in the notebooks: each one only sends the pages that are not done yet. Every step prints
# how many pages it will send and an estimated cost, and asks before sending. Pages land in data/outputs/<config name>/.
# If the connection drops while waiting, run the same command again: it collects the batch already sent.
set -euo pipefail
cd "$(dirname "$0")/.."

gen() { .venv/bin/python -u -m src.generate_claude --config "${CONFIG:-configs/sonnet.yaml}" --out data/outputs "$@"; }

case "${1:-}" in
	50)   gen --batch 1 --sample 50 ;;
	60)   gen --batch 1 --sample 60 ;;
	150)  gen --batch 1 --sample 150; gen --batch 2 --sample 150 ;;
	full) gen --batch 1; gen --batch 2 ;;
	*)    echo "usage: scripts/run_sonnet.sh 50 | 60 | 150 | full" >&2; exit 2 ;;
esac
