#!/usr/bin/env bash
# Compile the SHIPPED ThresherHullForm against a UnityEngine math stub with Roslyn and RUN its
# checks (topology across the four element extremes, blend@1 == extreme, bounds hold every weight
# corner, faces wound outward, the swim's parts exist and its tail chain never opens; the morning-star ball is watertight and wound outward, Squirrel-sized; the scythe joins end to end). --obj <dir> writes meshes.
# Exit 0 = all checks passed. Needs a dotnet 8 SDK (per-user install is fine:
# `bash <(curl -fsSL https://dot.net/v1/dotnet-install.sh) --channel 8.0 --install-dir
# $DOTNET_ROOT --no-path`), found through DOTNET_ROOT (default ~/.dotnet).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
DOTNET="$DOTNET_ROOT/dotnet"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The SDK's own reference pack: ref/net8.0 where it has one, else its newest (a .NET 10 SDK has only ref/net10.0).
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "no reference pack under $DOTNET_ROOT/packs/Microsoft.NETCore.App.Ref" >&2; exit 1; fi
OUT="${TMPDIR:-/tmp}/thresher_hull_harness"
mkdir -p "$OUT"
ls "$REFDIR"/*.dll | sed 's/^/-r:/' > "$OUT/refs.rsp"
printf '%s\n' "$HERE/../butterfly_hull_harness/Stubs.cs" "$HERE/Driver.cs" \
  "$ROOT/Assets/_Scripts/Data/Enums/Element.cs" \
  "$ROOT/Assets/_Scripts/Controller/Vessel/ThresherHullForm.cs" \
  "$ROOT/Assets/_Scripts/Controller/Animation/ThresherSwimMath.cs" \
  "$ROOT/Assets/_Scripts/Controller/Vessel/ThresherBallForm.cs" | sed 's/^/"/;s/$/"/' > "$OUT/files.rsp"
"$DOTNET" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig "@$OUT/refs.rsp" \
  -nowarn:CS1591,CS0067,CS0649,CS0414,CS1574,CS0169,CS8632,CS0660,CS0661 \
  -target:exe -main:Driver -out:"$OUT/hull.exe" "@$OUT/files.rsp" 1>&2
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | head -1)
printf '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$V" > "$OUT/hull.runtimeconfig.json"
"$DOTNET" "$OUT/hull.exe" "$@"
