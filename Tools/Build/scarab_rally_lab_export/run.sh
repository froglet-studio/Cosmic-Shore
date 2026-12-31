#!/usr/bin/env bash
# The Vessel Studio's Scarab page flies the REAL Scarab Rally: this compiles the shipped lap (the Track Forge laps, or the
# circuits when the scene's switch is off), its road and juke walls, its scenery and its ruins with Roslyn (no Unity) and
# writes them as one JavaScript data file.
#
#   bash Tools/Build/scarab_rally_lab_export/run.sh           # write Docs/Studios/VesselStudio/scarab-rally-course.js
#   bash Tools/Build/scarab_rally_lab_export/run.sh --check   # exit 1 when the committed file drifted from the game
#
# Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
cd "$ROOT"
A="$ROOT/Assets/_Scripts/Controller/Arcade"
SW="$ROOT/Tools/Build/switchback_sim_harness"
DEST="$ROOT/Docs/Studios/VesselStudio/scarab-rally-course.js"
S='Assets/_Scenes/Multiplayer Scenes/MinigameScarabRally.unity'
grep -q 'courseOuterRadius: 1080$' "$S" && grep -q 'courseInnerRadiusFallback: 480$' "$S" && grep -q 'innerRadiusNucleusFactor: 1.22$' "$S" \
  || { echo "the scene's course shell changed: change Inner / Outer / NucleusFactor in Export.cs" >&2; exit 2; }
FORGE=$(sed -n 's/^  raceTrackForgeLaps: \([01]\).*/\1/p' "$S"); [ -n "$FORGE" ] || { echo "the scene no longer says raceTrackForgeLaps" >&2; exit 2; }
if grep -q '^  laysRoad: 0\|^  laysScenery: 0\|^  layObstacles: 1' "$S"; then echo "the scene lays its road, scenery or obstacles differently now: change Export.cs" >&2; exit 2; fi
pick_root() {
  for r in "${DOTNET_ROOT:-}" "$HOME/.dotnet" "$(dirname "$(command -v dotnet 2>/dev/null || echo /nonexistent/x)")"; do
    [ -n "$r" ] && ls "$r"/sdk/*/Roslyn/bincore/csc.dll >/dev/null 2>&1 && { echo "$r"; return; }
  done
  echo "no .NET SDK with Roslyn (set DOTNET_ROOT)" >&2; exit 3
}
DOTNET_ROOT="$(pick_root)"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | tail -1)
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
OUT="${TMPDIR:-/tmp}/scarab_rally_lab_export"
mkdir -p "$OUT"
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
: > "$OUT/a.rsp"
for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/a.rsp"; done
for f in "$ROOT/Tools/Build/skimrace_sim_harness/UnityShim.cs" "$SW/ShimExtra.cs" "$ROOT/Tools/Build/scarab_rally_road_harness/Shim.cs" \
  "$ROOT/Assets/_Scripts/Data/Enums/PrismKind.cs" "$ROOT/Assets/_Scripts/Data/Enums/GameModes.cs" "$A/Racing/RaceCourseGeometry.cs" \
  "$A/Switchback/SwitchbackCourse.cs" "$A/Switchback/SwitchbackBlastRun.cs" "$A/Switchback/SwitchbackFeatures.cs" \
  "$A/Breakwater/BreakwaterStationBuilder.cs" "$A/Breakwater/BreakwaterCourse.cs" \
  "$A/Spearline/SpearlineSeals.cs" "$A/Spearline/SpearlineRuins.cs" \
  "$A/SkimRaceRuins.cs" "$A/SkimRaceLifeformSites.cs" "$A/SkimRaceSetPieces.cs" "$A/SkimRaceSetPieceShapes.cs" "$A/SkimRaceSetPieceChoices.cs" "$A/SkimRaceHoops.cs" \
  "$ROOT/Assets/_Scripts/Controller/Environment/Spawning/FloraPlantingSite.cs" \
  "$A/ScarabRally/ScarabRallyCourse.cs" "$A/ScarabRally/ScarabRallyRuins.cs" "$A/ScarabRally/ScarabRallyCircuit.cs" \
  "$A/ScarabRally/ScarabRallyRoad.cs" "$A/ScarabRally/ScarabRallyScenery.cs" "$A/ScarabRally/ScarabRallyCourseSource.cs" \
  "$A/ScarabRally/ScarabRallyTrackForge.cs" "$A/ScarabRally/ScarabRallyTrackForgeData.cs" "$HERE/Export.cs"; do
  printf '"%s"\n' "$(native "$f")" >> "$OUT/a.rsp"
done
"$DOTNET_ROOT/dotnet" "$(native "$CSC")" -nologo -langversion:latest -nostdlib -noconfig -optimize+ \
  -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587,CS0219 \
  -target:exe -main:ScarabRallyLabExport -out:"$(native "$OUT/export.dll")" "@$(native "$OUT/a.rsp")" 1>&2
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
  "${V%%.*}" "$V" > "$OUT/export.runtimeconfig.json"
"$DOTNET_ROOT/dotnet" "$(native "$OUT/export.dll")" "$(native "$OUT/course.js")" "$FORGE"
if [ "${1:-}" = "--check" ]; then
  if ! cmp -s <(tr -d '\r' < "$DEST") "$OUT/course.js"; then echo "DRIFT: $DEST is not what the game lays (run Tools/Build/scarab_rally_lab_export/run.sh)"; exit 1; fi
  echo "OK: the Scarab page's courses match the game"; exit 0
fi
cp "$OUT/course.js" "$DEST"; echo "wrote $DEST ($(($(wc -c < "$DEST") / 1024)) KB)"
