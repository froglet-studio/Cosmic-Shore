#!/usr/bin/env bash
# Compile the SHIPPED shapeshifter cores (ShapeshifterLibrary.cs, ShapeshifterGenome.cs, ShapeshifterColonyPose.cs,
# ShapeshifterOrbit.cs, ShapeshifterSchool.cs, ShapeshifterKin.cs, ShapeshifterSerpent.cs, ShapeshifterTour.cs,
# ShapeshifterRecipes.cs, ShapeshifterRagdoll.cs, ShapeshifterMurmuration.cs, ShapeshifterEcology.cs, ShapeshifterGrowth.cs, ShapeshifterSeats.cs: pure C#, no Unity) with Program.cs and hold them to the lab's Python (reference.json and
# recipe_reference.json, written by Tools/Build/fauna_kit/shapeshifter/unity_export.py). Exit code is non-zero on any failed bar.
#
#   bash Tools/Build/shapeshifter_harness/run.sh
#
# Needs a dotnet 8 SDK (a per-user install is fine, see .claude/skills/asset-surgery section 4). No .csproj on purpose:
# the repo gitignores *.csproj. Everything builds into $TMPDIR.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
if [ -z "${DOTNET_ROOT:-}" ]; then                       # a per-user install, else the system package
  DOTNET_ROOT="$HOME/.dotnet"; [ -x "$DOTNET_ROOT/dotnet" ] || DOTNET_ROOT=/usr/lib/dotnet
fi
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The SDK's own reference pack: ref/net8.0 where it has one, else its newest (a .NET 10 SDK has only ref/net10.0).
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "no reference pack under $DOTNET_ROOT/packs/Microsoft.NETCore.App.Ref" >&2; exit 1; fi
# The netstandard2.1 pack is not part of a stock SDK: take it from this root, else from the gates' root (~/.dotnet).
NSREF=$(ls "$DOTNET_ROOT"/packs/NETStandard.Library.Ref/*/ref/netstandard2.1/netstandard.dll \
           "$HOME"/.dotnet/packs/NETStandard.Library.Ref/*/ref/netstandard2.1/netstandard.dll 2>/dev/null | head -1 || true)
if [ -z "$NSREF" ]; then echo "no NETStandard.Library.Ref pack under $DOTNET_ROOT or $HOME/.dotnet: the Unity-profile compile cannot run" >&2; exit 1; fi
OUT="${TMPDIR:-/tmp}/shapeshifter_harness"
mkdir -p "$OUT"
ls "$REFDIR"/*.dll | sed 's/^/-r:/' > "$OUT/refs.rsp"
SS="$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter"
CORES=("$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/FaunaTurnField.cs" "$SS/ShapeshifterLibrary.cs" "$SS/ShapeshifterGenome.cs" "$SS/ShapeshifterColonyPose.cs" "$SS/ShapeshifterOrbit.cs" "$SS/ShapeshifterSchool.cs" "$SS/ShapeshifterKin.cs" "$SS/ShapeshifterSerpent.cs" "$SS/ShapeshifterTour.cs" "$SS/ShapeshifterRecipes.cs" "$SS/ShapeshifterRagdoll.cs" "$SS/ShapeshifterMurmuration.cs" "$SS/ShapeshifterEcology.cs" "$SS/ShapeshifterGrowth.cs" "$SS/ShapeshifterSeats.cs")
# Unity compiles these against netstandard2.1, which is narrower than net8.0: fail the way Unity would, first.
"$DOTNET" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig "-r:$NSREF" -target:library -out:"$OUT/unityprofile.dll" \
  "${CORES[@]}" || { echo "FAIL: the shapeshifter cores do not compile against netstandard2.1 (Unity's API profile)" >&2; exit 1; }
"$DOTNET" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig -optimize+ "@$OUT/refs.rsp" \
  -target:exe -main:Program -out:"$OUT/shapeshifter.exe" "${CORES[@]}" "$HERE/Program.cs"
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | head -1)
printf '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$V" > "$OUT/shapeshifter.runtimeconfig.json"
"$DOTNET" "$OUT/shapeshifter.exe" "${1:-$ROOT/Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes}" "${2:-$HERE/reference.json}" \
  "${3:-$ROOT/Assets/_SO_Assets/Shapeshifters/ShapeshifterRecipes.bytes}" "${4:-$HERE/recipe_reference.json}"
