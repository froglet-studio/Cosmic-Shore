#!/usr/bin/env python3
"""
Author the QUASICRYSTAL LAB cell - a freestyle Cell-Selector world that holds eight
quasicrystal colonies and nothing else, so the animated lattice can be looked at beside the
one that shipped before it, with nothing to configure:

    UPPER ring   four colonies, one per element, that BREATHE (Docs/ECOSYSTEM.md 37.17): the
                 complete cage of the element's kind decides which struts are shielded or
                 dangerous, and each plant hops four struts across a cage and back
    LOWER ring   the same four elements as they shipped: a static lattice that only grows

Each element's two colonies sit one above the other, so a pair is compared by looking up and
down. Round the rings, seen from above: Charge on +X, Mass on +Z, Space on -X, Time on -Z.

HOW A COLONY IS SWITCHED ON
---------------------------
The four upper configs set Variant.QuasicrystalCageBreath and Variant.QuasicrystalPackedBirths:
the founder stamps the choice on its colony's lattice frame, every daughter shares the frame,
and the cage breath treats a colony by its own flag. Packed births take the nearest open heart
first, so the crystal fills in and the larger cages can close. Nothing else in the game is
switched on by this cell. The console still overrides it (`quasicages off`), and the earlier
star shields and phason drift (37.12, 37.13), which this ring wore until 2026-12-12, are still
switched on for the lower ring by `quasistars on` and `quasiphason on`.

WHY A SCRIPT
------------
The same reasons as the Lattice cell (author_lattice_cell.py, whose model this follows): the
element IDENTITY is read verbatim off _SO_Assets/Lifeforms/Quasicrystal Flora {Element}.asset
so it can never disagree with the shipped plant, and the phase ladder is derived from the
forest the cell will actually grow, so it cannot freeze its own specimens.

WHAT IS DIFFERENT FROM THE LATTICE CELL
---------------------------------------
Placement    each config authors ONE planting pen of zero width (a point), so its founder
             roots at a fixed place and the pairs line up. A daughter is placed by her
             mother's lattice, never by the pen.
Population   CAP plants per colony, not 90: a specimen should stay a specimen. At the cap the
             largest colony (Space, whose lattice is scaled x2) is a ball of about 265 u, and
             the layout below keeps every pair clear of each other, the nucleus and the
             membrane - verify() asserts it from the same numbers.
Fauna        none. Nothing grazes the specimens, so what changes in a colony is the lattice's
             own doing.

Usage:
    python3 Tools/Build/author_quasicrystal_lab_assets.py            # write + print the table
    python3 Tools/Build/author_quasicrystal_lab_assets.py --check    # verify, exit 1 on drift
"""

import hashlib
import math
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SO = os.path.join(REPO, "Assets", "_SO_Assets")
CELL_DIR = os.path.join(SO, "Cell Configs", "Quasicrystal Lab Cell")
LIFEFORMS = os.path.join(SO, "Lifeforms")
# The Cell Selector toy lives in Menu_Main, so that is the one scene whose Cell lists the lab.
SCENES = [os.path.join(REPO, "Assets", "_Scenes", n) for n in ("Menu_Main.unity",)]

CELL_NAME = "Quasicrystal Lab"
PREFIX = "Quasicrystal Lab"      # author_flora_populations.py hands this prefix to this script

# ── Script GUIDs (the SO types these assets are instances of) ────────────────
SCRIPT = {
    "cell":    "01f934d50526431a9392a6ceca1dc33d",   # CellConfigDataSO
    "profile": "e8d8aa5d835249798a256e18f2f7d912",   # SpawnProfileSO
    "flora":   "a32a297a7606432885f4d3e1f83bea9a",   # FloraConfigurationSO
}

# ── Cell-owned visuals: the SAME prefabs the Blob and Lattice cells use ──────
MEMBRANE = ("346633111830028674", "6e330f85972faf843b8a128e7166f7b5")
NUCLEUS = ("7555898194514117247", "b9cf1833fa2493d4b8724ccb6740fb3a")
CYTOPLASM = ("639495419069806261", "9cacd903fcf4643459f5f14ac811bb20")
MODIFIER = ("8058406376250941529", "daa37ae0e7af4b04383c1c4e6e76817d")
ICON = "6aa1c06e11b265744a5f9fa8858ac72a"          # shared with Blob - no new art authored

MEMBRANE_RADIUS = 1200.0    # CapsuleMembrane.prefab -> radius
NUCLEUS_RADIUS = 392.0      # Node2 half-extent 0.9798 x Nucleus.prefab scale 400

# The scene Cell's CellConfigs list is a prefab-instance override on this object.
CELL_TARGET = "{fileID: 3197094124088707225, guid: cb702179ff5b42f41a3521ccd59e6934,\n        type: 3}"

# ── Population ──────────────────────────────────────────────────────────────
# One founder per colony, as in the Lattice cell and for its reason: a colony is ONE lattice
# frame grown outward from its founder, and a second founder would be a second, unmated frame.
INITIAL_SPAWN = 1
FLOOR = 1             # extinction recovery only: replants a colony a pilot has wiped out
CAP = 24              # plants per colony - a specimen, not a superstructure
# A breathing Charge or Time colony needs more plants before its cage can close at all: an icosahedron
# first completes at about 28 plants and a triacontahedron at about 36 (simulated on the shipped lattice
# with packed births, 2026-12-12; Docs/ECOSYSTEM.md 37.17). Mass and Space close theirs within one plant.
CAP_BREATHING_LARGE = 45
LARGE_CAGE_ELEMENTS = ("Charge", "Time")


def cap(kind, element):
    return CAP_BREATHING_LARGE if kind == "Drifting" and element in LARGE_CAGE_ELEMENTS else CAP

QUOTA = 22            # GrowthPerOffspring (inert for a colony birth, but must be sane)
COOLDOWN = 5
MATURITY = 0.5
SPREAD = 40

# Quasicrystal plant size, as author_lattice_cell.py and author_flora_populations.py state it:
# one heart's tree cell is 44..97 struts (mean 58.8), so the patch is the mean and the budget
# sits above the measured maximum.
PATCH = 59
BUDGET = 110

# ── Layout ──────────────────────────────────────────────────────────────────
# Two rings of four on one shell about the cell centre. A founder roots at exactly
#   radius   SHELL x membrane radius
#   azimuth  its element's, in the XZ plane
#   height   +ELEVATION (animated) or -ELEVATION (as shipped)
SHELL = 0.62
ELEVATION = 28.0
AZIMUTH = {"Charge": 0.0, "Mass": 90.0, "Space": 180.0, "Time": 270.0}
ELEMENT_ID = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}

# A colony of N plants fills a ball of about (N / HEARTS_PER_CUBIC_EDGE)^(1/3) lattice edges:
# measured on the shipped lattice (50 hearts within 6 edges of a heart, 105 within 9, 244 within 12).
HEARTS_PER_CUBIC_EDGE = 0.146
PREFAB_EDGE_LENGTH = 24.0   # QuasicrystalBlock Variant.prefab -> QuasicrystalAssembler.edgeLength
CLEARANCE = 60.0            # world units of open space verify() demands round every colony

# ── Ecosystem heartbeat: also the colony BIRTH clock ────────────────────────
# One daughter per colony per heartbeat, so a colony is full (CAP - 1) x HEARTBEAT after it is
# founded: about two minutes.
HEARTBEAT = 5.0

# ── Ladder ratios (against the mature forest at the per-plant BUDGET ceiling) ─
# The Lattice cell's, for its reasons: Frenzy sits ABOVE the mature forest so the cell never
# freezes its own growth, and releases with the forest intact.
FRENZY_ENTER_RATIO = 1.30
FRENZY_EXIT_RATIO = 1.10
RESTLESS_ENTER_RATIO = 0.22
RESTLESS_EXIT_RATIO = 0.16

# (kind, element): "Drifting" is the breathing colony (the name is kept from when it wore the stars and
# re-tiled, so the assets keep their names and GUIDs), "Static" is the lattice as shipped.
KINDS = ("Drifting", "Static")
SPECIMENS = [(kind, element) for kind in KINDS for element in ("Charge", "Mass", "Space", "Time")]


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def guid_for(name):
    """Deterministic asset GUID, so re-running never re-mints references."""
    return hashlib.md5(f"cosmicshore/quasicrystal-lab-cell/{name}".encode()).hexdigest()


def source_asset(element):
    return os.path.join(LIFEFORMS, f"Quasicrystal Flora {element}.asset")


def source_field(element, key, default=None):
    m = re.search(rf"^    {key}: ([-\d.eE+]+)$", read(source_asset(element)), flags=re.M)
    return float(m.group(1)) if m else default


def variant_block(kind, element):
    """The element's IDENTITY, read verbatim off the shipped per-element species asset."""
    match = re.search(r"^  Variant:\n((?:    .*\n)+)", read(source_asset(element)), flags=re.M)
    if not match:
        raise SystemExit(f"Quasicrystal {element}: no Variant block in the source asset")
    lines = [ln for ln in match.group(1).splitlines()
             # The founder is placed by this cell's pen, and the band is set to the pen's shell so
             # anything that still reads it (a plant with no cell to measure a pen in) agrees.
             if not ln.strip().startswith(("PlantRadiusCellFraction:",
                                           "PlantRadiusCellFractionMin:",
                                           "QuasicrystalStarShields:",
                                           "QuasicrystalPhasonDrift:",
                                           "QuasicrystalCageBreath:",
                                           "QuasicrystalPackedBirths:"))]
    lines.append(f"    PlantRadiusCellFraction: {SHELL}")
    lines.append(f"    PlantRadiusCellFractionMin: {SHELL}")
    # The upper ring breathes (37.17): cages decide its states and its plants hop struts. The star shields
    # and the phason drift (37.12, 37.13) are off in this cell; `quasistars on` / `quasiphason on` still
    # switch them on for the lower ring.
    on = 1 if kind == "Drifting" else 0
    lines.append("    QuasicrystalStarShields: 0")
    lines.append("    QuasicrystalPhasonDrift: 0")
    lines.append(f"    QuasicrystalCageBreath: {on}")
    lines.append(f"    QuasicrystalPackedBirths: {on}")
    return "\n".join(lines) + "\n"


def leaf_volume(element):
    m = re.search(r"LeafSize: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+)\}", read(source_asset(element)))
    if not m:
        raise SystemExit(f"Quasicrystal {element}: no LeafSize in the source asset")
    x, y, z = (float(v) for v in m.groups())
    return x * y * z


def prefab_ref():
    m = re.search(r"FloraPrefab: \{fileID: (-?\d+), guid: ([a-f0-9]{32})", read(source_asset("Charge")))
    return m.group(1), m.group(2)


def pen_axis(kind, element):
    """Unit direction from the cell centre to this colony's founder."""
    az = math.radians(AZIMUTH[element])
    el = math.radians(ELEVATION if kind == "Drifting" else -ELEVATION)
    x, y, z = math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)
    return tuple(0.0 if abs(v) < 5e-6 else round(v, 5) for v in (x, y, z))


def colony_radius(kind, element):
    """World radius of a colony at its cap: a ball of that many hearts on this element's lattice."""
    scale = source_field(element, "LatticeScale", 1.0)
    if scale <= 0:
        scale = 1.0
    edges = (cap(kind, element) / HEARTS_PER_CUBIC_EDGE) ** (1.0 / 3.0)
    return edges * PREFAB_EDGE_LENGTH * scale


# ── The model ────────────────────────────────────────────────────────────────

def budget():
    rows = []
    for kind, element in SPECIMENS:
        vol = leaf_volume(element)
        axis = pen_axis(kind, element)
        rows.append(dict(
            kind=kind, element=element, leaf_volume=vol, axis=axis,
            at=tuple(MEMBRANE_RADIUS * SHELL * c for c in axis),
            radius=colony_radius(kind, element),
            plants=cap(kind, element),
            prisms_settled=cap(kind, element) * PATCH,
            prisms_ceiling=cap(kind, element) * BUDGET,
            volume_ceiling=cap(kind, element) * BUDGET * vol,
        ))
    return rows


def totals(rows):
    return dict(
        settled=sum(r["prisms_settled"] for r in rows),
        ceiling=sum(r["prisms_ceiling"] for r in rows),
        volume=sum(r["volume_ceiling"] for r in rows),
        plants=sum(r["plants"] for r in rows),
    )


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

    # The roster: every element once animated and once as shipped, each pair one above the other.
    for element in AZIMUTH:
        pair = {r["kind"]: r for r in rows if r["element"] == element}
        if set(pair) != set(KINDS):
            problems.append(f"{element}: needs exactly one Drifting and one Static colony")
            continue
        up, down = pair["Drifting"]["axis"], pair["Static"]["axis"]
        if not (up[0] == down[0] and up[2] == down[2] and up[1] == -down[1] and up[1] > 0):
            problems.append(f"{element}: the pair is not one directly above the other")

    # Every colony clear of every other, of the nucleus and of the membrane, at its full size.
    for i, a in enumerate(rows):
        centre = math.sqrt(sum(c * c for c in a["at"]))
        if centre - a["radius"] < NUCLEUS_RADIUS + CLEARANCE:
            problems.append(f"{a['kind']} {a['element']} reaches the nucleus")
        if centre + a["radius"] > MEMBRANE_RADIUS - CLEARANCE:
            problems.append(f"{a['kind']} {a['element']} reaches the membrane")
        for b in rows[i + 1:]:
            gap = math.dist(a["at"], b["at"]) - a["radius"] - b["radius"]
            if gap < CLEARANCE:
                problems.append(f"{a['kind']} {a['element']} and {b['kind']} {b['element']} are "
                                f"{gap:.0f} u apart at full size (need {CLEARANCE:.0f})")

    # The forest must fit UNDER both ceilings, or the cell freezes its specimens mid-growth.
    for r in rows:
        if r["volume_ceiling"] >= L["FrenzyEnterVolume"]:
            problems.append(f"{r['kind']} {r['element']} alone reaches FrenzyEnterVolume")
    if L["FrenzyEnterVolume"] <= t["volume"]:
        problems.append("FrenzyEnterVolume is below the mature forest - the lab freezes")
    if L["FrenzyEnter"] <= t["ceiling"]:
        problems.append("FrenzyEnter (count backstop) is below the mature forest")
    if L["FrenzyExitVolume"] <= t["volume"]:
        problems.append("FrenzyExitVolume is below the mature forest")

    for hi, lo in (("FrenzyEnterVolume", "FrenzyExitVolume"),
                   ("RestlessEnterVolume", "RestlessExitVolume"),
                   ("FrenzyEnter", "FrenzyExit"), ("RestlessEnter", "RestlessExit")):
        if L[hi] <= L[lo]:
            problems.append(f"{hi} must exceed {lo}")

    return problems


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

META = """fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 11400000
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def flora_name(kind, element):
    return f"{PREFIX} {kind} {element} Flora Config Data"


def flora_asset(kind, element):
    name = flora_name(kind, element)
    file_id, prefab_guid = prefab_ref()
    x, y, z = pen_axis(kind, element)
    body = HEADER.format(script=SCRIPT["flora"], name=name)
    body += f"  FloraPrefab: {{fileID: {file_id}, guid: {prefab_guid}, type: 3}}\n"
    body += "  SpawnProbability: 1\n"
    body += f"  InitialSpawnCount: {INITIAL_SPAWN}\n"
    body += "  OverrideDefaultPlantPeriod: 0\n"
    body += "  NewPlantPeriod: 9999999\n"
    body += f"  PopulationSize: {FLOOR}\n"
    body += f"  MaxLivePopulation: {cap(kind, element)}\n"
    body += f"  GrowthPerOffspring: {QUOTA}\n"
    body += "  OffspringPerBirth: 1\n"
    body += f"  ReproductionCooldownSeconds: {COOLDOWN}\n"
    body += f"  MaturityFraction: {MATURITY}\n"
    body += f"  OffspringSpread: {SPREAD}\n"
    body += f"  Element: {ELEMENT_ID[element]}\n"
    body += "  Variant:\n" + variant_block(kind, element)
    # One pen of zero width: the founder roots at this point of the shell, every time.
    body += "  PlantingPens:\n"
    body += f"  - Axis: {{x: {x:g}, y: {y:g}, z: {z:g}}}\n"
    body += "    HalfAngle: 0\n"
    body += f"    InnerFraction: {SHELL}\n"
    body += f"    OuterFraction: {SHELL}\n"
    return name, body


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
  Description: Eight quasicrystal colonies. Upper ring - breathing, one per element. Cages
    decide shield and danger and plants hop struts. Lower ring - the same four as shipped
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


# ── Scene registration ───────────────────────────────────────────────────────
# The Cell Selector offers exactly the configs in the scene Cell's CellConfigs list, which is
# a run of prefab-instance modifications. The cell is APPENDED, so every index a mode or a
# boot rule already depends on stays where it is, and it is opt-in: BootDefault is not set.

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


def emit(check):
    rows = budget()
    L = ladder(rows)

    assets = []
    flora_names = []
    for kind, element in SPECIMENS:
        n, b = flora_asset(kind, element)
        flora_names.append(n)
        assets.append((n, b))
    pn, pb = profile_asset(flora_names)
    assets.append((pn, pb))
    cn, cb = cell_asset(pn, L)
    assets.append((cn, cb))

    drift = []
    if not check:
        os.makedirs(CELL_DIR, exist_ok=True)
    targets = [(CELL_DIR + ".meta",
                f"fileFormatVersion: 2\nguid: {guid_for('folder')}\nfolderAsset: yes\n"
                "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n"
                "  assetBundleVariant: \n")]
    for name, body in assets:
        path = os.path.join(CELL_DIR, name + ".asset")
        targets.append((path, body))
        targets.append((path + ".meta", META.format(guid=guid_for(name))))
    for scene in SCENES:
        with open(scene, encoding="utf-8", newline="") as fh:
            current = fh.read()
        targets.append((scene, register_in_scene(current, guid_for(cn))))

    for target, content in targets:
        existing = None
        if os.path.exists(target):
            with open(target, encoding="utf-8", newline="") as fh:
                existing = fh.read()
        if existing == content:
            continue
        if check:
            drift.append(os.path.relpath(target, REPO))
        else:
            with open(target, "w", encoding="utf-8", newline="") as fh:
                fh.write(content)
    return rows, L, drift, [n for n, _ in assets]


def main():
    check = "--check" in sys.argv
    rows, L, drift, names = emit(check)
    t = totals(rows)

    print(f"{'colony':<18}{'founder at (x, y, z)':>26}{'radius':>8}{'plants':>8}{'settled':>9}"
          f"{'ceiling':>9}{'volume':>12}")
    for r in rows:
        at = "(" + ", ".join(f"{c:.0f}" for c in r["at"]) + ")"
        print(f"{r['kind'] + ' ' + r['element']:<18}{at:>26}{r['radius']:>8.0f}{r['plants']:>8}"
              f"{r['prisms_settled']:>9}{r['prisms_ceiling']:>9}{r['volume_ceiling']:>12,.0f}")
    print(f"{'TOTAL':<18}{'':>26}{'':>8}{t['plants']:>8}{t['settled']:>9}{t['ceiling']:>9}"
          f"{t['volume']:>12,.0f}")
    print()
    print(f"  build time: ({CAP} - 1) x {HEARTBEAT:g}s heartbeat "
          f"= ~{(CAP - 1) * HEARTBEAT / 60:.0f} min per colony, "
          f"~{(CAP_BREATHING_LARGE - 1) * HEARTBEAT / 60:.0f} min for the breathing "
          f"{' and '.join(LARGE_CAGE_ELEMENTS)} (all {len(rows)} in parallel)")
    print("  ladder: " + "  ".join(f"{k}={v:g}" for k, v in L.items()))
    print()

    problems = verify(rows)
    for p in problems:
        print(f"  FAIL: {p}")
    if problems:
        return 1

    if check:
        if drift:
            print("DRIFT - these files no longer match the model:")
            for d in drift:
                print("  " + d)
            return 1
        print(f"OK - {len(names)} assets match the model and Menu_Main lists the cell.")
    else:
        print(f"Wrote {len(names)} assets to {os.path.relpath(CELL_DIR, REPO)} and listed the "
              f"cell in {', '.join(os.path.basename(s) for s in SCENES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
