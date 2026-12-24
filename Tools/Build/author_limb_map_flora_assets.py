#!/usr/bin/env python3
"""
The plant maker's species: one table, one prefab, four element configs and their Spawn Matrix rows each.

    python3 Tools/Build/author_limb_map_flora_assets.py           # report
    python3 Tools/Build/author_limb_map_flora_assets.py --check   # fail on a broken rule or a drifted asset
    python3 Tools/Build/author_limb_map_flora_assets.py --write   # author the assets
    python3 Tools/Build/author_limb_map_flora_assets.py --self-test

A plant is designed in the plant maker (froglet-tools, research/fractal-transform/flora: a page and its engine) and leaves
it as `Tools/Build/plant_maker/<name>.json`: the limb rules it grew from, and the table they gave. TO ADD ONE:

    node <froglet-tools>/research/fractal-transform/flora/export.js Tools/Build/plant_maker -   < the plant's code
    python3 Tools/Build/author_limb_map_flora_assets.py --write
    add its row and description to Tools/Build/author_spawn_matrix_roster.py, then run that

WHAT IS PROVED HERE, from the table alone and with none of the maker's code (it is another language, on purpose):
  1. a parent is earlier in the list, a limb starts on its parent's limb (a root's at the crystal), and a prism lies on
     its own limb and no longer than it: the plant is one connected thing at every step;
  2. no two prisms cross, in any element (15-axis box test); no two Mass SHIELDS cross (octahedra 1.5 sizes out);
  3. the crystal is clear by ElementalArmour's own distances, read out of the C#;
  4. the element numbers used are LimbMapFlora's own, read out of the C#.

POPULATION: Borromean's numbers, the other compact species: seed 1, floor 1, cap 8 (8 heart colliders an element), one
offspring per 0.35 of a plant grown, planted 1.2 spans away. In NO SpawnProfile, so no cell's cost moves until one adopts
it; a plant is at most 300 or so prisms and as many limbs. GUIDs are md5("cosmicshore/limbmap/<file>").
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SOURCES = os.path.join(ROOT, "Tools/Build/plant_maker")
SCRIPTS = os.path.join(ROOT, "Assets/_Scripts/Controller/Environment/FloraAndFauna")
FLORA_CS = os.path.join(SCRIPTS, "LimbMapFlora.cs")
ARMOUR_CS = os.path.join(ROOT, "Assets/_Scripts/Utility/DataContainers/ElementalArmour.cs")
FORM_CS = os.path.join(ROOT, "Assets/_Scripts/Utility/DataContainers/FloraElementalForm.cs")
OCTAHEDRON_CS = os.path.join(ROOT, "Assets/_Scripts/Utility/Foundation/OctahedronMeshGenerator.cs")
DONOR = os.path.join(ROOT, "Assets/_Prefabs/FloraAndFauna/BorromeanFlora.prefab")
DONOR_SCRIPT = "51d471a2f48426e98a4d4a605b2e6803"      # BorromeanFlora.cs
PREFABS = os.path.join(ROOT, "Assets/_Prefabs/FloraAndFauna")
LIFEFORMS = os.path.join(ROOT, "Assets/_SO_Assets/Lifeforms")
CONFIG_SCRIPT = "a32a297a7606432885f4d3e1f83bea9a"     # FloraConfigurationSO.cs
COMPONENT = 8186157953239024492                        # the donor's root component, kept by the fork
ELEMENTS = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}
CAP, QUOTA, SPREAD = 8, 0.35, 1.2
TOUCH = 1e-3      # tables are written to 4 decimals


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def guid(name):
    return hashlib.md5(f"cosmicshore/limbmap/{name}".encode()).hexdigest()


def meta_guid(path):
    return re.search(r"(?m)^guid: (\w{32})", read(path + ".meta")).group(1)


def constant(text, name):
    m = re.search(rf"\b{name}\s*=\s*([\d.]+)f(?:\s*\*\s*([\d.]+)f)?\s*;", text)
    if not m:
        raise SystemExit(f"{name} not found in the C#")
    return float(m.group(1)) * float(m.group(2) or 1)


def element_law():
    """{element: (spread, size, prism reach, heart clearance)} as the game's code has it."""
    cs, armour, form = read(FLORA_CS), read(ARMOUR_CS), read(FORM_CS)
    spread = {k: float(v) for k, v in re.findall(r"Element\.(\w+) => ([\d.]+)f,", cs)}
    m = re.search(r"Element\.Space => new Vector3\(([\d.]+)f, ([\d.]+)f, ([\d.]+)f\)", cs)
    if set(spread) != {"Mass", "Space"} or not m or "Element.Mass => Vector3.one * FloraElementalForm.MassAxisScale" not in cs:
        raise SystemExit("LimbMapFlora.SpreadOf / SizeOf no longer read as this tool expects")
    mass = (constant(form, "MassLeafVolume") / constant(form, "NeutralLeafVolume")) ** (1 / 3)
    swing, seat = constant(armour, "HeartSwingClearance"), constant(armour, "HeartSeatClearance")
    if "ShieldReach = OctahedronMeshGenerator.CIRCUMSCRIBING_SCALE * 0.5f" not in armour:
        raise SystemExit("ElementalArmour.ShieldReach is no longer half the octahedron's circumscribing scale")
    shield = constant(read(OCTAHEDRON_CS), "CIRCUMSCRIBING_SCALE") * 0.5
    one = np.ones(3)
    return {"Time": (1.0, one, 0.5, seat), "Charge": (1.0, one, 0.5, seat),
            "Mass": (spread["Mass"], one * mass, shield, swing),
            "Space": (spread["Space"], np.array([float(x) for x in m.groups()]), 0.5, seat)}


# ── the table ────────────────────────────────────────────────────────────────────────────────

class Table:
    def __init__(self, path):
        d = json.loads(read(path))
        self.name, s = d["name"], d["sites"]
        self.parent = np.array([x["parent"] for x in s])
        self.start, self.end, self.at, self.turn, self.size = (np.array([x[k] for x in s], float) for k in ("start", "end", "at", "turn", "size"))

    def __len__(self):
        return len(self.parent)

    def frames(self):
        """[n, 3, 3]: the prism's own right, up and forward as rows."""
        x, y, z, w = (self.turn / np.linalg.norm(self.turn, axis=1, keepdims=True)).T
        return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)], 1),
                         np.stack([2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)], 1),
                         np.stack([2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)], 1)], 1)

    def span(self):
        p = np.vstack([self.end, np.zeros((1, 3))])
        return float(max(np.ptp(p, axis=0)))


def pairs(at, reach):
    i, j = np.triu_indices(len(at), 1)
    near = np.linalg.norm(at[i] - at[j], axis=1) < reach[i] + reach[j]
    return i[near], j[near]


def crossing(at, F, half, shield):
    """How many pairs meet: boxes of `half`, or the octahedra whose points stand `half` out along each axis."""
    i, j = pairs(at, half.max(1) if shield else np.linalg.norm(half, axis=1))
    if not len(i):
        return 0
    A, B, a, b, d = F[i], F[j], half[i], half[j], at[j] - at[i]
    if shield:
        flips = np.array([[x, y, 1] for x in (1, -1) for y in (1, -1)], float)
        edges = np.array([[1, 1, 0], [1, -1, 0], [0, 1, 1], [0, 1, -1], [1, 0, 1], [1, 0, -1]], float)
        faces = lambda X, h: np.einsum("fk,nk,nkc->nfc", flips, 1 / h, X)
        sides = lambda X, h: np.einsum("fk,nk,nkc->nfc", edges, h, X)
        own, cross = (faces(A, a), faces(B, b)), np.cross(sides(A, a)[:, :, None], sides(B, b)[:, None])
        radius = lambda X, h, L: np.abs(np.einsum("nkc,nmc->nmk", X, L) * h[:, None]).max(2)
    else:
        own, cross = (A, B), np.cross(A[:, :, None], B[:, None])
        radius = lambda X, h, L: (np.abs(np.einsum("nkc,nmc->nmk", X, L)) * h[:, None]).sum(2)
    L = np.concatenate([*own, cross.reshape(len(i), -1, 3)], 1)
    n = np.linalg.norm(L, axis=2, keepdims=True)
    L = L / np.maximum(n, 1e-12)
    gap = np.abs(np.einsum("nc,nmc->nm", d, L)) - radius(A, a, L) - radius(B, b, L)
    gap[n[:, :, 0] < 1e-7] = -np.inf          # parallel edges span no axis: such a one separates nothing
    return int((gap.max(1) < -TOUCH).sum())


def problems(t, law):
    out, n, F = [], len(t), t.frames()
    if not 40 <= n <= 480:
        out.append(f"{n} prisms, wanted 40 to 480")
    if not all(p < i for i, p in enumerate(t.parent)):
        out.append("a prism grows before its parent")
        return out
    bond = t.end - t.start
    length = np.linalg.norm(bond, axis=1)
    root = t.parent < 0
    if np.linalg.norm(t.start[root], axis=1).max() > TOUCH:
        out.append("a first limb does not start at the crystal")
    p = t.parent[~root]
    along = np.clip(np.einsum("nc,nc->n", t.start[~root] - t.start[p], bond[p]) / length[p] ** 2, 0, 1)
    if len(p) and np.linalg.norm(t.start[p] + bond[p] * along[:, None] - t.start[~root], axis=1).max() > 4 * TOUCH:
        out.append("a limb starts off its parent's limb")
    way = bond / length[:, None]
    if np.linalg.norm(F[:, 2] - way, axis=1).max() > 0.01:
        out.append("a prism does not run along its limb")
    s = np.einsum("nc,nc->n", t.at - t.start, way)
    off = np.linalg.norm(t.at - t.start - way * s[:, None], axis=1).max()
    if off > 4 * TOUCH or (s - t.size[:, 2] / 2).min() < -4 * TOUCH or (s + t.size[:, 2] / 2 - length).max() > 4 * TOUCH:
        out.append("a prism is not on its limb")
    for e, (spread, size, reach, clear) in law.items():
        at, half = t.at * spread, t.size * size / 2
        hit = crossing(at, F, half, False)
        if hit:
            out.append(f"{e}: {hit} pairs of prisms cross")
        if reach > 0.5:
            hit = crossing(at, F, half * 2 * reach, True)
            if hit:
                out.append(f"{e}: {hit} pairs of shields cross")
        local = np.abs(np.einsum("nkc,nc->nk", F, at))
        gap = np.linalg.norm(np.maximum(0, local - half * 2 * reach), axis=1).min()
        if gap < clear - TOUCH:
            out.append(f"{e}: a prism is {gap:.2f} from the crystal, wanted {clear:.2f}")
    return out


# ── the assets ───────────────────────────────────────────────────────────────────────────────

HEAD = ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n"
        "  m_CorrespondingSourceObject: {{fileID: 0}}\n  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n"
        "  m_GameObject: {{fileID: 0}}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
        "  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}\n  m_Name: {name}\n  m_EditorClassIdentifier: \n")
META = "fileFormatVersion: 2\nguid: {g}\n{kind}Importer:\n  externalObjects: {{}}\n{main}  userData: \n  assetBundleName: \n  assetBundleVariant: \n"


def num(v):
    return f"{v:.6f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < 5e-7 else f"{v:.6f}".rstrip("0").rstrip(".")


def vec(v):
    return "{" + ", ".join(f"{k}: {num(x)}" for k, x in zip("xyzw", v)) + "}"


def table_asset(t):
    rows = "".join(f"  - Parent: {t.parent[i]}\n    Start: {vec(t.start[i])}\n    End: {vec(t.end[i])}\n    At: {vec(t.at[i])}\n"
                   f"    Turn: {vec(t.turn[i])}\n    Size: {vec(t.size[i])}\n" for i in range(len(t)))
    return HEAD.format(script=meta_guid(os.path.join(SCRIPTS, "LimbMapPlantSO.cs")), name=f"{t.name} Limb Map Plant") + "  sites:\n" + rows


def prefab(t):
    """BorromeanFlora.prefab with the root script swapped, its two own fields dropped and the table wired."""
    text = read(DONOR)
    own = "  maxTotalSpawnedObjects: 360\n  surfaceScale: 1\n"
    if text.count(DONOR_SCRIPT) != 1 or text.count(own) != 1 or f"&{COMPONENT}\n" not in text:
        raise SystemExit("BorromeanFlora.prefab has moved: this tool forks its root component")
    text = text.replace(DONOR_SCRIPT, meta_guid(FLORA_CS))
    text = text.replace(own, f"  plant: {{fileID: 11400000, guid: {guid(t.name + ' Limb Map Plant.asset')}, type: 2}}\n"
                             f"  maxTotalSpawnedObjects: {len(t)}\n  growthsPerTick: 6\n")
    text = re.sub(r"(?m)^  leafSize: .*$", f"  leafSize: {vec(t.size[0])}", text, count=1)
    text = text.replace("m_Name: BorromeanFlora\n", f"m_Name: {t.name}Flora\n").replace("value: BorromeanCrystal\n", f"value: {t.name}Crystal\n")
    if "orromean" in text:
        raise SystemExit("the fork still names the Borromean")
    return text


def config(t, element, law):
    spread, size, _r, _c = law[element]
    shield = {"Mass": "1", "Charge": "0"}.get(element, "-1")
    return HEAD.format(script=CONFIG_SCRIPT, name=f"{t.name} Flora {element}") + (
        f"  FloraPrefab: {{fileID: {COMPONENT}, guid: {guid(t.name + 'Flora.prefab')}, type: 3}}\n"
        "  SpawnProbability: 1\n  InitialSpawnCount: 1\n  OverrideDefaultPlantPeriod: 0\n  NewPlantPeriod: 9999999\n"
        f"  PopulationSize: 1\n  MaxLivePopulation: {CAP}\n  GrowthPerOffspring: {round(len(t) * QUOTA)}\n"
        "  OffspringPerBirth: 1\n  ReproductionCooldownSeconds: 5\n  MaturityFraction: 0.5\n"
        f"  OffspringSpread: {round(t.span() * spread * SPREAD)}\n  Element: {ELEMENTS[element]}\n"
        "  Variant:\n    Enabled: 1\n    HeartWorldScale: 3.55\n"
        f"    LeafSize: {vec(t.size[0] * size)}\n    GrowPeriod: -1\n    LatticeScale: -1\n    PlantScale: -1\n"
        f"    ShieldPeriod: {shield}\n    WitherRingInterval: -1\n    MaxTotalSpawnedObjects: {len(t)}\n"
        "    MaxTotalSpawnedObjectsScale: -1\n    ItemsPerGrow: -1\n    RandomItems: -1\n    MaturationSeconds: -1\n"
        "    MaxSpawnsPerFrame: -1\n    PlantRadiusCellFraction: -1\n    PlantRadiusCellFractionMin: -1\n")


def emit(tables, law):
    files = {}
    def put(folder, name, text, kind):
        path = os.path.join(folder, name)
        files[path] = text
        files[path + ".meta"] = META.format(g=guid(name), kind=kind, main="  mainObjectFileID: 11400000\n" if kind == "NativeFormat" else "")
    for t in tables:
        put(LIFEFORMS, f"{t.name} Limb Map Plant.asset", table_asset(t), "NativeFormat")
        put(PREFABS, f"{t.name}Flora.prefab", prefab(t), "Prefab")
        for e in ELEMENTS:
            put(LIFEFORMS, f"{t.name} Flora {e}.asset", config(t, e, law), "NativeFormat")
    return files


def self_test(tables, law):
    """Each rule must be able to fail: break a good table one way at a time."""
    good = tables[0]
    def broken(edit):
        import copy
        t = copy.deepcopy(good)
        edit(t)
        return problems(t, law)
    leaf = max(range(len(good)), key=lambda i: good.parent[i])
    cases = {
        "a parent after its child": lambda t: t.parent.__setitem__(leaf, len(t) - 1),
        "a limb off its parent": lambda t: t.start.__setitem__(leaf, t.start[leaf] + 1),
        "a prism off its limb": lambda t: t.at.__setitem__(leaf, t.at[leaf] + 2),
        "a prism turned": lambda t: t.turn.__setitem__(leaf, [0.5, 0.5, 0.5, 0.5]),
        "prisms made fat enough to cross": lambda t: t.size.__imul__([4, 4, 1]),
        "a prism on the crystal": lambda t: t.at.__setitem__(0, t.at[0] * 0.2),
        "too few prisms": lambda t: [setattr(t, k, getattr(t, k)[:20]) for k in ("parent", "start", "end", "at", "turn", "size")],
    }
    bad = 0
    for name, edit in cases.items():
        found = broken(edit)
        print(("ok   " if found else "FAIL ") + name + (": " + found[0] if found else " was not caught"))
        bad += not found
    # boxes square to each other, where the edge pairs give no axis; and shields alone: two needles whose boxes pass clear and whose octahedra do not
    F = np.stack([np.eye(3), np.eye(3)])
    half = np.array([[1, 1, 4.0]] * 2)
    at = np.array([[0, 0, 0], [2.4, 0, 0.0]])
    if not crossing(at * 0.7, F, half, False):
        print("FAIL two boxes square to each other that cross were not caught")
        bad += 1
    if crossing(at, F, half, False) or not crossing(at, F, half * 3, True):
        print("FAIL a shield that crosses alone was not caught")
        bad += 1
    return bad


def main():
    ap = argparse.ArgumentParser()
    for flag in ("--check", "--write", "--self-test"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args()
    law = element_law()
    tables = [Table(p) for p in sorted(glob.glob(os.path.join(SOURCES, "*.json")))]
    if not tables:
        raise SystemExit("no plants in Tools/Build/plant_maker")
    if a.self_test:
        return 1 if self_test(tables, law) else 0
    bad = 0
    for t in tables:
        found = problems(t, law)
        bad += bool(found)
        print(f"{'FAIL' if found else 'ok  '} {t.name:<10} {len(t)} prisms, {t.span():.0f} u across (Mass {t.span() * law['Mass'][0]:.0f}, Space {t.span() * law['Space'][0]:.0f})" + "".join(f"\n       {p}" for p in found))
    if bad:
        return 1
    files = emit(tables, law)
    drift = [p for p, text in files.items() if not os.path.exists(p) or read(p) != text]
    if a.write:
        for p in drift:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(files[p])
        print(f"wrote {len(drift)} of {len(files)} files")
        return 0
    if a.check and drift:
        print("FAIL: these differ from what this tool authors (run --write):")
        print("".join(f"  {os.path.relpath(p, ROOT)}\n" for p in drift), end="")
        return 1
    print(f"{len(files) - len(drift)} of {len(files)} files match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
