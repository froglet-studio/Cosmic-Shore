#!/usr/bin/env python3
"""
Author the MURMURATIONS cell - a freestyle Cell-Selector world where the four flock and school behaviours Garrett
approved from the lab (2026-12-13, the "Unshipped flora and fauna" triage: Spindle Swifts, Kite Tail, Hourglass Swarm,
Flashburst Sardine) fly as real flocks of real creatures, so he can fly through them and judge them.

Garrett, 2026-12-13: "lets get them into the game".

WHAT A FLOCK IS IN THE GAME (Docs/MURMURATION_FAUNA.md): every creature whose species data is one
MurmurationDataSO flies as one flock, steered by its rule in MurmurationCore (the lab's rule, ported line for line and
flown headless by Tools/Build/murmuration_harness against each card's signature). A rule rides any LightFauna body, so
this script writes, per flock:

  Assets/_SO_Assets/Light Fauna Data/<Flock> MurmurationDataSO.asset   the body's own LightFaunaDataSO numbers (copied
        verbatim from the body's data asset) + the rule's numbers (MurmurationParams.Lab, read from the harness's
        params.json so the asset and the harness fly the same numbers) + the flock's scale in the world;
  Cell Configs/Murmurations Cell/Murmuration <Flock> Fauna <Element> Config Data.asset   the body's canonical lifeform
        config verbatim (its element identity), with the population of a flock and SpeciesDataOverride -> the data asset.

The bodies: Spindle Swifts fly Swifts and Kite Tail flies Dragonflies (both ported for this by fauna_kit/unity_port.py),
the Hourglass Swarm flies Terns, and the Flashburst school is QuadFish (the game's school fish).

THE GARDEN is four of the alpine cushion flora of the Untested Lifeforms cell, one of each in each element (the same
model and ladder as author_untested_lifeforms_cell.py, which this script reuses): it is food, so a hungry member can
leave its flock to forage and rejoin, and mass, so fauna spawn at all.

CellSelectorToy reads Menu_Main's Cell.CellConfigs, so the cell is appended there and nowhere else.

Usage:
    bash Tools/Build/murmuration_harness/run.sh --dump-params Tools/Build/murmuration_harness/params.json
    python3 Tools/Build/author_murmuration_cell.py            # write + print the table
    python3 Tools/Build/author_murmuration_cell.py --check    # verify, exit 1 on drift
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_arboretum_cell as arboretum  # noqa: E402
import author_untested_lifeforms_cell as untested  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SO = os.path.join(REPO, "Assets", "_SO_Assets")
CELL_DIR = os.path.join(SO, "Cell Configs", "Murmurations Cell")
DATA_DIR = os.path.join(SO, "Light Fauna Data")
LIFEFORMS = os.path.join(SO, "Lifeforms")
PARAMS = os.path.join(REPO, "Tools", "Build", "murmuration_harness", "params.json")
SCRIPT_META = os.path.join(REPO, "Assets", "_Scripts", "Controller", "Environment", "FloraAndFauna", "Murmuration",
                           "MurmurationDataSO.cs.meta")
MENU_SCENE = arboretum.MENU_SCENE

CELL_NAME = "Murmurations"
PREFIX = "Murmuration"
ELEMENTS = untested.ELEMENTS

# flock: (rule, body species, world units in one lab unit, reacts to vessels, one-line description)
FLOCKS = {
    "Spindle Swifts": ("SpindleSwifts", "Swift", 28.0, False,
                       "Twin whirlpools of swifts spinning against each other, trading birds through the waist"),
    "Kite Tail": ("KiteTail", "Dragonfly", 45.0, False,
                  "A blazing head and a ribbon of a tail that writes the head's past path across the sky"),
    "Hourglass Swarm": ("HourglassSwarm", "Tern", 40.0, True,
                        "Parts like an hourglass to let a vessel through the waist, then pours back into one"),
    "Flashburst": ("Flashburst", "QuadFish", 22.0, True,
                   "A tight silver ball that bursts outward when a vessel dives in, then snaps back together"),
}
PER_ELEMENT = 6                  # six of each element: a flock of 24 (the harness flies 24)
ROOST_DRIFT = 6.0
AGILITY = 3.0
FORAGE_BELOW = 0.35
VESSEL_RADIUS = 15.0

GARDEN = ("MossCampion", "Saxifrage", "Llareta", "StarMoss")
MAX_HEART_COLLIDERS = 120


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def guid_for(name):
    return hashlib.md5(f"cosmicshore/murmurations-cell/{name}".encode()).hexdigest()


def script_guid():
    return re.search(r"guid: (\w+)", read(SCRIPT_META)).group(1)


def num(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    s = repr(float(v))
    return s[:-2] if s.endswith(".0") else s


# ── The rule's numbers ──────────────────────────────────────────────────────

def lab_params():
    if not os.path.exists(PARAMS):
        raise SystemExit(f"{os.path.relpath(PARAMS, REPO)} is missing - run "
                         "bash Tools/Build/murmuration_harness/run.sh --dump-params " + os.path.relpath(PARAMS, REPO))
    return json.loads(read(PARAMS))


# ── Assets ──────────────────────────────────────────────────────────────────

def data_name(flock):
    return f"{flock.replace(' ', '')} MurmurationDataSO"


def data_asset(flock, params):
    rule, body, unit, reacts, _ = FLOCKS[flock]
    src = os.path.join(DATA_DIR, f"{body}FaunaDataSO.asset")
    if not os.path.exists(src):
        raise SystemExit(f"{os.path.relpath(src, REPO)} is missing - run Tools/Build/fauna_kit/unity_port.py {body.lower()}")
    t = re.split(r"^  m_EditorClassIdentifier: ?\n", read(src), maxsplit=1, flags=re.M)[1].rstrip("\n") + "\n"
    p = params[rule]
    t += "  flock:\n" + "".join(f"    {k}: {num(v)}\n" for k, v in p.items())
    t += (f"  unitScale: {num(unit)}\n  roostDrift: {num(ROOST_DRIFT)}\n  agility: {num(AGILITY)}\n"
          f"  forageBelow: {num(FORAGE_BELOW)}\n  reactsToVessels: {num(reacts)}\n  vesselRadius: {num(VESSEL_RADIUS)}\n")
    return arboretum.HEADER % (script_guid(), data_name(flock)) + t


def fauna_name(flock, element):
    return f"{PREFIX} {flock} Fauna {element} Config Data"


def flora_name(species, element):
    return f"{PREFIX} {species} Flora {element} Config Data"


def fauna_asset(flock, element):
    body = FLOCKS[flock][1]
    path = os.path.join(LIFEFORMS, f"{body} Fauna {element}.asset")
    if not os.path.exists(path):
        raise SystemExit(f"{os.path.relpath(path, REPO)} is missing - run Tools/Build/fauna_kit/unity_port.py {body.lower()}")
    name = fauna_name(flock, element)
    t = untested.body(read(path))
    for key in ("InitialSpawnCount", "PopulationSize", "MaxLivePopulation"):
        t = untested.sub1(t, rf"^  {key}: .*$", f"  {key}: {PER_ELEMENT}", name)
    t = re.sub(r"^  SpeciesDataOverride: .*\n", "", t, flags=re.M)
    t = untested.sub1(t, r"^(  MaxLivePopulation: .*)$",
                      r"\1\n  SpeciesDataOverride: {fileID: 11400000, guid: %s, type: 2}" % guid_for(data_name(flock)), name)
    return arboretum.HEADER % (arboretum.SCRIPT["fauna"], name) + t


def flora_asset(species, element):
    name = flora_name(species, element)
    t = untested.body(untested.source("Flora", species, element))
    for key, val in (("InitialSpawnCount", 1), ("PopulationSize", 1), ("MaxLivePopulation", 1)):
        t = untested.sub1(t, rf"^  {key}: .*$", f"  {key}: {val}", name)
    t = re.sub(r"^    PlantRadiusCellFractionMin: .*\n", "", t, flags=re.M)
    t = untested.sub1(t, r"^    PlantRadiusCellFraction: .*$",
                      f"    PlantRadiusCellFraction: {untested.BAND_OUTER}\n"
                      f"    PlantRadiusCellFractionMin: {untested.BAND_INNER}", name)
    return arboretum.HEADER % (arboretum.SCRIPT["flora"], name) + t


def garden():
    return [r for r in untested.garden() if r["species"] in GARDEN]


def profile_asset():
    name = f"{PREFIX} Cell Spawn Profile"
    floras = "".join(f"  - {{fileID: 11400000, guid: {guid_for(flora_name(s, e))}, type: 2}}\n"
                     for s in GARDEN for e in ELEMENTS)
    faunas = "".join(f"  - {{fileID: 11400000, guid: {guid_for(fauna_name(f, e))}, type: 2}}\n"
                     for f in FLOCKS for e in ELEMENTS)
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
        f"  BaseFaunaSpawnTime: {untested.HEARTBEAT:g}\n"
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
    L = untested.ladder(rows)
    m, n, c, mod = arboretum.MEMBRANE, arboretum.NUCLEUS, arboretum.CYTOPLASM, arboretum.MODIFIER
    return arboretum.HEADER % (arboretum.SCRIPT["cell"], name) + (
        f"  CellName: {CELL_NAME}\n"
        "  Description: Four flocks and schools from the lab - Spindle Swifts, Kite Tail, Hourglass\n"
        "    Swarm and Flashburst - twenty-four of each, over a small alpine garden. Fly through them\n"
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


def verify(rows, params):
    problems = []
    t, L = untested.totals(rows), untested.ladder(rows)
    creatures = len(FLOCKS) * len(ELEMENTS) * PER_ELEMENT
    if len(rows) + creatures > MAX_HEART_COLLIDERS:
        problems.append(f"{len(rows) + creatures} always-on heart colliders (the bar is {MAX_HEART_COLLIDERS})")
    if L["FrenzyExitVolume"] <= t["volume"] or L["FrenzyExit"] <= t["prisms"]:
        problems.append("Frenzy exit is at or below the mature garden - a trail-caused freeze would not release")
    for flock, (rule, *_rest) in FLOCKS.items():
        if rule not in params:
            problems.append(f"{flock}: params.json has no rule {rule} - re-run the harness with --dump-params")
    if len(ELEMENTS) * PER_ELEMENT != 24:
        problems.append("a flock is not 24: Tools/Build/murmuration_harness flies 24 (Program.N)")
    return problems


def emit(rows, params):
    out = {}
    for s in GARDEN:
        for e in ELEMENTS:
            n = flora_name(s, e)
            out[os.path.join(CELL_DIR, n + ".asset")] = (flora_asset(s, e), guid_for(n))
    for f in FLOCKS:
        for e in ELEMENTS:
            n = fauna_name(f, e)
            out[os.path.join(CELL_DIR, n + ".asset")] = (fauna_asset(f, e), guid_for(n))
        n = data_name(f)
        out[os.path.join(DATA_DIR, n + ".asset")] = (data_asset(f, params), guid_for(n))
    n = f"{PREFIX} Cell Spawn Profile"
    out[os.path.join(CELL_DIR, n + ".asset")] = (profile_asset(), guid_for(n))
    n = f"{PREFIX} Cell Config"
    out[os.path.join(CELL_DIR, n + ".asset")] = (cell_asset(rows), guid_for(n))
    return out


def folder_meta():
    return CELL_DIR + ".meta", arboretum.FOLDER_META % guid_for("folder")


def listed():
    return guid_for(PREFIX + " Cell Config") in read(MENU_SCENE)


def report(rows):
    print(f"\n{CELL_NAME}: {len(FLOCKS)} flocks of {len(ELEMENTS) * PER_ELEMENT} over {len(GARDEN)} alpine flora")
    for f, (rule, body, unit, reacts, line) in FLOCKS.items():
        print(f"  {f:<16} {rule:<15} body {body:<10} {unit:>4.0f} u a lab unit  {'reacts to vessels' if reacts else ''}")
    L = untested.ladder(rows)
    print("  ladder: " + ", ".join(f"{k} {v:,}" for k, v in L.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    params = lab_params()
    rows = garden()
    report(rows)
    problems = verify(rows, params)
    assets = emit(rows, params)
    if args.check:
        drift = []
        for path, (text, g) in assets.items():
            if not os.path.exists(path) or read(path) != text:
                drift.append(path)
            if not os.path.exists(path + ".meta") or read(path + ".meta") != arboretum.META % g:
                drift.append(path + ".meta")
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
    for path, (text, g) in assets.items():
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        with open(path + ".meta", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(arboretum.META % g)
    print(f"\nwrote {len(assets)} assets")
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
