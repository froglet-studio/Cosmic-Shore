#!/usr/bin/env bash
# Roslyn TYPE-CHECK of the swarm's Unity glue against hand-copied stubs of every API it touches
# (Stubs.cs says what that does and does not prove). Library target: nothing runs.
#   bash Tools/Build/swarm_glue_typecheck/run.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
CSC=$(ls "$DOTNET_ROOT"/sdk/*/Roslyn/bincore/csc.dll | head -1)
# Unity's API profile (netstandard2.1) - narrower than net8.0, and what the editor compiles against
# The netstandard2.1 pack is not part of a stock SDK: take it from this root, else from the gates' root (~/.dotnet).
NSREF=$(ls "$DOTNET_ROOT"/packs/NETStandard.Library.Ref/*/ref/netstandard2.1/netstandard.dll \
           "$HOME"/.dotnet/packs/NETStandard.Library.Ref/*/ref/netstandard2.1/netstandard.dll 2>/dev/null | head -1 || true)
if [ -z "$NSREF" ]; then echo "no NETStandard.Library.Ref pack under $DOTNET_ROOT or $HOME/.dotnet: the Unity-profile compile cannot run" >&2; exit 1; fi
OUT="${TMPDIR:-/tmp}/swarm_glue_typecheck"; mkdir -p "$OUT"
echo "-r:$NSREF" > "$OUT/refs.rsp"
S="$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/Swarm"
# round 11e: the builder colonies' glue rides the same stubs (Docs/BUILDERS_AND_THIEVES.md)
B="$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/Builders"
# round 11f: the ecology LOD (pure cores + the CellEcologyLod host the swarm registers with; Docs/ECOLOGY_LOD.md)
E="$ROOT/Assets/_Scripts/Controller/Environment/FloraAndFauna/Ecology"
"$DOTNET_ROOT/dotnet" "$CSC" -nologo -langversion:9.0 -nostdlib -noconfig "@$OUT/refs.rsp" -target:library \
  -nowarn:CS0108,CS0114 -out:"$OUT/glue.dll" "$HERE/Stubs.cs" \
  "$S/ISwarmCore.cs" "$S/SwarmFieldCore.cs" "$S/SwarmGridCore.cs" "$S/SwarmSortCore.cs" "$S/SwarmEvoFateCore.cs" "$S/SwarmFaunaConfigSO.cs" "$S/SwarmPlanLibrary.cs" "$S/ISwarmDirector.cs" "$S/SwarmFauna.cs" "$S/SwarmTadpoleFauna.cs" \
  "$S/SwarmTickJob.cs" "$S/SwarmPrismSync.cs" "$S/KernelMath.cs" "$S/SwarmPoseJob.cs" "$S/SwarmMemberRenderer.cs" "$S/../VirtualFauna.cs" \
  "$B/BuilderCore.cs" "$B/BuilderColonyCore.cs" "$B/ThiefNestCore.cs" "$B/WearerCore.cs" "$B/BuilderRegistry.cs" \
  "$B/BuilderColonyConfigSO.cs" "$B/BuilderPrismWorld.cs" "$B/BuilderColonyFauna.cs" \
  "$E"/*.cs
echo "type-check OK"
