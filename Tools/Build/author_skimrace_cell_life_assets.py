#!/usr/bin/env python3
"""
Authors Skim Race's living cells: one cell config per intensity, each with the cell's own plants and creatures round
the ribbon as it is laid today (SKIMRACE.md section 5c). Deterministic and idempotent on arcade_mode_lib: every minted
guid is md5("CosmicShore/<stable name>"), the whole result is validated in memory before a byte is written, and
--check diffs every file.

    python3 Tools/Build/author_skimrace_cell_life_assets.py [--check]

WHAT IT IS (Bidipta, 2026-12-26, plan page "Skim Race cell life plan"): "Dont change the track for now, keep the old
track layouts, just add environmental stuffs, maybe get inspired from slingshot environment, and general lavalamp cells
and floras and faunas. No need of making planets and stars as this is our hypersea cell, make sure we dont violate our
lexicon rules." And, on the plan: "Keep the ruins too" (the I4 garden ruins stay as they are).

So the tracks, the crystal anchors, the rings and the I4 ruins are untouched. What changes is the cell each intensity
flies in, the way Thresher Time's four cells were made (author_thresher_time_assets.py):

  * Four cell configs, copied from the Skim Race Cell Config (never edited: other generators read it as a donor), each
    naming its own spawn profile, the prepared ground SpawnableSkimRaceLifeformSites at its own EnvironmentIntensity
    (which since 2026-12-27 also lays the prism set pieces of SkimRaceSetPieces, section 5d, from SpawnablePrism),
    and the cell kit's kelp membrane, minnow motes in streams and the murk sky (Docs/CELL_PARTS.md; no starfield, river,
    hearth or spiral sky, because a race cell is open sea, where stars are not seen).
  * Plants are the shared species most cells already grow (Assets/_SO_Assets/Lifeforms, the Time variants, because Skim
    Race is the Squirrel's Time game), copied with this cell's counts. They take the prepared sites
    (SkimRaceLifeformSites), so none roots in the clear lane. They do not seed children of their own here
    (GrowthPerOffspring 0, the seed floor is their only source): a child is planted at a random point near its parent
    and pulled into the species' band, which can be the lane. The cell's seeder replants a grazed plant at a site.
  * Creatures: today's two grazers stay on every rung (they clean the race's trail prisms), unchanged at I2-I4; I3 adds
    a shark, I4 two sharks and a piranha school (Thresher Time's donors). Live caps on I4 stay at Thresher Time's 25.
  * I1 is half as crowded (Bidipta, 2026-12-29: "Intensity 1 in any time game is for introducing the player to the vessel
    rather than facing chalenges to win"): 5 plants, not 10, and its own copies of the two grazers at half the counts and
    live caps, all kept 250 u off the track (SkimRaceLifeformSites). Its set pieces are halved in SkimRaceSetPieces.
  * From I2 the set pieces are choices (section 5e), so the prepared ground also carries a copy of the scene's ring
    anchors: which face the next ring stands on decides which face a live roof hangs over.
  * The scene's Cell becomes IntensityWise over the four configs. Nothing else in the scene changes.

The ecology law holds by construction: plants roll Jade, Ruby or Gold, creatures take the cell's controlling domain,
both grow in and wither out, and every population is held by consumption and starvation.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402
import skimrace_track_fingerprint as track_facts  # noqa: E402

ROOT = lib.ROOT
guid = lib.guid

# ── Paths ────────────────────────────────────────────────────────────────────
SKIM_DIR = "Assets/_SO_Assets/Cell Configs/Skim Race Cell"
OWN_DIR = "Assets/_SO_Assets/Cell Configs/Skim Race Cell Life"
# The plant and creature copies are species of their own, so they sit with the shared lifeforms, not in a cell's folder:
# the species catalog lets a branch's new species wait to be listed (author_ecology_species_catalog.py --wait), and
# names one species per marker from "Skim Race Tendril Flora " for all four rungs.
LIFE_DIR = "Assets/_SO_Assets/Lifeforms/Skim Race Cell Life"
SCENE = "Assets/_Scenes/Multiplayer Scenes/MinigameSkimRace.unity"
TRACK_PREFAB = "Assets/_Prefabs/Environment/Spawners/SkimRaceWaypointTrack.prefab"
SITES_PREFAB = "Assets/_Prefabs/Spawnables/SpawnableSkimRaceLifeformSites.prefab"
SCRIPTS = {
    "SkimRaceLifeformSites": "Assets/_Scripts/Controller/Arcade/SkimRaceLifeformSites.cs",
    "SpawnableSkimRaceLifeformSites": "Assets/_Scripts/Controller/Environment/MiniGameObjects/SpawnableSkimRaceLifeformSites.cs",
    "SkimRaceLifeformSitesTests": "Assets/_Scripts/Tests/Editor/SkimRaceLifeformSitesTests.cs",
    # The set pieces the prepared ground also lays (SKIMRACE.md section 5d, 2026-12-27).
    "SkimRaceSetPieces": "Assets/_Scripts/Controller/Arcade/SkimRaceSetPieces.cs",
    "SkimRaceSetPieceShapes": "Assets/_Scripts/Controller/Arcade/SkimRaceSetPieceShapes.cs",
    # The pieces that ask the pilot a question (section 5e, 2026-12-29).
    "SkimRaceSetPieceChoices": "Assets/_Scripts/Controller/Arcade/SkimRaceSetPieceChoices.cs",
    "SkimRaceSetPiecesTests": "Assets/_Scripts/Tests/Editor/SkimRaceSetPiecesTests.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPTS}
G_SITES_PREFAB = guid("prefab/SpawnableSkimRaceLifeformSites")

# ── What the configs point at (read off the repo, never invented) ────────────
SKIM_CELL = f"{SKIM_DIR}/Skim Race Cell Config.asset"
SKIM_PROFILE = f"{SKIM_DIR}/Skim Race Spawn Profile.asset"
EXISTING = {
    "SkimRaceCell": lib.existing_guid(SKIM_CELL),
    "SkimRaceProfile": lib.existing_guid(SKIM_PROFILE),
    "Tadpole": lib.existing_guid(f"{SKIM_DIR}/Skim Race Tadpole Fauna Config Data.asset"),
    "Brittlestar": lib.existing_guid(f"{SKIM_DIR}/Skim Race Brittlestar Fauna Config Data.asset"),
    "Track": lib.existing_guid(TRACK_PREFAB),
    "CapsuleMembrane": lib.existing_guid("Assets/_Prefabs/Environment/CapsuleMembrane.prefab"),
    "StandardCytoplasm": lib.CELL_VISUALS["CytoplasmPrefab"],
    "MembraneKelp": lib.existing_guid("Assets/_Prefabs/Environment/CellParts/Membrane Kelp.prefab"),
    "CytoplasmMinnowStreams": lib.existing_guid("Assets/_Prefabs/Environment/CellParts/Cytoplasm Minnow streams.prefab"),
    "SkyMurk": lib.existing_guid("Assets/_Graphics/Skyboxes/CellParts/Sky Murk.mat"),
    # The prism the set pieces are built from: the one the garden ruins and the authored worlds use.
    "SpawnablePrism": lib.existing_guid("Assets/_Prefabs/Trails/SpawnablePrism.prefab"),
}
# The cell kit's part prefabs keep their root GameObject and their component at fixed ids (cell_parts.IDS).
PART_GO, PART_COMPONENT = 4210000000000001, 4210000000000003
PRISM_COMPONENT = 4563009547826722997   # Prism on SpawnablePrism.prefab
TRACK_COMPONENT = 919132148000000003   # SpawnableWaypointTrack on SkimRaceWaypointTrack.prefab
SITES_IDS = (5512260000000001, 5512260000000002, 5512260000000003)   # the sites prefab's GameObject, Transform, script

FLORA_SOURCES = {sp: f"Assets/_SO_Assets/Lifeforms/{sp} Flora Time.asset"
                 for sp in ("Tendril", "Anemone", "Radiolarian", "Fiddlehead", "Clover", "GlowThreads")}
FAUNA_SOURCES = {
    "Shark": "Assets/_SO_Assets/Cell Configs/Garland Cell/Garland Shark Fauna Config Data.asset",
    "Piranha": "Assets/_SO_Assets/Cell Configs/Scarab Scramble Cell/Scarab Scramble Piranha Fauna Config Data.asset",
    "Tadpole": f"{SKIM_DIR}/Skim Race Tadpole Fauna Config Data.asset",
    "Brittlestar": f"{SKIM_DIR}/Skim Race Brittlestar Fauna Config Data.asset",
}

# Where each species roots (FloraSiteKind): beds, except the glow threads, which hang from the baskets.
BED, BASKET = 1, 4
SITE = {"Tendril": BED, "Anemone": BED, "Radiolarian": BED, "Fiddlehead": BED, "Clover": BED, "GlowThreads": BASKET}
# Each plant's live-prism budget here. Yash, 2026-12-28: "the flora shapes and colours look bad, make them bigger and
# brighter". The first budgets (FIRST_BUDGET) cut five of the six species short of their drawn form (the glow threads
# hung a ninth of their length). Tendril, Fiddlehead and Clover now grow whole; the three heaviest grow about half
# (their own budgets are 640, 1,230 and 658). Forty plants at I4 cost about 11,400 prisms when all are grown.
FIRST_BUDGET = {"Tendril": 120, "Anemone": 150, "Radiolarian": 250, "Fiddlehead": 150, "Clover": 150, "GlowThreads": 150}
BUDGET = {"Tendril": 120, "Anemone": 320, "Radiolarian": 400, "Fiddlehead": 300, "Clover": 247, "GlowThreads": 330}
# FloraVariantTuning.PlantScale by intensity: the whole plant (spacing and prism size), with no more prisms. Setting it
# at all is also what gives the four phyllotactic species their drawn stems and leaves instead of plain chips. Larger
# where the plants stand far from the lane (I1 keeps 250 u clear), smaller where they stand 35 u from it (I4).
PLANT_SCALE = {1: 2.6, 2: 2.2, 3: 2.0, 4: 1.8}

# intensity: (place, plants [(species, count)], creatures [(creature, initial, population, live cap)]).
# The shared grazers (Skim Race Tadpole 12 to 40, Skim Race Brittlestar 4 to 16) are on every rung as they are, beside
# these, except on a rung whose own list names them (I1: half as many of each).
PLACES = {
    1: ("Calm Water", [("Tendril", 2), ("Anemone", 1), ("Radiolarian", 1), ("Clover", 1)],
        [("Tadpole", 6, 6, 20), ("Brittlestar", 2, 2, 8)]),
    2: ("First Gardens", [("Tendril", 3), ("Anemone", 4), ("Radiolarian", 2), ("Fiddlehead", 5), ("Clover", 6)], []),
    3: ("Overgrown Lane", [("Tendril", 3), ("Anemone", 4), ("Radiolarian", 2), ("Fiddlehead", 7), ("Clover", 7),
                           ("GlowThreads", 5)],
        [("Shark", 1, 1, 2)]),
    4: ("Thicket", [("Tendril", 3), ("Anemone", 5), ("Radiolarian", 2), ("Fiddlehead", 10), ("Clover", 11),
                    ("GlowThreads", 9)],
        [("Shark", 2, 2, 3), ("Piranha", 6, 6, 10)]),
}
# The plant counts SkimRaceLifeformSitesTests.Plants holds the sites to.
PLANTS = {i: sum(c for _, c in p[1]) for i, p in PLACES.items()}
assert [PLANTS[i] for i in (1, 2, 3, 4)] == [5, 20, 28, 40], PLANTS


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def set_fields(text, src, pairs, indent="  "):
    for key, value in pairs:
        text, n = re.subn(rf"^{indent}{key}: -?[0-9.]+$", f"{indent}{key}: {value}", text, flags=re.M)
        assert n == 1, f"{src}: {indent!r}{key} not found once"
    return text


def renamed(text, name):
    text, n = re.subn(r"^  m_Name: .*$", f"  m_Name: {name}", text, count=1, flags=re.M)
    assert n == 1
    return text


def listing(key, guids):
    return f"  {key}:\n" + "".join(f"  - {{fileID: 11400000, guid: {x}, type: 2}}\n" for x in guids)


files, errors = {}, []


def emit(rel, content):
    files[rel] = content


def emit_asset(rel, g, content):
    emit(rel, content)
    emit(rel + ".meta", lib.asset_meta_text(g))


# ── Scripts' metas ───────────────────────────────────────────────────────────
for key, rel in SCRIPTS.items():
    if not os.path.exists(os.path.join(ROOT, rel)):
        errors.append(f"{rel} is missing")
    emit(rel + ".meta", lib.script_meta_text(G_SCRIPT[key]))

# ── The scenery look: Blue with a tint of the owner's colour (Yash, 2026-12-29) ──
# One asset for every vessel Time game (Scarab Rally's cells name the same one): it holds two weights and no colour,
# because ThemeManager blends the worn colour set's own Blue and owner colours with them. Each cell config below names
# it in SceneryLook; a cell that names none keeps plain domain colours.
SCENERY_LOOK = "Assets/_SO_Assets/Cell Configs/Time Game Scenery Look.asset"
SCENERY_LOOK_SCRIPT = "Assets/_Scripts/ScriptableObjects/SceneryLookSO.cs"
G_SCENERY_LOOK = guid("asset/Time Game Scenery Look")
SCENERY_TINT, SCENERY_BRIGHTNESS = 0.22, 0.8
if not (0 < SCENERY_TINT <= 0.35):
    errors.append("the scenery tint must stay slight (0..0.35): past that a Jade or Ruby piece reads as its domain again")
emit_asset(SCENERY_LOOK, G_SCENERY_LOOK, f"""%YAML 1.1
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
  m_Script: {{fileID: 11500000, guid: {lib.existing_guid(SCENERY_LOOK_SCRIPT)}, type: 3}}
  m_Name: Time Game Scenery Look
  m_EditorClassIdentifier: 
  domainTint: {SCENERY_TINT}
  brightness: {SCENERY_BRIGHTNESS}
""")

# ── The prepared ground: one prefab, its intensity set by each cell config ───
go, tr, mb = SITES_IDS


def ring_anchors():
    """The scene's ring anchors per intensity, so the set pieces know which ring comes next. I1 is left empty: its set
    pieces keep the crystal markers they were laid by (nothing there asks where the next ring is)."""
    facts = track_facts.read_scene(os.path.join(ROOT, SCENE))
    out = "  ringAnchors:\n  - positions: []\n"
    for intensity in (2, 3, 4):
        points = track_facts.resolved(facts, intensity)[3]
        assert points, f"the scene has no ring anchors for intensity {intensity}"
        out += "  - positions:\n" + "".join(f"    - {{x: {x}, y: {y}, z: {z}}}\n" for x, y, z in points)
    return out


SITES_PREFAB_TEXT = f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!1 &{go}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: {tr}}}
  - component: {{fileID: {mb}}}
  m_Layer: 0
  m_Name: SpawnableSkimRaceLifeformSites
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!4 &{tr}
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: 0}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
--- !u!114 &{mb}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {G_SCRIPT['SpawnableSkimRaceLifeformSites']}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
  seed: 0
  domain: 3
  children: []
  leafPrefab: {{fileID: 0}}
  layAcrossFrames: 0
  layBudgetMsPerFrame: 6
  intensityLevel: 1
  prism: {{fileID: {PRISM_COMPONENT}, guid: {EXISTING['SpawnablePrism']}, type: 3}}
  density: 1
  spawnClearRadius: 200
  spawnClearPoints:
  - {{x: 700, y: 0, z: -200}}
  track: {{fileID: {TRACK_COMPONENT}, guid: {EXISTING['Track']}, type: 3}}
  faunaCorridorStandoff: 50
  laySetPieces: 1
{ring_anchors()}"""
emit(SITES_PREFAB, SITES_PREFAB_TEXT)
emit(SITES_PREFAB + ".meta", lib.prefab_meta_text(G_SITES_PREFAB))
if f"&{PRISM_COMPONENT}\nMonoBehaviour:" not in read("Assets/_Prefabs/Trails/SpawnablePrism.prefab"):
    errors.append(f"SpawnablePrism.prefab: the Prism is no longer component {PRISM_COMPONENT}")
if f"&{TRACK_COMPONENT}\nMonoBehaviour:" not in read(TRACK_PREFAB):
    errors.append(f"{TRACK_PREFAB}: the SpawnableWaypointTrack is no longer component {TRACK_COMPONENT}")

# ── The four cells ───────────────────────────────────────────────────────────
cells = []
for intensity, (place, plants, creatures) in PLACES.items():
    flora_guids = []
    for species, count in plants:
        src = FLORA_SOURCES[species]
        text = set_fields(read(src), src, (
            ("InitialSpawnCount", count), ("PopulationSize", count), ("MaxLivePopulation", count),
            ("GrowthPerOffspring", 0), ("PreferredSites", SITE[species])))
        text = set_fields(text, src, (("MaxTotalSpawnedObjects", BUDGET[species]),), indent="    ")
        assert "    PlantScale:" not in text and text.count("    Enabled: 1\n") == 1, f"{src}: variant block changed"
        text = text.replace("    Enabled: 1\n", f"    Enabled: 1\n    PlantScale: {PLANT_SCALE[intensity]:g}\n")
        name = f"Skim Race {species} Flora I{intensity}"
        flora_guids.append(guid(f"asset/{name}"))
        emit_asset(f"{LIFE_DIR}/{name}.asset", flora_guids[-1], renamed(text, name))

    own_grazers = {creature for creature, *_ in creatures}
    fauna_guids = [EXISTING[grazer] for grazer in ("Tadpole", "Brittlestar") if grazer not in own_grazers]
    for creature, initial, population, cap in creatures:
        src = FAUNA_SOURCES[creature]
        text = set_fields(read(src), src, (
            ("InitialSpawnCount", initial), ("PopulationSize", population), ("MaxLivePopulation", cap)))
        if "  NetworkSynced: 1\n" not in text:
            errors.append(f"{src}: no longer on the fauna stream (NetworkSynced: 1); its copy would ship off it")
        name = f"Skim Race {creature} Fauna I{intensity}"
        fauna_guids.append(guid(f"asset/{name}"))
        emit_asset(f"{LIFE_DIR}/{name}.asset", fauna_guids[-1], renamed(text, name))

    profile = read(SKIM_PROFILE)
    for key, guids in (("SupportedFloras", flora_guids), ("SupportedFaunas", fauna_guids)):
        profile, n = re.subn(rf"^  {key}:(?: \[\])?\n(?:  - \{{[^\n]*\}}\n)*", listing(key, guids), profile, flags=re.M)
        assert n == 1, f"Skim Race Spawn Profile: {key} not found once"
    pname = f"Skim Race I{intensity} Spawn Profile"
    g_profile = guid(f"asset/{pname}")
    emit_asset(f"{OWN_DIR}/{pname}.asset", g_profile, renamed(profile, pname))

    cell = read(SKIM_CELL)
    assert cell.count(EXISTING["SkimRaceProfile"]) == 1, "Skim Race Cell Config: spawn profile not referenced once"
    cell = cell.replace(EXISTING["SkimRaceProfile"], g_profile)
    # The phase ladder counts volume, and a plant's volume grows with the cube of its scale and with its budget. The
    # thresholds rise by the same factor, so the cell turns Restless and Frenzy at the same share of its garden grown
    # as before (growth stops at Frenzy: unraised, two or three of the larger plants would end it).
    first = sum(FIRST_BUDGET[sp] * n for sp, n in plants)
    now = sum(BUDGET[sp] * n for sp, n in plants)
    phase_factor = PLANT_SCALE[intensity] ** 3 * now / first
    for key in ("RestlessEnter", "RestlessExit", "FrenzyEnter", "FrenzyExit"):
        own = re.search(rf"^    {key}: (\d+)$", cell, flags=re.M)
        assert own, f"Skim Race Cell Config: PhaseThresholds.{key} not found"
        cell = set_fields(cell, SKIM_CELL, ((key, round(int(own.group(1)) * phase_factor)),), indent="    ")
    cname = f"Skim Race I{intensity} Cell Config"
    cell = renamed(cell, cname)
    cell = re.sub(r"^  CellName: .*$", f"  CellName: Skim Race - {place}", cell, count=1, flags=re.M)
    cell = re.sub(r"^  Description: .*$",
                  # In quotes, as Unity writes a string that holds ": ": bare, it is not YAML.
                  f"  Description: 'Skim Race at intensity {intensity}, {place}: the race cell''s own plants and creatures"
                  f" round the track'", cell, count=1, flags=re.M)
    # The cell kit's parts: kelp wall, minnow motes in streams, the murk sky.
    old_membrane = f"  MembranePrefab: {{fileID: 346633111830028674, guid: {EXISTING['CapsuleMembrane']},\n    type: 3}}\n"
    old_cytoplasm = f"  CytoplasmPrefab: {{fileID: 639495419069806261, guid: {EXISTING['StandardCytoplasm']},\n    type: 3}}\n"
    for old in (old_membrane, old_cytoplasm):
        if cell.count(old) != 1:
            errors.append(f"{SKIM_CELL}: expected the shared part once: {old.strip()}")
    cell = cell.replace(old_membrane, f"  MembranePrefab: {{fileID: {PART_GO}, guid: {EXISTING['MembraneKelp']}, type: 3}}\n")
    cell = cell.replace(old_cytoplasm,
                        f"  CytoplasmPrefab: {{fileID: {PART_COMPONENT}, guid: {EXISTING['CytoplasmMinnowStreams']}, type: 3}}\n"
                        f"  Sky: {{fileID: 2100000, guid: {EXISTING['SkyMurk']}, type: 2}}\n")
    # The scenery look (above): the set pieces, ruins, plants and creatures of this cell are painted with it.
    look_anchor = "  CellModifiers:"
    if cell.count(look_anchor) != 1 or "SceneryLook:" in cell:
        errors.append(f"{SKIM_CELL}: CellModifiers not found once, or the donor already names a scenery look")
    cell = cell.replace(look_anchor, f"  SceneryLook: {{fileID: 11400000, guid: {G_SCENERY_LOOK}, type: 2}}\n" + look_anchor, 1)
    # The prepared ground at this cell's intensity.
    anchor = "  SenseRadiusOverride:"
    if cell.count(anchor) != 1 or "EnvironmentPrefab:" in cell:
        errors.append(f"{SKIM_CELL}: SenseRadiusOverride not found once, or it already names an environment")
    cell = cell.replace(anchor,
                        f"  EnvironmentPrefab: {{fileID: {mb}, guid: {G_SITES_PREFAB}, type: 3}}\n"
                        f"  EnvironmentIntensity: {intensity}\n" + anchor, 1)
    g_cell = guid(f"asset/{cname}")
    emit_asset(f"{OWN_DIR}/{cname}.asset", g_cell, cell)
    cells.append(g_cell)

for folder in (OWN_DIR, LIFE_DIR):
    emit(folder + ".meta", f"fileFormatVersion: 2\nguid: {guid('folder/' + folder)}\nfolderAsset: yes\nDefaultImporter:\n"
                           f"  externalObjects: {{}}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")

# ── The scene's Cell: IntensityWise over the four ───────────────────────────
CELL_PREFAB = "d262ca9df284a7940985455518ad5442"
CELL_TARGET = f"    - target: {{fileID: 3995624959153467944, guid: {CELL_PREFAB},\n        type: 3}}\n"


def override(path, value="", ref="{fileID: 0}"):
    return f"{CELL_TARGET}      propertyPath: {path}\n      value: {value}\n      objectReference: {ref}\n"


OLD_BLOCK = (override("cellTypeChoiceOptions", "0")
             + override("CellConfigs.Array.size", "1")
             + override("'CellConfigs.Array.data[0]'", "",
                        f"{{fileID: 11400000, guid: {EXISTING['SkimRaceCell']},\n        type: 2}}"))
NEW_BLOCK = (override("cellTypeChoiceOptions", "1")
             + override("CellConfigs.Array.size", "4")
             + "".join(override(f"'CellConfigs.Array.data[{i}]'", "", f"{{fileID: 11400000, guid: {g},\n        type: 2}}")
                       for i, g in enumerate(cells)))
scene = read(SCENE)
if NEW_BLOCK not in scene:
    if scene.count(OLD_BLOCK) != 1:
        errors.append(f"{SCENE}: the Cell's config block is neither the barren cell's nor this generator's")
    else:
        scene = scene.replace(OLD_BLOCK, NEW_BLOCK)
emit(SCENE, scene)

# ── Validate, then --check or write ──────────────────────────────────────────
minted = [*G_SCRIPT.values(), G_SITES_PREFAB, G_SCENERY_LOOK, *cells]
if len(set(minted)) != len(minted):
    errors.append("a minted guid collides with another")
if errors:
    print("author_skimrace_cell_life_assets: refusing to write:\n  " + "\n  ".join(errors))
    sys.exit(1)

if lib.CHECK_ONLY:
    changed = lib.drift(files)
    if changed:
        print("author_skimrace_cell_life_assets --check: drift in\n  " + "\n  ".join(changed))
        sys.exit(1)
    print(f"author_skimrace_cell_life_assets --check: {len(files)} files match")
    sys.exit(0)

for rel, content in files.items():
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    content = lib.shared_fills(rel, content)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
print(f"author_skimrace_cell_life_assets: wrote {len(files)} files "
      f"(plants by intensity {[PLANTS[i] for i in (1, 2, 3, 4)]})")
