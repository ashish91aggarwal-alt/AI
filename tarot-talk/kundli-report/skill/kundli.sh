#!/usr/bin/env bash
# Runs the kundli report from the live engine and remedy rulebook in the AI repo. This skill holds no copy of either.
# Usage: bash scripts/kundli.sh --name "Full Name" --date 1995-02-14 --time 10:20 --place Jaipur --out "Kundli report Full Name.pdf" [more options]
set -euo pipefail
REPO_URL="https://github.com/ashish91aggarwal-alt/AI.git"
# 1. use the repo already in this session if there is one, else a fresh shallow clone
DIR=""
for d in "${KUNDLI_REPO:-}" "$HOME/AI" "/home/claude/AI" "$PWD"; do
  [ -n "$d" ] && [ -f "$d/tarot-talk/kundli-report/build.js" ] && [ -f "$d/tarot-talk/astro-engine/rules/remedy_rulebook.py" ] && { DIR="$d"; break; }
done
if [ -z "$DIR" ]; then
  DIR="${TMPDIR:-/tmp}/tt-kundli-engine"
  if [ -d "$DIR/.git" ]; then git -C "$DIR" pull -q --ff-only >&2
  else git clone -q --depth 1 --filter=blob:none --sparse "$REPO_URL" "$DIR" >&2 && git -C "$DIR" sparse-checkout set tarot-talk/kundli-report tarot-talk/astro-engine >&2; fi
else
  git -C "$DIR" pull -q --ff-only >&2 || { echo "Could not update the engine from the repo, so no report (it would not be the latest engine)." >&2; exit 5; }
fi
K="$DIR/tarot-talk/kundli-report"
echo "Engine: $(git -C "$DIR" log -1 --format='%h %cd' --date=short)" >&2
python3 -c "import swisseph" 2>/dev/null || pip install -q --break-system-packages pyswisseph >&2 || true
# 2. build fresh, then the two gates; any failure stops the report
node "$K/build.js" >&2
node "$K/test_model.js" >/dev/null 2>&1 || { echo "test_model failed: engine maths disagrees with the Python model. No report." >&2; exit 4; }
node "$K/content_gate.js" >/dev/null 2>&1 || { node "$K/content_gate.js" 2>/dev/null | tail -20 >&2; echo "content gate failed: something went missing. No report." >&2; exit 4; }
node "$K/client_gate.js" >/dev/null 2>&1 || { node "$K/client_gate.js" 2>/dev/null | tail -20 >&2; echo "client gate failed: the client copy broke a wording, length or safety rule. No report." >&2; exit 4; }
node "$K/v4_gate.js" >/dev/null 2>&1 || { node "$K/v4_gate.js" 2>/dev/null | tail -20 >&2; echo "v4 gate failed: a fact repeats or a chapter is missing. No report." >&2; exit 4; }
node "$K/test_guide_gate.js" >/dev/null 2>&1 || { node "$K/test_guide_gate.js" 2>/dev/null | tail -10 >&2; echo "guide gate tests failed: a consultation question could clash with the client's life. No report." >&2; exit 4; }
python3 "$DIR/tarot-talk/astro-engine/tests/test_remedy_bank.py" >/dev/null 2>&1 || { python3 "$DIR/tarot-talk/astro-engine/tests/test_remedy_bank.py" 2>/dev/null | tail -10 >&2; echo "remedy bank gate failed: a remedy table is not in the bank. No report." >&2; exit 4; }
# 3. the report itself
node "$K/dist/make_report.js" "$@"
