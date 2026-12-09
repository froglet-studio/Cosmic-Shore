#!/usr/bin/env bash
# Compile the SHIPPED Headlong stampede code (RaceCourseGeometry, HeadlongCircuit, RedlineTimeCrystals.Apex, HeadlongHedges),
# its I4 garden ruins (HeadlongRuins, on Spearline's SpearlineRuins), its starting debris (HeadlongDebris) and their SHIPPED edit-mode tests (HeadlongHedgesTests,
# HeadlongRuinsTests, HeadlongDebrisTests) against race_course_source_harness's Unity math stub and an NUnit
# shim with Roslyn, and RUN every [Test] - the 400-seed ladder in a few seconds, no Unity.
#
#   bash Tools/Build/headlong_course_harness/run.sh                 # every test; exit 0 = all passed
#   bash Tools/Build/headlong_course_harness/run.sh --self-test     # ...plus negative controls that must FAIL
#   bash Tools/Build/headlong_course_harness/run.sh --sweep         # the stampede ladder per intensity (400 seeds)
#   bash Tools/Build/headlong_course_harness/run.sh --debris        # the starting debris over 400 seeds: blocks, lap-1 fuel
#   bash Tools/Build/headlong_course_harness/run.sh --ruins         # the I4 garden ruins over 400 seeds: prisms, wheels
#   bash Tools/Build/headlong_course_harness/run.sh --export I S... # JSON lines: gates, hedges, crystals (the model's input)
#
# Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH.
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
OUT="${TMPDIR:-/tmp}/headlong_course_harness"
mkdir -p "$OUT"

HEDGES="$A/Controller/Arcade/Headlong/HeadlongHedges.cs"
RUINS="$A/Controller/Arcade/Headlong/HeadlongRuins.cs"
DEBRIS="$A/Controller/Arcade/Headlong/HeadlongDebris.cs"

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

build() {   # $1 = hedges source, $2 = output name, $3 = ruins source, $4 = debris source (default: the shipped ones)
  : > "$OUT/refs.rsp"
  for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/refs.rsp"; done
  : > "$OUT/files.rsp"
  for f in "$ROOT/Tools/Build/race_course_source_harness/UnityMath.cs" "$HERE/NUnitShim.cs" "$HERE/Runner.cs" \
    "$A/Data/Enums/PrismKind.cs" "$A/Controller/Arcade/Racing/RaceCourseGeometry.cs" \
    "$A/Controller/Arcade/Headlong/HeadlongCircuit.cs" "$A/Controller/Arcade/Redline/RedlineTimeCrystals.cs" \
    "$A/Controller/Arcade/Spearline/SpearlineSeals.cs" "$A/Controller/Arcade/Spearline/SpearlineRuins.cs"     "$1" "${3:-$RUINS}" "${4:-$DEBRIS}" "$A/Tests/Editor/HeadlongHedgesTests.cs" "$A/Tests/Editor/HeadlongRuinsTests.cs" "$A/Tests/Editor/HeadlongDebrisTests.cs"; do
    printf '"%s"\n' "$(native "$f")" >> "$OUT/files.rsp"
  done
  "$DOTNET" "$CSC" -nologo -langversion:latest -nostdlib -noconfig -optimize+ "@$(native "$OUT/refs.rsp")" \
    -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587 \
    -target:exe -main:Runner -out:"$(native "$OUT/$2.dll")" "@$(native "$OUT/files.rsp")" 1>&2
  V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
  printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' \
    "${V%%.*}" "$V" > "$OUT/$2.runtimeconfig.json"
}

run() { "$DOTNET" "$(native "$OUT/$1.dll")" "${@:2}"; }

build "$HEDGES" headlong
case "${1:-}" in
  --sweep)  run headlong --sweep; exit 0 ;;
  --ruins)  run headlong --ruins; exit 0 ;;
  --debris) run headlong --debris; exit 0 ;;
  --export) run headlong "$@"; exit 0 ;;
esac

set +e; run headlong > "$OUT/result.txt"; rc=$?; set -e
cat "$OUT/result.txt"
[ $rc -eq 0 ] || exit $rc
[ "${1:-}" = "--self-test" ] || exit 0

# HeadlongDebris.FuelPerPrism is the plough's fuel a prism (the tests price lap 1 with it): held to the asset.
asset_fuel=$(sed -n 's/^ *_resourceAmount: *//p' "$ROOT/Assets/_SO_Assets/Effects/Vessel Prism Effects/RhinoPloughFuelByPrismEffect.asset")
code_fuel=$(sed -n 's/.*public const float FuelPerPrism = \([0-9.]*\)f;.*/\1/p' "$DEBRIS")
python3 -c "import sys; sys.exit(0 if abs(float('$asset_fuel') - float('$code_fuel')) < 1e-9 else 1)" \
  || { echo "HeadlongDebris.FuelPerPrism $code_fuel != RhinoPloughFuelByPrismEffect $asset_fuel"; exit 1; }
echo "fuel a prism matches the asset: $code_fuel"

# Negative controls: each mutated copy must make the tests fail.
negative() {   # $1 = label, $2 = hedges source
  build "$2" neg
  set +e; run neg > "$OUT/neg.txt"; local nrc=$?; set -e
  if [ $nrc -eq 0 ]; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate() {   # $1 = label, $2 = sed expression, $3 = probe the mutated copy must contain
  sed "$2" "$HEDGES" > "$OUT/HeadlongHedges_neg.cs"
  grep -q "$3" "$OUT/HeadlongHedges_neg.cs" || { echo "the mutation did not apply: $1"; exit 1; }
  negative "$1" "$OUT/HeadlongHedges_neg.cs"
}
mutate "hedges in the rings' approach" 's/public const float RingClearance = 150f;/public const float RingClearance = 20f;/' 'RingClearance = 20f'
mutate "the thorn window on the line" 's/public const float WindowOffset = 110f;/public const float WindowOffset = 0f;/' 'WindowOffset = 0f'
mutate "I4 without Time 5" 's/StartingTimeLevelByIntensity = { 0, 0, 0, 5 }/StartingTimeLevelByIntensity = { 0, 0, 0, 0 }/' '{ 0, 0, 0, 0 }'
mutate "slabs far apart (a hedge you slip through)" 's/public const float Pitch = 15f;/public const float Pitch = 4f;/' 'Pitch = 4f'
mutate_ruins() {   # $1 = label, $2 = sed expression, $3 = probe the mutated copy must contain
  sed "$2" "$RUINS" > "$OUT/HeadlongRuins_neg.cs"
  grep -q "$3" "$OUT/HeadlongRuins_neg.cs" || { echo "the mutation did not apply: $1"; exit 1; }
  build "$HEDGES" neg "$OUT/HeadlongRuins_neg.cs"
  set +e; run neg > "$OUT/neg.txt"; local nrc=$?; set -e
  if [ $nrc -eq 0 ]; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate_ruins "ruins on the easy levels" 's/SpearlineRuins.ForIntensity(intensity)/SpearlineRuins.ForIntensity(4)/' 'ForIntensity(4)'
mutate_ruins "ruins standing in the hedges" 's/if (Clearance(parts\[i\], hedges, crystals) < 0f) laid\[i\] = false;/if (false) laid[i] = false;/' 'if (false) laid'
mutate_ruins "a wheel turning through a hedge" 's/if (!WheelMeets(wheel, hedges, crystals)) continue;/continue;/' '^                continue;'
mutate_ruins "ruins on the Time crystals" 's/best = Mathf.Min(best, (p - crystals\[c\]).magnitude - half - CrystalGap);/{ }/' '^                { }'
mutate_debris() {   # $1 = label, $2 = sed expression, $3 = probe the mutated copy must contain
  sed "$2" "$DEBRIS" > "$OUT/HeadlongDebris_neg.cs"
  grep -q "$3" "$OUT/HeadlongDebris_neg.cs" || { echo "the mutation did not apply: $1"; exit 1; }
  build "$HEDGES" neg "$RUINS" "$OUT/HeadlongDebris_neg.cs"
  set +e; run neg > "$OUT/neg.txt"; local nrc=$?; set -e
  if [ $nrc -eq 0 ]; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate_debris "debris spread off the line" 's/public const float DriftRadius = 20f;/public const float DriftRadius = 90f;/' 'DriftRadius = 90f'
mutate_debris "debris too thin to fuel lap 1" 's/PiecesPerClumpByIntensity = { 22, 20, 19, 18 }/PiecesPerClumpByIntensity = { 6, 6, 6, 6 }/' '{ 6, 6, 6, 6 }'
mutate_debris "debris in the hedges" 's/if (HeadlongRuins.PointClearance(piece.Position, half, hedges, crystals) < 0f) return false;/{ }/' '^            { }'
mutate_debris "debris in a ring's approach" 's/public const float RingClearance = 120f;/public const float RingClearance = 20f;/' 'RingClearance = 20f'
echo "headlong_course_harness self-test: ok"
