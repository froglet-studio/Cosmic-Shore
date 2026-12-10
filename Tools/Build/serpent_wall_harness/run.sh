#!/usr/bin/env bash
# Compile the SHIPPED Serpent seed wall bookkeeping (SerpentWallEdgePool, SerpentWallStealPlanner) and its SHIPPED
# edit-mode tests (SerpentWallEdgePoolTests, SerpentWallStealPlannerTests) against race_course_source_harness's Unity
# math stub with Roslyn, and RUN every [Test], no Unity. The serpent_hood_harness pattern.
#
#   bash Tools/Build/serpent_wall_harness/run.sh              # every test; exit 0 = all passed
#   bash Tools/Build/serpent_wall_harness/run.sh --bench [h]  # old whole-wall steps vs the batches, wall (2h+1)^2
#
# Needs a .NET SDK (8+) or the nuget layout of unity_refcompile/dotnet_from_nuget.py: DOTNET_ROOT, else ~/.dotnet.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
A="$ROOT/Assets/_Scripts"
pick_root() {
  for r in "${DOTNET_ROOT:-}" "$HOME/.dotnet" "$(dirname "$(readlink -f "$(command -v dotnet 2>/dev/null || echo /nonexistent/x)")")" \
           /usr/lib/dotnet /usr/share/dotnet; do
    [ -n "$r" ] && ls "$r"/sdk/*/Roslyn/bincore/csc.dll >/dev/null 2>&1 && { echo "$r"; return; }
  done
  echo "no .NET SDK with Roslyn (set DOTNET_ROOT)" >&2; exit 3
}
DOTNET_ROOT="$(pick_root)"
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | tail -1)
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
OUT="${TMPDIR:-/tmp}/serpent_wall_harness"
mkdir -p "$OUT"
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

: > "$OUT/refs.rsp"
for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/refs.rsp"; done
: > "$OUT/files.rsp"
for f in "$ROOT/Tools/Build/race_course_source_harness/UnityMath.cs" "$ROOT/Tools/Build/serpent_hood_harness/Vector2Shim.cs" \
  "$HERE/Vector2IntShim.cs" "$HERE/NUnitShim.cs" "$HERE/Runner.cs" \
  "$A/Controller/Assemblers/SerpentWallEdgePool.cs" "$A/Controller/Assemblers/SerpentWallStealPlanner.cs" \
  "$A/Tests/Editor/SerpentWallEdgePoolTests.cs" "$A/Tests/Editor/SerpentWallStealPlannerTests.cs"; do
  printf '"%s"\n' "$(native "$f")" >> "$OUT/files.rsp"
done
"$DOTNET" "$CSC" -nologo -langversion:latest -nostdlib -noconfig -optimize+ "@$(native "$OUT/refs.rsp")" \
  -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587 \
  -target:exe -main:Runner -out:"$(native "$OUT/wall.dll")" "@$(native "$OUT/files.rsp")" 1>&2
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
  "${V%%.*}" "$V" > "$OUT/wall.runtimeconfig.json"
(cd "$ROOT" && "$DOTNET" "$(native "$OUT/wall.dll")" "$@")
