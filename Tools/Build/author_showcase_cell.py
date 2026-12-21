#!/usr/bin/env python3
"""
Author the SHOWCASE cell (Garrett, 2026-12-17: "get everything into the game and make me a new cell in the cell
selector that lets me feel the full potential of everything we have done").

Everything the December research brought into the game, in one world:

  flora that regrows        two edible lattice colonies (Blob's Time and Space gyroids: neither element is armoured,
                            so every grazer can eat them), the food the ecology balances
  free shapeshifters        of all four elements; they graze, grow on what they eat, split when food is plenty, and
                            bend through turns with the ragdoll chain (ShapeshifterRagdoll)
  the ecology               ShapeshifterEcology runs because this cell's profile has flora: when the shapeshifters eat
                            faster than the flora regrows, a crowd that holds a colony's recipe schools as a MIMIC
                            MURMURATION of that colony (ShapeshifterMimic, the baked fields) and merges into it, so one
                            mouth eats less; when food runs short, a merged colony breaks back into its members
  a kaiju                   circling outside the membrane, as in the Shapeshifters cell
  grown fauna               five species whose bodies bend through every turn with the learned turn field
                            (GrownLimbDriver, FaunaTurnField: the head leads, the body follows its path)

What it writes (all generated; --check holds it): Cell Configs/Showcase Cell/ (its own shapeshifter and kaiju configs,
the spawn profile, the cell config) and Menu_Main's Cell.CellConfigs entry. The flora and grown fauna configs are the
shipped ones, referenced and not copied: nothing in them is retuned for this cell (a per-cell number goes on the
profile, Docs/ECOSYSTEM.md).

LIFECYCLES (Garrett, 2026-10-06: every life form feeds and reproduces before it dies). Shapeshifters feed on the flora
and reproduce by splitting (FeedsPerOffspring 0 as everywhere; the split is their birth) and by merging into a colony
that later breaks apart; the grown fauna graze and breed on their own configs (20 feeds an offspring); the flora
colonies grow one plant a period. Shapeshifters still do not starve (rule 9 of /shapeshifter, decided again here with
/ecology: the ecology's split and merge already keep their number at the food, and a starvation clock would fight it).

THE LADDER. FrenzyEnterVolume is the ecology's carrying capacity K (ShapeshifterEcology aims the flora at half of it),
so it rides the MATURE flora plus the fauna's standing bodies plus the freestyle trail delta, the /ecology section 7
rule for a cell whose mass comes from flora.

Usage:
    python3 Tools/Build/author_showcase_cell.py            # write + print the table
    python3 Tools/Build/author_showcase_cell.py --check    # verify, exit 1 on drift
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import author_arboretum_cell as arboretum  # noqa: E402
import author_shapeshifter_cell as SS  # noqa: E402

REPO = SS.REPO
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Showcase Cell"
PREFIX = "Showcase"
CELL_NAME = "Shifting Sea"
MENU_SCENE = SS.MENU_SCENE

FREE_EACH = 8                  # free shapeshifters of each element at the start (the ecology splits and merges from there)
CAP_EACH = 16
SEED_FLOOR = 1
HEARTBEAT = 12.0               # the cell's period: a flora colony's birth clock and the seeder's (shorter than the
                               # Shapeshifters cell's 30 s, so the meadow fills within minutes)
FLORA = (                      # (config, plants at full growth, prisms a plant, leaf x y z): Blob's edible gyroids
    ("Assets/_SO_Assets/Cell Configs/Blob Cell/Blob Time Gyroid Flora Config Data.asset", 42, 30, (9.0, 3.4, 1.5)),
    ("Assets/_SO_Assets/Cell Configs/Blob Cell/Blob Space Gyroid Flora Config Data.asset", 33, 30, (40.0, 1.0, 1.0)),
)
FLORA_SCALE = 0.6              # the profile's FloraPopulationScale: Blob's colonies at 0.6 of their caps, so a vessel inside
                               # the meadow meets fewer live prism colliders (the hearts and fauna share the budget)
GROWN = ("Ray Fauna Time", "Whale Fauna Space", "Dragonfly Fauna Time", "Nettle Fauna Space", "Salp Fauna Time")
GROWN_KEYS = {"Ray": "ray", "Whale": "whale", "Dragonfly": "dragonfly", "Nettle": "nettle", "Salp": "salp"}


def guid(name):
    return hashlib.md5(f"cosmicshore/showcase/{name}".encode()).hexdigest()


def cell_name(e=None):
    return f"{PREFIX} Cell {e} Config Data" if e else f"{PREFIX} Cell Kaiju Config Data"


def free_config(e):
    t = SS.free_config(e, cell_name(e), FREE_EACH)
    t = SS.sub1(t, r"^  MaxLivePopulation: .*$", f"  MaxLivePopulation: {CAP_EACH}", cell_name(e))
    return SS.sub1(t, r"^  PopulationSize: .*$", f"  PopulationSize: {SEED_FLOOR}", cell_name(e))


def grown_rows():
    """[(config name, guid, live cap, prisms a body, volume a body)] of the grown fauna, from their own configs and specs."""
    sys.path.insert(0, os.path.join(HERE, "fauna_kit"))
    import body as BODY
    import celestial as C
    import elements as EL
    rows = []
    for name in GROWN:
        rel = SS.LIFEFORMS + name + ".asset"
        t = SS.read(rel)
        cap = int(re.search(r"(?m)^  MaxLivePopulation: (\d+)", t).group(1))
        scale = float((re.search(r"(?m)^    BaseBodyScale: ([0-9.]+)", t) or [0, 1])[1])
        species, e = name.split(" Fauna ")
        spec = EL.form(C.load(GROWN_KEYS[species]), e)
        made = BODY.from_spec(spec)
        vol = sum(p["size"][0] * p["size"][1] * p["size"][2] for p in made["prisms"]) * scale ** 3
        rows.append((name, SS.meta_guid(rel), cap, len(made["prisms"]), vol))
    return rows


def flora_rows():
    rows = []
    for rel, plants, prisms, leaf in FLORA:
        t = SS.read(rel)
        cap = int(re.search(r"(?m)^  MaxLivePopulation: (\d+)", t).group(1))
        budget = int(re.search(r"(?m)^    MaxTotalSpawnedObjects: (\d+)", t).group(1))
        got = tuple(float(x) for x in re.search(r"(?m)^    LeafSize: \{x: ([0-9.]+), y: ([0-9.]+), z: ([0-9.]+)\}", t).groups())
        if cap != plants or budget != prisms or got != leaf:
            raise SystemExit(f"{rel}: cap {cap}, budget {budget}, leaf {got}; this model says {plants}, {prisms}, {leaf}. "
                             "Read the change and update FLORA")
        scaled = int(plants * FLORA_SCALE + 0.5)      # Mathf.FloorToInt(x + 0.5), as the cell resolves a cap
        rows.append((os.path.basename(rel)[:-6], SS.meta_guid(rel), scaled, prisms, leaf[0] * leaf[1] * leaf[2]))
    return rows


def standing(forms):
    saved = SS.FREE_EACH
    SS.FREE_EACH = FREE_EACH
    try:
        return SS.standing(forms)
    finally:
        SS.FREE_EACH = saved


def ladder(st, grown, flora):
    fauna = st["p99"] + sum(cap * vol for _n, _g, cap, _p, vol in grown)
    meadow = sum(plants * prisms * v for _n, _g, plants, prisms, v in flora)
    base = arboretum.round_to(fauna, 1000)
    # the COUNT ladder rides the same model: the fauna's expected prisms, the meadow's, and the freestyle trail delta
    count = st["prisms"] * CAP_EACH / FREE_EACH + sum(cap * p for _n, _g, cap, p, _v in grown)
    plants = sum(pl * pr for _n, _g, pl, pr, _v in flora)
    L = {"RestlessEnter": arboretum.round_to(count + plants / 3, 100) + SS.TRAIL_COUNT["RestlessEnter"],
         "RestlessExit": arboretum.round_to(count + plants / 3, 100) + SS.TRAIL_COUNT["RestlessExit"],
         "FrenzyEnter": arboretum.round_to(count + plants, 100) + SS.TRAIL_COUNT["FrenzyEnter"],
         "FrenzyExit": arboretum.round_to(count + plants, 100) + SS.TRAIL_COUNT["FrenzyExit"]}
    L.update({k: base + v for k, v in SS.TRAIL_VOLUME.items()})
    # Frenzy (planting and growth stop there) rides the whole meadow; Restless at a third of it, when grazers start
    # to hunt a partly grown cell (/ecology section 7)
    full = arboretum.round_to(base + meadow, 1000)
    L["FrenzyEnterVolume"] = full + SS.TRAIL_VOLUME["FrenzyEnterVolume"]
    L["FrenzyExitVolume"] = full + SS.TRAIL_VOLUME["FrenzyExitVolume"]
    L["RestlessEnterVolume"] = arboretum.round_to(base + meadow / 3, 1000) + SS.TRAIL_VOLUME["RestlessEnterVolume"]
    L["RestlessExitVolume"] = arboretum.round_to(base + meadow / 3, 1000) + SS.TRAIL_VOLUME["RestlessExitVolume"]
    return L, meadow, fauna


def profile_asset(grown, flora):
    name = f"{PREFIX} Cell Spawn Profile"
    floras = "".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n" for _n, g, *_r in flora)
    faunas = "".join(f"  - {{fileID: 11400000, guid: {guid('cell:' + cell_name(e))}, type: 2}}\n" for e in SS.ELEMENTS)
    faunas += f"  - {{fileID: 11400000, guid: {guid('cell:' + cell_name())}, type: 2}}\n"
    faunas += "".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n" for _n, g, *_r in grown)
    # FaunaFoodFloor 0: the fauna are seeded at once and the meadow grows under them (the ecology's opening act)
    return arboretum.HEADER % (arboretum.SCRIPT["profile"], name) + (
        "  FloraExcludeLocalDomain: 0\n"
        "  FloraSpawnVolumeCeiling: 12000\n"
        "  FloraInitialDelaySeconds: 0\n"
        "  FloraSpawnIntervalSeconds: 0\n"
        f"  FloraPopulationScale: {FLORA_SCALE:g}\n"
        "  FloraPlantBudgetScale: 1\n"
        "  SupportedFloras:\n" + floras +
        "  FaunaExcludeLocalDomain: 0\n"
        "  InitialFaunaSpawnWaitTime: 3\n"
        "  FaunaSpawnVolumeThreshold: 1\n"
        "  FaunaPopulationScale: 1\n"
        f"  BaseFaunaSpawnTime: {HEARTBEAT:g}\n"
        "  SeedFullWaveEveryTick: 0\n"
        "  FaunaFoodFloor: 0\n"
        "  FaunaInitialDelaySeconds: 0\n"
        "  FaunaSpawnIntervalSeconds: 0\n"
        "  HerbivoreSpawnPointCount: 4\n"
        "  HerbivoreSpawnRadius: 700\n"
        "  PredatorSpawnPointCount: 0\n"
        "  PredatorSpawnRadius: 0\n"
        "  SupportedFaunas:\n" + faunas)


def cell_asset(L):
    name = f"{PREFIX} Cell Config"
    m, n, c, mod = arboretum.MEMBRANE, arboretum.NUCLEUS, arboretum.CYTOPLASM, arboretum.MODIFIER
    return arboretum.HEADER % (arboretum.SCRIPT["cell"], name) + (
        f"  CellName: {CELL_NAME}\n"
        "  Description: A living sea. Shapeshifters graze a growing meadow, split when food is plenty,\n"
        "    and when they eat too fast they school into the shape of a giant and become it.\n"
        f"  Icon: {{fileID: 21300000, guid: {arboretum.ICON}, type: 3}}\n"
        "  Difficulty: 2\n"
        "  CellEndGameScore: 0\n"
        f"  MembranePrefab: {{fileID: {m[0]}, guid: {m[1]}, type: 3}}\n"
        f"  NucleusPrefab: {{fileID: {n[0]}, guid: {n[1]}, type: 3}}\n"
        f"  CytoplasmPrefab: {{fileID: {c[0]}, guid: {c[1]}, type: 3}}\n"
        "  CellModifiers:\n"
        f"  - {{fileID: {mod[0]}, guid: {mod[1]}, type: 3}}\n"
        f"  SpawnProfile: {{fileID: 11400000, guid: {guid('cell:' + PREFIX + ' Cell Spawn Profile')}, type: 2}}\n"
        "  PhaseThresholds:\n" +
        "".join(f"    {k}: {L[k]}\n" for k in (
            "RestlessEnter", "RestlessExit", "FrenzyEnter", "FrenzyExit",
            "RestlessEnterVolume", "RestlessExitVolume", "FrenzyEnterVolume", "FrenzyExitVolume")))


def emit(L, grown, flora):
    out = {CELL_DIR + ".meta": arboretum.FOLDER_META % guid("cell:folder")}
    for e in SS.ELEMENTS:
        n = cell_name(e)
        out[f"{CELL_DIR}/{n}.asset"] = free_config(e)
        out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    n = cell_name()
    out[f"{CELL_DIR}/{n}.asset"] = SS.kaiju_config(n)
    out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    for n, text in ((f"{PREFIX} Cell Spawn Profile", profile_asset(grown, flora)), (f"{PREFIX} Cell Config", cell_asset(L))):
        out[f"{CELL_DIR}/{n}.asset"] = text
        out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    return out


def verify(out, L, meadow, fauna):
    problems = []
    mine = {re.search(r"guid: (\w{32})", t).group(1): p for p, t in out.items() if p.endswith(".meta")}
    import subprocess
    for path in subprocess.run(["git", "-C", REPO, "ls-files", "-z", "*.meta"], capture_output=True, text=True).stdout.split("\0"):
        if not path:
            continue
        if path in out:
            continue
        g = re.search(r"guid: (\w{32})", SS.read(path))
        if g and g.group(1) in mine:
            problems.append(f"guid {g.group(1)} of {mine[g.group(1)]} is already {path}'s")
    if L["FrenzyEnterVolume"] < fauna + meadow:
        problems.append("Frenzy would stop the meadow before it is grown")
    if not (L["RestlessEnterVolume"] < L["FrenzyExitVolume"] < L["FrenzyEnterVolume"]) or not (L["RestlessEnter"] < L["FrenzyExit"] < L["FrenzyEnter"]):
        problems.append("the ladder is out of order")
    shapes = SS.read(SS.SHAPES)
    if not re.search(r"(?m)^  ecology: 1$", shapes):
        problems.append("Shapeshifter Shapes.asset has the ecology switched off: this cell would not balance itself")
    if not re.search(r"(?m)^  murmurationFields: \{fileID: 4900000", shapes):
        problems.append("Shapeshifter Shapes.asset names no murmuration bank: no swarm would school as a mimic")
    return problems


def report(st, grown, flora, L, meadow, fauna):
    print(f"\n{CELL_NAME} ({PREFIX} Cell): {FREE_EACH} free shapeshifters of each element (cap {CAP_EACH}), {SS.KAIJU} kaiju, "
          f"{len(grown)} grown species, {len(flora)} flora colonies")
    for n, _g, plants, prisms, v in flora:
        print(f"  flora  {n:<44} {plants:>3} plants x {prisms} prisms x {v:g} = {plants * prisms * v:>9,.0f} volume at full growth")
    for n, _g, cap, prisms, vol in grown:
        print(f"  grown  {n:<44} up to {cap} x {prisms} prisms, {vol:,.0f} volume a body")
    print(f"  shapeshifters' standing volume under {st['p99']:,.0f} 99 times in 100; all fauna {fauna:,.0f}; meadow {meadow:,.0f}")
    hearts = 2 * (CAP_EACH * len(SS.ELEMENTS) + SS.KAIJU * SS.KAIJU_CRYSTALS[1] + sum(cap for _n, _g, cap, _p, _v in grown))
    fauna_prisms = st["worst_prisms"] * CAP_EACH // FREE_EACH + sum(cap * p for _n, _g, cap, p, _v in grown)
    plants = sum(pl * pr for _n, _g, pl, pr, _v in flora)
    print(f"  colliders: {hearts} hearts always on (two each, every species at its cap, the kaiju at {SS.KAIJU_CRYSTALS[1]}); "
          f"prisms live only within {SS.LOD_RADIUS:.0f} u of a vessel or a shot: fauna up to {fauna_prisms:,}, flora up to {plants:,} "
          f"in the whole cell. Budget {SS.COLLIDER_BUDGET}.")
    print("  ladder: " + ", ".join(f"{k} {v:,}" for k, v in L.items()))


def listed():
    return guid(f"cell:{PREFIX} Cell Config") in SS.read(MENU_SCENE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    forms, _colonies = SS.library()
    st = standing(forms)
    grown, flora = grown_rows(), flora_rows()
    L, meadow, fauna = ladder(st, grown, flora)
    report(st, grown, flora, L, meadow, fauna)
    out = emit(L, grown, flora)
    problems = verify(out, L, meadow, fauna)
    if args.check:
        drift = [p for p, text in out.items() if not SS.exists(p) or SS.read(p) != text]
        if not listed():
            drift.append(f"{MENU_SCENE} (Cell.CellConfigs)")
        if drift or problems:
            print("\nFAIL")
            for p in problems + ["differs from what this script authors: " + d for d in drift]:
                print("  - " + p)
            return 1
        print(f"\nOK - {len(out)} files match the model, and the cell is in the Cell Selector.")
        return 0
    if problems:
        print("\nFAIL - refusing to write:")
        for p in problems:
            print("  - " + p)
        return 1
    for p, text in out.items():
        full = os.path.join(REPO, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print(f"\nwrote {len(out)} files")
    if listed():
        print("  Cell Selector: already listed in Menu_Main")
    else:
        text = open(os.path.join(REPO, MENU_SCENE), encoding="utf-8", newline="").read()
        with open(os.path.join(REPO, MENU_SCENE), "w", encoding="utf-8", newline="") as fh:
            fh.write(arboretum.scene_patch(text, guid(f"cell:{PREFIX} Cell Config")))
        print("  Cell Selector: appended to Menu_Main's Cell.CellConfigs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
