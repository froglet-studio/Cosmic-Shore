#!/usr/bin/env python3
"""
Author the SHAPESHIFTERS in Unity, and their cell (Garrett, 2026-12-12: "lets get it fully fleshed out and into
cosmic shore ... I want a new cell in the cell selector that is 100% shapeshifters including a random kaiju the swims
around the cell").

What it writes, all of it generated and all of it checked by --check:

  the scripts' .meta files      Assets/_Scripts/Controller/Environment/FloraAndFauna/Shapeshifter/*.cs.meta, and the
                                edit-mode tests' (Assets/_Scripts/Tests/Editor/ShapeshifterTests.cs.meta)
  the shared asset              Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset (ShapeshifterLibraryAsset):
                                the library (unity_export.py), the prism a body is made of, and the species a
                                shapeshifter can be converted to (every form whose name has canonical configs)
  three prefabs                 Shapeshifter.prefab (the free one, ShapeshifterFauna), ShapeshifterMember.prefab (a
                                colony's member) - both made from the QuadFish donor as every grown creature is
                                (fauna_kit/unity_port.py), with no prism and no mesh: the body is built at run time
                                from the library - and ShapeshifterColony.prefab (the heartless anchor)
  the species data              Light Fauna Data/ShapeshifterFaunaDataSO.asset
  the canonical configs         Lifeforms/Shapeshifter Fauna <Element>.asset x 4, Lifeforms/Shapeshifter Kaiju Fauna.asset
  the cell                      Cell Configs/Shapeshifter Cell/: its own copies of the five configs (population is
                                the cell's), a spawn profile with NO flora, and the cell config
  the Cell Selector             Menu_Main's Cell.CellConfigs (CellSelectorToy reads that list and no other)

THE CELL is 100% shapeshifters: no flora, no environment, no other fauna. Its mass is the shapeshifters' own bodies
and whatever vessels lay; a shapeshifter that eats a trail grows a prism and steps up its ladder, and one that is shot
steps down. The kaiju is ONE colony (dragon, kraken or leviathan, at random, 50 to 100 crystals) that circles the cell
outside its membrane.

THE LADDER (CellPhaseThresholds) rides the standing volume of the free shapeshifters' bodies, which Cell.LiveVolume
counts (fauna bodies are volume-only), plus the trail deltas every freestyle cell uses (Docs/ECOSYSTEM.md section 18).
The kaiju swims outside the membrane, so its mass is not this cell's.

Usage:
    python3 Tools/Build/author_shapeshifter_cell.py            # write + print the table
    python3 Tools/Build/author_shapeshifter_cell.py --check    # verify, exit 1 on drift
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import author_arboretum_cell as arboretum  # noqa: E402  (shared cell visuals, YAML header, scene patch)
import author_species_shelves as shelves  # noqa: E402
import species_refs  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
assert os.path.isdir(os.path.join(REPO, "Assets")), REPO

SCRIPTS = "Assets/_Scripts/Controller/Environment/FloraAndFauna/"
SS_DIR = SCRIPTS + "Shapeshifter"
TESTS = "Assets/_Scripts/Tests/Editor/ShapeshifterTests.cs"
SO_DIR = "Assets/_SO_Assets/Shapeshifters"
LIBRARY = SO_DIR + "/ShapeshifterLibrary.bytes"
RECIPES = SO_DIR + "/ShapeshifterRecipes.bytes"
MURMURATION_FIELDS = SO_DIR + "/ShapeshifterMurmurationFields.bytes"   # fauna_kit/shapeshifter/murmuration/bake_fields.py
# the hearts of the largest (Garrett, 2026-12-13): a Giant's is an omni crystal, a Kaiju's a little cell round one
OMNI_CRYSTAL = "{fileID: 5535990081244205891, guid: 54802b89e00a0ed4281025fa5e770811, type: 3}"     # Crystal.prefab's Crystal
SEED_MEMBRANE = "{fileID: 4706187880104436496, guid: 14ec7ac4b3edad84fbda809cbd91f3a5, type: 3}"    # MembraneBase.prefab
SEED_NUCLEUS = "{fileID: 7555898194514117247, guid: a5417c1d3b5798f2864e48d67a393d44, type: 3}"     # Nucleus300.prefab
SEED_CELL_RADIUS = 120     # unity_export.py's too: every colony station's element and domain
SHAPES = SO_DIR + "/Shapeshifter Shapes.asset"
PREFABS = "Assets/_Prefabs/FloraAndFauna/"
LIFEFORMS = "Assets/_SO_Assets/Lifeforms/"
DATA = "Assets/_SO_Assets/Light Fauna Data/ShapeshifterFaunaDataSO.asset"
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Shapeshifter Cell"
MENU_SCENE = os.path.relpath(arboretum.MENU_SCENE, REPO)

DONOR = PREFABS + "QuadFish.prefab"
DONOR_DATA = "Assets/_SO_Assets/Light Fauna Data/QuadFishFaunaDataSO.asset"
DONOR_CFG = LIFEFORMS + "QuadFish Fauna {e}.asset"
HEALTH_BLOCK = "Assets/_Prefabs/Trails/HealthBlock.prefab"
SPINDLE_MATERIAL = "4f44fa5c7514a2c45b5af7f45bc51acd"      # SpindleMaterial.mat (/fauna section 4: the shared look)
# the donor's own ids (as fauna_kit/unity_port.py names them)
ROOT_GO, ROOT_TR, FAUNA_MB, SWIM = 6455206541193087406, 6455206541193087393, 4652232322436628206, 680405309579507621
BODY_TR, BODY_MF, BODY_SPINDLE = 9092437090346515695, 1812955174408973593, 7947330458120288988

CLASSES = ("ShapeshifterLibrary", "ShapeshifterGenome", "ShapeshifterColonyPose", "ShapeshifterOrbit",
           "ShapeshifterLibraryAsset", "ShapeshifterBody", "ShapeshifterFauna", "ShapeshifterMember", "ShapeshifterColony",
           "ShapeshifterFixer", "ShapeshifterKin", "ShapeshifterSerpent", "ShapeshifterTour", "ShapeshifterRecipes",
           "ShapeshifterWire", "ShapeshifterNetClock")   # S4: the form and topology on the fauna stream
ELEMENTS = ("Charge", "Mass", "Space", "Time")
ELEMENT_ID = {"Charge": 1, "Mass": 2, "Space": 3, "Time": 4}

CELL_NAME = "Shapeshifters"
PREFIX = "Shapeshifter"

# ── The population (the cell's own numbers) ─────────────────────────────────
FREE_EACH = 6                 # free shapeshifters of each element at the cell's start
# They do not breed: they grow, starve, merge and split (Garrett, 2026-12-13). A split adds one and a merge takes one away,
# so the seeder only brings a species back from nothing (floor 1: it never mints crystals the shapeshifters did not) and
# the cap bounds what splits can reach.
SEED_FLOOR = 1
CAP_EACH = 12
STANDING_DRAWS = 20000        # draws of the cell's standing volume (the ladder's baseline is their 99th percentile)
KAIJU = 1                     # one colony; the seeder brings another when the last member of this one has died
NETWORK_SYNCED = 1            # the form rides channel 16 and the kaiju's topology channel 17 (S4); StreamFlies admits both
KAIJU_CRYSTALS = (50, 100)    # the Kaiju bracket of the size ladder
HEARTBEAT = 30.0
SPACE_STRAND_WIDTH = 0.6      # a Space body's strands, a share of the genome's own (Garrett, 2026-12-13, decision 4B)
# the FIX (ShapeshifterFixer): the conversion trigger on a free shapeshifter (Docs/Studios/SHAPESHIFTERS.md section 6,
# step 4, with the vessel standing in for the artifact): a player's vessel this near, for this long, while it holds a
# real species' form, converts it
FIX_FIELDS = (("fixReach", "60"), ("fixSeconds", "2.5"), ("playersOnly", "0"), ("artifactId", "shapeshifter-fix"),
              ("senseInterval", "0.2"))
FIXER_ID = 5810342876402137711    # the fixer component's fileID in Shapeshifter.prefab
ORBIT_CLEARANCE = 1.15        # the kaiju's nearest edge, as a multiple of the membrane's radius
LOD_RADIUS = 200.0            # PrismColliderLodManager.lodRadiusMeters: prism colliders are live only this near a vessel or a shot
COLLIDER_BUDGET = 1200        # Docs/ECOSYSTEM_MASTERPLAN.md section 4
MEMBRANE_RADIUS = arboretum.MEMBRANE_RADIUS
# what a freestyle cell adds to its baseline for the mass vessels lay (Docs/ECOSYSTEM.md section 18)
TRAIL_COUNT = dict(RestlessEnter=700, RestlessExit=500, FrenzyEnter=3600, FrenzyExit=3000)
TRAIL_VOLUME = dict(RestlessEnterVolume=11200, RestlessExitVolume=8000, FrenzyEnterVolume=57600, FrenzyExitVolume=48000)


def guid(name):
    return hashlib.md5(f"cosmicshore/shapeshifter/{name}".encode()).hexdigest()


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def exists(rel):
    return os.path.exists(os.path.join(REPO, rel))


def meta_guid(rel):
    return re.search(r"guid: (\w{32})", read(rel + ".meta")).group(1)


def num(v):
    s = ("%.6f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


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
PREFAB_META = """fileFormatVersion: 2
guid: %s
PrefabImporter:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


# ── The library, read as the game reads it ──────────────────────────────────

def library():
    """The parts of ShapeshifterLibrary.bytes this script needs: each form's name, kind and prism sizes, and each
    colony's name, tier, bracket and the prisms it has at every crystal count. The layout is unity_export.py's."""
    b = open(os.path.join(REPO, LIBRARY), "rb").read()
    at = [0]

    def take(fmt):
        v = struct.unpack_from("<" + fmt, b, at[0])
        at[0] += struct.calcsize("<" + fmt)
        return v if len(v) > 1 else v[0]

    def text():
        n = take("B")
        s = b[at[0]:at[0] + n].decode()
        at[0] += n
        return s

    if b[:4] != b"SSL1":
        raise SystemExit(f"{LIBRARY}: not a shapeshifter library (run fauna_kit/shapeshifter/unity_export.py)")
    at[0] = 4
    take("H")
    strands, _cp, _rings, _trunk = take("4B")
    at[0] += strands * 2                    # sides, parent
    take("3f")
    dim = take("H")
    take("3f")
    forms = []
    for _ in range(take("H")):
        name, key = text(), text()
        kind, n, shipped = take("3B")
        take("4f")
        scales = dict(zip(ELEMENTS, take("4f")))
        prisms = []
        for _p in range(n):
            take("H")
            take("7f")
            size = take("3f")
            danger = take("B")
            prisms.append((size, danger))
        take("hf")
        take("hf")
        for _s in range(take("B")):
            take("hf")
        forms.append(dict(name=name, key=key, part=bool(kind), shipped=bool(shipped), prisms=prisms, scales=scales))
    at[0] += len(forms) * dim * 2
    colonies = []
    for _ in range(take("B")):
        key, name = text(), text()
        tier, lo, hi, hurt_to = take("4B")
        take("b")
        take("3f")
        records = []
        for _r in range(take("H")):
            _id, form = take("Hh")
            p = take("3f")
            take("4f")
            s = take("f")
            take("3f")
            take("2f")
            take("3f")
            records.append(dict(form=form, p=p, s=s))
        layouts = {}
        for c in range(hurt_to, hi + 1):
            n = take("B")
            layouts[c] = list(struct.unpack_from(f"<{n}H", b, at[0]))
            at[0] += 2 * n
        weave = {}
        if take("B"):                       # a serpent: its swell, then its S at every count (it swims along its own S)
            take("3f")
            for c in range(hurt_to, hi + 1):
                weave[c] = take("5f")[1]       # the S's sway toward the cell: the orbit leaves room for it
        colonies.append(dict(key=key, name=name, tier=tier, lo=lo, hi=hi, hurt_to=hurt_to, records=records, layouts=layouts, weave=weave))
    if at[0] != len(b):
        raise SystemExit(f"{LIBRARY}: {len(b) - at[0]} bytes left over; this reader and unity_export.py disagree")
    return forms, colonies


def volume(form, element):
    """A body's prism volume in an element: its seats' sizes at the size the library gives that element."""
    return sum(s[0] * s[1] * s[2] for s, _ in form["prisms"]) * form["scales"][element] ** 3


# ── Prefabs ─────────────────────────────────────────────────────────────────

def health_prism_id():
    t = read(HEALTH_BLOCK)
    hp = meta_guid(SCRIPTS.replace("FloraAndFauna/", "") + "HealthPrism.cs")
    m = re.search(r"--- !u!114 &(\d+)\nMonoBehaviour:\n(?:(?!--- ).*\n)*?  m_Script: \{fileID: 11500000, guid: %s" % hp, t)
    if not m:
        raise SystemExit(f"{HEALTH_BLOCK}: no HealthPrism component")
    return int(m.group(1))


def from_donor(name, script, fields, keep_data):
    """The QuadFish donor without its fins and swim driver, its body an empty skin, its script swapped in place (the
    component keeps its fileID, so a config's FaunaPrefab reference stays good)."""
    t = read(DONOR)
    health = meta_guid(HEALTH_BLOCK)
    head, *docs = re.split(r"(?m)^(?=--- !u!)", t)
    gone = set()
    for d in docs:
        m = re.match(r"--- !u!(\d+) &(-?\d+)", d)
        if m.group(1) == "1001" and f"guid: {health}" in d:
            gone.add(int(m.group(2)))
    keep = []
    for d in docs:
        m = re.match(r"--- !u!(\d+) &(-?\d+)( stripped)?", d)
        fid = int(m.group(2))
        if fid in gone or fid == SWIM:
            continue
        if m.group(3) and any(f"m_PrefabInstance: {{fileID: {g}}}" in d for g in gone):
            continue
        keep.append(d)
    t = head + "".join(keep)

    def once(pattern, repl, what):
        nonlocal t
        t, n = re.subn(pattern, repl, t, count=1)
        if n != 1:
            raise SystemExit(f"{DONOR}: {what} not found; the donor moved (update author_shapeshifter_cell.py)")

    once(r"  - component: \{fileID: %d\}\n" % SWIM, "", "the swim driver's component line")
    once(r"m_Name: QuadFish\n", f"m_Name: {name}\n", "the root's name")
    once(r"m_Name: BezierCurve\n", "m_Name: Body\n", "the body's name")
    once(r"(--- !u!4 &%d\n(?:.*\n)*?  m_LocalScale: )\{[^}]*\}" % ROOT_TR, r"\1{x: 1, y: 1, z: 1}", "the root's scale")
    once(r"(--- !u!4 &%d\n(?:.*\n)*?  m_LocalScale: )\{[^}]*\}" % BODY_TR, r"\1{x: 1, y: 1, z: 1}", "the body's scale")
    once(r"(--- !u!4 &%d\n(?:.*\n)*?  m_Children:)\n(?:  - \{fileID: -?\d+\}\n)+" % BODY_TR, r"\1 []\n", "the body's children")
    once(r"m_Mesh: \{fileID: -?\d+, guid: \w+, type: 3\}", "m_Mesh: {fileID: 0}", "the body's mesh")
    once(r"(m_Materials:\n  - \{fileID: 2100000, guid: )\w+", r"\g<1>" + SPINDLE_MATERIAL, "the body's material")
    once(r"(m_Script: \{fileID: 11500000, guid: )%s" % meta_guid(SCRIPTS + "LightFauna.cs"), r"\g<1>" + guid("script:" + script), "LightFauna's script")
    once(r"(?m)^  starvationSeconds: .*$", "  starvationSeconds: 0", "starvationSeconds")
    mine = "".join(f"  {k}: {v}\n" for k, v in fields)
    if keep_data:
        once(r"(  data: \{fileID: 11400000, guid: )\w+(, type: 2\}\n)", r"\g<1>" + guid("data") + r"\g<2>" + mine, "LightFauna.data")
    else:
        once(r"  data: \{fileID: 11400000, guid: \w+, type: 2\}\n", mine, "LightFauna.data")
    if "GlobalObjectIdHash" in t:
        raise SystemExit(f"{DONOR}: the donor carries a network rig again; a shapeshifter has none")
    return t


def body_fields():
    return [("shapes", f"{{fileID: 11400000, guid: {guid('shapes')}, type: 2}}"),
            ("body", f"{{fileID: {BODY_SPINDLE}}}"),
            ("skin", f"{{fileID: {BODY_MF}}}")]


def free_prefab():
    # spindleAuthoredEroded: the skin is made at run time, so the game's Space erosion (which rewrites prefab meshes)
    # has nothing to read; a Space shapeshifter is thinned in the decoder instead (SPACE_STRAND_WIDTH, decision 4B)
    t = from_donor("Shapeshifter", "ShapeshifterFauna", body_fields() + [
        ("bornWithPrisms", "{x: 1, y: 20}"), ("restSeconds", "{x: 20, y: 47}"), ("leastChangeSeconds", "0.8"),
        ("growthVolume", "16"), ("starveSeconds", "45"), ("mintVolume", "64"), ("kinSeconds", "4"),
        ("crowdedAt", "1.5"), ("sparseAt", "0.5"), ("mergeReach", "2"), ("moods", "1"), ("largeMoodDamping", "0.5"),
        # Garrett, 2026-12-13, items 5 and 12: a swarm merges into a colony whose recipe it holds, so the cell's free
        # shapeshifters are born in all four domains (the colonies are many-domain); see SHAPESHIFTERS.md
        ("bornInAnyDomain", "1"), ("gatherReach", "600"), ("convergeSeconds", "6"), ("colonyTiers", "7"), ("leastBigSwarm", "6"), ("shedSkeletonOnMerge", "0"),
        ("spindleAuthoredEroded", "1")], keep_data=True)
    return with_fixer(t)


def with_fixer(t):
    """The free shapeshifter carries its conversion trigger (ShapeshifterFixer) on its root, beside ShapeshifterFauna.
    Its own function so another trigger can replace it in one place."""
    line = "  - component: {fileID: %d}\n" % FAUNA_MB
    if t.count(line) != 1:
        raise SystemExit(f"{DONOR}: the root's ShapeshifterFauna component line not found; the donor moved")
    t = t.replace(line, line + "  - component: {fileID: %d}\n" % FIXER_ID)
    fields = "".join(f"  {k}: {v}\n" for k, v in FIX_FIELDS)
    return t + f"""--- !u!114 &{FIXER_ID}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {ROOT_GO}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {guid('script:ShapeshifterFixer')}, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
{fields}"""


def member_prefab():
    return from_donor("ShapeshifterMember", "ShapeshifterMember", body_fields() + [
        ("heartElement", "2"), ("leastChangeSeconds", "1.5"), ("spindleAuthoredEroded", "1")], keep_data=False)


# A colony a CELL is made for (ShapeshifterColony.Seat.cs; the cell kit's COLONIES, Docs/ECOSYSTEM.md section 72): always the
# same giant, circling outside its cell, or, with a seat radius, one of up to six inside it that never meet.
#   library key: (name, tier, crystals it is born with, how many a cell holds, seat radius, wears its seat's team, speed)
NAMED = {
    "great_volvox": ("Great Volvox", 2, (30, 30), 6, 800, 1, 30),
    "luna_moth": ("Luna Moth", 2, (20, 30), 1, 0, 0, 60),
    "siphonophore": ("Siphonophore Giant", 2, (20, 30), 1, 0, 0, 60),
    "kraken": ("Kraken Kaiju", 3, (50, 60), 1, 0, 0, 90),
}


def named_prefab(key):
    """The colony prefab, born as one colony: the Kaiju's own but for the lines a named giant states."""
    name, tier, born, _count, seat, team, speed = NAMED[key]
    t = colony_prefab().replace("m_Name: ShapeshifterColony", f"m_Name: {name.replace(' ', '')}Colony")
    for field, value in (("tier", tier), ("bornWithCrystals", f"{{x: {born[0]}, y: {born[1]}}}"), ("swimSpeed", speed),
                         ("bornAs", key), ("seatRadius", seat), ("wearsItsTeam", team)):
        t = sub1(t, rf"^  {field}:.*$", f"  {field}: {value}", name)
    return t


def named_config(key):
    name, _tier, _born, count, *_ = NAMED[key]
    t = kaiju_config(f"{name} Fauna").replace(guid("prefab:ShapeshifterColony"), guid(f"prefab:{name.replace(' ', '')}Colony"))
    for field in ("InitialSpawnCount", "PopulationSize", "MaxLivePopulation"):
        t = sub1(t, rf"^  {field}: .*$", f"  {field}: {count}", name)
    return t


def colony_prefab():
    cell_data = re.search(r"cellData: (\{[^}]*\})", read(DONOR)).group(1)
    return f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!1 &1000
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: 1001}}
  - component: {{fileID: 1002}}
  m_Layer: 0
  m_Name: ShapeshifterColony
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!4 &1001
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 1000}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: 0}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
--- !u!114 &1002
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 1000}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {guid('script:ShapeshifterColony')}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
  cellData: {cell_data}
  domain: 0
  goalUpdateInterval: 5
  goalUpdateIntervalByAggression:
  - 1
  - 0.55
  - 0.25
  goalOrbitRadius: 0
  diet: 0
  predationImmunitySeconds: 6
  starvationSeconds: 0
  stomachCapacity: -1
  shapes: {{fileID: 11400000, guid: {guid('shapes')}, type: 2}}
  memberPrefab: {{fileID: {FAUNA_MB}, guid: {guid('prefab:ShapeshifterMember')}, type: 3}}
  tier: 3
  bornWithCrystals: {{x: {KAIJU_CRYSTALS[0]}, y: {KAIJU_CRYSTALS[1]}}}
  membersBornAFrame: 2
  orbitClearance: {num(ORBIT_CLEARANCE)}
  swimSpeed: 90
  orbitTiltDegrees: {{x: 10, y: 35}}
  fallbackMembraneRadius: {num(MEMBRANE_RADIUS)}
  closeRanksSeconds: 6
  orbitRadiusRate: 40
  triggerRippleShare: 0.35
  attackStrikers: 6
  insideShare: 0.8
  kaijuLingerSeconds: 20
  growSeconds: 10
  biteSeconds: 1
  biteReach: 60
  leaveRadiusRate: 150
  leftAtMembranes: 5
  absorbSeconds: 4
  absorbReach: 300
  ripenSeconds: 90
  orbitResyncSeconds: 10
  bornAs:
  seatRadius: 0
  wearsItsTeam: 0
"""


# ── Assets ──────────────────────────────────────────────────────────────────

def species_rows(forms):
    """Every form whose name has canonical configs: the fauna a shapeshifter can be converted to."""
    rows = []
    for f in forms:
        if f["part"]:
            continue
        refs = {e: LIFEFORMS + f"{f['name']} Fauna {e}.asset" for e in ELEMENTS}
        have = {e: p for e, p in refs.items() if exists(p) and exists(p + ".meta") and not p.startswith(LIFEFORMS + "Shapeshifter ")}
        if have:
            rows.append((f["name"], {e: meta_guid(p) for e, p in have.items()}))
    return rows


RAGDOLL_STIFFNESS = 0.5    # the vertex-turns lab page's chain, the one Garrett picked
BENDS_A_FRAME = 10         # chain steps a frame, all shapeshifters together (about 0.2 ms each)
BEND_REACH = 700           # farther from the camera than this a body turns rigidly
# Garrett, 2026-12-17: a swarm "swims as a mimic of a bigger form ... then combines into it" (ShapeshifterMimic)
MIMIC_STEPS_A_SECOND = 20  # murmuration steps a second (its speeds and its 240-step swim cycle are in steps)
MIMIC_SECONDS = 16         # how long a swarm holds the colony's shape before it becomes it (the lab: shape in 120-240 steps)
# Garrett, 2026-12-17: "the ecology test was great" (ShapeshifterEcology; only in a cell that grows flora)
ECOLOGY_TARGET = 0.5       # flora stock held, a share of the cell's Frenzy volume (the lab's target)
ECOLOGY_STEPS_A_SECOND = 20  # the lab's controller steps a game second (its time constants were learned in steps)


def shapes_asset(forms):
    # named, not referenced: a cell with a shapeshifter in it would else load every creature (species_refs.py)
    def ref(name, e, g):
        config = f"{name} Fauna {e}"
        shelf = shelves.shelf_for(read(LIFEFORMS + config + ".asset"), prefabs) if g else ""
        return species_refs.fields("      ", shelf, config, g) if g else species_refs.empty("      ")
    prefabs = shelves.prefab_names(REPO)
    rows = "".join(f"  - Form: {name}\n" + "".join(f"    {e}:\n{ref(name, e, g.get(e))}" for e in ELEMENTS)
                   for name, g in species_rows(forms))
    return arboretum.HEADER % (guid("script:ShapeshifterLibraryAsset"), "Shapeshifter Shapes") + (
        f"  library: {{fileID: 4900000, guid: {meta_guid(LIBRARY)}, type: 3}}\n"
        f"  prism: {{fileID: {health_prism_id()}, guid: {meta_guid(HEALTH_BLOCK)}, type: 3}}\n"
        "  decodesAFrame: 8\n"
        # Garrett, 2026-12-17: "the ragdoll chain is perfect for the shapeshifters" (ShapeshifterRagdoll)
        f"  ragdollTurns: 1\n  ragdollStiffness: {RAGDOLL_STIFFNESS}\n  bendsAFrame: {BENDS_A_FRAME}\n  bendReach: {BEND_REACH}\n"
        f"  murmurationFields: {{fileID: 4900000, guid: {meta_guid(MURMURATION_FIELDS)}, type: 3}}\n"
        f"  mimicMurmuration: 1\n  mimicStepsPerSecond: {MIMIC_STEPS_A_SECOND}\n  mimicSeconds: {MIMIC_SECONDS}\n"
        f"  ecology: 1\n  ecologyTarget: {ECOLOGY_TARGET}\n  ecologyStepsPerSecond: {ECOLOGY_STEPS_A_SECOND}\n  ecologyTuned20261224: 1\n"
        f"  spaceStrandWidth: {SPACE_STRAND_WIDTH}\n"
        f"  recipes: {{fileID: 4900000, guid: {meta_guid(RECIPES)}, type: 3}}\n"
        f"  colonyConfig: {{fileID: 11400000, guid: {guid('config:kaiju')}, type: 2}}\n"
        "  freeConfigs:\n" + "".join(f"  - {{fileID: 11400000, guid: {guid('config:' + e)}, type: 2}}\n" for e in ELEMENTS) +
        f"  omniCrystal: {OMNI_CRYSTAL}\n  seedMembrane: {SEED_MEMBRANE}\n  seedNucleus: {SEED_NUCLEUS}\n"
        f"  seedCellRadius: {SEED_CELL_RADIUS}\n" +
        "  species:" + ("\n" + rows if rows else " []\n"))


def data_asset():
    t = read(DONOR_DATA)
    t = re.sub(r"m_Name: .*", "m_Name: ShapeshifterFaunaDataSO", t, count=1)
    # a drifter: slower than the fish it is made from, with the same senses
    for field, value in (("minSpeed", 8.0), ("maxSpeed", 18.0)):
        t, n = re.subn(r"(?m)^(  %s: ).*$" % field, r"\g<1>" + num(value), t, count=1)
        if n != 1:
            raise SystemExit(f"{DONOR_DATA}: no {field}")
    return t


def sub1(text, pat, rep, what):
    out, n = re.subn(pat, rep, text, count=1, flags=re.M)
    if n != 1:
        raise SystemExit(f"{what}: no line for {pat}")
    return out


def network_synced(t, name, synced=True):
    """The stream opt-in (Docs/ECOSYSTEM_NETWORK_SYNC.md §5) is OURS to state, never the donor's: QuadFish is opted in
    since the fauna stream (ECOLOGY_SYNC_PLAN S2), and a shapeshifter may fly on the stream only once its form rides
    channel 16 and FaunaNetworkSync.StreamFlies admits its class (S4). Set, or inserted after SpawnProbability.
    The canonical Lifeforms configs are opted in too: Shapeshifter Shapes.asset names them (colonyConfig, freeConfigs),
    and a colony a swarm merges into, a budded daughter and a member that goes free are born under them
    (ShapeshifterFauna.MergeIntoColony, ShapeshifterColony.Bud and GoFree), so without the opt-in a guest would see the
    swarm die and no colony. synced=False writes a config with no opt-in line at all (kept for a config nothing spawns)."""
    if not synced:
        return re.sub(r"(?m)^  NetworkSynced: .*\n", "", t)
    if re.search(r"(?m)^  NetworkSynced: ", t):
        return sub1(t, r"^  NetworkSynced: .*$", f"  NetworkSynced: {NETWORK_SYNCED}", name)
    return sub1(t, r"^(  SpawnProbability: .*)$", rf"\g<1>\n  NetworkSynced: {NETWORK_SYNCED}", name)


def free_config(e, name, population, synced=True):
    t = read(DONOR_CFG.format(e=e))
    t = re.sub(r"m_Name: .*", f"m_Name: {name}", t, count=1)
    t = sub1(t, r"(FaunaPrefab: \{fileID: )\d+(, guid: )\w+", rf"\g<1>{FAUNA_MB}\g<2>{guid('prefab:Shapeshifter')}", name)
    for key, val in (("InitialSpawnCount", population), ("PopulationSize", SEED_FLOOR), ("MaxLivePopulation", CAP_EACH),
                     ("FeedsPerOffspring", 0)):      # a shapeshifter does not breed: it grows, merges and splits
        t = sub1(t, rf"^  {key}: .*$", f"  {key}: {val}", name)
    t = sub1(t, r"^  Element: .*$", f"  Element: {ELEMENT_ID[e]}", name)
    # No body scale here: a shapeshifter's size is its FORM's, in its element (the library's element scales, applied
    # by ShapeshifterFauna every frame), so the donor's own is taken out and the prefab's 1 stands under it.
    t = re.sub(r"(?m)^    (BaseBodyScale|HeartWorldScale): .*\n", "", t)
    if not re.search(r"(?m)^  Variant:\n    \w", t):
        t = sub1(t, r"^  Variant:\n", "  Variant:\n    Enabled: 0\n", name)
    return network_synced(t, name, synced)


def kaiju_config(name, synced=True):
    # one config, every element: SpreadElements with an empty palette rolls the element at each birth and applies
    # this config's own block to it, so the kaiju is a random colony AND a random element
    t = read(DONOR_CFG.format(e="Time"))
    t = re.sub(r"m_Name: .*", f"m_Name: {name}", t, count=1)
    t = sub1(t, r"(FaunaPrefab: \{fileID: )\d+(, guid: )\w+", rf"\g<1>1002\g<2>{guid('prefab:ShapeshifterColony')}", name)
    for key, val in (("InitialSpawnCount", KAIJU), ("PopulationSize", KAIJU), ("MaxLivePopulation", KAIJU), ("FeedsPerOffspring", 0)):
        t = sub1(t, rf"^  {key}: .*$", f"  {key}: {val}", name)
    if re.search(r"(?m)^  SpreadElements: ", t):
        t = sub1(t, r"^  SpreadElements: .*$", "  SpreadElements: 1", name)
    else:
        t = sub1(t, r"^(  Element: .*)$", r"\g<1>\n  SpreadElements: 1", name)
    return network_synced(t, name, synced)


def cell_name(e=None):
    return f"{PREFIX} Cell {e} Config Data" if e else f"{PREFIX} Cell Kaiju Config Data"


def standing(forms):
    """What the cell holds when every free shapeshifter is alive. A shapeshifter's volume is a STATE, not a number: a
    newborn is a body of 1 to 20 prisms at random (ShapeshifterFauna.Build: the count uniform, then a body of that
    count uniform), each body is its species' own size in its element, and it drifts. So the standing volume is a
    distribution, drawn here as the game draws it (a fixed seed: the same table every run): its mean, its median, the
    level it is under 99 times in 100 (the ladder's baseline), and the impossible worst (every one the largest body)."""
    import random
    by_count = {}
    for f in forms:
        if not f["part"]:
            by_count.setdefault(len(f["prisms"]), []).append(f)
    counts = sorted(by_count)
    rng = random.Random(20261212)
    draws = []
    for _ in range(STANDING_DRAWS):
        v = 0.0
        for e in ELEMENTS:
            for _k in range(FREE_EACH):
                v += volume(rng.choice(by_count[rng.choice(counts)]), e)
        draws.append(v)
    draws.sort()
    out = dict(prisms=FREE_EACH * len(ELEMENTS) * sum(counts) / len(counts), creatures=FREE_EACH * len(ELEMENTS),
               volume=sum(draws) / len(draws), median=draws[len(draws) // 2], p99=draws[int(len(draws) * 0.99)],
               worst_prisms=FREE_EACH * len(ELEMENTS) * max(counts),
               worst_volume=FREE_EACH * sum(max(volume(f, e) for fs in by_count.values() for f in fs) for e in ELEMENTS))
    return out


def kaiju_table(forms, colonies):
    rows = []
    for c in colonies:
        if c["tier"] != 3:
            continue
        for n in (max(c["lo"], KAIJU_CRYSTALS[0]), min(c["hi"], KAIJU_CRYSTALS[1])):
            recs = [c["records"][i] for i in c["layouts"][n]]
            prisms = sum(len(forms[r["form"]]["prisms"]) for r in recs)
            half = max(abs(r["p"][0]) for r in recs) + c["weave"].get(n, 0.0)   # a serpent's S is in its path, not its stations
            length = max(-r["p"][2] for r in recs)
            # the most prisms of this body inside one LOD bubble: members whose station is within the radius of a point
            # on the body (a vessel beside it), at the densest such point
            best = 0
            for a in recs:
                near = sum(len(forms[b["form"]]["prisms"]) for b in recs
                           if sum((a["p"][k] - b["p"][k]) ** 2 for k in range(3)) <= LOD_RADIUS ** 2)
                best = max(best, near)
            rows.append(dict(name=c["name"], crystals=n, prisms=prisms, half=half, length=length, bubble=best))
    return rows


def ladder(st):
    L = dict(TRAIL_COUNT)
    # The baseline is the level the shapeshifters' own bodies stay under 99 times in 100, so the cell does not turn
    # Restless because a few of them drifted into large forms; what a vessel lays is counted on top of it.
    base = arboretum.round_to(st["p99"], 1000)
    L.update({k: base + v for k, v in TRAIL_VOLUME.items()})
    return L


def profile_asset():
    name = f"{PREFIX} Cell Spawn Profile"
    faunas = "".join(f"  - {{fileID: 11400000, guid: {guid('cell:' + cell_name(e))}, type: 2}}\n" for e in ELEMENTS)
    faunas += f"  - {{fileID: 11400000, guid: {guid('cell:' + cell_name())}, type: 2}}\n"
    # FaunaFoodFloor 0: there is no flora to wait for; the cell IS its shapeshifters and they are seeded at once.
    return arboretum.HEADER % (arboretum.SCRIPT["profile"], name) + (
        "  FloraExcludeLocalDomain: 0\n"
        "  FloraSpawnVolumeCeiling: 12000\n"
        "  FloraInitialDelaySeconds: 0\n"
        "  FloraSpawnIntervalSeconds: 0\n"
        "  FloraPopulationScale: 1\n"
        "  FloraPlantBudgetScale: 1\n"
        "  SupportedFloras: []\n"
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


def cell_asset(st):
    name = f"{PREFIX} Cell Config"
    L = ladder(st)
    m, n, c, mod = arboretum.MEMBRANE, arboretum.NUCLEUS, arboretum.CYTOPLASM, arboretum.MODIFIER
    return arboretum.HEADER % (arboretum.SCRIPT["cell"], name) + (
        f"  CellName: {CELL_NAME}\n"
        "  Description: Nothing here is one thing for long. Shapeshifters drift from body to body,\n"
        "    grow on what they eat and shrink when they are hurt, and a kaiju circles the cell\n"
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


def emit(forms, st):
    """{repo path: text} for everything but the scene."""
    out = {SS_DIR + ".meta": arboretum.FOLDER_META % guid("folder:scripts")}
    for c in CLASSES:
        out[f"{SS_DIR}/{c}.cs.meta"] = SCRIPT_META % guid("script:" + c)
    out[TESTS + ".meta"] = SCRIPT_META % guid("script:ShapeshifterTests")
    out[SHAPES] = shapes_asset(forms)
    out[SHAPES + ".meta"] = arboretum.META % guid("shapes")
    out[DATA] = data_asset()
    out[DATA + ".meta"] = re.sub(r"guid: \w{32}", "guid: " + guid("data"), read(DONOR_DATA + ".meta"), count=1)
    for name, text in (("Shapeshifter", free_prefab()), ("ShapeshifterMember", member_prefab()), ("ShapeshifterColony", colony_prefab())):
        out[f"{PREFABS}{name}.prefab"] = text
        out[f"{PREFABS}{name}.prefab.meta"] = PREFAB_META % guid("prefab:" + name)
    for e in ELEMENTS:
        n = f"Shapeshifter Fauna {e}"
        out[f"{LIFEFORMS}{n}.asset"] = free_config(e, n, FREE_EACH)
        out[f"{LIFEFORMS}{n}.asset.meta"] = arboretum.META % guid("config:" + e)
        n = cell_name(e)
        out[f"{CELL_DIR}/{n}.asset"] = free_config(e, n, FREE_EACH)
        out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    n = "Shapeshifter Kaiju Fauna"
    out[f"{LIFEFORMS}{n}.asset"] = kaiju_config(n)
    out[f"{LIFEFORMS}{n}.asset.meta"] = arboretum.META % guid("config:kaiju")
    for key, (named, *_rest) in NAMED.items():
        file = named.replace(" ", "") + "Colony"
        out[f"{PREFABS}{file}.prefab"] = named_prefab(key)
        out[f"{PREFABS}{file}.prefab.meta"] = PREFAB_META % guid("prefab:" + file)
        out[f"{LIFEFORMS}{named} Fauna.asset"] = named_config(key)
        out[f"{LIFEFORMS}{named} Fauna.asset.meta"] = arboretum.META % guid("config:named:" + key)
    n = cell_name()
    out[f"{CELL_DIR}/{n}.asset"] = kaiju_config(n)
    out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    out[CELL_DIR + ".meta"] = arboretum.FOLDER_META % guid("cell:folder")
    for n, text in ((f"{PREFIX} Cell Spawn Profile", profile_asset()), (f"{PREFIX} Cell Config", cell_asset(st))):
        out[f"{CELL_DIR}/{n}.asset"] = text
        out[f"{CELL_DIR}/{n}.asset.meta"] = arboretum.META % guid("cell:" + n)
    return out


# ── What can be held without the editor ─────────────────────────────────────

def serialized_fields(cls):
    """A class's own serialized field names (a [SerializeField] or public field), read from its source."""
    src = "".join(open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(REPO, SS_DIR, f"{cls}*.cs")))
                  if os.path.basename(p)[len(cls)] == ".")     # the class and its partials (ShapeshifterColony.Seat.cs)
    src = re.sub(r"\[Tooltip\((?:[^()]|\([^()]*\))*\)\]", "", src, flags=re.S)
    names = set(re.findall(r"\[SerializeField[^\]]*\]\s*(?:\[[^\]]*\]\s*)*[\w<>\[\], .]+?\s+(\w+)\s*(?:=|;)", src))
    return names


def verify(out, forms, colonies, st):
    problems = []
    # 1. every guid a generated file names has exactly one owner
    owners = {}
    for path, text in out.items():
        if path.endswith(".meta"):
            owners.setdefault(re.search(r"guid: (\w{32})", text).group(1), []).append(path)
    for g, ps in owners.items():
        if len(ps) > 1:
            problems.append(f"guid {g} is given to {len(ps)} files: {', '.join(ps)}")
    owners.setdefault(meta_guid(LIBRARY), [LIBRARY + ".meta"])   # the library is unity_export.py's, written beside these
    owners.setdefault(meta_guid(RECIPES), [RECIPES + ".meta"])   # and so is the recipe table
    owners.setdefault(meta_guid(MURMURATION_FIELDS), [MURMURATION_FIELDS + ".meta"])   # and the murmuration bank
    known = set(owners)
    # every .meta the repository tracks (the index, so a sparse checkout sees them all), read once
    tracked = {}
    for line in os.popen(f"cd '{REPO}' && git grep --cached -h -o -E '^guid: [0-9a-f]{{32}}' -- '*.meta' 2>/dev/null"):
        g = line.split()[-1]
        tracked[g] = tracked.get(g, 0) + 1
    for path, text in out.items():
        if path.endswith(".meta"):
            continue
        for g in set(re.findall(r"guid: (\w{32})", text)):
            if g in known or g.strip("0") == "":
                continue
            if tracked.get(g, 0) != 1:
                problems.append(f"{path}: guid {g} has {tracked.get(g, 0)} owners in the repository")
    for g in known:
        if tracked.get(g, 0) > 1 or (tracked.get(g, 0) == 1 and not any(exists(p) for p in owners[g])):
            problems.append(f"guid {g} ({owners[g][0]}) is already another file's in the repository")
    # 2. the prefabs: no reference to a document that was removed, no key stated twice in a component, and every
    #    field authored on a shapeshifter component is a field of its class
    for name, cls in (("Shapeshifter", "ShapeshifterFauna"), ("ShapeshifterMember", "ShapeshifterMember"), ("ShapeshifterColony", "ShapeshifterColony"),
                      *((n.replace(" ", "") + "Colony", "ShapeshifterColony") for n, *_ in NAMED.values())):
        t = out[f"{PREFABS}{name}.prefab"]
        ids = set(int(i) for i in re.findall(r"(?m)^--- !u!\d+ &(-?\d+)", t))
        for ref in set(int(i) for i in re.findall(r"\{fileID: (-?\d+)\}", t)):
            if ref and ref not in ids:
                problems.append(f"{name}.prefab: a reference to fileID {ref}, which the prefab does not hold")
        doc = next(d for d in re.split(r"(?m)^(?=--- !u!)", t) if f"guid: {guid('script:' + cls)}" in d)
        keys = re.findall(r"(?m)^  (\w+):", doc.split("m_EditorClassIdentifier:", 1)[1])
        for k in set(keys):
            if keys.count(k) > 1:
                problems.append(f"{name}.prefab: the component states '{k}' {keys.count(k)} times")
        own = serialized_fields(cls)
        for k in ("shapes", "body", "skin", "memberPrefab", "tier", "bornWithCrystals", "bornWithPrisms", "restSeconds",
                  "growthVolume", "heartElement", "orbitClearance", "swimSpeed", "closeRanksSeconds", "membersBornAFrame",
                  "orbitTiltDegrees", "fallbackMembraneRadius", "orbitRadiusRate", "leastChangeSeconds",
                  "starveSeconds", "mintVolume", "kinSeconds", "crowdedAt", "sparseAt", "mergeReach", "moods",
                  "largeMoodDamping", "triggerRippleShare", "attackStrikers"):
            if k in keys and k not in own:
                problems.append(f"{name}.prefab: '{k}' is authored and {cls} has no such serialized field")
        for k in own:
            if k not in keys:
                problems.append(f"{name}.prefab: {cls}.{k} is not authored (it would take its C# initializer silently)")
        if cls != "ShapeshifterColony":
            if "m_Mesh: {fileID: 0}" not in t or f"guid: {SPINDLE_MATERIAL}" not in t:
                problems.append(f"{name}.prefab: the body is not an empty skin on the shared spindle material")
            if re.search(r"guid: %s" % meta_guid(HEALTH_BLOCK), t):
                problems.append(f"{name}.prefab: a donor fin is still in it")
            if "starvationSeconds: 0" not in t:
                problems.append(f"{name}.prefab: it starves (there is no flora in its cell)")
    # the fixer: on the free shapeshifter's root, every field of its class authored, nothing else
    doc = next((d for d in re.split(r"(?m)^(?=--- !u!)", out[f"{PREFABS}Shapeshifter.prefab"])
                if f"guid: {guid('script:ShapeshifterFixer')}" in d), None)
    if doc is None or f"m_GameObject: {{fileID: {ROOT_GO}}}" not in doc:
        problems.append("Shapeshifter.prefab: no ShapeshifterFixer on its root (nothing would convert a shapeshifter)")
    else:
        keys = set(re.findall(r"(?m)^  (\w+):", doc.split("m_EditorClassIdentifier:", 1)[1]))
        own = serialized_fields("ShapeshifterFixer")
        if keys != own:
            problems.append(f"Shapeshifter.prefab: ShapeshifterFixer authors {sorted(keys)}, its class has {sorted(own)}")
    if "  data:" in out[f"{PREFABS}ShapeshifterMember.prefab"]:
        problems.append("ShapeshifterMember.prefab: LightFauna's data key is still on a component that is not a LightFauna")
    own = serialized_fields("ShapeshifterLibraryAsset")
    for k in re.findall(r"(?m)^  (\w+):", out[SHAPES].split("m_EditorClassIdentifier:", 1)[1]):
        if k not in own:
            problems.append(f"Shapeshifter Shapes.asset: '{k}' is authored and ShapeshifterLibraryAsset has no such serialized field")
    # 3. the library holds what the cell needs
    counts = {len(f["prisms"]) for f in forms if not f["part"]}
    if counts != set(range(1, 21)):
        problems.append(f"the library has no body for {sorted(set(range(1, 21)) - counts)} prisms")
    kaiju = [c for c in colonies if c["tier"] == 3]
    if len(kaiju) < 2:
        problems.append(f"{len(kaiju)} kaiju colonies: 'a random kaiju' needs a choice")
    for c in kaiju:
        if c["hi"] < KAIJU_CRYSTALS[0] or c["lo"] > KAIJU_CRYSTALS[1]:
            problems.append(f"{c['name']} cannot be born with {KAIJU_CRYSTALS[0]} to {KAIJU_CRYSTALS[1]} crystals")
    # 4. the ladder
    L = ladder(st)
    if not (L["RestlessExitVolume"] < L["RestlessEnterVolume"] < L["FrenzyExitVolume"] < L["FrenzyEnterVolume"]):
        problems.append("the volume ladder is not ordered")
    if L["RestlessEnterVolume"] <= st["p99"]:
        problems.append("the shapeshifters' own bodies reach Restless with no trail laid more than 1 time in 100")
    # 5. colliders (the hard gate): hearts are always on; prism colliders are live only inside a vessel's LOD bubble
    hearts = 2 * (CAP_EACH * len(ELEMENTS) + KAIJU * KAIJU_CRYSTALS[1])
    bubble = max(r["bubble"] for r in kaiju_table(forms, colonies))
    free_near = 4 * 20          # four of the largest free bodies beside one vessel
    if hearts + bubble + free_near > COLLIDER_BUDGET:
        problems.append(f"{hearts} heart colliders + {bubble} kaiju prisms + {free_near} free prisms in one LOD bubble exceed {COLLIDER_BUDGET}")
    # 6. the kaiju stays outside the membrane
    for r in kaiju_table(forms, colonies):
        if MEMBRANE_RADIUS * ORBIT_CLEARANCE <= MEMBRANE_RADIUS:
            problems.append("the kaiju's clearance puts it inside the membrane")
    for f in forms:
        s = f["scales"]
        if min(s.values()) <= 0 or (not f["part"] and s["Space"] < s["Mass"]):
            problems.append(f"{f['name']}: its element sizes are not the element law's ({s})")
    return problems


def listed():
    return guid(f"cell:{PREFIX} Cell Config") in read(MENU_SCENE)


def report(forms, colonies, st):
    L = ladder(st)
    bodies = [f for f in forms if not f["part"]]
    print(f"\n{CELL_NAME}: {st['creatures']} free shapeshifters ({FREE_EACH} of each element) and {KAIJU} kaiju; no flora, no environment")
    print(f"  library: {len(bodies)} bodies (1 to 20 prisms), {len(forms) - len(bodies)} colony parts, {len(colonies)} colonies")
    for e in ELEMENTS:
        ss = sorted(f["scales"][e] for f in bodies)
        print(f"  {e:<6} body size: {num(ss[0])} to {num(ss[-1])} x the Time-space body (median {num(ss[len(ss) // 2])}), from each species' own element law")
    print(f"  free bodies: {st['prisms']:.0f} prisms expected ({st['worst_prisms']} at most); standing volume median {st['median']:,.0f}, mean {st['volume']:,.0f}, "
          f"under {st['p99']:,.0f} 99 times in 100 (the ladder's baseline); every one the largest body of its element: {st['worst_volume']:,.0f}")
    print("  kaiju                  crystals  prisms  length  half-width  orbit radius  prisms in one 200 u bubble")
    for r in kaiju_table(forms, colonies):
        radius = max(MEMBRANE_RADIUS * ORBIT_CLEARANCE + r["half"], r["length"] / (2 * 3.14159265 * 0.85))
        print(f"    {r['name']:<20} {r['crystals']:>8}  {r['prisms']:>6}  {r['length']:>6.0f}  {r['half']:>10.0f}  {radius:>12.0f}  {r['bubble']:>6}")
    hearts = 2 * (CAP_EACH * len(ELEMENTS) + KAIJU * KAIJU_CRYSTALS[1])
    print(f"  colliders: {hearts} always on (hearts, two each, at {KAIJU_CRYSTALS[1]} crystals); prisms are live only within "
          f"{LOD_RADIUS:.0f} u of a vessel or a shot (PrismColliderLodManager). Budget {COLLIDER_BUDGET}.")
    print(f"    with the LOD switched off the cell would hold {st['worst_prisms'] + max(r['prisms'] for r in kaiju_table(forms, colonies)) + hearts:,} colliders at worst")
    print("  convertible species: " + (", ".join(n for n, _ in species_rows(forms)) or "none"))
    print("  ladder: " + ", ".join(f"{k} {v:,}" for k, v in L.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    forms, colonies = library()
    st = standing(forms)
    report(forms, colonies, st)
    out = emit(forms, st)
    problems = verify(out, forms, colonies, st)
    if args.check:
        drift = [p for p, text in out.items() if not exists(p) or read(p) != text]
        if not listed():
            drift.append(f"{MENU_SCENE} (Cell.CellConfigs)")
        if drift or problems:
            print("\nFAIL")
            for p in problems:
                print("  - " + p)
            for d in drift:
                print("  - differs from what this script authors: " + d)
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
    print(f"\nwrote {len(out)} files, {shelves.run(REPO, False)} species shelves")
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
