#!/usr/bin/env bash
# The arcade fidelity check as a harness (a Tools/Build/*_harness folder with a run.sh, the form every other
# headless check in this repo has, so anything that walks those folders runs this one too).
#
# Every card on the Arcade and Arena rosters, with no Unity and no per-game code:
#   contract   the card has the standard arcade architecture: launch panel, spawner, scoreboard, results, domains
#              (Tools/Build/check_arcade_contract.py, about 2 s)
#   matrix     the card is opened on the real configure modal on the engine port, a player's presses (or none) are
#              made, Start is pressed, and what the panel SHOWED = what was LAUNCHED = what was SEATED = what the
#              scoreboard REPORTS (Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs, about 90 s)
#
#   bash Tools/Build/arcade_fidelity_harness/run.sh                  # every card; exit 0 = clean
#   bash Tools/Build/arcade_fidelity_harness/run.sh --card Joust     # one card (asset or display name)
#   bash Tools/Build/arcade_fidelity_harness/run.sh --realplay       # ...and PLAY the quick set from the real menu
#                                                                    # to the end screen on Amoebius (minutes)
# Every argument goes to Tools/Build/arcade_fidelity.py (see its --help).
#
# Exit 0 = clean. 1 = a contract finding or a launch mismatch. 2 = a layer could not run (never a pass).
# The matrix needs the .NET 10 SDK ($DOTNET10_ROOT, default ~/.dotnet10). Where the repo has
# Tools/Build/ensure_dotnet.sh it is asked for the SDK first; otherwise arcade_fidelity.py prints the two lines
# that install it.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
SDK_ROOT="${DOTNET10_ROOT:-$HOME/.dotnet10}"
have_sdk10() {
  { [ -x "$SDK_ROOT/dotnet" ] && "$SDK_ROOT/dotnet" --list-sdks 2>/dev/null | grep -q '^10\.'; } \
    || dotnet --list-sdks 2>/dev/null | grep -q '^10\.'
}
if ! have_sdk10 && [ -f Tools/Build/ensure_dotnet.sh ]; then
  bash Tools/Build/ensure_dotnet.sh --sdk >&2 || true
fi
exec python3 Tools/Build/arcade_fidelity.py "$@"
