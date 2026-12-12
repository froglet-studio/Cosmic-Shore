#!/usr/bin/env bash
# The gates /ship runs on the merged tree before the PR (SKILL.md 1.5). A READER script: it writes nothing.
#
# Shared from froglet-tools, so it runs the GAME's gates: `.froglet/game.json` "ship": {"gates": "<command>"}
# (Cosmic Shore: python3 Tools/Build/ship_gates.py, the static checks bleeding-edge-guard.yml runs, every asset
# generator's --check and the headless reference compile), else each command in "checks", else the shared checks
# every game has. Add a gate to the game's own gate list, never here.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
setting() { python3 .froglet/tools/froglet_game.py "$1" 2>/dev/null; }
gates=$(python3 -c 'import json,sys; d=json.load(open(".froglet/game.json")) if __import__("os").path.exists(".froglet/game.json") else {}; print((d.get("ship") or {}).get("gates",""))' 2>/dev/null)
if [ -n "$gates" ]; then
  exec $gates "$@"
fi
checks=$(python3 -c 'import json,os; d=json.load(open(".froglet/game.json")) if os.path.exists(".froglet/game.json") else {}; print("\n".join(d.get("checks") or []))' 2>/dev/null)
fail=0
if [ -n "$checks" ]; then
  while IFS= read -r c; do
    [ -z "$c" ] && continue
    if bash -c "$c" >/tmp/gate.$$ 2>&1; then echo "PASS  $c"; else echo "FAIL  $c"; tail -20 /tmp/gate.$$; fail=1; fi
  done <<< "$checks"
else
  echo "No game gates in .froglet/game.json (\"ship\": {\"gates\": ...} or \"checks\"): running the shared ones only."
fi
base="$(setting base)"; base="${base:-origin/main}"
for c in "python3 .froglet/tools/check_claude_md_size.py" "python3 .froglet/tools/check_large_files.py --base $base --head HEAD"; do
  if bash -c "$c" >/tmp/gate.$$ 2>&1; then echo "PASS  $c"; else echo "FAIL  $c"; tail -20 /tmp/gate.$$; fail=1; fi
done
rm -f /tmp/gate.$$
[ $fail = 0 ] && echo "gates: PASS" || echo "gates: FAIL"
exit $fail
