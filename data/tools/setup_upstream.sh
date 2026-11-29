#!/usr/bin/env bash
# Clone the upstream SafeChat repo OUTSIDE this repo, at a pinned commit, and
# create a small virtualenv for the intent-generation step only.
#
# Upstream (ai4society/trustworthy-chatbot) has no LICENSE file, so its code is
# never copied into this repo. This script only runs a separate, untouched clone.
#
# Usage: data/tools/setup_upstream.sh [UPSTREAM_DIR]
#   UPSTREAM_DIR defaults to ../trustworthy-chatbot next to this repo.
# Needs: git, and either uv (preferred) or python3.10/3.11 with venv.
set -euo pipefail

PIN=b0d14abeed896d7805ba12e570da7088d3a16853
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
UPSTREAM_DIR="${1:-${UPSTREAM_DIR:-$REPO_ROOT/../trustworthy-chatbot}}"

if [ ! -d "$UPSTREAM_DIR/.git" ]; then
  GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/ai4society/trustworthy-chatbot "$UPSTREAM_DIR"
fi
git -C "$UPSTREAM_DIR" fetch --quiet origin "$PIN" 2>/dev/null || true
git -C "$UPSTREAM_DIR" checkout --quiet "$PIN"
if [ -n "$(git -C "$UPSTREAM_DIR" status --porcelain)" ]; then
  echo "Upstream clone at $UPSTREAM_DIR has local changes; refusing to continue." >&2
  exit 1
fi

VENV="$UPSTREAM_DIR/../safechat-intent-venv"
if [ ! -d "$VENV" ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv --python 3.11 "$VENV"
    uv pip install --python "$VENV/bin/python" "nltk" "pandas<3"
  else
    python3.11 -m venv "$VENV"
    "$VENV/bin/pip" install "nltk" "pandas<3"
  fi
fi
# NLTK's own downloader refuses to run through an HTTPS proxy (SSRF guard), so
# fetch the three data packages directly and point NLTK_DATA at them.
NLTK_DIR="$UPSTREAM_DIR/../safechat-nltk-data"
fetch_nltk() {  # category package
  [ -d "$NLTK_DIR/$1/$2" ] && return 0
  mkdir -p "$NLTK_DIR/$1"
  curl -fsSL "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/$1/$2.zip" -o "$NLTK_DIR/$1/$2.zip"
  "$VENV/bin/python" -m zipfile -e "$NLTK_DIR/$1/$2.zip" "$NLTK_DIR/$1/"
}
fetch_nltk corpora stopwords
fetch_nltk corpora wordnet
fetch_nltk tokenizers punkt

echo "Upstream: $UPSTREAM_DIR @ $PIN"
echo "NLTK data: $NLTK_DIR"
echo "Venv:     $VENV"
