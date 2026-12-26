#!/usr/bin/env python3
"""
Author the FIGURE FLORA: plants that grow a form drawn prism by prism (FigureFlora.cs). For each species in a drawing
file (fungi_figures.py, bloom_figures.py) this writes the table it grows (_SO_Assets/Lifeforms/Figures/<Species>.bytes), its prefab and
its four element configs (_SO_Assets/Lifeforms/<Species> Flora <Element>.asset).

To add a plant: draw it in a function that returns a finished flora_figure.Figure, look at it, add the row, run this,
then the shared rosters (.claude/skills/flora). One drawing serves all four elements, so there is nothing to tune per
element, and `Figure.problems` refuses a drawing whose prisms meet or whose crystal has no room.

The donor of the prefab's shell and of the element contract (shield, quota, tempo) is the Rosette, as for the alpine
species (author_alpine_flora_assets.py).

Usage:
    python3 Tools/Build/author_figure_flora_assets.py            # write
    python3 Tools/Build/author_figure_flora_assets.py --check    # verify the disk, exit 1 on drift
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_alpine_flora_assets as alpine  # noqa: E402
import flora_figure  # noqa: E402

REPO = alpine.REPO
SCRIPTS = "Assets/_Scripts/Controller/Environment/FloraAndFauna"
TABLES = os.path.join(alpine.LIFEFORMS, "Figures")
DONOR_SCRIPT = "bcdd7421354c7d0d46befa924daa94b6"      # PhyllotacticFlora.cs.meta
GROW_PERIOD = 5.0          # seconds a ring; the element's tempo scales it
SPAWNS_PER_FRAME = 3

# species -> (drawing, one line[, the player's description])
SPECIES = flora_figure.drawings()

SCRIPT_META = """fileFormatVersion: 2
guid: %s
MonoImporter:
  externalObjects: {}
  serializedVersion: 2
  defaultReferences: []
  executionOrder: 0
  icon: {instanceID: 0}
  userData:
  assetBundleName:
  assetBundleVariant:
"""
BYTES_META = """fileFormatVersion: 2
guid: %s
TextScriptImporter:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""
FOLDER_META = """fileFormatVersion: 2
guid: %s
folderAsset: yes
DefaultImporter:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def guid(name):
    return hashlib.md5(f"cosmicshore/figure-flora/{name}".encode()).hexdigest()


def config_guid(name, element):
    """For the generators that quote these configs."""
    return guid(f"{name} Flora {element}.asset")


def prefab_text(name, f):
    shell = next(iter(alpine.SPECIES.values()))[1]         # its growth fields are the ones cut out below
    text = alpine.prefab_text(name, dict(shell, leafSize=(2.0, 1.0, 4.0), growPeriod=GROW_PERIOD * f.pace))
    text = text.replace(f"guid: {DONOR_SCRIPT}, type: 3", f"guid: {guid('FigureFlora.cs')}, type: 3", 1)
    fields = (f"  figure: {{fileID: 4900000, guid: {guid(name + '.bytes')}, type: 3}}\n"
              f"  maxTotalSpawnedObjects: 10000\n  maxSpawnsPerFrame: {SPAWNS_PER_FRAME}\n")
    text, n = re.subn(r"(?s)^  initialTips: .*?(?=^--- !u!1001 )", lambda _m: fields, text, count=1, flags=re.M)
    if n != 1 or guid("FigureFlora.cs") not in text:
        raise SystemExit("donor prefab: the growth fields or the script moved - read the donor again")
    return text


def config_text(name, element, f, contract):
    c, count = contract[element], len(f.c)
    pos, _size = flora_figure.element(element, np.array(f.c), np.array(f.s))
    across = 2 * float(np.hypot(pos[:, 0], pos[:, 2]).max())
    text = alpine.donor_config(element)
    subs = {
        r"^  m_Name: .*$": f"  m_Name: {name} Flora {element}",
        r"^  FloraPrefab: .*$": f"  FloraPrefab: {{fileID: {alpine.PHYLLOTACTIC_FILEID}, guid: {guid(name + 'Flora.prefab')}, type: 3}}",
        r"^  GrowthPerOffspring: .*$": f"  GrowthPerOffspring: {max(1, round(count * c['quota']))}",
        r"^  OffspringSpread: .*$": f"  OffspringSpread: {round(across * 1.4)}",      # clear of its parent
        # zero keeps the prefab's: the figure owns every size
        r"^    LeafSize: .*$": "    LeafSize: {x: 0, y: 0, z: 0}",
        r"^    GrowPeriod: .*$": f"    GrowPeriod: {round(GROW_PERIOD * f.pace * c['grow'], 3):g}",
        r"^    MaxTotalSpawnedObjects: .*$": f"    MaxTotalSpawnedObjects: {count}",
        r"^    PlantRadiusCellFraction: .*$": "    PlantRadiusCellFraction: 0.6",
    }
    for pat, rep in subs.items():
        text, n = re.subn(pat, rep, text, count=1, flags=re.M)
        if n != 1:
            raise SystemExit(f"donor config {element}: no line for {pat}")
    return text


def emit(figures):
    """path -> bytes, every file this tool owns."""
    contract = alpine.element_contract()
    out = {os.path.join(REPO, SCRIPTS, f + ".meta"): SCRIPT_META % guid(f) for f in ("FloraFigure.cs", "FigureFlora.cs")}
    out[TABLES + ".meta"] = FOLDER_META % guid("Figures")
    for name, f in figures.items():
        t = os.path.join(TABLES, f"{name}.bytes")
        out[t] = flora_figure.encode(f)
        out[t + ".meta"] = BYTES_META % guid(f"{name}.bytes")
        p = os.path.join(alpine.PREFABS, f"{name}Flora.prefab")
        out[p] = prefab_text(name, f)
        out[p + ".meta"] = alpine.PREFAB_META % guid(f"{name}Flora.prefab")
        for e in alpine.ELEMENTS:
            a = os.path.join(alpine.LIFEFORMS, f"{name} Flora {e}.asset")
            out[a] = config_text(name, e, f, contract)
            out[a + ".meta"] = alpine.ASSET_META % config_guid(name, e)
    return {k: v if isinstance(v, bytes) else v.encode() for k, v in out.items()}


def reach(table):
    """How long the way from the crystal to each prism is, along the table's own limbs (parents come first)."""
    pos, parent = table["pos"], table["parent"]
    out = np.zeros(len(pos))
    for i, p in enumerate(parent):
        if p >= 0:
            out[i] = out[p] + np.linalg.norm(pos[i] - pos[p]) ** 1.6
    return out


def same(path, want):
    """Text to the byte; a table to a thousandth of a unit, because two machines' maths libraries may round apart."""
    if not os.path.exists(path):
        return False
    with open(path, "rb") as fh:
        have = fh.read()
    if not path.endswith(".bytes"):
        return have.replace(b"\r\n", b"\n") == want
    if len(have) != len(want) or have[:12] != want[:12]:
        return False
    a, b = flora_figure.decode(have), flora_figure.decode(want)
    b["quat"] = b["quat"] * np.where((a["quat"] * b["quat"]).sum(1, keepdims=True) < 0, -1.0, 1.0)      # q and -q are one turn
    return (all(np.abs(a[k] - b[k]).max() < 1e-3 for k in ("pos", "quat", "size", "foot")) and
            (a["wave"] == b["wave"]).all() and ((a["parent"] < 0) == (b["parent"] < 0)).all() and
            # a symmetric plant has limbs with two parents exactly as near; which one wins is the last bit's choice
            ((a["parent"] == b["parent"]) | (np.abs(reach(a) - reach(b)) < 1e-3)).all())


def taken(name):
    """True when a plant of this name is already in the game and another tool or a person made it."""
    meta = os.path.join(alpine.PREFABS, f"{name}Flora.prefab.meta")
    if not os.path.exists(meta):
        return False
    with open(meta, encoding="utf-8") as fh:
        return f"guid: {guid(name + 'Flora.prefab')}" not in fh.read()


def draw(name):
    """One species drawn and looked over, in a process of its own: (the figure, what is wrong with it)."""
    f = SPECIES[name][0]()
    return f, f.problems()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    # No drawing reads another, so they are drawn side by side; the results come back in the order of SPECIES.
    # An executor and not a Pool: a drawing that is refused raises SystemExit, which a Pool never hands back.
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        drawn = dict(zip(SPECIES, pool.map(draw, SPECIES, chunksize=4)))
    figures = {n: f for n, (f, _wrong) in drawn.items()}
    bad = [f"{n}: {p}" for n, (_f, wrong) in drawn.items() for p in wrong]
    bad += [f"{n}: the game already has a plant of this name that this tool did not make; pick another name" for n in figures if taken(n)]
    print(f"figure flora: {len(figures)} FigureFlora species, donor RosetteFlora.prefab")
    for n, f in figures.items():
        print(f"    {n:<14} {len(f.c):>4} prisms in {f.wave.max() + 1:>2} rings, the crystal {f.foot:.0f} u up  {SPECIES[n][1]}")
    files = emit(figures) if not bad else {}
    if args.check:
        bad += [f"{os.path.relpath(p, REPO)} differs from what this tool authors" for p, d in files.items() if not same(p, d)]
    for b in bad:
        print("  FAIL " + b)
    if bad:
        return 1
    if args.check:
        print(f"OK - {len(files)} files match")
        return 0
    os.makedirs(TABLES, exist_ok=True)
    for p, d in files.items():
        with open(p, "wb") as fh:
            fh.write(d)
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
