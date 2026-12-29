#!/usr/bin/env bash
# The ecology sync harness (Docs/Multiplayer/ECOLOGY_SYNC_RECHECK.md): compiles the SHIPPED replication sources
# (the fauna stream and its wire, the cell's config seam, the flora slot list, the shapeshifter and colony wire, the
# species catalog) against small stand-ins for UnityEngine and Unity.Netcode, then runs, headless:
#   1. the slices' own EditMode test files, unmodified, through an NUnit stand-in;
#   2. property / fuzz round trips of every wire struct (random, truncated and oversized buffers);
#   3. a two-peer SIMULATION over an in-memory network (delay, loss and reordering on the unreliable lane): a host and
#      a guest run the real FaunaPopulationSync, CellNetworkSync and FloraNetworkSync and must converge.
#
#   bash Tools/Build/ecology_sync_harness/run.sh              # everything; exit 1 on any failure
#   bash Tools/Build/ecology_sync_harness/run.sh --self-test  # plants each defect and expects the bar that holds it to fail
#   bash Tools/Build/ecology_sync_harness/run.sh --list       # the cases, and which could not run here and why
#
# Needs a dotnet SDK, 8 or newer (a per-user install is fine: curl -sSL https://dot.net/v1/dotnet-install.sh | bash -s --
# --channel 8.0 --install-dir ~/.dotnet). No .csproj on purpose: the repo gitignores *.csproj. Everything builds into $TMPDIR.
# What it is NOT: a Unity compile or an EditMode run. Cell.cs, Fauna.cs and the flora classes are stood in for
# (Stubs/GameStubs.cs mirrors the call order of the lines it names); only the files in REAL below are the shipped code.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
# --base <checkout>: compile ANOTHER checkout's sources (the commit before a fix) with this harness, to see which
# cases fail without the fix. The cases that name an API the fix added are compiled out (ECOSYNC_BASE).
DEFINES=""
if [ "${1:-}" = "--base" ]; then ROOT="$(cd "$2" && pwd)"; DEFINES="-define:ECOSYNC_BASE"; shift 2; fi
DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
DOTNET="$DOTNET_ROOT/dotnet"
if [ ! -x "$DOTNET" ]; then echo "SKIP: no dotnet SDK at $DOTNET_ROOT (see the header of this script)" >&2; exit 3; fi
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# The reference assemblies: net8.0 where the SDK has that pack, else the newest pack it does have. An SDK carries the
# pack of its own version only, so a machine with just the .NET 10 SDK has ref/net10.0 and this line stopped the run
# with "ls: cannot access .../ref/net8.0" (2026-12-19). The sources stay C# 10 (-langversion below) and the runtime
# config names the pack's own framework, so the same cases run on either.
REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net8.0 2>/dev/null | head -1 || true)
[ -n "$REFDIR" ] || REFDIR=$(ls -d "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/*/ref/net* 2>/dev/null | sort -V | tail -1 || true)
if [ -z "$REFDIR" ]; then echo "SKIP: no reference pack under $DOTNET_ROOT/packs/Microsoft.NETCore.App.Ref (see the header of this script)" >&2; exit 3; fi
TFM=$(basename "$REFDIR")
# One build directory per run: the ship gates run this and its --self-test side by side.
OUT="$(mktemp -d "${TMPDIR:-/tmp}/ecology_sync_harness.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT
ls "$REFDIR"/*.dll | sed 's/^/-r:/' > "$OUT/refs.rsp"

S="$ROOT/Assets/_Scripts"
ENV="$S/Controller/Environment"
FF="$ENV/FloraAndFauna"
SS="$FF/Shapeshifter"
T="$S/Tests/Editor"
# The shipped sources, compiled as they are.
REAL=(
  "$FF/FaunaStreamWire.cs" "$FF/VirtualBodyWire.cs" "$FF/FaunaPopulationSync.cs" "$FF/FaunaPopulationSync.S5.cs" "$S/Controller/Toys/EcologyToyRelay.cs" "$FF/FaunaNetworkSync.cs" "$FF/Fauna.Replication.cs"
  "$ENV/Cell.ConfigReplication.cs" "$ENV/CellNetworkSync.cs" "$ENV/FloraNetworkSync.cs"
  "$SS/ShapeshifterWire.cs" "$SS/ShapeshifterNetClock.cs"
  "$SS/ShapeshifterLibrary.cs" "$SS/ShapeshifterGenome.cs" "$SS/ShapeshifterColonyPose.cs" "$SS/ShapeshifterOrbit.cs"
  "$S/Utility/DataContainers/EcologySpeciesCatalog.cs"
  "$S/Utility/DataContainers/OnDemandList.cs" "$S/Utility/DataContainers/OnDemandAssets.cs" "$S/Utility/DataContainers/OnDemandAssetSO.cs"
  "$S/Data/Enums/Domains.cs" "$S/Data/Enums/Element.cs" "$S/Data/Enums/LifeformDeathStyle.cs" "$S/Data/Enums/WormSegmentRole.cs" "$S/Data/Enums/CellPhase.cs"
)
# The slices' EditMode test files, compiled as they are and run through Stubs/NUnitStubs.cs.
TESTS=(
  "$T/FaunaStreamWireTests.cs" "$T/VirtualBodyWireTests.cs" "$T/FaunaStreamAuthorityTests.cs" "$T/EcologyNetworkAuthorityTests.cs"
  "$T/CellConfigReplicationTests.cs" "$T/FloraSlotDataTests.cs" "$T/EcologySpeciesCatalogTests.cs"
)
"$DOTNET" "$CSC" -nologo -langversion:10.0 -nostdlib -noconfig -nowarn:CS0675,CS0649,CS0414,CS0169,CS0067,CS0659,CS0661,CS1591,CS8632,CS0108,CS0114 \
  -unsafe+ $DEFINES "@$OUT/refs.rsp" -target:exe -main:EcologySyncHarness.Program -out:"$OUT/ecology_sync.exe" \
  "${REAL[@]}" "${TESTS[@]}" "$HERE"/Stubs/*.cs "$HERE"/Sim/*.cs "$HERE"/*.cs
V=$(ls "$DOTNET_ROOT"/shared/Microsoft.NETCore.App | head -1)
printf '{"runtimeOptions":{"tfm":"%s","framework":{"name":"Microsoft.NETCore.App","version":"%s"}}}' "$TFM" "$V" > "$OUT/ecology_sync.runtimeconfig.json"
ECOSYNC_SCRIPTS="$S" ECOSYNC_LIBRARY="${ECOSYNC_LIBRARY:-$ROOT/Assets/_SO_Assets/Shapeshifters/ShapeshifterLibrary.bytes}" \
  "$DOTNET" "$OUT/ecology_sync.exe" "$@"
