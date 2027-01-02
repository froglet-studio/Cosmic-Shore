#!/usr/bin/env bash
# Compile the SHIPPED murmuration core (Assets/_Scripts/Controller/Environment/FloraAndFauna/Murmuration/MurmurationCore.cs:
# pure C#, no Unity) with Program.cs and fly every rule headless at the game's flock size, held to each lab card's
# signature. Exit code is non-zero on any failed bar.
#
#   bash Tools/Build/murmuration_harness/run.sh                 # the bars
#   bash Tools/Build/murmuration_harness/run.sh --frames out/   # also write each rule's frames (render.py draws them)
#
# Needs a dotnet 8 SDK (apt-get install dotnet-sdk-8.0, or per-user: .claude/skills/asset-surgery section 4). No .csproj
# on purpose: the repo gitignores *.csproj. Everything builds into $TMPDIR.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DOTNET_ROOT="${DOTNET_ROOT:-/usr/lib/dotnet}"
[ -x "$DOTNET_ROOT/dotnet" ] || DOTNET_ROOT="$HOME/.dotnet"
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The SDK's own reference pack: ref/net8.0 where it has one, else its newest (a .NET 10 SDK has only ref/net10.0).
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "no reference pack under $DOTNET_ROOT/packs/Microsoft.NETCore.App.Ref" >&2; exit 1; fi
NSREF=$(ls "$DOTNET_ROOT"/packs/NETStandard.Library.Ref/*/ref/netstandard2.1/netstandard.dll 2>/dev/null | head -1 || true)
OUT="${TMPDIR:-/tmp}/murmuration_harness"
mkdir -p "$OUT"
ls "$REFDIR"/*.dll | sed 's/^/-r:/' > "$OUT/refs.rsp"
CORE="$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/Murmuration/MurmurationCore.cs"
if [ -n "$NSREF" ]; then
  # Unity compiles it against netstandard2.1, which is narrower than net8.0: fail the way Unity would, first.
  "$DOTNET" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig "-r:$NSREF" -target:library -out:"$OUT/unityprofile.dll" \
    "$CORE" || { echo "FAIL: the murmuration core does not compile against netstandard2.1 (Unity's API profile)" >&2; exit 1; }
fi
"$DOTNET" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig -optimize+ "@$OUT/refs.rsp" \
  -target:exe -main:Program -out:"$OUT/murmuration.exe" "$CORE" "$HERE/Program.cs"
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | head -1)
printf '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$V" > "$OUT/murmuration.runtimeconfig.json"
"$DOTNET" "$OUT/murmuration.exe" "$@"
