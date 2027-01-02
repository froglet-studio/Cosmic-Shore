#!/usr/bin/env bash
# Compile the SHIPPED Scarab Rally circuit, Track Forge laps, road and scenery (ScarabRallyCircuit, ScarabRallyTrackForge,
# ScarabRallyRoad, ScarabRallyScenery, the Skim Race set pieces the scenery calls) and their SHIPPED edit-mode tests
# (ScarabRallyRoadTests, ScarabRallyTrackForgeTests) against the Skim Race
# harness's Unity shim and the Switchback harness's NUnit shim with Roslyn, and RUN every [Test] - no Unity.
#
#   bash Tools/Build/scarab_rally_road_harness/run.sh              # every test; exit 0 = all passed
#   bash Tools/Build/scarab_rally_road_harness/run.sh --report     # each rung's measurements (lap, walls, prisms, colours),
#                                                                  # for the circuits and then for the Track Forge laps
#   bash Tools/Build/scarab_rally_road_harness/run.sh --dump DIR   # each rung's rings and prisms as CSV, for a picture
#                                                                  # (I1.csv..I4.csv the circuits, TF1.csv..TF4.csv Track Forge)
#   bash Tools/Build/scarab_rally_road_harness/run.sh --self-test  # the tests, plus negative controls that must FAIL
#
# Run from the repo root. Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
cd "$ROOT"
A="$ROOT/Assets/_Scripts/Controller/Arcade"
SW="$ROOT/Tools/Build/switchback_sim_harness"
pick_root() {
  for r in "${DOTNET_ROOT:-}" "$HOME/.dotnet" "$(dirname "$(command -v dotnet 2>/dev/null || echo /nonexistent/x)")"; do
    [ -n "$r" ] && ls "$r"/sdk/*/Roslyn/bincore/csc.dll >/dev/null 2>&1 && { echo "$r"; return; }
  done
  echo "no .NET SDK with Roslyn (set DOTNET_ROOT)" >&2; exit 3
}
DOTNET_ROOT="$(pick_root)"
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | tail -1)
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
OUT="${TMPDIR:-/tmp}/scarab_rally_road_harness"
mkdir -p "$OUT"

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

build() {   # $1 = output name, $2 = main type, $3.. = replacements "Name.cs=path"
  local name="$1" main="$2"; shift 2
  : > "$OUT/refs.rsp"
  for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/refs.rsp"; done
  : > "$OUT/files.rsp"
  for f in "$ROOT/Tools/Build/skimrace_sim_harness/UnityShim.cs" "$SW/ShimExtra.cs" "$SW/NUnitShim.cs" "$SW/TestRunner.cs" \
    "$HERE/Shim.cs" "$HERE/Report.cs" \
    "$ROOT/Assets/_Scripts/Data/Enums/PrismKind.cs" "$ROOT/Assets/_Scripts/Data/Enums/GameModes.cs" "$A/Racing/RaceCourseGeometry.cs" \
    "$A/Switchback/SwitchbackCourse.cs" "$A/Switchback/SwitchbackBlastRun.cs" "$A/Switchback/SwitchbackFeatures.cs" \
    "$A/Breakwater/BreakwaterStationBuilder.cs" "$A/Breakwater/BreakwaterCourse.cs" \
    "$A/Spearline/SpearlineSeals.cs" "$A/Spearline/SpearlineRuins.cs" \
    "$A/SkimRaceRuins.cs" "$A/SkimRaceLifeformSites.cs" "$A/SkimRaceSetPieces.cs" "$A/SkimRaceSetPieceShapes.cs" "$A/SkimRaceSetPieceChoices.cs" "$A/SkimRaceHoops.cs" \
    "$ROOT/Assets/_Scripts/Controller/Environment/Spawning/FloraPlantingSite.cs" \
    "$A/ScarabRally/ScarabRallyCourse.cs" "$A/ScarabRally/ScarabRallyRuins.cs" "$A/ScarabRally/ScarabRallyCircuit.cs" \
    "$A/ScarabRally/ScarabRallyRoad.cs" "$A/ScarabRally/ScarabRallyScenery.cs" \
    "$A/ScarabRally/ScarabRallyTrackForge.cs" "$A/ScarabRally/ScarabRallyTrackForgeData.cs" "$A/ScarabRally/ScarabRallyCourseSource.cs" \
    "$ROOT/Assets/_Scripts/Tests/Editor/ScarabRallyRoadTests.cs" "$ROOT/Assets/_Scripts/Tests/Editor/ScarabRallyTrackForgeTests.cs"; do
    for r in "$@"; do [ "$(basename "$f")" = "${r%%=*}" ] && f="${r#*=}"; done
    [ -f "$f" ] && printf '"%s"\n' "$(native "$f")" >> "$OUT/files.rsp"
  done
  "$DOTNET" "$(native "$CSC")" -nologo -langversion:latest -nostdlib -noconfig -optimize+ "@$(native "$OUT/refs.rsp")" \
    -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587,CS0219 \
    -target:exe -main:"$main" -out:"$(native "$OUT/$name.dll")" "@$(native "$OUT/files.rsp")" 1>&2
  V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
  printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
    "${V%%.*}" "$V" > "$OUT/$name.runtimeconfig.json"
}

run() { "$DOTNET" "$(native "$OUT/$1.dll")" "${@:2}"; }

case "${1:-}" in
  --report) build report ScarabRallyRoadReport; run report; exit 0 ;;
  --dump)   build report ScarabRallyRoadReport; mkdir -p "$2"; run report --dump "$2"; exit 0 ;;
esac

build tests TestRunner
set +e; run tests > "$OUT/result.txt"; rc=$?; set -e
cat "$OUT/result.txt"
[ $rc -eq 0 ] || exit $rc
[ "${1:-}" = "--self-test" ] || exit 0

# Negative controls: each mutated copy of a shipped file must make the tests fail.
mutate() {   # $1 = label, $2 = file name, $3 = sed expression, $4 = probe the mutated copy must contain
  local src; src=$(ls "$A/ScarabRally/$2")
  sed "$3" "$src" > "$OUT/neg_$2"
  grep -q "$4" "$OUT/neg_$2" || { echo "the mutation did not apply: $1"; exit 1; }
  build neg TestRunner "$2=$OUT/neg_$2"
  set +e; run neg > "$OUT/neg.txt"; local nrc=$?; set -e
  if [ $nrc -eq 0 ]; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate "a rung has the wrong ring count" ScarabRallyCircuit.cs 's/{ 8, 10, 14, 13 }/{ 8, 10, 14, 14 }/' '{ 8, 10, 14, 14 }'
mutate "I4 has I2's corners" ScarabRallyCircuit.cs 's/{ 0f, 170f, 95f, 64f }/{ 0f, 170f, 95f, 170f }/' '95f, 170f }'
mutate "the slabs stop at the centre line" ScarabRallyRoad.cs 's/{ 0f, 0f, 6f, 8f }/{ 0f, 0f, 0f, 0f }/' '{ 0f, 0f, 0f, 0f }'
mutate "the walls stand at the rings" ScarabRallyRoad.cs 's/if (lap.Ahead(i - ringKeep, ring) <= gap + 2 \* ringKeep) ok = false;/if (lap.Ahead(i - ringKeep, ring) <= gap + 2 * ringKeep) near = true;/; s/free\[i\] = ok;/free[i] = ok \&\& near;/; s/bool ok = true;/bool ok = true, near = false;/' 'free\[i\] = ok && near;'
mutate "a chevron may stand in a mouth" ScarabRallyRoad.cs 's/MouthKeep = 30f/MouthKeep = 0f/' 'MouthKeep = 0f'
mutate "both slabs of a pair on one side" ScarabRallyRoad.cs 's/((c + slab) % 2 == 0 ? 1f : -1f)/(c % 2 == 0 ? 1f : -1f)/' '(c % 2 == 0 ? 1f : -1f)'
mutate "the AI is shoved into the slab" ScarabRallyRoad.cs 's/shove = -wall.Side;/shove = wall.Side;/' 'shove = wall.Side;'
mutate "the scenery may stand on the road" ScarabRallyScenery.cs 's/Mathf.Max(0f, push)/0f/; s/ - size < keep) return false;/ < 0f) return false;/' ' < 0f) return false;'
mutate "the scenery keeps Skim Race's colours" ScarabRallyScenery.cs 's/if (p.Domain != main) continue;/if (true) continue;/' 'if (true) continue;'
mutate "Skim Race's track pieces count as scenery" ScarabRallyScenery.cs 's/ and <= SkimRaceSetPieces.Shell;/;/' '>= SkimRaceSetPieces.Cluster;'
mutate "I1 is as dense as I4" ScarabRallyScenery.cs 's/{ 0.2f, 0.8f, 1f, 1f }/{ 1f, 1f, 1f, 1f }/' '{ 1f, 1f, 1f, 1f }'
mutate "the Track Forge switch is ignored" ScarabRallyTrackForge.cs 's/if (trackForgeLaps)$/if (true)/' 'if (true)'
mutate "a Track Forge lap that does not fit the shell is raced anyway" ScarabRallyTrackForge.cs 's/if (Fits(lap, inner, outer)) return lap;/if (lap != null) return lap;/' 'if (lap != null) return lap;'
mutate "the authored up is not squared to the road" ScarabRallyTrackForge.cs 's/up = (up - t \* Vector3.Dot(up, t)).normalized;/up = up.normalized;/' 'up = up.normalized;'
mutate "a Track Forge lap loses a ring" ScarabRallyTrackForgeData.cs '0,/new\[\] { 0, [0-9]*, /s/new\[\] { 0, [0-9]*, /new[] { 0, \/\*ring dropped\*\/ /' 'ring dropped'
echo "self-test OK"
