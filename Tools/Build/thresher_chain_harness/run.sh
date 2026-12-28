#!/usr/bin/env bash
# Compile and RUN the SHIPPED ThresherChainSolver.cs and the SHIPPED ThresherChainSolverTests.cs (both from
# their real paths) against Unity-shaped stubs with real vector maths, then print the feel table.
# Exit 1 on any failing test. See README.md.
set -euo pipefail
cd "$(dirname "$0")/../../.."
DOTNET="${DOTNET_ROOT:-$HOME/.dotnet}"
if [ ! -x "$DOTNET/dotnet" ]; then
  echo "No per-user dotnet at $DOTNET. Install it (no root needed, ~40s):" >&2
  echo "  curl -fsSL https://dot.net/v1/dotnet-install.sh | bash -s -- --channel 8.0 --install-dir \"\$HOME/.dotnet\"" >&2
  exit 2
fi
CSC=$(ls "$DOTNET"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The SDK's own reference pack: ref/net8.0 where it has one, else its newest (a .NET 10 SDK has only ref/net10.0).
REFDIR=$(ls -d "$DOTNET"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "no reference pack under $DOTNET/packs/Microsoft.NETCore.App.Ref" >&2; exit 1; fi
REFS=$(ls "$REFDIR"/*.dll | sed 's/^/-r:/' | tr '\n' ' ')
VER=$(ls "$DOTNET"/shared/Microsoft.NETCore.App | head -1)
OUT=$(mktemp -d)
"$DOTNET/dotnet" "$CSC" -langversion:9.0 -nostdlib -noconfig $REFS -target:exe -main:Driver \
  -define:UNITY_EDITOR -nowarn:CS0414 -out:"$OUT/x.exe" \
  Tools/Build/thresher_chain_harness/Stubs.cs \
  Tools/Build/thresher_chain_harness/Driver.cs \
  Assets/_Scripts/Controller/Vessel/ThresherChainSolver.cs \
  Assets/_Scripts/Controller/Vessel/ThresherTouchLaunch.cs \
  Assets/_Scripts/Controller/Vessel/ThresherSnapAim.cs \
  Assets/_Scripts/Tests/Editor/ThresherChainSolverTests.cs \
  Assets/_Scripts/Tests/Editor/ThresherAnalogTriggerTests.cs
printf '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$VER" \
  > "$OUT/x.runtimeconfig.json"
"$DOTNET/dotnet" "$OUT/x.exe"
