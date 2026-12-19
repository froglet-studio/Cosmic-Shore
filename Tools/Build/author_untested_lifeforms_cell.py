#!/usr/bin/env python3
"""
Author the UNTESTED LIFEFORMS cell - a freestyle Cell-Selector world that holds one of each of the
newest, never-played lifeforms in each of its four elements, so a person can meet all of them in one
place and judge which stay: the twelve alpine flora (author_alpine_flora_assets.py), the two lab flora Garrett
approved from the triage page (author_lab_flora_assets.py, 2026-12-13) and twelve grown fauna taken to Unity from
the Fauna Lab (Tools/Build/fauna_kit/unity_port.py). 26 species, 104 configs.

Garrett, 2026-12-09: "make a new cell in the toybox cell spawner that populates the cell with all 24
of the untested lifeforms ... i will test all 24 lifeforms by selecting that cell in bleeding edge."

THE MODEL is the Arboretum's (author_arboretum_cell.py, Docs/ECOSYSTEM.md section 57): a COLLECTION, not
a forest. Every config holds exactly one specimen - floor 1, cap 1, initial 1 - which is a cap and never
a cull; the seeder's whole remaining job is extinction recovery. The element IDENTITY is never authored
here: each cell config copies its canonical _SO_Assets/Lifeforms/<Species> <Kingdom> <Element>.asset
verbatim and overrides only the population (and, for flora, the planting band), because the canonical
assets are the element palette and a fork would be two sources of truth (/flora section 7.1).

THE LADDER is derived from ratios against the mature garden, as the Arboretum's is. The garden is
MEASURED with alpine_flora_preview.grow (the Python transcription of PhyllotacticFlora's walk), the
same budget and leaf the game grows; fauna bodies are not edible volume and do not enter it.

CellSelectorToy authors no list of its own: it reads Menu_Main's Cell.CellConfigs, so the cell is
appended there and nowhere else (Docs/ToySystem/ARCHITECTURE.md).

Usage:
    python3 Tools/Build/author_untested_lifeforms_cell.py            # write + print the table
    python3 Tools/Build/author_untested_lifeforms_cell.py --check    # verify, exit 1 on drift
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_alpine_flora_assets as alpine  # noqa: E402
import author_lab_flora_assets as lab  # noqa: E402
import alpine_flora_preview as preview  # noqa: E402
import author_arboretum_cell as arboretum  # noqa: E402  (shared cell visuals, YAML header, scene patch)

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assert os.path.isdir(os.path.join(REPO, "Assets")), REPO
SO = os.path.join(REPO, "Assets", "_SO_Assets")
CELL_DIR = os.path.join(SO, "Cell Configs", "Untested Lifeforms Cell")
LIFEFORMS = os.path.join(SO, "Lifeforms")
MENU_SCENE = arboretum.MENU_SCENE

CELL_NAME = "Untested Lifeforms"
PREFIX = "Untested"
ELEMENTS = ("Charge", "Mass", "Space", "Time")

FLORA = tuple(alpine.SPECIES) + tuple(lab.SPECIES)
FLORA_TABLE = {**alpine.SPECIES, **lab.SPECIES}
# Twelve grown creatures with their own four forms, all passing fauna.py check, elements.py --check and the
# full silhouette (Docs/Studios/FAUNA_LAB.md round 15): the three grazers whose forms were written for this
# cell, and nine round-14 bodies picked for nine different body plans.
FAUNA = ("Rootvole", "Glasscud", "Plowsnout", "Wisp", "Whale", "Spore", "Weaver", "Salp", "Beetle", "Heron",
         "Copepod", "Tern")

INITIAL = 1
FLOOR = 1
CAP = 1
BAND_OUTER = 0.92
BAND_INNER = 0.42
MEMBRANE_RADIUS = arboretum.MEMBRANE_RADIUS
NUCLEUS_RADIUS = arboretum.NUCLEUS_RADIUS
HEARTBEAT = 30.0
NOMINAL_PRISM_VOLUME = 16.0

RESTLESS_ENTER_RATIO = 0.35
RESTLESS_EXIT_RATIO = 0.26
FRENZY_ENTER_RATIO = 1.45
FRENZY_EXIT_RATIO = 1.25
LATTICE_FRENZY_ENTER = arboretum.LATTICE_FRENZY_ENTER


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def guid_for(name):
    return hashlib.md5(f"cosmicshore/untested-lifeforms-cell/{name}".encode()).hexdigest()


def source(kingdom, species, element):
    path = os.path.join(LIFEFORMS, f"{species} {kingdom} {element}.asset")
    if not os.path.exists(path):
        tool = ("author_lab_flora_assets.py" if species in lab.SPECIES else "author_alpine_flora_assets.py") \
            if kingdom == "Flora" else f"fauna_kit/unity_port.py {species.lower()}"
        raise SystemExit(f"{os.path.relpath(path, REPO)} is missing - run Tools/Build/{tool}")
    return read(path)


def asset_name(kingdom, species, element):
    return f"{PREFIX} {species} {kingdom} {element} Config Data"


def body(text):
    """Everything after m_EditorClassIdentifier: the canonical asset's own fields, verbatim."""
    return text.split("  m_EditorClassIdentifier:\n", 1)[1]


def sub1(text, pat, rep, what):
    out, n = re.subn(pat, rep, text, count=1, flags=re.M)
    if n != 1:
        raise SystemExit(f"{what}: no line for {pat}")
    return out


def flora_asset(species, element):
    name = asset_name("Flora", species, element)
    t = body(source("Flora", species, element))
    for key, val in (("InitialSpawnCount", INITIAL), ("PopulationSize", FLOOR), ("MaxLivePopulation", CAP)):
        t = sub1(t, rf"^  {key}: .*$", f"  {key}: {val}", name)
    t = re.sub(r"^    PlantRadiusCellFractionMin: .*\n", "", t, flags=re.M)
    t = sub1(t, r"^    PlantRadiusCellFraction: .*$",
             f"    PlantRadiusCellFraction: {BAND_OUTER}\n    PlantRadiusCellFractionMin: {BAND_INNER}", name)
    return arboretum.HEADER % (arboretum.SCRIPT["flora"], name) + t


def fauna_asset(species, element):
    name = asset_name("Fauna", species, element)
    t = body(source("Fauna", species, element))
    for key, val in (("InitialSpawnCount", INITIAL), ("PopulationSize", FLOOR), ("MaxLivePopulation", CAP)):
        t = sub1(t, rf"^  {key}: .*$", f"  {key}: {val}", name)
    return arboretum.HEADER % (arboretum.SCRIPT["fauna"], name) + t


# ── The garden, measured ────────────────────────────────────────────────────

def garden():
    rows = []
    contract = alpine.element_contract()
    for species in FLORA:
        s = FLORA_TABLE[species][1]
        for e in ELEMENTS:
            c = contract[e]
            leaf = (s["leafSize"][0] * c["leaf"][0] * preview.LEAF_LAW[e],
                    s["leafSize"][1] * c["leaf"][1] * preview.LEAF_LAW[e])
            s2 = dict(s, maxTotalSpawnedObjects=int(s["maxTotalSpawnedObjects"] * c["budget"]))
            prisms = preview.grow(s2, leaf, reach=preview.REACH[e])
            pts = [p for p, _, _, _ in prisms]
            radius = max((sum(x * x for x in p) ** 0.5 for p in pts), default=0.0)
            rows.append(dict(species=species, element=e, prisms=len(prisms),
                             volume=sum(sc[0] * sc[1] * sc[2] for _, _, sc, _ in prisms), radius=radius))
    return rows


def totals(rows):
    return dict(prisms=sum(r["prisms"] for r in rows) * CAP, volume=sum(r["volume"] for r in rows) * CAP,
                heaviest=max(r["volume"] for r in rows), widest=max(r["radius"] for r in rows),
                plants=len(rows) * CAP, creatures=len(FAUNA) * len(ELEMENTS) * CAP)


def ladder(rows):
    t = totals(rows)
    v, n = t["volume"], t["prisms"]
    r = arboretum.round_to
    return dict(
        RestlessEnter=r(n * RESTLESS_ENTER_RATIO, 100), RestlessExit=r(n * RESTLESS_EXIT_RATIO, 100),
        FrenzyEnter=r(n * FRENZY_ENTER_RATIO, 100), FrenzyExit=r(n * FRENZY_EXIT_RATIO, 100),
        RestlessEnterVolume=r(v * RESTLESS_ENTER_RATIO, 1000), RestlessExitVolume=r(v * RESTLESS_EXIT_RATIO, 1000),
        FrenzyEnterVolume=r(v * FRENZY_ENTER_RATIO, 1000), FrenzyExitVolume=r(v * FRENZY_EXIT_RATIO, 1000))


def verify(rows):
    t, L = totals(rows), ladder(rows)
    problems = []
    if len(FLORA) != 14 or len(FAUNA) != 12:
        problems.append(f"{len(FLORA)} flora and {len(FAUNA)} fauna species, not the 14 and 12 this cell is for")
    if len(set(FLORA) & set(FAUNA)):
        problems.append("a species name is both a flora and a fauna")
    if L["FrenzyExitVolume"] <= t["volume"] or L["FrenzyExit"] <= t["prisms"]:
        problems.append("Frenzy exit is at or below the mature garden - a trail-caused freeze would not release")
    if L["RestlessEnterVolume"] >= t["volume"] * 0.5:
        problems.append("Restless enters past half the mature garden - the food web sleeps while it grows")
    if t["heaviest"] >= L["FrenzyEnterVolume"]:
        problems.append("one specimen alone reaches FrenzyEnterVolume")
    if L["FrenzyEnter"] > LATTICE_FRENZY_ENTER * 1.05:
        problems.append(f"FrenzyEnter {L['FrenzyEnter']:,} exceeds the Lattice cell's {LATTICE_FRENZY_ENTER:,}")
    if t["plants"] + t["creatures"] > 120:
        problems.append(f"{t['plants'] + t['creatures']} always-on heart colliders")
    if BAND_INNER * MEMBRANE_RADIUS <= NUCLEUS_RADIUS:
        problems.append("the planting band starts inside the nucleus")
    shell = (BAND_OUTER * MEMBRANE_RADIUS) ** 3 - (BAND_INNER * MEMBRANE_RADIUS) ** 3
    if sum(r["radius"] ** 3 for r in rows) > shell * 0.10:      # each specimen's own bounding sphere
        problems.append("the specimens' bounding spheres fill over 10% of the planting band")
    return problems


# ── Assets ──────────────────────────────────────────────────────────────────

def profile_asset():
    name = f"{PREFIX} Cell Spawn Profile"
    floras = "".join(f"  - {{fileID: 11400000, guid: {guid_for(asset_name('Flora', s, e))}, type: 2}}\n"
                     for s in FLORA for e in ELEMENTS)
    faunas = "".join(f"  - {{fileID: 11400000, guid: {guid_for(asset_name('Fauna', s, e))}, type: 2}}\n"
                     for s in FAUNA for e in ELEMENTS)
    # FaunaFoodFloor 0: every creature is seeded whatever the garden holds - this cell exists so each one is
    # SEEN, and a predator held back until enough prey lives (the floor's other reading) would hide it.
    return arboretum.HEADER % (arboretum.SCRIPT["profile"], name) + (
        "  FloraExcludeLocalDomain: 0\n"
        "  FloraSpawnVolumeCeiling: 12000\n"
        "  FloraInitialDelaySeconds: 0\n"
        "  FloraSpawnIntervalSeconds: 0\n"
        "  FloraPopulationScale: 1\n"
        "  FloraPlantBudgetScale: 1\n"
        "  SupportedFloras:\n" + floras +
        "  FaunaExcludeLocalDomain: 0\n"
        "  InitialFaunaSpawnWaitTime: 5\n"
        "  FaunaSpawnVolumeThreshold: 1\n"
        "  FaunaPopulationScale: 1\n"
        f"  BaseFaunaSpawnTime: {HEARTBEAT:g}\n"
        "  SeedFullWaveEveryTick: 0\n"
        "  FaunaFoodFloor: 0\n"
        "  FaunaInitialDelaySeconds: 0\n"
        "  FaunaSpawnIntervalSeconds: 0\n"
        "  HerbivoreSpawnPointCount: 4\n"
        "  HerbivoreSpawnRadius: 800\n"
        "  PredatorSpawnPointCount: 2\n"
        "  PredatorSpawnRadius: 900\n"
        "  SupportedFaunas:\n" + faunas)


def cell_asset(rows):
    name = f"{PREFIX} Cell Config"
    L = ladder(rows)
    m, n, c, mod = arboretum.MEMBRANE, arboretum.NUCLEUS, arboretum.CYTOPLASM, arboretum.MODIFIER
    return arboretum.HEADER % (arboretum.SCRIPT["cell"], name) + (
        f"  CellName: {CELL_NAME}\n"
        "  Description: Every new lifeform nobody has played yet - fourteen flora and twelve\n"
        "    grown creatures, one of each in each element - to meet and judge\n"
        f"  Icon: {{fileID: 21300000, guid: {arboretum.ICON}, type: 3}}\n"
        "  Difficulty: 2\n"
        "  CellEndGameScore: 0\n"
        f"  MembranePrefab: {{fileID: {m[0]}, guid: {m[1]}, type: 3}}\n"
        f"  NucleusPrefab: {{fileID: {n[0]}, guid: {n[1]}, type: 3}}\n"
        f"  CytoplasmPrefab: {{fileID: {c[0]}, guid: {c[1]}, type: 3}}\n"
        "  CellModifiers:\n"
        f"  - {{fileID: {mod[0]}, guid: {mod[1]}, type: 3}}\n"
        f"  SpawnProfile: {{fileID: 11400000, guid: {guid_for(PREFIX + ' Cell Spawn Profile')}, type: 2}}\n"
        "  PhaseThresholds:\n" +
        "".join(f"    {k}: {L[k]}\n" for k in (
            "RestlessEnter", "RestlessExit", "FrenzyEnter", "FrenzyExit",
            "RestlessEnterVolume", "RestlessExitVolume", "FrenzyEnterVolume", "FrenzyExitVolume")))


def emit(rows):
    out = {}
    for s in FLORA:
        for e in ELEMENTS:
            n = asset_name("Flora", s, e)
            out[n] = (flora_asset(s, e), guid_for(n))
    for s in FAUNA:
        for e in ELEMENTS:
            n = asset_name("Fauna", s, e)
            out[n] = (fauna_asset(s, e), guid_for(n))
    n = f"{PREFIX} Cell Spawn Profile"
    out[n] = (profile_asset(), guid_for(n))
    n = f"{PREFIX} Cell Config"
    out[n] = (cell_asset(rows), guid_for(n))
    return out


def folder_meta():
    return CELL_DIR + ".meta", arboretum.FOLDER_META % guid_for("folder")


def listed():
    return guid_for(PREFIX + " Cell Config") in read(MENU_SCENE)


def report(rows):
    t, L = totals(rows), ladder(rows)
    print(f"\n{CELL_NAME}: {len(FLORA)} flora + {len(FAUNA)} fauna species, one of each in each element")
    print(f"  {t['plants']} plants, {t['creatures']} creatures; garden {t['prisms']:,} prisms, {t['volume']:,.0f} volume, "
          f"widest plant {2 * t['widest']:.0f} u")
    print("  species          prisms (C/M/S/T)          volume (C/M/S/T)")
    for s in FLORA:
        rs = [r for r in rows if r["species"] == s]
        print(f"    {s:<15} {'/'.join(str(r['prisms']) for r in rs):<22}  "
              + "/".join("%.0f" % r["volume"] for r in rs))
    print("  fauna: " + ", ".join(FAUNA))
    print("  ladder: " + ", ".join(f"{k} {v:,}" for k, v in L.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    rows = garden()
    report(rows)
    problems = verify(rows)
    assets = emit(rows)
    if args.check:
        drift = []
        for name, (text, g) in assets.items():
            p = os.path.join(CELL_DIR, name + ".asset")
            if not os.path.exists(p) or read(p) != text:
                drift.append(p)
            if not os.path.exists(p + ".meta") or read(p + ".meta") != arboretum.META % g:
                drift.append(p + ".meta")
        fp, ft = folder_meta()
        if not os.path.exists(fp) or read(fp) != ft:
            drift.append(fp)
        if not listed():
            drift.append(f"{MENU_SCENE} (Cell.CellConfigs)")
        if drift or problems:
            print("\nFAIL")
            for p in problems:
                print("  - " + p)
            for d in drift:
                print("  - differs from what this script authors: " + os.path.relpath(d, REPO))
            return 1
        print("\nOK - every asset matches the model, and the cell is in the Cell Selector.")
        return 0
    if problems:
        print("\nFAIL - refusing to write:")
        for p in problems:
            print("  - " + p)
        return 1
    os.makedirs(CELL_DIR, exist_ok=True)
    fp, ft = folder_meta()
    with open(fp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ft)
    for name, (text, g) in assets.items():
        p = os.path.join(CELL_DIR, name + ".asset")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        with open(p + ".meta", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(arboretum.META % g)
    print(f"\nwrote {len(assets)} assets to {os.path.relpath(CELL_DIR, REPO)}")
    if listed():
        print("  Cell Selector: already listed in Menu_Main")
    else:
        text = read(MENU_SCENE)
        with open(MENU_SCENE, "w", encoding="utf-8", newline="") as fh:
            fh.write(arboretum.scene_patch(text, guid_for(PREFIX + " Cell Config")))
        print("  Cell Selector: appended to Menu_Main's Cell.CellConfigs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
