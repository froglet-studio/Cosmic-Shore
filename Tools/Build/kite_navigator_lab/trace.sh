#!/usr/bin/env bash
# Compile the SHIPPED KiteNavigatorCore.cs (from its real path; it needs no engine stubs) with TraceDriver.cs, run it over
# the scenarios file $1 and print the reference trace. Needs a per-user .NET 8 SDK under $HOME/.dotnet:
#   curl -fsSL https://dot.net/v1/dotnet-install.sh | bash -s -- --channel 8.0 --install-dir "$HOME/.dotnet"
set -euo pipefail
cd "$(dirname "$0")/../../.."
DOTNET="${DOTNET_ROOT:-$HOME/.dotnet}"
if [ ! -x "$DOTNET/dotnet" ]; then echo "No per-user dotnet at $DOTNET (see the install line at the top of this file)." >&2; exit 2; fi
CSC=$(ls "$DOTNET"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The SDK's own reference pack: ref/net8.0 where it has one, else its newest (a .NET 10 SDK has only ref/net10.0).
REFDIR=$(ls -d "$DOTNET"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "no reference pack under $DOTNET/packs/Microsoft.NETCore.App.Ref" >&2; exit 1; fi
REFS=$(ls "$REFDIR"/*.dll | sed 's/^/-r:/' | tr '\n' ' ')
VER=$(ls "$DOTNET"/shared/Microsoft.NETCore.App | head -1)
OUT=$(mktemp -d)
"$DOTNET/dotnet" "$CSC" -langversion:9.0 -nostdlib -noconfig $REFS -target:exe -main:TraceDriver -out:"$OUT/t.exe" \
  Tools/Build/kite_navigator_lab/TraceDriver.cs \
  Assets/_Scripts/Controller/Vessel/Crew/KiteNavigatorCore.cs \
  Assets/_Scripts/Controller/AI/Wrasse/KiteNavigatorAI.cs >&2
printf '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$VER" > "$OUT/t.runtimeconfig.json"
"$DOTNET/dotnet" "$OUT/t.exe" "$1"
