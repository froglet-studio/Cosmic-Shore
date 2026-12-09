#!/usr/bin/env python3
"""wire_orca_grizzly.py - takes world-look round R3 (the Orca's missile and the Grizzly bomb) into the game, from the
look kit's specs.

    python3 Tools/Build/look_kit/wire_orca_grizzly.py            # write everything below
    python3 Tools/Build/look_kit/wire_orca_grizzly.py --check    # exit 1 if any written asset drifted

Garrett's go, 2026-12-09: "do both of the next changes, /ship them and merge them", with the R1 tone (keep each
vessel's bespoke work, a bit more juice, don't overdo it). What this writes (nothing else is touched):

  Assets/_Models/LookKit/OrcaMissileBurst*.asset, GrizzlyBombShellTriangle.asset   the plates (effect.py)
  Assets/_SO_Assets/LookKit/OrcaMissileBurst.asset        the missile burst's look (specs/orca_missile_burst.json)
  Assets/_Prefabs/LookKit/OrcaMissileBurst{Space,Mass,Charge}.prefab   one burst per gunner seat, its element's plate
  Assets/_SO_Assets/VesselActions/OrcaCrew/OrcaCrewConfig.asset   missileBursts (sniper, fast gun, bomb)
  Assets/_Models/LookKit/GrizzlyBombShellTriangle.asset   the bomb's casing plate (specs/grizzly_bomb_shell.json)

The bomb PREFAB is not written here: Tools/Build/author_grizzly_bomb_assets.py owns GrizzlyBomb.prefab and reads the
same spec for the shell's numbers and plate (the Shell and Wake children keep the halo and ring quads' fileIDs).
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import effect as E  # noqa: E402
import wire_crystal_capture as W  # noqa: E402  (config_text, burst_prefab, metas, guid, fid, fmt)

MISSILE_SPEC, SHELL_SPEC = "orca_missile_burst", "grizzly_bomb_shell"
ORCA_CONFIG = "Assets/_SO_Assets/VesselActions/OrcaCrew/OrcaCrewConfig.asset"
ORCA_LIT = "ca4c63633add406ba5732231ca75f4e5"        # Resources/OrcaCrewLit.mat (the missile visual's material template)
SEATS = ("Space", "Mass", "Charge")                  # gunner seats 1-3: sniper, fast gun, bomb (ORCA_CREW.md round 6)


def missile_outputs(out: dict) -> None:
    spec = E.load_spec(MISSILE_SPEC)
    out.update(E.mesh_texts(spec))
    cfg = W.guid("config/orca_missile_burst")
    out[f"{W.SO_DIR}/OrcaMissileBurst.asset"] = W.config_text(spec, "OrcaMissileBurst")
    out[f"{W.SO_DIR}/OrcaMissileBurst.asset.meta"] = W.NATIVE_META.format(guid=cfg, main=11400000)
    refs = []
    for element in SEATS:
        name = f"OrcaMissileBurst{element}"
        g = W.guid(f"prefab/{name}")
        text, _, _ = W.burst_prefab(name, spec, element, ORCA_LIT, cfg)
        out[f"{W.PREFAB_DIR}/{name}.prefab"] = text
        out[f"{W.PREFAB_DIR}/{name}.prefab.meta"] = W.PREFAB_META.format(guid=g)
        refs.append(f"  - {{fileID: {W.fid(name + '/burst')}, guid: {g}, type: 3}}\n")
    t = W.read(ORCA_CONFIG)
    t = re.sub(r"  missileBursts:\n(?:  - .*\n)*", "", t)
    t, n = re.subn(r"(  missileBankSmooth: .*\n)", lambda m: m.group(1) + "  missileBursts:\n" + "".join(refs), t)
    if n != 1:
        raise RuntimeError("OrcaCrewConfig: expected one missileBankSmooth")
    out[ORCA_CONFIG] = t


def outputs() -> dict:
    out = {}
    missile_outputs(out)
    out.update(E.mesh_texts(E.load_spec(SHELL_SPEC)))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    drift = []
    for rel, text in sorted(outputs().items()):
        path = os.path.join(W.ROOT, rel)
        current = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if current == text:
            continue
        if a.check:
            drift.append(rel)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print("wrote", rel)
    if a.check:
        for d in drift:
            print("DRIFT", d)
        print("wire_orca_grizzly.py --check:", "FAIL" if drift else "ok")
        return 1 if drift else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
