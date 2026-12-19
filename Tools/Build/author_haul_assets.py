#!/usr/bin/env python3
"""
Authors every serialized asset the Haul game mode needs (GameModes.Haul = 93, row 3 of
Docs/ElementalLoop/GAME_KIT_ROSTER.md, whose reserved ids it takes).

Haul is the Thresher's MASS game: a timed steal. HOOPS of neutral (Blue, no-team) prisms hang in a bare nucleus cell,
laid by HaulController on every peer from the intensity (HaulField). Every Thresher spawns in Mass Mode, where the ball
STEALS what it touches that is not its colour, SHIELDS what is and lays a trail (THRESHER.md 2b). The score is the
volume standing in your colour at the whistle (VolumeRemaining): the platform credits every steal to its thief, so the
mode adds nothing to the score.

WHY HOOPS (2026-12-01, Tools/Build/thresher_arcade_lab, the shipped chain solver): in a turn the ball rides OUTSIDE the
hull's lap, and the chain cuts whatever is not its pilot's colour, in Mass Mode too. Round a bale (the field as first
built) the ball stole 0 prisms and hull and chain destroyed about 20. A hoop is loot on the outside of a lap: lap
inside it with the Winch held and the ball rides the ring.

THE LADDER (HaulField.ForIntensity; mirrored in RUNGS and checked against the C# below):
  I1 Hayfield   - eight hoops of two rings close to the core, four omni crystals (each a 12 s Windmill).
  I2 Harvest    - twelve hoops, farther out.
  I3 Granary    - twelve hoops of three rings, the INNER ring shielded: a steal only sheds a shield, so two laps.
  I4 Stronghold - sixteen such hoops out by the membrane, two omni crystals.

NOTHING ABOUT THE THRESHER CHANGES (the LOCKED vessel rule). The AI (HaulHauler) steers and holds the hull's own Winch
while it laps; it never presses A, so it stays in Mass Mode (THRESHER.md 2b).

The scene is cloned from Glasshouse's (a timed monitor, a controller declaring settings / rule / arenaCell, a nucleus
cell), with its identity, monitor, cells, the controller's field fields and the AI hulls swapped.

Idempotent and deterministic (arcade_mode_lib). Run from the repo root:
    python3 Tools/Build/author_haul_assets.py [--check]
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402

MODE_ID = 93                 # GAME_KIT_ROSTER.md row 3
TOAST_HINT = 168             # GAME_KIT_ROSTER.md row 3
TOAST_LEAD = 130             # DomainRaceLeadChanged, posted by the controller's own lead sampler
ROUND_SECONDS = 90           # Docs/ARCADE_MATCH_LENGTH.md; EndConditionOverridesSO.DefaultHaulRoundSeconds
g = lib.Generator(MODE_ID, "Haul")
guid = lib.guid

AR = "Assets/_Scripts/Controller/Arcade"
SCRIPT_PATHS = {
    "HaulController":      f"{AR}/Haul/HaulController.cs",
    "HaulSettingsSO":      f"{AR}/Haul/HaulSettingsSO.cs",
    "HaulScoringRuleSO":   f"{AR}/Haul/HaulScoringRuleSO.cs",
    "HaulField":           f"{AR}/Haul/HaulField.cs",
    "HaulHauler":          f"{AR}/Haul/HaulHauler.cs",
    "HaulTimeTurnMonitor": f"{AR}/TurnMonitors/HaulTimeTurnMonitor.cs",
    "HaulTests":           "Assets/_Scripts/Tests/Editor/HaulTests.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPT_PATHS}
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Haul Cell"
G_ASSET = {
    "ArcadeGameHaul":      guid("asset/ArcadeGameHaul"),
    "HaulScoringRule":     guid("asset/HaulScoringRule"),
    "HaulSettings":        guid("asset/HaulSettings"),
    "GameToastConfigHaul": guid("asset/GameToastConfigHaul"),
    "ModePreviewHaul":     guid("asset/ModePreviewHaul"),
    "MinigameHaul.unity":  guid("asset/MinigameHaul.unity"),
}
for i in (1, 2, 3, 4):
    G_ASSET[f"HaulCellConfig{i}"] = guid(f"asset/HaulCellConfig{i}")
    G_ASSET[f"HaulSpawnProfile{i}"] = guid(f"asset/HaulSpawnProfile{i}")

# ── What it reads (never edits) ──────────────────────────────────────────────
EXISTING = dict(lib.SCRIPT_GUIDS)
EXISTING.update(lib.CARD_ART)
EXISTING["Vessel_Thresher"] = lib.existing_guid("Assets/_SO_Assets/Classes/SO_Class_Thresher.asset")
SPAWNABLE_PRISM_PATH = "Assets/_Prefabs/Trails/SpawnablePrism.prefab"
EXISTING["SpawnablePrism"] = lib.existing_guid(SPAWNABLE_PRISM_PATH)
SPAWNABLE_PRISM_FILEID = 4563009547826722997
EXISTING["CapsuleMembrane_prefab"] = "6e330f85972faf843b8a128e7166f7b5"   # the standard 1,200 u cell
EXISTING["Nucleus_prefab"] = "b9cf1833fa2493d4b8724ccb6740fb3a"          # Barren's nucleus (~392 u radius)
EXISTING["Cytoplasm_prefab"] = lib.CELL_VISUALS["Cytoplasm_prefab"] if "Cytoplasm_prefab" in lib.CELL_VISUALS \
    else lib.CELL_VISUALS["CytoplasmPrefab"]
EXISTING["CellIcon"] = lib.CELL_VISUALS["CellIcon"]
THRESHER_ID = lib.VESSEL_CLASS_ID["Thresher"]
ANGLER_ID = lib.VESSEL_CLASS_ID["Angler"]
EXECUTOR = "Assets/_Scripts/Controller/Vessel/R_VesselActions/Executors/ThresherExecutor.cs"
REEF_CS = f"{AR}/Chum/ChumReef.cs"

DONOR_SCENE = f"{lib.SCENES_DIR}/MinigameGlasshouse.unity"
DONOR = {
    "GlasshouseController":      guid("script/GlasshouseController"),
    "GlasshouseTimeTurnMonitor": guid("script/GlasshouseTimeTurnMonitor"),
    "GlasshouseSettings":        guid("asset/GlasshouseSettings"),
    "GlasshouseScoringRule":     guid("asset/GlasshouseScoringRule"),
}
DONOR_CELLS = [guid(f"asset/GlasshouseCellConfig{i}") for i in (1, 2, 3, 4)]

MEMBRANE_FILEID = 346633111830028674
NUCLEUS_FILEID = 7555898194514117247
CYTOPLASM_FILEID = 639495419069806261
MEMBRANE_RADIUS = 1200.0
NUCLEUS_RADIUS = 392.0
SPAWN_RING = 450
PILOTS = 4

PRISM_SIZE = 7.0                 # HaulField.PrismSize
RING_SPACING = 15.0              # HaulField.RingSpacing
INNER_RADIUS = 110.0             # HaulField.InnerRadius
WINCH_REACH = 21.0               # HaulField.WinchReach
NUCLEUS_CLEARANCE = 60.0         # HaulField.NucleusClearance
MEMBRANE_CLEARANCE = 40.0        # HaulField.MembraneClearance
RUNGS = [
    dict(i=1, label="Hayfield", hoops=8, rings=2, band=0.30, rind=False, omni=4,
         blurb="eight hoops of two rings close to the core - room to learn the lap"),
    dict(i=2, label="Harvest", hoops=12, rings=2, band=0.45, rind=False, omni=3,
         blurb="twelve hoops farther out, and every rival's ball stealing too"),
    dict(i=3, label="Granary", hoops=12, rings=3, band=0.45, rind=True, omni=3,
         blurb="hoops of three rings, the inner one shielded - a steal only sheds a shield, so two laps"),
    dict(i=4, label="Stronghold", hoops=16, rings=3, band=0.60, rind=True, omni=2,
         blurb="sixteen shielded hoops out by the membrane, and two Windmills"),
]


def ring_radius(ring):
    return INNER_RADIUS + ring * RING_SPACING


def ring_count(ring):
    return int(math.floor(2 * math.pi * ring_radius(ring) / RING_SPACING + 0.5))


def spiral(i, n):
    y = 1 - 2 * (i + 0.5) / max(1, n)
    ring = math.sqrt(max(0.0, 1 - y * y))
    th = i * 2.39996323
    return (ring * math.cos(th), y, ring * math.sin(th))


for r in RUNGS:
    outer_ring = ring_radius(r["rings"] - 1) + PRISM_SIZE
    inner = NUCLEUS_RADIUS + NUCLEUS_CLEARANCE
    farthest = max(outer_ring + 1, MEMBRANE_RADIUS - MEMBRANE_CLEARANCE)
    outer = max(inner, math.sqrt(farthest * farthest - outer_ring * outer_ring))
    rad = inner + (outer - inner) * r["band"]
    r["centres"] = [tuple(c * rad for c in spiral(b, r["hoops"])) for b in range(r["hoops"])]
    r["per"] = sum(ring_count(k) for k in range(r["rings"]))
    r["prisms"] = r["hoops"] * r["per"]
    r["shielded"] = r["hoops"] * ring_count(0) if r["rind"] else 0
    r["reach"] = outer_ring
    r["shell"] = rad

BALE_PRISM = PRISM_SIZE ** 3
# A reference domain holds a quarter of the I2 field (three domains and the leftovers) - what a comeback is measured
# against. A quarter of THAT behind must buy at least one element level; the rate is chosen to buy 1.5.
REFERENCE_DOMAIN_VOLUME = RUNGS[1]["prisms"] * BALE_PRISM / 4
COMEBACK_RATE = round(1.5 / (0.25 * REFERENCE_DOMAIN_VOLUME), 6)
TRAIL = re.search(r"^  massTrailPrismScale: \{x: ([0-9.]+), y: ([0-9.]+), z: ([0-9.]+)\}",
                  g.read("Assets/_SO_Assets/VesselActions/Thresher/ThresherConfig.asset"), re.M)
assert TRAIL, "ThresherConfig massTrailPrismScale not found"
TRAIL_PRISM = float(TRAIL.group(1)) * float(TRAIL.group(2)) * float(TRAIL.group(3))


def ladder(r):
    """PhaseThresholds: the cell grows nothing; Frenzy sits 25 % above the whole field plus four balls' whole-round
    trail at Mass 10 (x2 on every axis) and never fires; Restless at 7 % of it."""
    trail = PILOTS * ROUND_SECONDS * 30          # a generous bound: a ball lays one prism per 6 u at up to ~180 u/s
    count = r["prisms"] + trail
    volume = r["prisms"] * BALE_PRISM + trail * TRAIL_PRISM * 8
    fe, fev = round(count * 1.25), round(volume * 1.25)
    return dict(RestlessEnter=round(fe * 0.07), RestlessExit=round(fe * 0.05), FrenzyEnter=fe,
                FrenzyExit=round(fe * 0.85), RestlessEnterVolume=round(fev * 0.07),
                RestlessExitVolume=round(fev * 0.05), FrenzyEnterVolume=fev, FrenzyExitVolume=round(fev * 0.85),
                maxCount=round(count), maxVolume=round(volume))


CARD_REL = "Assets/_SO_Assets/Games/ArcadeGameHaul.asset"

# ── 1. .cs.meta, folders, doc ────────────────────────────────────────────────
for k, p in SCRIPT_PATHS.items():
    g.script_meta(p, G_SCRIPT[k])
g.folder_meta(f"{AR}/Haul")
g.folder_meta(CELL_DIR)
g.text_meta(f"{AR}/HAUL.md")

# ── 2. Scoring rule (timed, highest wins, VolumeRemaining = 12) ──────────────
g.emit_asset("Assets/_SO_Assets/Scoring Rules/HaulScoringRule.asset", G_ASSET["HaulScoringRule"],
             lib.header_for(G_SCRIPT["HaulScoringRuleSO"], "HaulScoringRule") +
             """  metric: 12
  golfRules: 0
  volumeTemplate: '{volume} Volume'
  stolenTemplate: '{count} stolen'
  victoryHeader: VICTORY
  defeatHeader: DEFEAT
  revealLabel: VOLUME HAULED
""")

# ── 3. Settings (AI ladders: index = AI difficulty - 1; Easy, Medium, Hard, Legendary) ──
LADDERS = {
    "aiRaidDeficitFraction": ([1, 0.3, 0.15, 0.05], "down"),
    "aiLateRaidSeconds":     ([0, 15, 25, 35], "up"),
    "aiRetargetSeconds":     ([12, 9, 7, 5], "down"),
    # How far off the true lap a level may hold a ring. The ball takes a ring within about 9 u of it; past that the
    # chain cuts it instead (thresher_arcade_lab haul: 12 u of error loses a quarter of a hoop).
    "aiLapError":            ([12, 8, 4, 0], "down"),
}
# The lap's shared numbers (the SO's field order).
LAP = {"aiRingLaps": 1.4, "aiLapLeadDegrees": 40, "aiEnterPlaneBand": 50, "aiWinchCheckSeconds": 0.5,
       "aiCensusSeconds": 0.5}


def ladder_yaml(name):
    return f"  {name}:\n" + "".join(f"  - {lib.num(float(v))}\n" for v in LADDERS[name][0])


g.emit_asset("Assets/_SO_Assets/Games/HaulSettings.asset", G_ASSET["HaulSettings"],
             lib.header_for(G_SCRIPT["HaulSettingsSO"], "HaulSettings")
             + "  leadAnnounceAfterSeconds: 20\n  leadAnnounceMinGapSeconds: 10\n  progressSampleSeconds: 1\n"
             + "  aiDecisionSeconds: 5\n"
             + "".join(ladder_yaml(n) for n in LADDERS)
             + "".join(f"  {k}: {lib.num(float(v))}\n" for k, v in LAP.items()))

# ── 4. Arcade card ───────────────────────────────────────────────────────────
# MinPlayers 1 / MinDomains 1: a haul against the clock is still a game (the field is finite).
DESCRIPTION = ("Threshers only - a timed steal. Hoops of loose prisms hang round the core. Your ball is in Mass Mode: "
               "hold the Winch and lap inside a hoop, and the ball rides the ring and turns it your colour. Work from "
               "the inner ring out. Your chain armours what is yours and cuts what is not, so a slack chain shreds the "
               "loot. Lap a rival's hoop to steal it back. The most volume standing in your colour when the clock runs "
               "out wins. Higher intensities hang more hoops farther out, with a third ring and a shielded inner ring.")
g.emit_asset(CARD_REL, G_ASSET["ArcadeGameHaul"],
             lib.header_for(EXISTING["SO_ArcadeGame"], "ArcadeGameHaul") + f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: Haul
  Description: {lib.wrap_yaml_scalar(DESCRIPTION)}
  IconActive: {{fileID: 21300000, guid: {EXISTING['IconActive']}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {EXISTING['IconInactive']}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {lib.card_background(CARD_REL)}, type: 3}}
  GolfScoring: 0
  SceneName: MinigameHaul
  Vessels:
  - {{fileID: 11400000, guid: {EXISTING['Vessel_Thresher']}, type: 2}}
  MinPlayersAllowed: 1
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 1
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 4
  ViewUserAction: 0
  PlayUserAction: 0
  ComebackRatePerScoreDeficit: {lib.num(COMEBACK_RATE)}
""")

# ── 5. Toasts ────────────────────────────────────────────────────────────────
g.emit_asset("Assets/_SO_Assets/Game Toasts/GameToastConfig_Haul.asset", G_ASSET["GameToastConfigHaul"],
             lib.header_for(EXISTING["GameToastConfigSO"], "GameToastConfig_Haul") +
             f"  gameMode: {MODE_ID}\n  toasts:\n" +
             lib.toast(TOAST_LEAD, "{0} takes the lead - {1} standing", tint_domain=1, domain_names=0) +
             lib.toast(TOAST_HINT, "Hold the Winch and lap inside a hoop - your ball rides the ring and turns it your "
                       "colour", domain_names=0) +
             lib.toast(30, "Comeback system is on", domain_names=0, alpha=0.9))
g.register_toast_config(G_ASSET["GameToastConfigHaul"])

# ── 6. The arena: a bare nucleus cell per rung (no flora, no fauna: Tapestry's reasoning) ──
for r in RUNGS:
    i = r["i"]
    TH = ladder(r)
    g.emit_asset(f"{CELL_DIR}/Haul Spawn Profile {i}.asset", G_ASSET[f"HaulSpawnProfile{i}"],
                 lib.header_for(EXISTING["SpawnProfileSO"], f"Haul Spawn Profile {i}") + """  FloraExcludeLocalDomain: 0
  FloraSpawnVolumeCeiling: 0
  FloraInitialDelaySeconds: 0
  FloraSpawnIntervalSeconds: 0
  FloraPopulationScale: 1
  FloraPlantBudgetScale: 1
  FloraPrismScale: 1
  SupportedFloras: []
  FaunaExcludeLocalDomain: 1
  InitialFaunaSpawnWaitTime: 6
  InitialFaunaReleaseTier: 0
  FaunaSpawnVolumeThreshold: 1
  BaseFaunaSpawnTime: 30
  SeedFullWaveEveryTick: 0
  FaunaFoodFloor: 10
  FaunaInitialDelaySeconds: 0
  FaunaSpawnIntervalSeconds: 1
  HerbivoreSpawnPointCount: 0
  HerbivoreSpawnRadius: 0
  PredatorSpawnPointCount: 0
  PredatorSpawnRadius: 0
  SupportedFaunas: []
""")
    desc = (f"{r['label']} - intensity {i} of Haul: {r['blurb']}. The standard {int(MEMBRANE_RADIUS)} u cell with "
            f"its nucleus (~{int(NUCLEUS_RADIUS)} u), no environment, no flora and no fauna. The field ({r['hoops']} "
            f"hoops of {r['rings']} rings, {r['prisms']:,} prisms of {int(PRISM_SIZE)} u, {r['shielded']:,} of them a "
            f"shielded inner ring) is laid by "
            f"HaulController. {r['omni']} omni crystals respawn inside the nucleus (the scene's CrystalManager). Frenzy "
            f"sits 25% above the full arena ({TH['maxCount']:,} prisms, {TH['maxVolume']:,} volume). Authored by "
            f"Tools/Build/author_haul_assets.py - re-run it rather than hand-editing.")
    g.emit_asset(f"{CELL_DIR}/Haul Cell Config {i}.asset", G_ASSET[f"HaulCellConfig{i}"],
                 lib.header_for(EXISTING["CellConfigDataSO"], f"Haul Cell Config {i}") + f"""  CellName: Haul
  Description: {lib.wrap_yaml_scalar(desc)}
  Icon: {{fileID: 21300000, guid: {EXISTING['CellIcon']}, type: 3}}
  Difficulty: {i}
  CellEndGameScore: 0
  MembranePrefab: {{fileID: {MEMBRANE_FILEID}, guid: {EXISTING['CapsuleMembrane_prefab']}, type: 3}}
  NucleusPrefab: {{fileID: {NUCLEUS_FILEID}, guid: {EXISTING['Nucleus_prefab']}, type: 3}}
  CytoplasmPrefab: {{fileID: {CYTOPLASM_FILEID}, guid: {EXISTING['Cytoplasm_prefab']}, type: 3}}
  CytoplasmShardDistance: 0
  CellModifiers: []
  SpawnProfile: {{fileID: 11400000, guid: {G_ASSET[f'HaulSpawnProfile{i}']}, type: 2}}
  EnvironmentPrefab: {{fileID: 0}}
  EnvironmentIntensity: {i}
  SenseRadiusOverride: 0
  PhaseThresholds:
    RestlessEnter: {TH['RestlessEnter']}
    RestlessExit: {TH['RestlessExit']}
    FrenzyEnter: {TH['FrenzyEnter']}
    FrenzyExit: {TH['FrenzyExit']}
    RestlessEnterVolume: {TH['RestlessEnterVolume']}
    RestlessExitVolume: {TH['RestlessExitVolume']}
    FrenzyEnterVolume: {TH['FrenzyEnterVolume']}
    FrenzyExitVolume: {TH['FrenzyExitVolume']}
""")

CELLS = [G_ASSET[f"HaulCellConfig{i}"] for i in (1, 2, 3, 4)]


def cell_list(guids):
    return "".join(f"  - {{fileID: 11400000, guid: {gd}, type: 2}}\n" for gd in guids)


OMNI = ("  noNucleusSpawnRadius: 200\n  crystalCountMode: 2\n  fixedCrystalCount: 1\n"
        "  extraCrystalsToSpawnBeyondPlayerCount: 0\n  crystalCountByIntensity:\n"
        + "".join(f"  - CrystalsPerPlayer: 0\n    ExtraCrystals: {r['omni']}\n" for r in RUNGS))
MONITOR_DONOR = (f"  m_Script: {{fileID: 11500000, guid: {DONOR['GlasshouseTimeTurnMonitor']}, type: 3}}\n"
                 "  m_Name: \n  m_EditorClassIdentifier: \n  ShowTopMostFoldoutHeaderGroup: 1\n  _updateInterval: 1\n"
                 "  duration: 90\n")
MONITOR = (f"  m_Script: {{fileID: 11500000, guid: {G_SCRIPT['HaulTimeTurnMonitor']}, type: 3}}\n"
           "  m_Name: \n  m_EditorClassIdentifier: \n  ShowTopMostFoldoutHeaderGroup: 1\n  _updateInterval: 1\n"
           f"  duration: {ROUND_SECONDS}\n")
CONTROLLER_DONOR_TAIL = (f"  settings: {{fileID: 11400000, guid: {DONOR['GlasshouseSettings']}, type: 2}}\n"
                         f"  rule: {{fileID: 11400000, guid: {DONOR['GlasshouseScoringRule']}, type: 2}}\n"
                         "  arenaCell: {fileID: 1700000065}\n")
CONTROLLER_TAIL = (f"  settings: {{fileID: 11400000, guid: {G_ASSET['HaulSettings']}, type: 2}}\n"
                   f"  rule: {{fileID: 11400000, guid: {G_ASSET['HaulScoringRule']}, type: 2}}\n"
                   "  arenaCell: {fileID: 1700000065}\n"
                   f"  balePrefab: {{fileID: {SPAWNABLE_PRISM_FILEID}, guid: {EXISTING['SpawnablePrism']}, type: 3}}\n"
                   f"  nucleusRadius: {int(NUCLEUS_RADIUS)}\n"
                   f"  membraneRadius: {int(MEMBRANE_RADIUS)}\n")
AI_DONOR = "".join(f"  - vesselClass: {ANGLER_ID}\n" for _ in range(1))
AI = f"  - vesselClass: {THRESHER_ID}\n"

# ── 7. Mode preview ──────────────────────────────────────────────────────────
g.emit_asset("Assets/_SO_Assets/Mode Previews/ModePreview_Haul.asset", G_ASSET["ModePreviewHaul"],
             lib.header_for(EXISTING["ModePreviewDefinitionSO"], "ModePreview_Haul") + f"""  Mode: {MODE_ID}
  Notes: 'The bare nucleus cell at each intensity. OPEN-ENDED - the field is laid by HaulController at match start,
    so a preview has none - it teaches the Mass Mode ball. Vessel pinned to Thresher({THRESHER_ID}).'
  PreviewCell: {{fileID: 11400000, guid: {CELLS[0]}, type: 2}}
  PreviewCellsByIntensity:
{cell_list(CELLS)}  StructurePrefab: {{fileID: 0}}
  TrackSpawnablesByIntensity: []
  PreviewFauna: {{fileID: 0}}
  PreviewFaunaCount: 4
  Vessel: {THRESHER_ID}
  ObjectiveText: Hold the Winch and lap inside the hoops - everything standing in your colour at the whistle is score
  ObjectiveMetric: 12
  ObjectiveTarget: 0
  DurationSeconds: 60
  SpawnFromCellRing: 1
  SpawnDistanceOutsideNucleus: 40
  SpawnRingRadiusFloor: {SPAWN_RING}
  SpawnRingRadiusFloorByIntensity:
""" + "".join(f"  - {SPAWN_RING}\n" for _ in RUNGS) + """  SpawnFormation: 0
  SpawnPoints: []
""")
g.register_preview(G_ASSET["ModePreviewHaul"])

# ── 8. Scene: Glasshouse's, with the identity, the monitor, the cells, the field fields and the AI hulls swapped ──
errors = []


def build_clone():
    scene = g.read(DONOR_SCENE)
    scene = lib.replace_block(scene, MONITOR_DONOR, MONITOR, "turn monitor")
    scene = lib.replace_block(scene, CONTROLLER_DONOR_TAIL, CONTROLLER_TAIL, "controller fields")
    scene = lib.swap_guid(scene, DONOR["GlasshouseController"], G_SCRIPT["HaulController"], "controller")
    scene = lib.replace_block(scene, "  CellConfigs:\n" + cell_list(DONOR_CELLS) + "  cellTypeChoiceOptions: 1\n",
                              "  CellConfigs:\n" + cell_list(CELLS) + "  cellTypeChoiceOptions: 1\n", "cell list")
    n = scene.count(AI_DONOR)
    assert n == 4, f"donor scene has {n} Angler AI seats, expected 4"
    scene = scene.replace(AI_DONOR, AI)
    return scene


AUTHORED_BLOCKS = ["  CellConfigs:\n" + cell_list(CELLS) + "  cellTypeChoiceOptions: 1\n", OMNI, MONITOR,
                   CONTROLLER_TAIL]
SCENE_REL = f"{lib.SCENES_DIR}/MinigameHaul.unity"
scene, scene_errs = lib.committed_scene(SCENE_REL, build_clone, AUTHORED_BLOCKS)
errors += scene_errs
g.emit_scene("MinigameHaul", G_ASSET["MinigameHaul.unity"], scene)

# ── 9. Registries ────────────────────────────────────────────────────────────
g.register_arcade_card(G_ASSET["ArcadeGameHaul"])
g.register_always_unlocked()
build = g.read_current(lib.BUILD_SETTINGS)
g.register_build_scene("MinigameStarweave" if "MinigameStarweave.unity" in build else "MinigameGlasshouse",
                       "MinigameHaul", G_ASSET["MinigameHaul.unity"])
end = g.read_current(lib.END_CONDITIONS)
g.set_end_condition("haulRoundSeconds",
                    after="starweaveRoundSeconds" if "starweaveRoundSeconds:" in end else "glasshouseRoundSeconds",
                    value=ROUND_SECONDS)

# ══ VALIDATE EVERYTHING BEFORE WRITING ANYTHING ═════════════════════════════
at_quarter = 0.25 * REFERENCE_DOMAIN_VOLUME * COMEBACK_RATE
if at_quarter < 1.0:
    errors.append(f"comeback rate {COMEBACK_RATE} buys {at_quarter:.2f} levels a quarter of the reference "
                  f"({REFERENCE_DOMAIN_VOLUME:.0f}) behind (< 1)")
prisms = [r["prisms"] for r in RUNGS]
if any(b <= a for a, b in zip(prisms, prisms[1:])):
    errors.append(f"the field must grow every rung: {prisms}")
for r in RUNGS:
    if r["prisms"] > 3500:
        errors.append(f"I{r['i']}: {r['prisms']} hoop prisms - keep the field under the collider budget")
    worst = min(math.dist(a, b) for k, a in enumerate(r["centres"]) for b in r["centres"][k + 1:])
    if worst < 2 * r["reach"] + 60:
        errors.append(f"I{r['i']}: two hoops sit {worst:.0f} u apart - closer than two hoops and a lap between them")
    # A hull laps inside the first ring: the Thresher's tightest lap at cruise (125 u/s at 120 deg/s) is 60 u.
    if ring_radius(0) - WINCH_REACH < 60 * 1.3:
        errors.append(f"the first ring's lap ({ring_radius(0) - WINCH_REACH:.0f} u) is too tight for the hull")
    # The lap stays clear of the nucleus, and the outer ring inside the membrane.
    if r["shell"] < NUCLEUS_RADIUS + NUCLEUS_CLEARANCE - 1e-6:
        errors.append(f"I{r['i']}: the hoops hang inside the nucleus clearance")
    if math.hypot(r["shell"], r["reach"]) > MEMBRANE_RADIUS - MEMBRANE_CLEARANCE + 1e-3:
        errors.append(f"I{r['i']}: a hoop's outer ring reaches the membrane")
# The ball's reach on a prism (its radius + half the cube's diagonal) is under the ring spacing: a ball on one ring
# never touches the next.
BALL_REACH = 3.1 + 0.5 * PRISM_SIZE * math.sqrt(3)
if BALL_REACH >= RING_SPACING:
    errors.append(f"rings {RING_SPACING} u apart are inside the ball's reach ({BALL_REACH:.1f} u)")
for name, (values, way) in LADDERS.items():
    pairs = list(zip(values, values[1:]))
    if any((b < a) if way == "up" else (b > a) for a, b in pairs):
        errors.append(f"AI ladder {name} must run {way} from Easy to Legendary")

# The twin and the C# agree: the ladder table and every constant of the hoop.
field_cs = g.read(SCRIPT_PATHS["HaulField"])
for r in RUNGS:
    row = (f"{r['i'] if r['i'] < 4 else '_'} => new Rung({r['hoops']}, {r['rings']}, {r['band']:.2f}f, "
           f"{'true' if r['rind'] else 'false'}),")
    if row not in field_cs:
        errors.append(f"HaulField.ForIntensity no longer has '{row}' - the generator's RUNGS and the C# disagree")
for needle in (f"PrismSize = {lib.num(PRISM_SIZE)}f;", f"RingSpacing = {lib.num(RING_SPACING)}f;",
               f"InnerRadius = {lib.num(INNER_RADIUS)}f;", f"WinchReach = {lib.num(WINCH_REACH)}f;",
               f"NucleusClearance = {lib.num(NUCLEUS_CLEARANCE)}f, MembraneClearance = {lib.num(MEMBRANE_CLEARANCE)}f;",
               "Mathf.RoundToInt(2f * Mathf.PI * RingRadius(ring) / RingSpacing)",
               "ChumReef.SpiralDirection(index, rung.HoopCount)"):
    if needle not in field_cs:
        errors.append(f"HaulField no longer has '{needle}' - re-derive the generator's twin")
if "const float golden = 2.39996323f;" not in g.read(REEF_CS):
    errors.append("ChumReef.SpiralDirection no longer turns by the golden angle - Haul places its hoops with it")

# The settings asset and the C# agree on every field the generator writes.
settings_cs = g.read(SCRIPT_PATHS["HaulSettingsSO"])
for field in ["leadAnnounceAfterSeconds", "leadAnnounceMinGapSeconds", "progressSampleSeconds", "aiDecisionSeconds",
              *LAP, *LADDERS]:
    if not re.search(rf"public (?:int|float)(?:\[\])? {field} = ", settings_cs):
        errors.append(f"HaulSettingsSO has no public field '{field}' - the asset and the C# disagree")
for name, (values, _) in LADDERS.items():
    init = "{ " + ", ".join(lib.num(float(v)) + "f" for v in values) + " }"
    if f"public float[] {name} = {init};" not in settings_cs:
        errors.append(f"HaulSettingsSO.{name}'s initializer is not {init} - the asset and the C# disagree")
for field, value in LAP.items():
    if f"public float {field} = {lib.num(float(value))}f;" not in settings_cs:
        errors.append(f"HaulSettingsSO.{field}'s initializer differs from the authored {value}")

# The load-bearing assumptions about the Thresher. A retune that breaks any of these breaks the mode.
executor = g.read(EXECUTOR)
for needle in ("FrenzyVesselRules.StealOrDestroy(prism, _status.PlayerName, _status.Domain,", "else prism.ActivateShield();",
               "void MassModeTouch(Prism prism, bool ownDomain, Vector3 at)",
               # The two facts the hoops are cut to: the ball is swept before the chain cuts, and the chain cuts
               # every prism that is not its pilot's, with no Mass Mode exception.
               "void CutWithChain(float dt)", "if (prism.Domain == own)",
               "public void BeginPayOut() { _payOut = true;"):
    if needle not in executor:
        errors.append(f"ThresherExecutor no longer has '{needle}' - Haul's whole economy is the Mass Mode ball stealing "
                      f"the neutral hoops, its chain cutting what is not its own, and the Winch a held press; "
                      f"re-check THRESHER.md 2-2b")
if "internal static void CreditPrismSteal(IRoundStats thief, float volume" not in g.read(
        "Assets/_Scripts/Controller/Managers/StatsManager.cs"):
    errors.append("StatsManager.CreditPrismSteal is gone - Haul relies on the platform crediting every steal")
controller = g.read(SCRIPT_PATHS["HaulController"])
for needle in ("_hauler.Arm(", "_hauler.Disarm()", "HaulField.Lay(", "GameToastSituation.HaulHint",
               "GameToastSituation.DomainRaceLeadChanged", "Domains.Blue"):
    if needle not in controller:
        errors.append(f"HaulController no longer has '{needle}'")
# The hauler reads the seat's difficulty, never the intensity (AIDifficulty.cs), and presses exactly one thing of the
# hull's: the Winch, through the replicated path. It never presses Mass Mode (an AI Thresher stays in it) or Plant.
hauler = g.read(SCRIPT_PATHS["HaulHauler"])
if "SelectedIntensity" in hauler or "AIDifficultyFor(" not in hauler:
    errors.append("HaulHauler must key its ladders on gameData.AIDifficultyFor(seat), not the intensity")
for needle in ("SetExternalTargetProvider", "ClearExternalTargetProvider", "ThresherActionSO.ThresherControl.Winch",
               "PerformShipControllerActionsReplicated", "StopShipControllerActionsReplicated",
               "HaulField.LapRadius("):
    if needle not in hauler:
        errors.append(f"HaulHauler no longer has '{needle}'")
for banned in ("ThresherControl.MassMode", "ThresherControl.Plant", "ToggleMassMode"):
    if banned in hauler or banned in controller:
        errors.append(f"Haul's AI touches '{banned}' - it holds the Winch and nothing else")
enum_src = g.read("Assets/_Scripts/Data/Enums/GameModes.cs")
if f"Haul = {MODE_ID}," not in enum_src:
    errors.append(f"GameModes.Haul is not {MODE_ID}")
if f"HaulHint = {TOAST_HINT}," not in g.read("Assets/_Scripts/Data/Enums/GameToastSituation.cs"):
    errors.append(f"GameToastSituation.HaulHint is not {TOAST_HINT}")

# The scene: every new identity present, every donor one gone, four Thresher AIs.
if scene is not None:
    for name, gd in {"controller": G_SCRIPT["HaulController"], "monitor": G_SCRIPT["HaulTimeTurnMonitor"],
                     "settings": G_ASSET["HaulSettings"], "rule": G_ASSET["HaulScoringRule"],
                     **{f"cell {i + 1}": c for i, c in enumerate(CELLS)}}.items():
        if gd not in scene:
            errors.append(f"scene is missing the {name} ({gd})")
    for name, gd in {**DONOR, **{f"Glasshouse cell {i}": c for i, c in enumerate(DONOR_CELLS, 1)}}.items():
        if gd in scene:
            errors.append(f"scene still references the donor's {name}")
    if scene.count(AI) != 4 or AI_DONOR in scene:
        errors.append("scene does not seat exactly four Thresher AIs")
    if f"  duration: {ROUND_SECONDS}\n" not in scene:
        errors.append("scene's monitor carries no duration")

for r in RUNGS:
    print(f"  I{r['i']} {r['label']}: {r['hoops']} hoops of {r['rings']} rings, {r['prisms']} prisms "
          f"({r['shielded']} shielded), on a {r['shell']:.0f} u shell")
print(f"comeback {COMEBACK_RATE} against a reference domain of {REFERENCE_DOMAIN_VOLUME:.0f} volume "
      f"({at_quarter:.2f} levels a quarter behind); a hoop prism is {BALE_PRISM:.0f} volume, a trail prism "
      f"{TRAIL_PRISM:.0f}")

g.finish(errors, referenced=EXISTING,
         minted=list(G_SCRIPT.values()) + list(G_ASSET.values())
                + [guid(f"folder/{AR}/Haul"), guid(f"folder/{CELL_DIR}"), guid(f"text/{AR}/HAUL.md")])
