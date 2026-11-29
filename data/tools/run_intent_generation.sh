#!/usr/bin/env bash
# Run upstream's extract_intent.py (B2 Intent Generator) on the prepared input
# and copy the result into this repo. Paraphrasing (B3) is NOT run here; it is
# an optional later step (see docs/specs/phase-2-offline-prep.md).
#
# Usage: data/tools/run_intent_generation.sh [UPSTREAM_DIR]
# Run data/tools/setup_upstream.sh first.
set -euo pipefail

PIN=b0d14abeed896d7805ba12e570da7088d3a16853
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
UPSTREAM_DIR="$(cd "${1:-${UPSTREAM_DIR:-$REPO_ROOT/../trustworthy-chatbot}}" && pwd)"
VENV="$UPSTREAM_DIR/../safechat-intent-venv"
NAME=safechat_prepared.csv
export NLTK_DATA="$UPSTREAM_DIR/../safechat-nltk-data"

[ "$(git -C "$UPSTREAM_DIR" rev-parse HEAD)" = "$PIN" ] || { echo "Upstream is not at the pinned commit $PIN" >&2; exit 1; }
[ -z "$(git -C "$UPSTREAM_DIR" status --porcelain)" ] || { echo "Upstream clone has local changes; refusing." >&2; exit 1; }

python3 "$REPO_ROOT/data/tools/preflight.py"

cp "$REPO_ROOT/data/output/prepared_input.csv" "$UPSTREAM_DIR/data/input/$NAME"
restore() { git -C "$UPSTREAM_DIR" checkout --quiet -- data/input; git -C "$UPSTREAM_DIR" clean -fdq data/input; }
trap restore EXIT

( cd "$UPSTREAM_DIR" && "$VENV/bin/python" code/extract_intent.py -f "$NAME" )

cp "$UPSTREAM_DIR/data/input/Chat_intent.csv" "$REPO_ROOT/data/output/Chat_intent.csv"
python3 "$REPO_ROOT/data/tools/check_intents.py"
