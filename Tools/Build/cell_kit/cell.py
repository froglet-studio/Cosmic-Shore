#!/usr/bin/env python3
"""
The CELL MAKER: one Python world (cells/<key>.py) to one playable cell in Unity, and pictures of it on the way.

    python3 Tools/Build/cell_kit/cell.py names                    # every cell there is, open pull requests included: read it before you start one
    python3 Tools/Build/cell_kit/cell.py names mitosis divid chromosome   # only those that say one of these words anywhere, in full
    python3 Tools/Build/cell_kit/cell.py near <key or file> ...   # the three cells most like yours, whatever words they use: run it on the opening, before you draw
    python3 Tools/Build/cell_kit/cell.py look <key> [shot,shot]   # pictures as the game draws them, plants and creatures in place
    python3 Tools/Build/cell_kit/cell.py form <key> [shot,shot]   # the same, every prism bright and outlined: shows the form
    python3 Tools/Build/cell_kit/cell.py try <key> Veins,Abyss Druse+Foam  # one shot, dressed several ways, side by side
    python3 Tools/Build/cell_kit/cell.py atlas [key ...]          # every cell's first shot on one page: which are weak, which look alike
    python3 Tools/Build/cell_kit/cell.py muddle [key ...]         # how mixed the colours are inside each part, worst first
    python3 Tools/Build/cell_kit/cell.py lost [key ...]           # parts that lost a quarter of their prisms to overlaps, worst first
    python3 Tools/Build/cell_kit/cell.py write [key ...]          # author the game's files, print the budget table
    python3 Tools/Build/cell_kit/cell.py list                     # write every WAITING cell into the lists all cells share
    python3 Tools/Build/cell_kit/cell.py casts [key ...]          # who lives where: how common each plant and creature is, and cells with the same cast
    python3 Tools/Build/cell_kit/cell.py --check [key ...]        # hold every shipped file to its Python (ship gate)
    python3 Tools/Build/cell_kit/cell.py origins                  # what made each cell, and what the game still lacks for it

A cell file states KEY, NAME, DESCRIPTION, ORIGIN, SEED, build(w), SHOTS, FLORA, FAUNA and HIVES,
and may name its own nucleus, membrane and cytoplasm in PARTS (cell_parts.py); the guide is the
/cell-maker skill. For each cell this writes, under Assets/_SO_Assets/Cell Configs/<NAME> Cell/ and Assets/_Prefabs/Spawnables/:

    <key>.bytes                     the layout: prisms and planting sites (SpawnableAuthoredWorld reads it). Once the cell
                                    is listed it lives in Assets/Resources/WorldLayouts and is read when the cell is entered
    SpawnableAuthored<NAME>.prefab  the environment, which names the layout
    <NAME> <species> <element> ...  a flora config per plant: the canonical species asset with only this cell's
                                    population, planting ground and plant size changed
    <NAME> Cell Spawn Profile       the cast. Creatures and hives are the canonical assets, referenced, not copied. Once the
                                    cell is listed it is Assets/Resources/WorldLife/<key>.asset, read when the cell is entered
    <NAME> Cell Config              the cell, its phase ladder worked out from the measured world and its grown cast

A new cell is then WAITING (waiting.py): its marker is committed instead of a change to the lists all cells share, so two cell
branches never conflict. `list` offers every waiting cell everywhere a cell can be played:

    Menu_Main's Cell.CellConfigs    the Toy Box's Cell Selector and the Arkway
    Voyage's Cell.CellConfigs       the voyages' sea; a location may name the cell as its own world (voyage_slice.json)
    Resources/WorldLibrary.asset    the launch panel's world choice in arena and arcade modes (arenas.py)
"""
from __future__ import annotations

import contextlib
import functools
import glob
import hashlib
import importlib.util
import io
import multiprocessing
import os
import re
import subprocess
import sys
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import author_arboretum_cell as arboretum  # noqa: E402
import author_shapeshifter_cell as SS  # noqa: E402
import cell_parts  # noqa: E402
import everywhere  # noqa: E402
import subjects  # noqa: E402
import waiting  # noqa: E402
import lifeforms as L  # noqa: E402
import world as W  # noqa: E402

REPO = L.REPO
SCRIPT = "Assets/_Scripts/Controller/Environment/MiniGameObjects/SpawnableAuthoredWorld.cs"
ON_DEMAND = "Assets/Resources/WorldLayouts"         # SpawnableAuthoredWorld.OnDemandFolder
LIFE = "Assets/Resources/WorldLife"                 # CellConfigDataSO.OnDemandFolder
PRISM = "{fileID: 4563009547826722997, guid: ed9defc56162b4b4588e61c20984b6d9, type: 3}"
COMPONENT = 5270000000000103
SCENES = (SS.MENU_SCENE, "Assets/_Scenes/Voyage.unity")   # the Toy Box's Cell Selector and Arkway; the voyages' sea
SITE_KINDS = 31
MAX_PRISMS = 40000               # the heaviest worlds the game ships are 34-41k (Atlantis 68k)
WHOLE = 11000                    # PrismLayDecimation.HeaviestWorld over the voyages' stride of 4
HEARTS = 2                       # colliders a lifeform's heart always keeps on
ORIGIN = ("maker", "today", "needs")   # what made the subject; what the game does of that now; what it lacks
SMALL = 0.02                     # the teams' volumes agree to this share
LONGEST_NAME = 58


def guid(key, name):
    return hashlib.md5(f"cosmicshore/cell-kit/{key}/{name}".encode()).hexdigest()


def cells(keys=()):
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, "cells", "*.py"))):
        key = os.path.basename(path)[:-3]
        if keys and key not in keys:
            continue
        spec = importlib.util.spec_from_file_location("cell_" + key, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        if m.KEY != key:
            raise SystemExit(f"{path}: KEY is {m.KEY}, the file is {key}")
        if any(not getattr(m, "ORIGIN", {}).get(k) for k in ORIGIN):
            raise SystemExit(f"{path}: ORIGIN must state {', '.join(ORIGIN)} (/cell-maker section 3)")
        out.append(m)
    missing = set(keys) - {m.KEY for m in out}
    if missing:
        raise SystemExit(f"no cells/{', '.join(sorted(missing))}.py")
    return out


def build(m):
    w = W.World(m.SEED)
    m.build(w)
    laid = len(w.c)
    fit = w.settle()
    fit.update(laid=laid, thinned=w.balance())
    return w, fit


# ── the numbers ──────────────────────────────────────────────────────────────────────────────

def cast(m):
    """Each plant and creature at its cap: [(name, cap, prisms, volume a body)]."""
    flora, fauna = [], []
    for f in m.FLORA:
        life = L.plant(f["species"], f["element"], scale=f.get("scale", 1.0))
        flora.append((f"{f['species']} {f['element']}", f["cap"], len(life.pos), L.volume(life)))
    for f in m.FAUNA:
        text = L.read(L.config(f["species"], "Fauna", f["element"]))
        life = L.creature(f["species"], f["element"], f.get("spec"))
        fauna.append((f"{f['species']} {f['element']}", int(L.number(text, "MaxLivePopulation")), len(life.pos), L.volume(life)))
    for c in giants(m):
        g = L.giant(c["colony"])
        parts = [life for _dom, life in L.colony(c["colony"], g["crystals"])]
        fauna.append((g["name"], g["count"], sum(len(x.pos) for x in parts), sum(map(L.volume, parts))))
    return flora, fauna


def giants(m):
    """The colonies made for this cell (its COLONIES, optional): rows of {"colony": a key of author_shapeshifter_cell.NAMED,
    ...where a picture shows it (look.giants)}."""
    return getattr(m, "COLONIES", [])


def hearts_of(m, flora, fauna):
    """Heart colliders, always on: one plant or creature has one crystal, a giant one for every member."""
    many = {g["name"]: g["crystals"] for g in (L.giant(c["colony"]) for c in giants(m))}
    return HEARTS * (sum(c for _n, c, _p, _v in flora) + sum(c * many.get(n, 1) for n, c, _p, _v in fauna) + 3 * len(m.HIVES))


def ladder(w, flora, fauna):
    """The /ecology section 7 rule: Restless at the world, its fauna and a third of its planting; Frenzy, where planting
    stops, at the whole mature cell; each with the freestyle trail delta on top."""
    n, v = len(w.c), w.volume()
    n += sum(cap * p for _n, cap, p, _v in fauna)
    v += sum(cap * x for _n, cap, _p, x in fauna)
    plants = sum(cap * p for _n, cap, p, _v in flora)
    mass = sum(cap * x for _n, cap, _p, x in flora)
    out = {}
    for key, delta in SS.TRAIL_COUNT.items():
        out[key] = int(arboretum.round_to(n + plants * (1 / 3 if key.startswith("Restless") else 1), 100) + delta)
    for key, delta in SS.TRAIL_VOLUME.items():
        out[key] = int(arboretum.round_to(v + mass * (1 / 3 if key.startswith("Restless") else 1), 1000) + delta)
    return out


def crushed(w, least=0.25):
    """[(share, part, lost, laid)], worst first: the parts that lost many prisms because they clip earlier ones. `settle` takes
    those out without a word, and what goes is often what a body is known by: its eyes, its wings, a tree's leaves."""
    rows = [(n / (n + w.tag.count(part)), part, n, n + w.tag.count(part)) for part, n in w.crushed.items()]
    return sorted((r for r in rows if r[2] >= 8 and r[0] >= least), reverse=True)


def crush_note(w):
    return "".join(f"  NOTE '{part}' lost {n} of its {laid} prisms to overlaps ({share:.0%}): is it still there to see?\n" for share, part, n, laid in crushed(w))


MOST_LOST = 0.25      # a part may lose this share of its prisms to the core and the wall before the cell fails
MOST_CRUSHED = 0.75   # and this share to clipping what was laid before it: past here the part is simply not in the world


BY_TURN = 0.25        # a part in which every team holds at least this share was handed its colours in rotation


def by_turn(w, least=60):
    """The parts whose prisms are shared out between all three teams. In a crowd of trees, towers or soldiers that is confetti: the eye finds
    neither the kind of thing nor the one thing. It is only a note, because some parts mean it (a striped tent, three rival swarms)."""
    teams = {}
    for tag, dom in zip(w.tag, w.dom):
        if dom != W.BLUE:
            teams.setdefault(tag, []).append(dom)
    return [part for part, d in teams.items() if part and len(d) >= least and min(d.count(t) for t in W.TEAMS) >= BY_TURN * len(d)]


def turn_note(w):
    parts = by_turn(w)
    return f"  NOTE shared out between all three teams: {', '.join(parts)}. Unless that is the point, give each one team (detail.paint)\n" if parts else ""


STUNTED = 4                                   # a plant that has no more prisms than this when it stops
# FloraElementalForm.ReachScale over the reach L.plant draws with (alpine_flora_preview.REACH, which is older): how long a plant's
# steps really are in the game. A Mass plant's are about half what the pictures show.
STEP = {"Time": 1.0444, "Charge": 1.0444, "Mass": 0.6684 / 1.2786, "Space": 1.3464 / 1.35}


def stunted(m):
    """Plants sized so small that they stop at a prism or two. PhyllotacticFlora will not lay a prism within 1.5 u of another
    (Claim), and that 1.5 does not shrink with the plant: once a step is shorter, the next one is always refused. A small plant
    that only ends up with fewer prisms than a large one is no fault: flown for 200 s, those had filled out."""
    out = []
    for f in m.FLORA:
        scale = f.get("scale", 1.0)
        if scale >= 1 or L.figure_table(f["species"]):
            continue
        count = lambda at: len(L.plant(f["species"], f["element"], scale=at * STEP[f["element"]]).pos)
        n = count(scale)
        if n <= STUNTED < count(1.0):
            enough = next(at / 20 for at in range(int(scale * 20) + 1, 21) if count(at / 20) > STUNTED)
            out.append(f"{f['species']} {f['element']} at scale {scale} stops at {n} prisms: give it {enough} or more")
    return out


def problems(m, w, flora, fauna, Lad):
    out = []
    if len(w.clips()):
        out.append(f"{len(w.clips())} pairs of prisms clip")
    for part, lost in w.refused.items():
        whole = lost + w.tag.count(part)
        if lost >= 10 and lost > MOST_LOST * whole and part not in getattr(m, "CUT", ()):
            out.append(f"{lost} of the {whole} prisms of '{part}' do not fit between the core and the wall, so it is not there to see: move it, "
                       f"or name it in CUT if the ball is meant to slice it")
    for _share, part, n, laid in crushed(w, MOST_CRUSHED):
        out.append(f"{n} of the {laid} prisms of '{part}' clip what was laid before them and were removed, so it is not there to see: move it, "
                   f"or lay it first with land.first(w, '{part}') at the end of build")
    C, R, s, _d, _k = w.arrays()
    reach = np.array([W.span(*box) for box in zip(C, R, s)])
    if reach[:, 0].min() < 392 or reach[:, 1].max() > 1200:
        out.append("a prism is inside the nucleus or outside the membrane")
    v = [w.by_domain()[t] for t in W.TEAMS]
    if max(v) - min(v) > SMALL * max(v):
        out.append(f"the teams' volumes differ: {[round(x) for x in v]}")
    if len(C) > MAX_PRISMS:
        out.append(f"{len(C)} prisms, over {MAX_PRISMS}")
    kinds = {k for _p, _u, k in w.sites}
    for f in m.FLORA:
        room = sum(1 for _p, _u, k in w.sites if k & f["sites"])
        if room < f["count"]:
            out.append(f"{f['species']} seeds {f['count']} plants on {room} sites")
        if not L.scalable(f["species"]):
            out.append(f"{f['species']} does not read PlantScale: only the phyllotactic and figure plants may be sized per cell")
    if not kinds:
        out.append("no planting sites")
    named = [(f["species"], f["element"]) for f in m.FLORA]
    out += [f"{s} {e} is listed twice: a cell has one config for each, so the second would overwrite the first"
            for s, e in sorted({n for n in named if named.count(n) > 1})]
    if all(f["element"] == "Mass" for f in m.FLORA):
        out.append("every plant is armoured (Mass), so nothing can graze")
    hearts = hearts_of(m, flora, fauna)
    if hearts > SS.COLLIDER_BUDGET / 2:
        out.append(f"{hearts} heart colliders, over half of the cell's {SS.COLLIDER_BUDGET}")
    if not Lad["RestlessEnterVolume"] < Lad["FrenzyExitVolume"] < Lad["FrenzyEnterVolume"]:
        out.append("the volume ladder is out of order")
    if ":" in m.DESCRIPTION or "\n" in m.DESCRIPTION:
        out.append("DESCRIPTION holds a colon or a line break, which breaks its asset")
    if len(m.NAME) > LONGEST_NAME:
        out.append(f"NAME is {len(m.NAME)} characters, over {LONGEST_NAME}: the Toy Box looks up no name over 60, and a path that holds it twice nears what Windows allows")
    return out


# ── the files ────────────────────────────────────────────────────────────────────────────────

BYTES_META = ("fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n"
              "  assetBundleName: \n  assetBundleVariant: \n")
PREFAB_META = ("fileFormatVersion: 2\nguid: %s\nPrefabImporter:\n  externalObjects: {}\n  userData: \n"
               "  assetBundleName: \n  assetBundleVariant: \n")


def folder(m):
    return f"Assets/_SO_Assets/Cell Configs/{m.NAME} Cell"


def layout_path(m):
    """Where the cell's layout is kept. A listed cell's is in ON_DEMAND, which the game reads by name when the cell is entered: the menu
    offers every listed cell, so a layout its prefab pointed at would be in memory for as long as the menu is. A waiting cell keeps
    its layout beside its config, out of the player build, until `list` moves it."""
    return f"{folder(m)}/{m.KEY}.bytes" if unlisted(m) else f"{ON_DEMAND}/{m.KEY}.bytes"


def profile_path(m):
    """Where the cell's spawn profile is kept, by the rule of `layout_path`: a profile references every creature of the cell."""
    return f"{folder(m)}/{m.NAME} Cell Spawn Profile.asset" if unlisted(m) else f"{LIFE}/{m.KEY}.asset"


def profile_lines(m):
    """How the cell's config holds its spawn profile."""
    if unlisted(m):
        return f"  SpawnProfile: {{fileID: 11400000, guid: {guid(m.KEY, f'{m.NAME} Cell Spawn Profile')}, type: 2}}\n"
    return f"  SpawnProfile: {{fileID: 0}}\n  spawnProfileKey: {m.KEY}\n"


def prefab(m):
    name = f"SpawnableAuthored{m.NAME.replace(' ', '')}"
    text = L.read(os.path.join(REPO, "Assets/_Prefabs/Spawnables/SpawnableGarland.prefab"))
    text = text.replace("52600000000001", "52700000000001").replace("SpawnableGarland", name)
    text = re.sub(r"(m_Script: \{fileID: 11500000, guid: )\w{32}", r"\g<1>" + L.guid_of(os.path.join(REPO, SCRIPT)), text)
    text = re.sub(r"(?m)^  seed: \d+$", f"  seed: {m.SEED}", text)
    held = f"  layout: {{fileID: 4900000, guid: {guid(m.KEY, 'layout')}, type: 3}}\n  layoutKey: \n"
    named = f"  layout: {{fileID: 0}}\n  layoutKey: {m.KEY}\n"
    return name, text.rstrip("\n") + "\n" + (held if unlisted(m) else named)


def flora_config(m, f):
    """The canonical species asset with this cell's population, ground and size, and nothing else, changed."""
    name = f"{m.NAME} {f['species']} {f['element']} Flora Config Data"
    t = L.read(L.config(f["species"], "Flora", f["element"]))
    def put(key, value, text, after, pad="  "):
        line = f"{pad}{key}: {value}"
        if re.search(rf"(?m)^{pad}{key}: .*$", text):
            return re.sub(rf"(?m)^{pad}{key}: .*$", line, text)
        new = re.sub(rf"(?m)^({pad}{after}: .*)$", rf"\g<1>\n{line}", text, count=1)
        if new == text:
            raise SystemExit(f"{f['species']}: no {after} to put {key} after")
        return new
    t = put("m_Name", name, t, "m_EditorHideFlags")
    t = put("InitialSpawnCount", f["count"], t, "SpawnProbability")
    t = put("PopulationSize", max(1, f["count"] // 2), t, "InitialSpawnCount")
    t = put("MaxLivePopulation", f["cap"], t, "PopulationSize")
    t = put("PreferredSites", f["sites"], t, "OffspringSpread")
    t = put("PlantScale", f"{f.get('scale', 1.0):g}", t, "Enabled", "    ")
    if "pace" in f:                              # this cell's share of the species' own time to stand; the element's law still applies on top
        own = re.search(r"(?m)^    GrowPeriod: ([\d.]+)$", t)
        if not own or not 0.1 <= f["pace"] <= 2:
            raise SystemExit(f"{f['species']} {f['element']}: a pace is 0.1 to 2, of a species that states its own GrowPeriod")
        t = put("GrowPeriod", f"{float(own.group(1)) * f['pace']:.3g}", t, "LeafSize", "    ")
    if not re.search(r"(?m)^    Enabled: 1$", t):
        raise SystemExit(f"{f['species']} {f['element']}: its variant block is off, so PlantScale would not be read")
    return name, t


def ref(g):
    return f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n"


def profile(m, floras):
    faunas = [L.guid_of(L.config(f["species"], "Fauna", f["element"])) for f in m.FAUNA]
    faunas += [L.guid_of(L.giant(c["colony"])["config"]) for c in giants(m)]
    name = os.path.basename(profile_path(m))[:-len(".asset")]          # Unity wants an asset's name to be its file's
    return name, arboretum.HEADER % (arboretum.SCRIPT["profile"], name) + (
        "  FloraExcludeLocalDomain: 0\n  FloraSpawnVolumeCeiling: 12000\n  FloraInitialDelaySeconds: 0\n"
        "  FloraSpawnIntervalSeconds: 0\n  FloraPopulationScale: 1\n  FloraPlantBudgetScale: 1\n"
        "  SupportedFloras:\n" + "".join(map(ref, floras)) +
        "  FaunaExcludeLocalDomain: 0\n  InitialFaunaSpawnWaitTime: 6\n  FaunaSpawnVolumeThreshold: 1\n"
        "  FaunaPopulationScale: 1\n  BaseFaunaSpawnTime: 15\n  SeedFullWaveEveryTick: 0\n  FaunaFoodFloor: 0\n"
        "  FaunaInitialDelaySeconds: 0\n  FaunaSpawnIntervalSeconds: 0\n  HerbivoreSpawnPointCount: 6\n"
        "  HerbivoreSpawnRadius: 700\n  PredatorSpawnPointCount: 0\n  PredatorSpawnRadius: 0\n"
        "  SupportedFaunas:\n" + "".join(map(ref, faunas)))


def cell_config(m, Lad):
    name = f"{m.NAME} Cell Config"
    worn, mod = cell_parts.refs(m), arboretum.MODIFIER
    a, n, c = (worn.get(k, shared) for k, shared in (
        ("membrane", arboretum.MEMBRANE), ("nucleus", arboretum.NUCLEUS), ("cytoplasm", arboretum.CYTOPLASM)))
    return name, arboretum.HEADER % (arboretum.SCRIPT["cell"], name) + (
        f"  CellName: {m.NAME}\n  Description: {m.DESCRIPTION}\n"
        f"  Icon: {{fileID: 21300000, guid: {arboretum.ICON}, type: 3}}\n  Difficulty: 1\n  CellEndGameScore: 0\n"
        f"  MembranePrefab: {{fileID: {a[0]}, guid: {a[1]}, type: 3}}\n"
        f"  NucleusPrefab: {{fileID: {n[0]}, guid: {n[1]}, type: 3}}\n"
        f"  CytoplasmPrefab: {{fileID: {c[0]}, guid: {c[1]}, type: 3}}\n"
        + ("  Sky: {fileID: %d, guid: %s, type: 2}\n" % worn["sky"] if "sky" in worn else "") +
        f"  CellModifiers:\n  - {{fileID: {mod[0]}, guid: {mod[1]}, type: 3}}\n"
        + profile_lines(m) +
        f"  EnvironmentPrefab: {{fileID: {COMPONENT}, guid: {guid(m.KEY, 'prefab')}, type: 3}}\n"
        "  EnvironmentIntensity: 1\n  SenseRadiusOverride: 0\n  PhaseThresholds:\n" +
        "".join(f"    {k}: {Lad[k]}\n" for k in (
            "RestlessEnter", "RestlessExit", "FrenzyEnter", "FrenzyExit",
            "RestlessEnterVolume", "RestlessExitVolume", "FrenzyEnterVolume", "FrenzyExitVolume")))


def emit(m, w, Lad):
    """{path: bytes} of everything this cell ships, Menu_Main aside."""
    d, layout = folder(m), layout_path(m)
    out = {d + ".meta": arboretum.FOLDER_META % guid(m.KEY, "folder"),
           layout: W.encode(w, m.KEY), layout + ".meta": BYTES_META % guid(m.KEY, "layout")}
    name, text = prefab(m)
    out[f"Assets/_Prefabs/Spawnables/{name}.prefab"] = text
    out[f"Assets/_Prefabs/Spawnables/{name}.prefab.meta"] = PREFAB_META % guid(m.KEY, "prefab")
    made = [flora_config(m, f) for f in m.FLORA]
    floras = [guid(m.KEY, n) for n, _t in made] + [L.guid_of(L.config(s, "Flora", e)) for s, e in m.HIVES]
    for n, text in made + [cell_config(m, Lad)]:
        out[f"{d}/{n}.asset"] = text
        out[f"{d}/{n}.asset.meta"] = arboretum.META % guid(m.KEY, n)
    out[profile_path(m)] = profile(m, floras)[1]
    out[profile_path(m) + ".meta"] = arboretum.META % guid(m.KEY, f"{m.NAME} Cell Spawn Profile")
    return {k: v if isinstance(v, bytes) else v.encode() for k, v in out.items()}


def unlisted(m):
    """The scenes that should offer the cell and do not."""
    g = guid(m.KEY, f"{m.NAME} Cell Config")
    return [s for s in SCENES if g not in SS.read(s)]


def on_disk(path):
    full = os.path.join(REPO, path)
    if not os.path.exists(full):
        return None
    with open(full, "rb") as fh:
        data = fh.read()
    return data if path.endswith(".bytes") else data.replace(b"\r\n", b"\n")


def same(path, want):
    """Text to the byte; a layout to a thousandth of a unit, because two machines' maths libraries may round apart."""
    have = on_disk(path)
    if have is None or not path.endswith(".bytes") or have == want:
        return have == want
    a, b = W.decode(have), W.decode(want)
    if len(a["pos"]) != len(b["pos"]) or len(a["sites"]) != len(b["sites"]) or have[:16] != want[:16]:
        return False
    return (all(np.abs(a[k] - b[k]).max() < 1e-3 for k in ("pos", "quat", "size")) and
            (a["dom"] == b["dom"]).all() and (a["kind"] == b["kind"]).all() and
            all(np.abs(p[0] - q[0]).max() < 1e-3 and np.abs(p[1] - q[1]).max() < 1e-3 and p[2] == q[2]
                for p, q in zip(a["sites"], b["sites"])))


def refusals(w):
    """One line naming the parts that lost prisms because a corner reached past the core's or the wall's limit, or ''."""
    if not w.refused:
        return ""
    laid = {p: w.tag.count(p) for p in w.refused}
    return "  refused: " + ", ".join(f"{p} {n:,} of {n + laid[p]:,}" for p, n in sorted(w.refused.items(), key=lambda t: -t[1])) + (
        f" (every corner must lie {w.inner:.0f} to {w.outer:.0f} from the middle)")


def report(m, w, fit, flora, fauna, Lad):
    v = w.by_domain()
    print(f"\n{m.NAME}: {len(w.c):,} prisms, volume {w.volume():,.0f} ({', '.join(f'{v[t]:,.0f}' for t in W.TEAMS)}, neutral "
          f"{v[W.BLUE]:,.0f}), {len(w.sites)} planting sites; {fit}")
    for kind, rows in (("flora", flora), ("fauna", fauna)):
        for n, cap, prisms, vol in rows:
            print(f"  {kind}  {n:<24} up to {cap:>3} x {prisms:>4} prisms, {vol:>8,.0f} volume a body")
    if w.refused:
        print(refusals(w))
    hearts = hearts_of(m, flora, fauna)
    print(f"  colliders: {hearts} hearts always on; at most {w.crowd()} of the world's prisms within {SS.LOD_RADIUS:.0f} u of a "
          f"vessel. Budget {SS.COLLIDER_BUDGET}.")
    print("  ladder: " + ", ".join(f"{k} {x:,}" for k, x in Lad.items()))


def run(m, check):
    w, fit = build(m)
    flora, fauna = cast(m)
    Lad = ladder(w, flora, fauna)
    report(m, w, fit, flora, fauna, Lad)
    bad = problems(m, w, flora, fauna, Lad)
    files = emit(m, w, Lad)
    if check:
        bad += [f"{p} is left from an earlier cast (cell.py write {m.KEY})" for p in stale(m, files)]
        bad += [f"{p} differs from what the kit authors" for p, data in files.items() if not same(p, data)]
        if m.KEY in waiting.folders():
            print("  waiting to be listed (cell.py list)")
        else:
            bad += [f"{s} does not list the cell, and it has no marker in {waiting.FOLDER} (cell.py write {m.KEY})" for s in unlisted(m)]
        print("".join(f"  NOTE {b}\n" for b in stunted(m)), end="")       # cells from before this was known still pass
    else:
        bad += stunted(m)
    for b in bad:
        print("  FAIL " + b)
    print(crush_note(w) + turn_note(w), end="")
    if len(w.c) > WHOLE:
        print(f"  NOTE over {WHOLE:,} prisms, so a voyage and the mode preview lay only some of them "
              "(PrismLayDecimation.StrideFor). Look at it thinned before shipping it.")
    if bad or check:
        return not bad
    for p, data in files.items():
        full = os.path.join(REPO, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(data)
    for beside in (f"{folder(m)}/{m.KEY}.bytes", f"{folder(m)}/{m.NAME} Cell Spawn Profile.asset"):
        if beside not in files and os.path.exists(os.path.join(REPO, beside)):
            for end in ("", ".meta"):
                os.remove(os.path.join(REPO, beside + end))
    for old in stale(m, files):
        os.remove(os.path.join(REPO, old))
        print(f"  removed {old}: the cell no longer grows it. Rebuild the species catalog")
    print(f"  wrote {len(files)} files")
    return True


def stale(m, files):
    """Plant configs an earlier cast of this cell left in its folder, with their metas."""
    folders = {os.path.dirname(p) for p in files if p.endswith(" Flora Config Data.asset")}
    return sorted(f"{d}/{n}" for d in folders for n in os.listdir(os.path.join(REPO, d))
                  if n.startswith(m.NAME + " ") and n.endswith((" Flora Config Data.asset", " Flora Config Data.asset.meta")) and f"{d}/{n}" not in files)


def enlist(m, scenes=SCENES):
    """Offer the cell in the scenes that lack it. Every cell writes the same scenes, so this is never done by two at once."""
    for name in (s for s in unlisted(m) if s in scenes):
        scene = os.path.join(REPO, name)
        with open(scene, encoding="utf-8", newline="") as fh:
            text = fh.read()
        with open(scene, "w", encoding="utf-8", newline="") as fh:
            fh.write(arboretum.scene_patch(text, guid(m.KEY, f"{m.NAME} Cell Config")))
        print(f"  {m.NAME}: listed in {name}")


def move_layout(m):
    """Bring a listed cell's layout and prefab to where a listed cell keeps them. Nothing is built again. True if it was not there yet."""
    old, new = f"{folder(m)}/{m.KEY}.bytes", layout_path(m)
    if old == new or not os.path.exists(os.path.join(REPO, old)):
        return False
    os.makedirs(os.path.join(REPO, ON_DEMAND), exist_ok=True)
    for end in ("", ".meta"):
        os.replace(os.path.join(REPO, old + end), os.path.join(REPO, new + end))
    name, text = prefab(m)
    with open(os.path.join(REPO, f"Assets/_Prefabs/Spawnables/{name}.prefab"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return True


def move_life(m):
    """The same for its spawn profile: the file moves with its guid, and the config names it. True if it was not there yet."""
    old, new = f"{folder(m)}/{m.NAME} Cell Spawn Profile.asset", profile_path(m)
    if old == new or not os.path.exists(os.path.join(REPO, old)):
        return False
    os.makedirs(os.path.join(REPO, LIFE), exist_ok=True)
    os.replace(os.path.join(REPO, old + ".meta"), os.path.join(REPO, new + ".meta"))
    os.replace(os.path.join(REPO, old), os.path.join(REPO, new))
    for path, was, now in ((new, r"(?m)^  m_Name: .*$", f"  m_Name: {m.KEY}"),
                           (f"{folder(m)}/{m.NAME} Cell Config.asset", r"(?m)^  SpawnProfile: .*\n(?:  spawnProfileKey: .*\n)?", profile_lines(m))):
        text = L.read(os.path.join(REPO, path))
        text, n = re.subn(was, lambda _m: now, text)
        if n != 1:
            raise SystemExit(f"{path}: {n} lines to change where one was expected")
        with open(os.path.join(REPO, path), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return True


def alone(job):
    """run() of one cell in a process of its own: (passed, what it had to say)."""
    key, check = job
    words = io.StringIO()
    try:
        with contextlib.redirect_stdout(words):
            ok = run(cells([key])[0], check)
    except (Exception, SystemExit) as e:             # one broken cell is reported by name; the others still finish
        ok = False
        words.write(f"\n{key}\n  FAIL {type(e).__name__}: {e}\n{'' if isinstance(e, SystemExit) else traceback.format_exc()}")
    return ok, words.getvalue()


@contextlib.contextmanager
def workers(jobs):
    """A pool with a process for every processor, or for every job when there are fewer. Yields its imap: results in order."""
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):    # read by numpy as each process starts
        os.environ.setdefault(name, "1")
    here = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    with multiprocessing.get_context("spawn").Pool(max(1, min(jobs, here))) as pool:
        yield pool.imap


def run_all(made, check):
    """Every cell, as many at a time as there are processors. What they print comes out in the cells' own order."""
    jobs = [(m.KEY, check) for m in made]
    ok = []
    with workers(len(jobs)) as each:
        for passed, words in each(alone, jobs):
            print(words, end="", flush=True)
            ok.append(passed)
    if not check:
        for m, passed in zip(made, ok):
            if passed and unlisted(m):
                waiting.add(m.KEY, f"Assets/_SO_Assets/Cell Configs/{m.NAME} Cell")
                print(f"  {m.NAME}: waiting to be listed. Commit its marker; the shared lists stay as they are")
    return ok


def dressed(m, names):
    """The cell's PARTS with some of them changed: names is any of a nucleus, a membrane and a sky, joined by a comma or a plus."""
    parts = dict(getattr(m, "PARTS", {}))
    tables = {"nucleus": cell_parts.NU.NUCLEI, "membrane": cell_parts.MB.MEMBRANES, "sky": cell_parts.SK.SKIES}
    for name in filter(None, re.split(r"[,+]", names)):
        slot = next((k for k, table in tables.items() if name in table), None)
        if slot is None:
            raise SystemExit(f"{name!r} is no nucleus, membrane or sky (cell_parts.py list)")
        parts[slot] = name
    return parts


def try_on(argv):
    """The cell as it is, then in each set of parts asked for. `shot=<name>` picks the shot; the first of SHOTS by default."""
    import look
    m = cells(argv[:1])[0]
    shot = next((a[5:] for a in argv[1:] if a.startswith("shot=")), next(iter(m.SHOTS)))
    ways = [""] + [a for a in argv[1:] if not a.startswith("shot=")]
    w, _fit = build(m)
    own = dict(getattr(m, "PARTS", {}))
    out = os.path.join(os.environ.get("CELL_LOOK_DIR", os.path.join(L.tempfile.gettempdir(), "cell_looks")), "try")
    paths = []
    for i, way in enumerate(ways):
        m.PARTS = own
        m.PARTS = dressed(m, way)
        paths += look.shoot(w, {f"{i}": m.SHOTS[shot]}, out, m.KEY, m.FLORA, m.FAUNA, colonies=giants(m), parts=cell_parts.chosen(m))[0]
    print(look.sheet(paths, os.path.join(out, f"{m.KEY}_ways.png"), 2, labels=["as it is"] + ways[1:], width=900))
    return 0


def open_shot(m, w):
    """The first of a cell's shots whose camera has open space round it. A cave's `whole` stands in the rock."""
    import detail
    import sky_look
    room = detail.Room(w)
    return next((n for n, shot in m.SHOTS.items() if room.free(np.array(sky_look.stand(shot)["pos"], float), 45, 0)), next(iter(m.SHOTS)))


def atlas(keys):
    """One shot of every cell on one page, by name. A picture newer than its cell file is kept, so a second run is quick."""
    import look
    out = os.path.join(os.environ.get("CELL_LOOK_DIR", os.path.join(L.tempfile.gettempdir(), "cell_looks")), "atlas")
    made, paths = cells(keys), []
    for m in made:
        path = os.path.join(out, f"{m.KEY}.png")
        if not os.path.exists(path) or os.path.getmtime(path) < os.path.getmtime(os.path.join(HERE, "cells", f"{m.KEY}.py")):
            w, _fit = build(m)
            shot = m.SHOTS[open_shot(m, w)]
            os.replace(look.shoot(w, {"atlas": shot}, out, m.KEY, m.FLORA, m.FAUNA, colonies=giants(m), parts=cell_parts.chosen(m))[0][0], path)
            print(f"  {m.NAME}", flush=True)
        paths.append(path)
    print(look.sheet(paths, os.path.join(out, "atlas.png"), 6, labels=[m.NAME for m in made], width=480))
    return 0


@functools.lru_cache(maxsize=1)
def trunk_base():
    """Where this branch left bleeding-edge as last fetched."""
    return subprocess.run(("git", "merge-base", "HEAD", "origin/bleeding-edge"), cwd=REPO, capture_output=True, text=True).stdout.strip()


@functools.lru_cache(maxsize=1)
def trunk_names():
    """Every NAME line on bleeding-edge as last fetched, read once for a whole run: it takes git most of a second."""
    return subprocess.run(("git", "grep", "-E", "^NAME = ", "origin/bleeding-edge", "--", "Tools/Build/cell_kit/cells"),
                          cwd=REPO, capture_output=True, text=True).stdout.splitlines()


def taken(m):
    """Why this cell's KEY or NAME cannot be used: bleeding-edge has it for another cell. Reads the trunk as last fetched."""
    def git(*args):
        return subprocess.run(("git", *args), cwd=REPO, capture_output=True, text=True).stdout
    here, trunk = "Tools/Build/cell_kit/cells", "origin/bleeding-edge"
    path = f"{here}/{m.KEY}.py"
    base = trunk_base()
    theirs = git("rev-parse", "-q", "--verify", f"{trunk}:{path}")
    ours = git("hash-object", path)                      # the same file: a merge of the trunk that is not committed yet
    if theirs and base and theirs != ours and not git("ls-tree", base, path):
        return f"bleeding-edge has a cell with the KEY {m.KEY} that this branch has not merged"
    for line in trunk_names():
        _ref, other, text = line.split(":", 2)
        name = text.split("=", 1)[1].strip()[1:-1]
        if other == path and name != m.NAME and not os.environ.get("CELL_RENAME"):
            return f"bleeding-edge has {name} under the KEY {m.KEY}: take another KEY, or set CELL_RENAME=1 if this is that cell renamed"
        if other != path and name.lower() == m.NAME.lower():
            return f"bleeding-edge's {other} is already called {m.NAME}"
    return ""


def names(words=()):
    """Every cell on bleeding-edge and in the open pull requests, with the first line of what it is. Read this before you design one:
    four cells were made twice in a day by people who looked at the trunk alone. With words, only the cells that use one of them anywhere in
    their name, their opening or their description, and all of what each says: a cell of the same thing may well not say so in its first line."""
    words = subjects.widen(words)                                            # "synapse" also looks for "nerve": see subjects.py
    if words:
        print("looking for: " + ", ".join(words))
    wanted = re.compile(r"\b(?:" + "|".join(map(re.escape, words)) + ")", re.I) if words else None

    def line_of(path, text):
        name, about, told = everywhere.says(path, text)
        if wanted is None:
            return f"  {name:<22} {about[:150]}"
        whole = f"{name:<22} {about} {told}"
        return f"  {whole}" if wanted.search(whole + " " + os.path.basename(path)) else ""

    for where, told in everywhere.cells():
        lines = sorted(filter(None, (line_of(path, text) for path, text in told)))
        if lines or not where.startswith("#"):
            print("\n".join([where] + lines))
    return 0


def settle_listed(waiting_keys):
    """Move the layouts and spawn profiles of cells that a branch from before ON_DEMAND or LIFE listed."""
    done = [m for m in cells() if m.KEY not in waiting_keys]
    for what, move, where in (("layout", move_layout, ON_DEMAND), ("spawn profile", move_life, LIFE)):
        moved = sum(move(m) for m in done)
        if moved:
            print(f"{moved} listed cells had their {what} beside their config: moved to {where}")


def list_waiting():
    """Write every waiting cell and species into the shared lists, and take its marker away."""
    import arenas
    keys, species = list(waiting.folders()), list(waiting.species())
    settle_listed(keys)
    if not keys and not species:
        print("no cell or species is waiting to be listed")
        return 0
    for m in cells(keys) if keys else ():
        enlist(m)
        move_layout(m)
        move_life(m)
        waiting.remove(m.KEY)
    if keys and not arenas.write(keys):
        return 1
    for name in species:
        waiting.remove(os.path.join("species", name))
    return subprocess.run([sys.executable, os.path.join(REPO, "Tools/Build/author_ecology_species_catalog.py")]).returncode


def conflicted():
    """The asset and kit files that still hold a merge conflict. Unity and the authoring scripts both read past the markers."""
    found = subprocess.run(["git", "grep", "--untracked", "-lE", "^(<{7}|>{7}) ", "--", "Assets/_SO_Assets", "Assets/_Prefabs/Spawnables", "Assets/_Scenes",
                            "Assets/Resources/*.asset", "Tools/Build/cell_kit"], cwd=REPO, capture_output=True, text=True)
    if found.returncode not in (0, 1):
        return [f"could not look for merge conflicts: {found.stderr.strip()}"]
    return [f"{f} still holds a merge conflict: take bleeding-edge's copy, then run the script that writes it" for f in found.stdout.split("\n") if f]


def main(argv):
    if argv and (argv[0] in ("list", "write") or "--check" in argv):
        bad = conflicted()
        if bad:
            print("\n".join("  FAIL " + x for x in bad))
            return 1
    if argv == ["list"]:
        return list_waiting()
    if argv[:1] == ["names"]:
        return names(argv[1:])
    if argv[:1] == ["near"] and len(argv) > 1:
        return everywhere.near(argv[1:])
    if argv and argv[0] == "try":
        return try_on(argv[1:])
    if argv and argv[0] == "muddle":
        import muddle
        found = [(*muddle.score(build(m)[0]), m) for m in cells(argv[1:])]
        for total, worst, m in sorted(found, key=lambda f: -f[0]):
            print(f"{total:.2f}  {m.KEY:<16} " + ", ".join(f"{p} {s:.2f}" for p, s in worst))
        return 0
    if argv and argv[0] == "lost":
        found = [(*row, m) for m in cells(argv[1:]) for row in crushed(build(m)[0])]
        for share, part, n, laid, m in sorted(found, key=lambda f: -f[0]):
            print(f"{share:.2f}  {m.KEY:<16} {part}: {n} of {laid}")
        return 0
    if argv and argv[0] == "casts":
        import casts
        print(casts.report(cells([]), argv[1:]))
        return 0
    if argv and argv[0] == "atlas":
        return atlas(argv[1:])
    if argv and argv[0] in ("look", "form"):
        import look
        out = os.environ.get("CELL_LOOK_DIR", os.path.join(L.tempfile.gettempdir(), "cell_looks"))
        sheet = os.path.join(out, f"{argv[1]}_sheet.png") if len(argv) > 1 else ""
        if os.path.exists(sheet):
            os.remove(sheet)                                                 # a look that fails must not leave the last picture there to be taken for this one
        m = cells(argv[1:2])[0]
        w, _fit = build(m)
        if w.refused:
            print(refusals(w))
        print(crush_note(w) + turn_note(w), end="")
        only = argv[2].split(",") if len(argv) > 2 else None
        paths, grown = look.shoot(w, m.SHOTS, out, m.KEY, m.FLORA, m.FAUNA, only=only, colonies=giants(m), parts=cell_parts.chosen(m), game=argv[0] == "look")
        print(grown)
        print("\n".join(paths + [look.sheet(paths, os.path.join(out, f"{m.KEY}_sheet.png"), min(2, len(paths)), width=800)]))
        return 0
    if argv and argv[0] == "origins":
        for m in cells(argv[1:]):
            print(m.NAME + "".join(f"\n  {k:<6} {m.ORIGIN[k]}" for k in ORIGIN))
        return 0
    check = "--check" in argv
    if not check and (not argv or argv[0] != "write"):
        print(__doc__)
        return 2
    keys = [a for a in argv if a not in ("--check", "write")]
    if not check:
        clash = [f"  FAIL {m.NAME}: {why}" for m in cells(keys) for why in (taken(m),) if why]
        if clash:
            print("\n".join(clash))
            return 1
    ok = run_all(cells(keys), check)
    if all(ok):
        import arenas   # last, and once: it reads every layout just written
        print("\nWorld library")
        bad = arenas.check(keys) if check else [] if arenas.write(keys or None) else ["the world library was not written"]
        print("\n".join("  FAIL " + b for b in bad) or "  OK")
        if bad:
            return 1
    if not check and keys and (note := cell_parts.crowded(keys)):
        print("\nBackdrops many cells share already (advice)\n" + "\n".join(note))
    print(f"\n{'OK' if all(ok) else 'FAIL'} - {sum(ok)} of {len(ok)} cells passed")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
