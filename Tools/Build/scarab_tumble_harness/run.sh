#!/usr/bin/env bash
# Compile the SHIPPED Scarab Tumble (ScarabTumble, ScarabTumblePilot) and its SHIPPED edit-mode tests against the Skim Race
# harness's Unity shim and the Switchback harness's NUnit shim with Roslyn, and RUN every [Test] - no Unity.
#   bash Tools/Build/scarab_tumble_harness/run.sh               # every test; exit 0 = all passed
#   bash Tools/Build/scarab_tumble_harness/run.sh --self-test   # plus negative controls that must FAIL
# The golden numbers are the Vessel Studio page's own: node goldens.cjs --three <three.min.js> [--check].
# Needs a .NET SDK (8+): DOTNET_ROOT, else ~/.dotnet, else the folder of `dotnet` on PATH.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT"
pick_root() {
  for r in "${DOTNET_ROOT:-}" "$HOME/.dotnet" "$(dirname "$(command -v dotnet 2>/dev/null || echo /nonexistent/x)")"; do
    [ -n "$r" ] && ls "$r"/sdk/*/Roslyn/bincore/csc.dll >/dev/null 2>&1 && { echo "$r"; return; }
  done
  echo "no .NET SDK with Roslyn (set DOTNET_ROOT)" >&2; exit 3
}
DOTNET_ROOT="$(pick_root)"; DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | tail -1)
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | tail -1)
OUT="${TMPDIR:-/tmp}/scarab_tumble_harness"; mkdir -p "$OUT"
native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
V="$ROOT/Assets/_Scripts/Controller/Vessel"; SW="$ROOT/Tools/Build/switchback_sim_harness"
build() {   # $1 = output name, $2 = the ScarabTumble.cs to compile, $3 = the ScarabTumblePilot.cs
  : > "$OUT/$1.rsp"
  for d in "$REFDIR"/*.dll; do printf -- '-r:"%s"\n' "$(native "$d")" >> "$OUT/$1.rsp"; done
  for f in "$ROOT/Tools/Build/skimrace_sim_harness/UnityShim.cs" "$SW/ShimExtra.cs" "$SW/NUnitShim.cs" "$SW/TestRunner.cs" "$2" "$3" \
    "$ROOT/Assets/_Scripts/Tests/Editor/ScarabTumbleTests.cs" "$ROOT/Assets/_Scripts/Tests/Editor/ScarabTumbleGoldens.cs"; do
    printf '"%s"\n' "$(native "$f")" >> "$OUT/$1.rsp"
  done
  "$DOTNET" "$(native "$CSC")" -nologo -langversion:latest -nostdlib -noconfig -optimize+ -target:exe -main:TestRunner \
    -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0108,CS1587,CS0219 -out:"$(native "$OUT/$1.dll")" "@$(native "$OUT/$1.rsp")" 1>&2
  local v; v=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | tail -1)
  printf '{"runtimeOptions":{"tfm":"net%s.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "${v%%.*}" "$v" > "$OUT/$1.runtimeconfig.json"
}
build tests "$V/ScarabTumble.cs" "$V/ScarabTumblePilot.cs"
"$DOTNET" "$(native "$OUT/tests.dll")"
[ "${1:-}" = "--self-test" ] || exit 0
mutate() {   # $1 = label, $2 = file, $3 = sed expression
  sed "$3" "$V/$2" > "$OUT/neg_$2"
  cmp -s "$V/$2" "$OUT/neg_$2" && { echo "the mutation did not apply: $1"; exit 1; }
  local a="$V/ScarabTumble.cs" b="$V/ScarabTumblePilot.cs"
  if [ "$2" = ScarabTumble.cs ]; then a="$OUT/neg_$2"; else b="$OUT/neg_$2"; fi
  build neg "$a" "$b"
  if "$DOTNET" "$(native "$OUT/neg.dll")" > "$OUT/neg.txt"; then echo "NEGATIVE CONTROL DID NOT FIRE: $1"; exit 1; fi
  echo "negative control fired: $1 ($(grep -c '^FAIL' "$OUT/neg.txt") failing test(s))"
}
mutate "a back roll keeps all it sheds" ScarabTumble.cs 's/Wind + cut \* K.Store/Wind + cut/'
mutate "the landing window never tightens" ScarabTumble.cs 's/Mathf.Lerp(1f, K.Tighten, /Mathf.Lerp(1f, 1f, /'
mutate "a replica ignores the back roll" ScarabTumble.cs 's/StepTriggers(rt, lt, Vector3.zero, 1f, h/StepTriggers(rt, 0f, Vector3.zero, 1f, h/'
mutate "every pilot times alike" ScarabTumblePilot.cs 's/Gauss() \* landingSpread/Gauss() * 0.03f/'
echo "self-test OK"
