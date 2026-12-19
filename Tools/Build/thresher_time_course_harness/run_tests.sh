#!/usr/bin/env bash
# Compile the SHIPPED Thresher Time course (RaceCourseGeometry, ThresherTimeCourse, ThresherBelfry, ThresherTimeRuins and
# Spearline's ruins it calls) and its SHIPPED edit-mode tests (ThresherTimeCourseTests, ThresherBelfryTests,
# ThresherTimeRuinsTests) against the race-course harness's Unity math stub and an NUnit shim with Roslyn, and RUN every
# [Test] - no Unity (the clump lap, 2026-12-09; the waystation_tower_harness pattern).
#
#   bash Tools/Build/thresher_time_course_harness/run_tests.sh               # every test; exit 0 = none failed
#   bash Tools/Build/thresher_time_course_harness/run_tests.sh --self-test   # ...plus negative controls that must FAIL
#
# Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH. Builds in a scratch folder,
# never in the repo.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
A="$ROOT/Assets/_Scripts"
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
OUT="${TMPDIR:-/tmp}/thresher_time_course_tests"
mkdir -p "$OUT"

COURSE="$A/Controller/Arcade/ThresherTime/ThresherTimeCourse.cs"
BELFRY="$A/Controller/Arcade/ThresherTime/ThresherBelfry.cs"
cd "$ROOT"

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

build() {   # $1 = course source, $2 = belfry source, $3 = output name
  : > "$OUT/refs.rsp"
  for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/refs.rsp"; done
  : > "$OUT/files.rsp"
  for f in "$ROOT/Tools/Build/race_course_source_harness/UnityMath.cs" "$HERE/NUnitShim.cs" "$HERE/TestRunner.cs" \
    "$A/Controller/Arcade/Racing/RaceCourseGeometry.cs" "$1" "$2" \
    "$A/Data/Enums/PrismKind.cs" "$A/Controller/Arcade/Spearline/SpearlineSeals.cs" \
    "$A/Controller/Arcade/Spearline/SpearlineRuins.cs" "$A/Controller/Arcade/ThresherTime/ThresherTimeRuins.cs" \
    "$A/Tests/Editor/ThresherTimeCourseTests.cs" "$A/Tests/Editor/ThresherBelfryTests.cs" \
    "$A/Tests/Editor/ThresherTimeRuinsTests.cs"; do
    printf '"%s"\n' "$(native "$f")" >> "$OUT/files.rsp"
  done
  "$DOTNET" "$CSC" -nologo -langversion:latest -nostdlib -noconfig -optimize+ "@$(native "$OUT/refs.rsp")" \
    -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587 \
    -target:exe -main:TestRunner -out:"$(native "$OUT/$3.dll")" "@$(native "$OUT/files.rsp")" 1>&2
  V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
  printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
    "${V%%.*}" "$V" > "$OUT/$3.runtimeconfig.json"
}

run() { "$DOTNET" "$(native "$OUT/$1.dll")"; }

build "$COURSE" "$BELFRY" tests
set +e; run tests > "$OUT/result.txt"; rc=$?; set -e
cat "$OUT/result.txt"
[ $rc -eq 0 ] || exit $rc
[ "${1:-}" = "--self-test" ] || exit 0

# Negative controls: each mutated copy of the shipped source must make the tests fail.
negative() {   # $1 = label, $2 = course source, $3 = belfry source
  build "$2" "$3" neg
  set +e; run neg > "$OUT/neg.txt"; local nrc=$?; set -e
  if [ $nrc -eq 0 ]; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate() {   # $1 = label, $2 = file (course|belfry), $3 = sed expression, $4 = probe the mutated copy must contain
  local src; [ "$2" = course ] && src="$COURSE" || src="$BELFRY"
  sed "$3" "$src" > "$OUT/neg_$2.cs"
  grep -q "$4" "$OUT/neg_$2.cs" || { echo "the mutation did not apply: $1"; exit 1; }
  if [ "$2" = course ]; then negative "$1" "$OUT/neg_course.cs" "$BELFRY"; else negative "$1" "$COURSE" "$OUT/neg_belfry.cs"; fi
}
mutate "Headlong-sized legs: the clumps on a 400 u sphere, so no leg crosses the cell" course \
  's/ClumpSphereRadius = new\[\] { 660f, 720f, 770f, 810f }\[i\],/ClumpSphereRadius = new[] { 400f, 400f, 400f, 400f }[i],/' \
  'ClumpSphereRadius = new\[\] { 400f'
mutate "every clump on top of the first (no wander off one point)" course \
  's/Vector3 v = Corner(n, j);/Vector3 v = Corner(n, 0);/' 'Vector3 v = Corner(n, 0);'
mutate "ring 0 left where the shape puts it, off the spawn pole" course \
  's/p = RaceCourseGeometry.RotateAbout(p, tilt, tiltAngle);/p = p + 0f * tiltAngle * tilt;/' 'p = p + 0f'
mutate "a hairpin as tight as the cruise circle" course \
  's/HairpinRadius = new\[\] { 260f, 210f, 180f, 150f }\[i\],/HairpinRadius = new[] { 260f, 210f, 180f, 60f }[i],/' \
  'HairpinRadius = new\[\] { 260f, 210f, 180f, 60f }'
mutate "maces in the hairpins (every leg a straight)" belfry \
  's/public const float MaceMinLeg = 400f;/public const float MaceMinLeg = 0f;/' 'MaceMinLeg = 0f'
echo "thresher_time_course_harness tests self-test: ok"
