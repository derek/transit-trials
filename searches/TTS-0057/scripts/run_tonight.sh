#!/usr/bin/env bash
# Set up a fresh cloud machine and run (or resume) the blind test. Safe to run again: finished stars are skipped.
#   TT_MODEL=<model id> bash searches/TTS-0057/scripts/run_tonight.sh
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
VENV=${VENV:-/home/user/venv}
METHOD=${TT_METHOD_DIR:-/home/user/method}
: "${TT_MODEL:?set TT_MODEL to the model id doing this run (docs/MODELS.md)}"

if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c "import triceratops.triceratops, leo_vetter" 2>/dev/null; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  "$VENV/bin/pip" install -q --require-hashes -r "$REPO/requirements.lock"
  "$VENV/bin/pip" install -q triceratops leo-vetter
  "$VENV/bin/pip" install -q --require-hashes -r "$REPO/requirements.lock"   # put pinned versions back
  "$VENV/bin/pip" install -q "setuptools<81"                                  # pytransit still imports pkg_resources
  "$VENV/bin/python" "$REPO/searches/TTS-0057/scripts/patch_pytransit.py"     # numpy 2: np.int and trapz are gone
fi
"$VENV/bin/python" -c "import triceratops.triceratops, leo_vetter" || { echo "TRICERATOPS or LEO-Vetter does not import: fix before running"; exit 1; }
if [ ! -d "$METHOD/tools" ]; then
  git -C "$REPO" fetch -q origin main || true
  git -C "$REPO" worktree add -f "$METHOD" 98dc7a9
fi
export TT_METHOD_DIR="$METHOD" TT_MODEL
mkdir -p /mnt/project-files/blind-test/TTS-0057/run
exec "$VENV/bin/python" "$REPO/searches/TTS-0057/scripts/run_blind.py" all
