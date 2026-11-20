#!/usr/bin/env bash
#
# verify.sh — the single quality gate for this repo.
#
# One entrypoint that a human, a git hook, and CI can all call, so the
# list of checks lives in exactly one place. Runs the fast, deterministic
# checkers. Any failure aborts immediately (fail-fast) and exits non-zero,
# which is the signal a hook or CI reads to block a commit/push.
#
# Deliberately NOT here:
#   - check-links.py       hits the network, flaky -> belongs in a nightly job
#   (backend test-facts.mjs runs below when the sibling repo is present;
#    it guards facts.js + grounding.js, fact surfaces 6 and 7)

set -euo pipefail

# Run from this script's own directory so it works no matter where it is
# called from (repo root, a hook, or CI). The checkers resolve the repo
# root themselves, so running them from scripts/ is the known-good state.
cd "$(dirname "$0")"

checks=(
  check-portfolio-v3.py
  check-public-facts.py
  check-canon.py
  check-agent-harness.py
  check-receipts.py
  check-dupes.py
  check-design-system.py
  check-analytics-selectors.py
)

for check in "${checks[@]}"; do
  echo "→ $check"
  python3 "$check"
done

# Fact surfaces 6 and 7 (the voice agent's facts.js and grounding.js) live in
# the sibling backend repo. Run their guard here so a site commit cannot land
# while the agent says something the site no longer does (2026-11-20 drift).
# Skips, loudly, where the sibling is absent (e.g. a Sculptor worktree).
BACKEND="../../portfolio-voice-backend"
if [ -f "$BACKEND/test-facts.mjs" ]; then
  echo "→ portfolio-voice-backend/test-facts.mjs"
  (cd "$BACKEND" && node test-facts.mjs)
else
  echo "SKIP  portfolio-voice-backend not found next to this repo; agent facts unchecked"
fi

echo "✓ verify.sh passed — all checks PASSED"
