#!/usr/bin/env python3
"""
Author the BREATHING CRYSTAL flora and its cell (Docs/ECOSYSTEM.md 37.15).

WHAT IT WRITES
--------------
The species
    Assets/Resources/BreathingCrystalTable_{Element}.bytes   the baked timeline a crystal of that element plays
                                                      (breathing_crystal_bake.py is the bake)
    Assets/Resources/BreathingCrystalConfig.asset     the dials (BreathingCrystalConfigSO)
    Assets/_Prefabs/FloraAndFauna/BreathingCrystalFlora.prefab
    Assets/_SO_Assets/Lifeforms/Breathing Crystal Flora {Charge,Mass,Space,Time}.asset
                                                      the four configs the Spawn Matrix row lists
    the .meta of each of its six scripts              so their GUIDs are this file's, not an editor's
The cell
    Assets/_SO_Assets/Cell Configs/Breathing Crystals Cell/   twelve flora configs (three per
                                                      element, one founder each), the spawn
                                                      profile and the cell config
    Assets/_Scenes/Menu_Main.unity                    the cell appended to the Cell Selector's list

The Spawn Matrix row itself is author_spawn_matrix_roster.py's (it owns the toy's roster); this
file only writes the four configs that row points at.

WHY A SCRIPT
------------
The lab cell's reasons (author_quasicrystal_lab_assets.py, whose model this follows): each
element's IDENTITY (strut size, lattice scale, heart size) is read verbatim off the shipped
_SO_Assets/Lifeforms/Quasicrystal Flora {Element}.asset, so a breathing crystal and a
quasicrystal colony of one element are the same lattice at the same size and can never
disagree; the phase ladder is derived from the crystals the cell will actually hold; and the
layout is checked from the same numbers it is written from.

THE CELL
--------
Twelve crystals on one shell, at the twelve vertices of an icosahedron. The twelve vertices
split into four triangular faces that share no vertex (a tetrahedral four of the twenty), and
each element takes one face, so an element's three crystals are neighbours and the four
elements sit as far from each other as the cell allows. A crystal's first breathing axis, a
five-fold one, points away from the cell's centre (BreathingCrystalFlora.Plant), so a pilot
leaving the nucleus looks straight down it.

A crystal never seeds a daughter and regrows its own struts, so the population is exactly its
founders: one config per crystal, each with one planting pen of zero width.

Usage:
    python3 Tools/Build/author_breathing_crystal_assets.py            # write + print the table
    python3 Tools/Build/author_breathing_crystal_assets.py --check    # verify, exit 1 on drift
"""

import hashlib
import itertools
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breathing_crystal_bake as bake   # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = lambda *p: os.path.join(REPO, "Assets", *p)   # noqa: E731
SO = A("_SO_Assets")
CELL_DIR = os.path.join(SO, "Cell Configs", "Breathing Crystals Cell")
LIFEFORMS = os.path.join(SO, "Lifeforms")
SCRIPTS = A("_Scripts")
SCENES = [A("_Scenes", "Menu_Main.unity")]

TABLE_NAME = "BreathingCrystalTable_{element}.bytes"     # one per element: the struts move alike, the cages differ
OLD_TABLE = A("Resources", "BreathingCrystalTable.bytes")   # the one table of version 1, removed on write
CONFIG = A("Resources", "BreathingCrystalConfig.asset")
PREFAB = A("_Prefabs", "FloraAndFauna", "BreathingCrystalFlora.prefab")
DONOR = A("_Prefabs", "FloraAndFauna", "QuasicrystalFlora.prefab")

SPECIES = "Breathing Crystal"       # the Spawn Matrix row, and "{SPECIES} Flora {Element}.asset"
CELL_NAME = "Breathing Crystals"
ELEMENTS = ("Charge", "Mass", "Space", "Time")
ELEMENT_ID = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}
PER_ELEMENT = 3

# ── The scripts this species adds, and where each lives ──────────────────────
SCRIPT_FILES = {
    "BreathingCrystalTable": "Controller/Assemblers/BreathingCrystalTable.cs",
    "BreathingCrystalPlayer": "Controller/Assemblers/BreathingCrystalPlayer.cs",
    "BreathingCrystalFlora": "Controller/Environment/FloraAndFauna/BreathingCrystalFlora.cs",
    "BreathingCrystals": "Controller/Environment/FloraAndFauna/BreathingCrystals.cs",
    "BreathingCrystalConsoleCommand": "Controller/Environment/FloraAndFauna/BreathingCrystalConsoleCommand.cs",
    "BreathingCrystalConfigSO": "ScriptableObjects/BreathingCrystalConfigSO.cs",
    "BreathingCrystalTests": "Tests/Editor/BreathingCrystalTests.cs",
}

# ── Script GUIDs of the SO types the assets are instances of ─────────────────
SCRIPT = {
    "cell":    "01f934d50526431a9392a6ceca1dc33d",   # CellConfigDataSO
    "profile": "e8d8aa5d835249798a256e18f2f7d912",   # SpawnProfileSO
    "flora":   "a32a297a7606432885f4d3e1f83bea9a",   # FloraConfigurationSO
}

# ── The prefab: the quasicrystal flora's, with this species' component and a plain strut ──
DONOR_SCRIPT_GUID = "d3651588f6d7bbd4ba59c18516075c9a"      # AssembledFlora.cs.meta
FLORA_COMPONENT_FILEID = "8186157953239024492"              # the donor's root MonoBehaviour
DONOR_PRISM = "{fileID: 8110546509497104660, guid: 4b1eade2426644d09f8f96590360520d,\n    type: 3}"
# HealthBlock.prefab: the plain health prism 29 flora use. The donor's variant of it carries a
# QuasicrystalAssembler, which this species never programs.
PLAIN_PRISM = "{fileID: 6313579230210663873, guid: 1488a2ac58b2b4c43b14f84206bd9195,\n    type: 3}"
PREFAB_EDGE_LENGTH = 24.0   # QuasicrystalBlock Variant.prefab -> QuasicrystalAssembler.edgeLength

# ── Cell-owned visuals: the SAME prefabs the Blob, Lattice and Lab cells use ─
MEMBRANE = ("346633111830028674", "6e330f85972faf843b8a128e7166f7b5")
NUCLEUS = ("7555898194514117247", "b9cf1833fa2493d4b8724ccb6740fb3a")
CYTOPLASM = ("639495419069806261", "9cacd903fcf4643459f5f14ac811bb20")
MODIFIER = ("8058406376250941529", "daa37ae0e7af4b04383c1c4e6e76817d")
ICON = "6aa1c06e11b265744a5f9fa8858ac72a"          # shared with Blob - no new art authored

MEMBRANE_RADIUS = 1200.0    # CapsuleMembrane.prefab -> radius
NUCLEUS_RADIUS = 392.0      # Node2 half-extent 0.9798 x Nucleus.prefab scale 400
CELL_TARGET = "{fileID: 3197094124088707225, guid: cb702179ff5b42f41a3521ccd59e6934,\n        type: 3}"

SHELL = 0.62                # founders root at SHELL x membrane radius
CLEARANCE = 40.0            # world units of open space verify() demands round every crystal
HEARTBEAT = 5.0

# ── Ladder ratios (against the crystals at their fullest moment of the loop) ─
FRENZY_ENTER_RATIO = 1.30
FRENZY_EXIT_RATIO = 1.10
RESTLESS_ENTER_RATIO = 0.22
RESTLESS_EXIT_RATIO = 0.16


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def guid_for(name):
    """Deterministic asset GUID, so re-running never re-mints references."""
    return hashlib.md5(f"cosmicshore/breathing-crystal/{name}".encode()).hexdigest()


# ── The bake ─────────────────────────────────────────────────────────────────

_BAKED = {}


def baked(element="Time"):
    """The bake for an element's kind of cage. The crystal's shape, places and moves are the same for
    every element, so anything that only asks about those takes the default."""
    if element not in _BAKED:
        data = bake.bake(dict(family=bake.ELEMENT_FAMILY[element]))
        problems, _ = bake.replay(data)
        if problems:
            raise SystemExit(f"the {element} bake does not verify: " + "; ".join(problems[:5]))
        fullest = max(struts for _, struts, _, _ in data["checks"])
        _BAKED[element] = dict(data=data, bytes=bake.pack(data), fullest=fullest)
    return _BAKED[element]


def table_path(element):
    return A("Resources", TABLE_NAME.format(element=element))


# ── The element's identity, off the shipped quasicrystal species asset ───────

def source_asset(element):
    return os.path.join(LIFEFORMS, f"Quasicrystal Flora {element}.asset")


def source_field(element, key, default=None):
    m = re.search(rf"^    {key}: ([-\d.eE+]+)$", read(source_asset(element)), flags=re.M)
    return float(m.group(1)) if m else default


def leaf(element):
    m = re.search(r"LeafSize: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+)\}", read(source_asset(element)))
    if not m:
        raise SystemExit(f"Quasicrystal {element}: no LeafSize in the source asset")
    return tuple(float(v) for v in m.groups())


def edge_length(element):
    scale = source_field(element, "LatticeScale", 1.0)
    return PREFAB_EDGE_LENGTH * (scale if scale and scale > 0 else 1.0)


def crystal_radius(element):
    """World radius of a crystal: no strut midpoint is farther out, plus half the longest strut."""
    return baked()["data"]["reach"] * edge_length(element)


def variant_block(element, shell=None):
    """The element's IDENTITY, read verbatim off the shipped per-element quasicrystal asset."""
    match = re.search(r"^  Variant:\n((?:    .*\n)+)", read(source_asset(element)), flags=re.M)
    if not match:
        raise SystemExit(f"Quasicrystal {element}: no Variant block in the source asset")
    # Dropped: what the cages decide here (the shield cadence), what belongs to the quasicrystal's own
    # growth rule (its per-plant budget and its two sweeps), and the band, which the cell's pen sets.
    owned = ("PlantRadiusCellFraction:", "PlantRadiusCellFractionMin:", "QuasicrystalStarShields:",
             "QuasicrystalPhasonDrift:", "ShieldPeriod:", "MaxTotalSpawnedObjects:", "HeartSeatInset:")
    lines = [ln for ln in match.group(1).splitlines() if not ln.strip().startswith(owned)]
    lines.append("    ShieldPeriod: 0")
    lines.append("    MaxTotalSpawnedObjects: -1")
    lines.append(f"    PlantRadiusCellFraction: {shell if shell is not None else -1}")
    lines.append(f"    PlantRadiusCellFractionMin: {shell if shell is not None else -1}")
    return "\n".join(lines) + "\n"


# ── Layout: an icosahedron's twelve vertices, four disjoint faces ────────────

def layout():
    """[(element, index 1..3, unit axis)]: each element on one face of the icosahedron, the four faces sharing no vertex."""
    phi = (1 + math.sqrt(5)) / 2
    verts = []
    for a in (1, -1):
        for b in (phi, -phi):
            verts += [(0, a, b), (a, b, 0), (b, 0, a)]
    n = math.sqrt(1 + phi * phi)
    verts = [tuple(c / n for c in v) for v in verts]
    edge = min(math.dist(a, b) for a, b in itertools.combinations(verts, 2))
    faces = [f for f in itertools.combinations(range(12), 3)
             if all(abs(math.dist(verts[i], verts[j]) - edge) < 1e-9 for i, j in itertools.combinations(f, 2))]

    def centre(f):
        return tuple(sum(verts[i][k] for i in f) / 3 for k in range(3))
    # The first tetrahedral four in a fixed order: the face nearest +Y first, then by azimuth.
    for four in itertools.combinations(faces, 4):
        if len({i for f in four for i in f}) != 12:
            continue
        ordered = sorted(four, key=lambda f: (-round(centre(f)[1], 6), round(math.atan2(centre(f)[2], centre(f)[0]), 6)))
        out = []
        for element, face in zip(ELEMENTS, ordered):
            ring = sorted(face, key=lambda i: (round(math.atan2(verts[i][2], verts[i][0]), 6), verts[i][1]))
            for index, i in enumerate(ring, 1):
                out.append((element, index, tuple(0.0 if abs(c) < 5e-6 else round(c, 5) for c in verts[i])))
        return out
    raise SystemExit("no four disjoint faces found - the icosahedron is wrong")


# ── The model ────────────────────────────────────────────────────────────────

def budget():
    b = baked()
    rows = []
    for element, index, axis in layout():
        x, y, z = leaf(element)
        vol = x * y * z
        rows.append(dict(
            element=element, index=index, axis=axis,
            at=tuple(MEMBRANE_RADIUS * SHELL * c for c in axis),
            radius=crystal_radius(element), edge=edge_length(element),
            prisms_settled=b["data"]["struts"], prisms_ceiling=b["fullest"],
            leaf_volume=vol, volume_ceiling=b["fullest"] * vol,
        ))
    return rows


def totals(rows):
    return dict(settled=sum(r["prisms_settled"] for r in rows), ceiling=sum(r["prisms_ceiling"] for r in rows),
                volume=sum(r["volume_ceiling"] for r in rows))


def round_to(value, step):
    return int(round(value / step) * step)


def ladder(rows):
    t = totals(rows)
    v, n = t["volume"], t["ceiling"]
    return dict(
        RestlessEnter=round_to(n * RESTLESS_ENTER_RATIO, 100),
        RestlessExit=round_to(n * RESTLESS_EXIT_RATIO, 100),
        FrenzyEnter=round_to(n * FRENZY_ENTER_RATIO, 100),
        FrenzyExit=round_to(n * FRENZY_EXIT_RATIO, 100),
        RestlessEnterVolume=round_to(v * RESTLESS_ENTER_RATIO, 1000),
        RestlessExitVolume=round_to(v * RESTLESS_EXIT_RATIO, 1000),
        FrenzyEnterVolume=round_to(v * FRENZY_ENTER_RATIO, 1000),
        FrenzyExitVolume=round_to(v * FRENZY_EXIT_RATIO, 1000),
    )


def verify(rows):
    """Assert the RELATIONSHIPS, not the numbers."""
    t, L = totals(rows), ladder(rows)
    problems = []

    for element in ELEMENTS:
        mine = [r for r in rows if r["element"] == element]
        if len(mine) != PER_ELEMENT:
            problems.append(f"{element}: {len(mine)} crystals, need {PER_ELEMENT}")
    if len({r["axis"] for r in rows}) != len(rows):
        problems.append("two crystals share a place")

    for i, a in enumerate(rows):
        name = f"{a['element']} {a['index']}"
        centre = math.sqrt(sum(c * c for c in a["at"]))
        if centre - a["radius"] < NUCLEUS_RADIUS + CLEARANCE:
            problems.append(f"{name} reaches the nucleus")
        if centre + a["radius"] > MEMBRANE_RADIUS - CLEARANCE:
            problems.append(f"{name} reaches the membrane")
        for b in rows[i + 1:]:
            gap = math.dist(a["at"], b["at"]) - a["radius"] - b["radius"]
            if gap < CLEARANCE:
                problems.append(f"{name} and {b['element']} {b['index']} are {gap:.0f} u apart (need {CLEARANCE:.0f})")

    # The crystals must fit UNDER both ceilings at the fullest moment of their loop, or the cell
    # enters Frenzy on its own specimens and stops them regrowing.
    if L["FrenzyEnterVolume"] <= t["volume"]:
        problems.append("FrenzyEnterVolume is below the crystals at their fullest")
    if L["FrenzyEnter"] <= t["ceiling"]:
        problems.append("FrenzyEnter (count backstop) is below the crystals at their fullest")
    if L["FrenzyExitVolume"] <= t["volume"]:
        problems.append("FrenzyExitVolume is below the crystals at their fullest")
    for hi, lo in (("FrenzyEnterVolume", "FrenzyExitVolume"), ("RestlessEnterVolume", "RestlessExitVolume"),
                   ("FrenzyEnter", "FrenzyExit"), ("RestlessEnter", "RestlessExit")):
        if L[hi] <= L[lo]:
            problems.append(f"{hi} must exceed {lo}")

    # The table's lattice directions must be the game's own, or every strut is laid askew.
    problems += axis_parity()
    problems += config_parity()
    return problems


def axis_parity():
    """The bake's six strut directions against QuasicrystalLatticeData.cs's ParUnit rows."""
    src = read(os.path.join(SCRIPTS, "Controller/Assemblers/QuasicrystalLatticeData.cs"))
    m = re.search(r"static readonly double\[,\] Par\w* =\s*\{(.*?)\};", src, re.S)
    if not m:
        return []    # the C# keeps its axes in another shape: the edit-mode test is then the check
    rows = re.findall(r"\{\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\}", m.group(1))
    if len(rows) != 6:
        return []
    out = []
    for i, (row, axis) in enumerate(zip(rows, baked()["data"]["axes"])):
        v = [float(c) for c in row]
        n = math.sqrt(sum(c * c for c in v))
        if any(abs(v[k] / n - axis[k]) > 1e-6 for k in range(3)):
            out.append(f"lattice axis {i} differs between the bake and QuasicrystalLatticeData.cs")
    return out


# ── Asset emission ───────────────────────────────────────────────────────────

HEADER = """%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}
  m_Name: {name}
  m_EditorClassIdentifier:
"""

ASSET_META = """fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 11400000
  userData:
  assetBundleName:
  assetBundleVariant:
"""

SCRIPT_META = """fileFormatVersion: 2
guid: {guid}
MonoImporter:
  externalObjects: {{}}
  serializedVersion: 2
  defaultReferences: []
  executionOrder: 0
  icon: {{instanceID: 0}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""

PREFAB_META = """fileFormatVersion: 2
guid: {guid}
PrefabImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""

BYTES_META = """fileFormatVersion: 2
guid: {guid}
TextScriptImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""

FOLDER_META = """fileFormatVersion: 2
guid: {guid}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""

# The config asset states every dial, so what ships is what this file says and not a field default.
CONFIG_FIELDS = [
    ("breathing", "1"),
    ("pace", "1"),
    ("growthPace", "2"),
    ("frameBudgetMs", "1"),
    ("maxEventsPerFrame", "400"),
    ("maxStepSeconds", "0.1"),
    ("newStrutsPerSecond", "300"),
    ("regrowPerTick", "4"),
    ("settlePerFrame", "32"),
    ("massMakes", "1"),             # Shield: the edges of complete thin rhombohedra
    ("chargeMakes", "2"),           # Danger: the edges of complete rhombic icosahedra
    ("spaceMakes", "1"),            # Shield: the edges of complete rhombic dodecahedra
    ("timeMakes", "2"),             # Danger: the edges of complete rhombic triacontahedra
    ("lapsPerBud", "4"),            # a grown crystal buds once every four loops (about five minutes)
    ("budGapEdges", "1.2"),
    ("budTries", "24"),
]


def serialized_fields(cs_path):
    return re.findall(r"\[SerializeField\]\s+[\w<>\[\].]+\s+(\w+)\s*(?:=|;)", read(cs_path))


def config_parity():
    declared = serialized_fields(os.path.join(SCRIPTS, SCRIPT_FILES["BreathingCrystalConfigSO"]))
    written = [k for k, _ in CONFIG_FIELDS]
    out = []
    if sorted(declared) != sorted(written):
        out.append(f"BreathingCrystalConfig.asset writes {sorted(set(written) ^ set(declared))} differently "
                   "from BreathingCrystalConfigSO's fields")
    flora = serialized_fields(os.path.join(SCRIPTS, SCRIPT_FILES["BreathingCrystalFlora"]))
    if sorted(flora) != ["edgeLength", "latticeScale"]:
        out.append(f"the prefab writes edgeLength and latticeScale; BreathingCrystalFlora declares {flora}")
    return out


def config_asset():
    body = HEADER.format(script=guid_for("BreathingCrystalConfigSO.cs"), name="BreathingCrystalConfig")
    return body + "".join(f"  {k}: {v}\n" for k, v in CONFIG_FIELDS)


def build_prefab():
    """Donor-clone QuasicrystalFlora: same structure, same fileIDs, same nested heart crystal - so the
    serializer version and the heart's wiring are correct by construction. The component, the strut
    prefab and the species' own fields change."""
    out = read(DONOR)
    out = out.replace("m_Name: QuasicrystalFlora", "m_Name: BreathingCrystalFlora")
    if f"guid: {DONOR_SCRIPT_GUID}, type: 3" not in out:
        raise SystemExit("donor: QuasicrystalFlora.prefab no longer carries AssembledFlora")
    out = out.replace(f"guid: {DONOR_SCRIPT_GUID}, type: 3", f"guid: {guid_for('BreathingCrystalFlora.cs')}, type: 3")
    if DONOR_PRISM not in out:
        raise SystemExit("donor: the strut prefab reference has changed shape")
    out = out.replace(DONOR_PRISM, PLAIN_PRISM)
    # The nested heart is named through the PrefabInstance modification, not an m_Name key.
    out, n = re.subn(r"^(\s*value: )QuasicrystalCrystal$", r"\1BreathingCrystalHeart", out, flags=re.M)
    if n != 1:
        raise SystemExit("donor: the heart crystal's name override was not found")

    tail = re.search(r"(  leafSize: .*?\n)(?=--- !u!1001)", out, re.S)
    if not tail:
        raise SystemExit("donor: tuning block not found - QuasicrystalFlora.prefab has changed shape")
    # The prefab carries the lattice at scale 1 with the Time/Charge strut: what a crystal with no
    # element would be. Each element's config states its own strut and scale (variant_block).
    mine = ("  leafSize: {x: 22, y: 1, z: 1}\n"
            "  growPeriod: 0.8\n"
            "  PlantPeriod: 120\n"
            "  stunDuration: 2\n"
            "  plantRadiusCellFraction: 0.6\n"
            f"  edgeLength: {PREFAB_EDGE_LENGTH:g}\n"
            "  latticeScale: 1\n")
    out = out[:tail.start(1)] + mine + out[tail.end(1):]

    # A crystal is mature when most of it stands, and only its heart or its last strut kills it:
    # it regrows what is taken, so a floor above zero would let a pilot kill it by eating a newborn.
    out, a = re.subn(r"^  healthBlocksForMaturity: \d+$",
                     f"  healthBlocksForMaturity: {baked()['data']['struts'] // 2}", out, count=1, flags=re.M)
    out, b = re.subn(r"^  minHealthBlocks: \d+$", "  minHealthBlocks: 0", out, count=1, flags=re.M)
    if a != 1 or b != 1:
        raise SystemExit("donor: the maturity fields were not found")
    if "Quasicrystal" in out:
        left = [ln.strip() for ln in out.splitlines() if "Quasicrystal" in ln]
        raise SystemExit(f"donor name survived the clone: {left}")
    return out


def flora_config(name, element, cap, pen=None):
    body = HEADER.format(script=SCRIPT["flora"], name=name)
    body += f"  FloraPrefab: {{fileID: {FLORA_COMPONENT_FILEID}, guid: {guid_for('BreathingCrystalFlora.prefab')}, type: 3}}\n"
    body += "  SpawnProbability: 1\n"
    body += "  InitialSpawnCount: 1\n"
    body += "  OverrideDefaultPlantPeriod: 0\n"
    body += "  NewPlantPeriod: 9999999\n"
    body += "  PopulationSize: 1\n"                 # extinction recovery only
    body += f"  MaxLivePopulation: {cap}\n"
    # A crystal buds on its own clock (BreathingCrystalConfigSO.lapsPerBud), not on growth: the quota below
    # only answers a creature that nourishes it.
    body += f"  GrowthPerOffspring: {baked()['data']['struts']}\n"
    body += "  OffspringPerBirth: 1\n"
    body += "  ReproductionCooldownSeconds: 60\n"
    body += "  MaturityFraction: 0.5\n"
    body += f"  OffspringSpread: {int(round(2 * crystal_radius(element)))}\n"
    body += f"  Element: {ELEMENT_ID[element]}\n"
    body += "  Variant:\n" + variant_block(element, SHELL if pen else None)
    if pen:
        x, y, z = pen
        body += "  PlantingPens:\n"
        body += f"  - Axis: {{x: {x:g}, y: {y:g}, z: {z:g}}}\n"
        body += "    HalfAngle: 0\n"
        body += f"    InnerFraction: {SHELL}\n"
        body += f"    OuterFraction: {SHELL}\n"
    return body


def species_name(element):
    return f"{SPECIES} Flora {element}"


def cell_flora_name(element, index):
    return f"{CELL_NAME} {element} {index} Flora Config Data"


def profile_asset(flora_names):
    name = f"{CELL_NAME} Cell Spawn Profile"
    body = HEADER.format(script=SCRIPT["profile"], name=name)
    body += """  FloraExcludeLocalDomain: 1
  FloraSpawnVolumeCeiling: 12000
  FloraInitialDelaySeconds: 0
  FloraSpawnIntervalSeconds: 0
  FloraPopulationScale: 1
  FloraPlantBudgetScale: 1
  SupportedFloras:
"""
    for n in flora_names:
        body += f"  - {{fileID: 11400000, guid: {guid_for(n)}, type: 2}}\n"
    body += f"""  FaunaExcludeLocalDomain: 1
  InitialFaunaSpawnWaitTime: 20
  FaunaSpawnVolumeThreshold: 1
  FaunaPopulationScale: 1
  BaseFaunaSpawnTime: {HEARTBEAT:g}
  SeedFullWaveEveryTick: 0
  FaunaFoodFloor: 5
  FaunaInitialDelaySeconds: 0
  FaunaSpawnIntervalSeconds: 0
  HerbivoreSpawnPointCount: 3
  HerbivoreSpawnRadius: 700
  PredatorSpawnPointCount: 0
  PredatorSpawnRadius: 900
  SupportedFaunas: []
"""
    return name, body


def cell_asset(profile_name, L):
    name = f"{CELL_NAME} Cell Config"
    body = HEADER.format(script=SCRIPT["cell"], name=name)
    body += f"""  CellName: {CELL_NAME}
  Description: Twelve breathing crystals, three of each element. Their struts change
    place in fives, threes and twos, and wear danger or a shield for the cage they complete
  Icon: {{fileID: 21300000, guid: {ICON}, type: 3}}
  Difficulty: 1
  CellEndGameScore: 0
  MembranePrefab: {{fileID: {MEMBRANE[0]}, guid: {MEMBRANE[1]}, type: 3}}
  NucleusPrefab: {{fileID: {NUCLEUS[0]}, guid: {NUCLEUS[1]}, type: 3}}
  CytoplasmPrefab: {{fileID: {CYTOPLASM[0]}, guid: {CYTOPLASM[1]}, type: 3}}
  CellModifiers:
  - {{fileID: {MODIFIER[0]}, guid: {MODIFIER[1]}, type: 3}}
  SpawnProfile: {{fileID: 11400000, guid: {guid_for(profile_name)}, type: 2}}
  PhaseThresholds:
    RestlessEnter: {L['RestlessEnter']}
    RestlessExit: {L['RestlessExit']}
    FrenzyEnter: {L['FrenzyEnter']}
    FrenzyExit: {L['FrenzyExit']}
    RestlessEnterVolume: {L['RestlessEnterVolume']}
    RestlessExitVolume: {L['RestlessExitVolume']}
    FrenzyEnterVolume: {L['FrenzyEnterVolume']}
    FrenzyExitVolume: {L['FrenzyExitVolume']}
"""
    return name, body


# ── Scene registration (author_quasicrystal_lab_assets.py's, for the same list) ──

SIZE_RE = re.compile(r"(      propertyPath: CellConfigs\.Array\.size\n      value: )(\d+)\n")
ENTRY_RE = re.compile(
    r"    - target: \{fileID: 3197094124088707225, guid: cb702179ff5b42f41a3521ccd59e6934,\n"
    r"        type: 3\}\n"
    r"      propertyPath: 'CellConfigs\.Array\.data\[(\d+)\]'\n"
    r"      value: \n"
    r"      objectReference: \{fileID: 11400000, guid: ([a-f0-9]{32}),\n"
    r"        type: 2\}\n")


def register_in_scene(text, cell_guid):
    """The scene text with the cell appended to CellConfigs (unchanged if it is already listed)."""
    entries = list(ENTRY_RE.finditer(text))
    size = SIZE_RE.search(text)
    if not entries or not size:
        raise SystemExit("scene: no CellConfigs list found on the Cell prefab instance")
    if any(m.group(2) == cell_guid for m in entries):
        return text
    count = int(size.group(2))
    last = entries[-1]
    if count != len(entries) or int(last.group(1)) != count - 1:
        raise SystemExit("scene: CellConfigs size and entries disagree - register the cell by hand")
    entry = (f"    - target: {CELL_TARGET}\n"
             f"      propertyPath: 'CellConfigs.Array.data[{count}]'\n"
             f"      value: \n"
             f"      objectReference: {{fileID: 11400000, guid: {cell_guid},\n"
             f"        type: 2}}\n")
    text = text[:last.end()] + entry + text[last.end():]
    return SIZE_RE.sub(lambda m: f"{m.group(1)}{count + 1}\n", text, count=1)


def plan():
    """{path: text or bytes} for everything this file owns."""
    rows = budget()
    L = ladder(rows)
    files = {}

    for script, rel in SCRIPT_FILES.items():
        files[os.path.join(SCRIPTS, rel) + ".meta"] = SCRIPT_META.format(guid=guid_for(script + ".cs"))

    for element in ELEMENTS:
        name = TABLE_NAME.format(element=element)
        files[table_path(element)] = baked(element)["bytes"]
        files[table_path(element) + ".meta"] = BYTES_META.format(guid=guid_for(name))
    files[CONFIG] = config_asset()
    files[CONFIG + ".meta"] = ASSET_META.format(guid=guid_for("BreathingCrystalConfig.asset"))
    files[PREFAB] = build_prefab()
    files[PREFAB + ".meta"] = PREFAB_META.format(guid=guid_for("BreathingCrystalFlora.prefab"))

    # The four the Spawn Matrix lists: no pen, so a station plants one where the pilot asks.
    for element in ELEMENTS:
        name = species_name(element)
        path = os.path.join(LIFEFORMS, name + ".asset")
        files[path] = flora_config(name, element, cap=3)
        files[path + ".meta"] = ASSET_META.format(guid=guid_for(name))

    files[CELL_DIR + ".meta"] = FOLDER_META.format(guid=guid_for("folder"))
    flora_names = []
    for r in rows:
        name = cell_flora_name(r["element"], r["index"])
        flora_names.append(name)
        path = os.path.join(CELL_DIR, name + ".asset")
        files[path] = flora_config(name, r["element"], cap=1, pen=r["axis"])
        files[path + ".meta"] = ASSET_META.format(guid=guid_for(name))
    pn, pb = profile_asset(flora_names)
    cn, cb = cell_asset(pn, L)
    for name, body in ((pn, pb), (cn, cb)):
        path = os.path.join(CELL_DIR, name + ".asset")
        files[path] = body
        files[path + ".meta"] = ASSET_META.format(guid=guid_for(name))

    for scene in SCENES:
        with open(scene, encoding="utf-8", newline="") as fh:
            files[scene] = register_in_scene(fh.read(), guid_for(cn))
    return rows, L, files


def check_guid_uniqueness(files):
    """None of this file's GUIDs may already belong to another asset."""
    mine = {}
    for path, content in files.items():
        if path.endswith(".meta"):
            mine[re.search(r"^guid: ([a-f0-9]{32})$", content, re.M).group(1)] = path
    if len(mine) != sum(1 for p in files if p.endswith(".meta")):
        return ["two of this file's assets share a GUID"]
    problems = []
    for root, _, names in os.walk(os.path.join(REPO, "Assets")):
        for n in names:
            if not n.endswith(".meta"):
                continue
            path = os.path.join(root, n)
            if path in files:
                continue
            with open(path, encoding="utf-8", errors="ignore") as fh:
                m = re.search(r"^guid: ([a-f0-9]{32})$", fh.read(400), re.M)
            if m and m.group(1) in mine:
                problems.append(f"GUID of {os.path.relpath(mine[m.group(1)], REPO)} is already "
                                f"{os.path.relpath(path, REPO)}'s")
    return problems


def main():
    check = "--check" in sys.argv
    rows, L, files = plan()
    t = totals(rows)
    data = baked()["data"]
    s = bake.summary(data)

    print(f"the bake: {s['struts']} struts at rest on {s['places']} places, {baked()['fullest']} at the fullest; "
          f"loop {s['period']:.1f} s")
    for element in ELEMENTS:
        e = bake.summary(baked(element)["data"])
        print(f"  {element:<7}{bake.FAMILY_NAMES[bake.ELEMENT_FAMILY[element]]:<17}{e['cages_at_rest']:>4} complete at rest, "
              f"{e['rest_states'][1]:>5} struts caged; loop {e['loop_events']:>6} events ({e['per_second']:.0f} a second); "
              f"table {len(baked(element)['bytes']):,} bytes")
    print()
    print(f"{'crystal':<12}{'founder at (x, y, z)':>26}{'edge':>7}{'radius':>8}{'struts':>8}{'fullest':>9}{'volume':>12}")
    for r in rows:
        at = "(" + ", ".join(f"{c:.0f}" for c in r["at"]) + ")"
        print(f"{r['element'] + ' ' + str(r['index']):<12}{at:>26}{r['edge']:>7.1f}{r['radius']:>8.0f}"
              f"{r['prisms_settled']:>8}{r['prisms_ceiling']:>9}{r['volume_ceiling']:>12,.0f}")
    print(f"{'TOTAL':<12}{'':>26}{'':>7}{'':>8}{t['settled']:>8}{t['ceiling']:>9}{t['volume']:>12,.0f}")
    print()
    print("  ladder: " + "  ".join(f"{k}={v:g}" for k, v in L.items()))
    print()

    problems = verify(rows) + check_guid_uniqueness(files)
    for p in problems:
        print(f"  FAIL: {p}")
    if problems:
        return 1

    drift = []
    # The single table of version 1 is gone: every element has its own.
    for stale in (OLD_TABLE, OLD_TABLE + ".meta"):
        if os.path.exists(stale):
            if check:
                drift.append(os.path.relpath(stale, REPO) + " (stale: remove it)")
            else:
                os.remove(stale)
    for target, content in files.items():
        binary = isinstance(content, bytes)
        existing = None
        if os.path.exists(target):
            with open(target, "rb") as fh:
                existing = fh.read()
        wanted = content if binary else content.encode("utf-8")
        if existing == wanted:
            continue
        if check:
            drift.append(os.path.relpath(target, REPO))
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(wanted)

    if check:
        if drift:
            print("DRIFT - these files no longer match the model:")
            for d in drift:
                print("  " + d)
            return 1
        print(f"OK - {len(files)} files match the model and Menu_Main lists the cell.")
    else:
        print(f"Wrote {len(files)} files: {len(ELEMENTS)} tables, the config, the prefab, {len(ELEMENTS)} species configs, "
              f"the {CELL_NAME} cell ({len(rows)} crystals) and its entry in "
              f"{', '.join(os.path.basename(s) for s in SCENES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
