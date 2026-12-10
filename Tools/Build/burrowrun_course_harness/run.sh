#!/usr/bin/env bash
# Compile the SHIPPED Burrow Run course (RaceCourseGeometry, JewelWaspRingHop, BurrowRunCourse) and its SHIPPED edit-mode
# tests (BurrowRunCourseTests, and BurrowRunRuinsTests: Spearline's I4 ruins on this lap) against race_course_source_harness's Unity math stub and an NUnit shim with Roslyn, and RUN
# every [Test] - 200 seeds a rung in seconds, no Unity.
#
#   bash Tools/Build/burrowrun_course_harness/run.sh               # every test; exit 0 = all passed
#   bash Tools/Build/burrowrun_course_harness/run.sh --sweep       # the ladder and a race-clock model per rung
#   bash Tools/Build/burrowrun_course_harness/run.sh --ruins       # the I4 ruins per seed
#   bash Tools/Build/burrowrun_course_harness/run.sh --self-test   # ...plus negative controls that must FAIL
#
# Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
A="$ROOT/Assets/_Scripts"
pick_root() {
  for r in "${DOTNET_ROOT:-}" "$HOME/.dotnet" "$(dirname "$(readlink -f "$(command -v dotnet 2>/dev/null || echo /nonexistent/x)")")"; do
    [ -n "$r" ] && ls "$r"/sdk/*/Roslyn/bincore/csc.dll >/dev/null 2>&1 && { echo "$r"; return; }
  done
  echo "no .NET SDK with Roslyn (set DOTNET_ROOT)" >&2; exit 3
}
DOTNET_ROOT="$(pick_root)"
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | tail -1)
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
OUT="${TMPDIR:-/tmp}/burrowrun_course_harness"
mkdir -p "$OUT"
COURSE="$A/Controller/Arcade/BurrowRun/BurrowRunCourse.cs"

build() {   # $1 = course source, $2 = output name
  : > "$OUT/refs.rsp"
  for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$d" >> "$OUT/refs.rsp"; done
  : > "$OUT/files.rsp"
  for f in "$ROOT/Tools/Build/race_course_source_harness/UnityMath.cs" "$HERE/Shim.cs" "$HERE/NUnitShim.cs" "$HERE/Runner.cs" \
    "$A/Controller/Arcade/Racing/RaceCourseGeometry.cs" \
    "$A/Controller/Vessel/R_VesselActions/Executors/JewelWaspRingHop.cs" \
    "$A/Data/Enums/PrismKind.cs" "$A/Controller/Arcade/Spearline/SpearlineSeals.cs" "$A/Controller/Arcade/Spearline/SpearlineRuins.cs" \
    "$1" "$A/Tests/Editor/BurrowRunCourseTests.cs" "$A/Tests/Editor/BurrowRunRuinsTests.cs"; do
    printf '"%s"\n' "$f" >> "$OUT/files.rsp"
  done
  "$DOTNET" "$CSC" -nologo -langversion:latest -nostdlib -noconfig -optimize+ "@$OUT/refs.rsp" \
    -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587 \
    -target:exe -main:Runner -out:"$OUT/$2.dll" "@$OUT/files.rsp" 1>&2
  V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
  printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
    "${V%%.*}" "$V" > "$OUT/$2.runtimeconfig.json"
}
run() { "$DOTNET" "$OUT/$1.dll" "${@:2}"; }

build "$COURSE" burrowrun
if [ "${1:-}" = "--sweep" ]; then run burrowrun --sweep; exit 0; fi
if [ "${1:-}" = "--ruins" ]; then run burrowrun --ruins; exit 0; fi
run burrowrun
if [ "${1:-}" = "--self-test" ]; then
  # Negative controls: a mutated copy of the shipped course must FAIL the shipped tests.
  control() {   # $1 = name, $2 = sed expression
    sed "$2" "$COURSE" > "$OUT/$1.cs"
    if cmp -s "$COURSE" "$OUT/$1.cs"; then echo "SELF-TEST BROKEN: $1 changed nothing" >&2; exit 4; fi
    build "$OUT/$1.cs" "$1"
    if run "$1" >/dev/null; then echo "SELF-TEST FAILED: $1 passed the tests" >&2; exit 5; fi
    echo "negative control fired: $1"
  }
  control links_past_reach 's/LinkFill = new\[\] { 0.75f, 0.85f, 0.88f, 0.92f }/LinkFill = new[] { 0.75f, 1.05f, 0.88f, 0.92f }/'
  control gap_hoppable 's/=> LongestReach(s) \* GapClearShare + ExitDistance + s.GapFlown;/=> LongestReach(s) * 0.7f;/'
  control flat_top_rungs 's/BendDegrees = new\[\] { 10f, 17f, 34f, 42f }/BendDegrees = new[] { 10f, 17f, 10f, 10f }/'
fi
