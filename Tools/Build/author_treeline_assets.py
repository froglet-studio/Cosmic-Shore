#!/usr/bin/env python3
"""
Authors every serialized asset the Treeline game mode needs (GameModes.Treeline = 128).

Treeline is the Squirrel's MASS-SPACE game (Yash's kit decision of 2026-12-01, on the pattern of
Docs/ArcadeRestructure/PLAN.md): a timed team race on the volume books. Avenues of neutral (Blue, no-team) prisms
stand in a bare nucleus cell, laid by TreelineController on every peer from the intensity (TreelineGrove). A Squirrel
flown down an avenue's bore STEALS every rail prism its skimmer reaches (its Space verb) and is paid skim boost for each
one; its Boost Ring (its Mass verb) lays mass of its own. A pilot's score is VC + VD from VolumeLedger: the volume they
added to their own domain plus the volume they took from the others. The platform books every lay and steal, so the
mode adds nothing to the score; the controller posts the books into each pilot's replicated Score and the rule folds a
domain from those.

THE LADDER (TreelineGrove.ForIntensity; mirrored in RUNGS and checked against the C# below), on top of the standard
element ladder (the card authors Mass 5 AND Space 5 from I2, because a Mass-Space game raises both; the platform adds
team Mass crystals at I3 and Mass fauna at I4):
  I1 Orchard  - eight straight avenues of two rails.
  I2 Grove    - ten avenues of three rails; Twin Rings and Iron Grip are live from the start.
  I3 Ironwood - twelve avenues of four rails, one in four SHIELDED (Iron Grip takes a shielded prism whole, and its
                shell is 3.5 more boxes on the books; without it a pass only strips the shield).
  I4 Wildwood - fourteen avenues of four rails on a 360 u bend, one in three shielded.

A RAIL PRISM IS A FIN (8 across, 15 outward, 6 along: 720 volume), not a small cube. The Squirrel lays 82.5 volume of
trail every 7 u it flies, so at cruise a pilot's own trail is about 64,000 volume a round; with 125-volume cubes the
whole I1 field was worth one pilot's trail and the avenues would not have decided a match. The generator fails if a
rung's field is worth less than one and a half times four pilots' whole-round cruise trail.

NOTHING ABOUT THE SQUIRREL CHANGES (the LOCKED vessel rule). The AI only steers; the hull's own boost policy lays rings.

The scene is cloned from Haul's (a timed monitor, a controller declaring settings / rule / arenaCell / balePrefab /
nucleusRadius / membraneRadius, a bare nucleus cell, omni crystals in the nucleus), with its identity, monitor, cells
and AI hulls swapped.

Idempotent and deterministic (arcade_mode_lib). Run from the repo root:
    py Tools/Build/author_treeline_assets.py [--check]
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402

MODE_ID = 128                # highest id + 1 on every branch on 2026-12-01 (244 refs scanned)
TOAST_HINT = 210             # 203 was the next free; 203-209 left for the three sessions working beside this one
TOAST_LEAD = 130             # DomainRaceLeadChanged, posted by the controller's own lead sampler
# The game's toast rows (its config, the TreelineHint enum member, the hint post) sit in the in-game HUD lane, which was
# occupied on 2026-12-01 (approvals.py check: COLLISION, by name only). Yash said to apply them the same day; False
# authors the game without them.
TOASTS = True
ROUND_SECONDS = 90           # Docs/ARCADE_MATCH_LENGTH.md; EndConditionOverridesSO.DefaultTreelineRoundSeconds
g = lib.Generator(MODE_ID, "Treeline")
guid = lib.guid

AR = "Assets/_Scripts/Controller/Arcade"
SCRIPT_PATHS = {
    "TreelineController":      f"{AR}/Treeline/TreelineController.cs",
    "TreelineSettingsSO":      f"{AR}/Treeline/TreelineSettingsSO.cs",
    "TreelineScoringRuleSO":   f"{AR}/Treeline/TreelineScoringRuleSO.cs",
    "TreelineGrove":           f"{AR}/Treeline/TreelineGrove.cs",
    "TreelineTimeTurnMonitor": f"{AR}/TurnMonitors/TreelineTimeTurnMonitor.cs",
    "TreelineTests":           "Assets/_Scripts/Tests/Editor/TreelineTests.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPT_PATHS}
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Treeline Cell"
G_ASSET = {
    "ArcadeGameTreeline":      guid("asset/ArcadeGameTreeline"),
    "TreelineScoringRule":     guid("asset/TreelineScoringRule"),
    "TreelineSettings":        guid("asset/TreelineSettings"),
    "GameToastConfigTreeline": guid("asset/GameToastConfigTreeline"),
    "ModePreviewTreeline":     guid("asset/ModePreviewTreeline"),
    "MinigameTreeline.unity":  guid("asset/MinigameTreeline.unity"),
}
for i in (1, 2, 3, 4):
    G_ASSET[f"TreelineCellConfig{i}"] = guid(f"asset/TreelineCellConfig{i}")
    G_ASSET[f"TreelineSpawnProfile{i}"] = guid(f"asset/TreelineSpawnProfile{i}")

# ── What it reads (never edits) ──────────────────────────────────────────────
EXISTING = dict(lib.SCRIPT_GUIDS)
EXISTING.update(lib.CARD_ART)
EXISTING["Vessel_Squirrel"] = lib.existing_guid("Assets/_SO_Assets/Classes/SO_Class_Squirrel.asset")
EXISTING["SpawnablePrism"] = lib.existing_guid("Assets/_Prefabs/Trails/SpawnablePrism.prefab")
SPAWNABLE_PRISM_FILEID = 4563009547826722997
EXISTING["CapsuleMembrane_prefab"] = "6e330f85972faf843b8a128e7166f7b5"   # the standard 1,200 u cell
EXISTING["Nucleus_prefab"] = "b9cf1833fa2493d4b8724ccb6740fb3a"          # Barren's nucleus (~392 u radius)
EXISTING["Cytoplasm_prefab"] = lib.CELL_VISUALS["Cytoplasm_prefab"] if "Cytoplasm_prefab" in lib.CELL_VISUALS \
    else lib.CELL_VISUALS["CytoplasmPrefab"]
EXISTING["CellIcon"] = lib.CELL_VISUALS["CellIcon"]
SQUIRREL_ID = lib.VESSEL_CLASS_ID["Squirrel"]
THRESHER_ID = lib.VESSEL_CLASS_ID["Thresher"]
TUBE_ASSET = "Assets/_SO_Assets/VesselActions/Squirrel/SquirrelTubeAction.asset"
STEAL_CS = ("Assets/_Scripts/Controller/ImpactEffects/EffectsSO/Skimmer Prism Effects/SkimmerStealPrismEffectSO.cs")

DONOR_SCENE = f"{lib.SCENES_DIR}/MinigameHaul.unity"
DONOR = {
    "HaulController":      guid("script/HaulController"),
    "HaulTimeTurnMonitor": guid("script/HaulTimeTurnMonitor"),
    "HaulSettings":        guid("asset/HaulSettings"),
    "HaulScoringRule":     guid("asset/HaulScoringRule"),
}
DONOR_CELLS = [guid(f"asset/HaulCellConfig{i}") for i in (1, 2, 3, 4)]

MEMBRANE_FILEID = 346633111830028674
NUCLEUS_FILEID = 7555898194514117247
CYTOPLASM_FILEID = 639495419069806261
MEMBRANE_RADIUS = 1200.0
NUCLEUS_RADIUS = 392.0
SPAWN_RING = 450
PILOTS = 9

# TreelineGrove's constants (checked against the C# below).
FIN_WIDTH = 8.0
FIN_DEPTH = 15.0
FIN_LENGTH = 6.0
BORE_HALF_WIDTH = 5.5
PITCH = 7.0
RAIL_OFFSET = BORE_HALF_WIDTH + 0.5 * FIN_DEPTH
RAIL_PRISM = FIN_WIDTH * FIN_DEPTH * FIN_LENGTH
CRUISE = 60.0                # the Squirrel's cruise, u/s (JoustSpeedConfigSO's tooltip; SQUIRREL.md)
REFERENCE_PILOTS = 4         # the field must outweigh this many pilots' trail
NUCLEUS_MARGIN = 60.0
MEMBRANE_MARGIN = 140.0
GOLDEN = 2.39996323
SHIELD_SHELL = 3.5           # a shield's shell is 4.5 boxes, so 3.5 on top of the prism's own (VolumeLedger.ShieldExtra)
RUNGS = [
    dict(i=1, label="Orchard", avenues=8, rails=2, length=252.0, arc=0.0, band=0.35, sc=0, cy=0, omni=4,
         blurb="eight straight avenues of two rails - room to learn the line down the middle"),
    dict(i=2, label="Grove", avenues=10, rails=3, length=252.0, arc=0.0, band=0.45, sc=0, cy=0, omni=3,
         blurb="ten avenues of three rails, with Twin Rings and Iron Grip live from the start"),
    dict(i=3, label="Ironwood", avenues=12, rails=4, length=252.0, arc=0.0, band=0.50, sc=1, cy=4, omni=3,
         blurb="twelve avenues of four rails, one in four shielded - Iron Grip takes them whole"),
    dict(i=4, label="Wildwood", avenues=14, rails=4, length=252.0, arc=360.0, band=0.55, sc=1, cy=3, omni=2,
         blurb="fourteen avenues of four rails on a bend, one in three shielded"),
]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    m = math.sqrt(sum(c * c for c in a))
    return tuple(c / m for c in a)


def bore_point(r, avenue, s):
    """TreelineGrove.BorePoint, line for line."""
    n = max(1, r["avenues"])
    y = 1 - 2 * (avenue + 0.5) / n
    ring = math.sqrt(max(0.0, 1 - y * y))
    theta = avenue * GOLDEN
    up = (ring * math.cos(theta), y, ring * math.sin(theta))
    inner = NUCLEUS_RADIUS + NUCLEUS_MARGIN
    outer = max(inner, MEMBRANE_RADIUS - MEMBRANE_MARGIN)
    shell = inner + (outer - inner) * r["band"]
    centre = tuple(c * shell for c in up)
    a = unit(cross(up, (0, 1, 0) if abs(up[1]) < 0.9 else (1, 0, 0)))
    b = cross(up, a)
    turn = avenue * GOLDEN * 1.7
    along = tuple(a[k] * math.cos(turn) + b[k] * math.sin(turn) for k in range(3))
    side = cross(up, along)
    if r["arc"] <= 0:
        return tuple(centre[k] + along[k] * s for k in range(3))
    rad = r["arc"]
    sign = 1.0 if avenue % 2 == 0 else -1.0
    phi = s / rad
    return tuple(centre[k] + along[k] * rad * math.sin(phi) + side[k] * sign * rad * (1 - math.cos(phi))
                 for k in range(3))


for r in RUNGS:
    r["per_rail"] = int(math.floor(r["length"] / PITCH)) + 1
    r["prisms"] = r["avenues"] * r["rails"] * r["per_rail"]
    r["shielded_avenues"] = sum(1 for a in range(r["avenues"]) if r["cy"] > 0 and a % r["cy"] < r["sc"])
    r["shielded"] = r["shielded_avenues"] * r["rails"] * r["per_rail"]
    half = 0.5 * (r["per_rail"] - 1) * PITCH
    r["bores"] = [[bore_point(r, a, -half + j * PITCH) for j in range(r["per_rail"])] for a in range(r["avenues"])]
    radii = [math.sqrt(sum(c * c for c in p)) for bore in r["bores"] for p in bore]
    r["min_radius"], r["max_radius"] = min(radii), max(radii)
    r["gap"] = min(math.dist(p, q) for k, a in enumerate(r["bores"]) for b in r["bores"][k + 1:]
                   for p in a[::4] for q in b[::4])
    r["volume"] = (r["prisms"] + r["shielded"] * SHIELD_SHELL) * RAIL_PRISM
    r["plain_volume"] = r["prisms"] * RAIL_PRISM

# A reference domain's score is a third of the I2 field taken once. A quarter of THAT behind must buy at least one
# element level; the rate is chosen to buy 1.5.
REFERENCE_DOMAIN_SCORE = RUNGS[1]["volume"] / 3
COMEBACK_RATE = round(1.5 / (0.25 * REFERENCE_DOMAIN_SCORE), 6)
TUBE = g.read(TUBE_ASSET)


def tube(field):
    m = re.search(rf"^  {field}: ([0-9.\-]+)", TUBE, re.M)
    assert m, f"SquirrelTubeAction.asset has no '{field}'"
    return float(m.group(1))


RING_VOLUME = tube("segments") * tube("prismScale") ** 3
SQUIRREL_PREFAB = g.read("Assets/_Prefabs/Spacevessels/Squirrel.prefab")
_trail = re.search(r"^  BaseScale: \{x: ([0-9.]+), y: ([0-9.]+), z: ([0-9.]+)\}", SQUIRREL_PREFAB, re.M)
_wave = re.search(r"^  initialWavelength: ([0-9.]+)", SQUIRREL_PREFAB, re.M)
assert _trail and _wave, "Squirrel.prefab: the trail's BaseScale / initialWavelength not found"
TRAIL_PRISM = float(_trail.group(1)) * float(_trail.group(2)) * float(_trail.group(3))
TRAIL_ROUND = TRAIL_PRISM / float(_wave.group(1)) * CRUISE * ROUND_SECONDS   # one pilot, cruising all round


def ladder(r):
    """PhaseThresholds: the cell grows nothing; Frenzy sits 25 % above the whole field (shells included) plus nine
    pilots' whole-round rings and trail, generously bounded, and never fires; Restless at 7 % of it."""
    laid = PILOTS * ROUND_SECONDS * 30
    count = r["prisms"] + laid
    volume = r["volume"] + laid * 100
    fe, fev = round(count * 1.25), round(volume * 1.25)
    return dict(RestlessEnter=round(fe * 0.07), RestlessExit=round(fe * 0.05), FrenzyEnter=fe,
                FrenzyExit=round(fe * 0.85), RestlessEnterVolume=round(fev * 0.07),
                RestlessExitVolume=round(fev * 0.05), FrenzyEnterVolume=fev, FrenzyExitVolume=round(fev * 0.85),
                maxCount=round(count), maxVolume=round(volume))


CARD_REL = "Assets/_SO_Assets/Games/ArcadeGameTreeline.asset"

# ── 1. .cs.meta, folders, doc ────────────────────────────────────────────────
for k, p in SCRIPT_PATHS.items():
    g.script_meta(p, G_SCRIPT[k])
g.folder_meta(f"{AR}/Treeline")
g.folder_meta(CELL_DIR)
g.text_meta(f"{AR}/TREELINE.md")

# ── 2. Scoring rule (timed, highest wins; metric 12 names the element, the books are the score) ──
g.emit_asset("Assets/_SO_Assets/Scoring Rules/TreelineScoringRule.asset", G_ASSET["TreelineScoringRule"],
             lib.header_for(G_SCRIPT["TreelineScoringRuleSO"], "TreelineScoringRule") +
             """  metric: 12
  golfRules: 0
  pilotScoreText: '{score}'
  pilotBooksLine: '{total} = {built} built + {taken} taken'
  teamBooksLine: '{built} built  {taken} taken  {total} total  {left} standing'
  victoryHeader: VICTORY
  defeatHeader: DEFEAT
  revealLabel: BUILT AND TAKEN
""")

# ── 3. Settings (AI ladders: index = AI difficulty - 1; Easy, Medium, Hard, Legendary) ──
LADDERS = {
    "aiAvenueTimeoutSeconds": ([22, 18, 15, 12], "down"),
    "aiRivalPrismWeight":     ([0.5, 1, 1.5, 2], "up"),
    "aiMinPrismsWorthAPass":  ([30, 20, 12, 6], "down"),
}
SCALARS = [("booksSampleSeconds", "0.5"), ("leadAnnounceAfterSeconds", "20"), ("leadAnnounceMinGapSeconds", "10"),
           ("aiRunUp", "140"), ("aiBoreSamples", "6"), ("aiArriveDistance", "30")]


def ladder_yaml(name):
    return f"  {name}:\n" + "".join(f"  - {lib.num(float(v))}\n" for v in LADDERS[name][0])


g.emit_asset("Assets/_SO_Assets/Games/TreelineSettings.asset", G_ASSET["TreelineSettings"],
             lib.header_for(G_SCRIPT["TreelineSettingsSO"], "TreelineSettings")
             + "".join(f"  {k}: {v}\n" for k, v in SCALARS)
             + "".join(ladder_yaml(n) for n in LADDERS))

# ── 4. Arcade card ───────────────────────────────────────────────────────────
# MinPlayers 1 / MinDomains 1: a run through the avenues against the clock is still a game (the field is finite).
# StartingElements: the card authors its own table because a Mass-Space game starts BOTH its elements at level 5 from
# I2 (the platform default would raise Mass alone, and I3 / I4's shielded avenues are taken whole only with Space 5).
DESCRIPTION = ("Squirrels only - a timed team race to build and take. Avenues of loose prisms stand round the core. "
               "Fly down the middle of one and your skimmer steals every prism on both sides into your colour, and "
               "each one pays boost. Lay Boost Rings to add mass of your own. A rival avenue is worth double - what "
               "you take from another team counts twice. The team that has built and taken the most volume when the "
               "clock runs out wins. Higher intensities add rails, shield the avenues and bend them.")
STARTING = "  StartingElements:\n" + "".join(
    f"  - Class: {SQUIRREL_ID}\n    Intensity: {i}\n    Levels:\n      Mass: 0.5\n      Charge: 0\n      Space: 0.5\n"
    f"      Time: 0\n" for i in (2, 3, 4))
g.emit_asset(CARD_REL, G_ASSET["ArcadeGameTreeline"],
             lib.header_for(EXISTING["SO_ArcadeGame"], "ArcadeGameTreeline") + f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: Treeline
  Description: {lib.wrap_yaml_scalar(DESCRIPTION)}
  IconActive: {{fileID: 21300000, guid: {EXISTING['IconActive']}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {EXISTING['IconInactive']}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {lib.card_background(CARD_REL)}, type: 3}}
  GolfScoring: 0
  SceneName: MinigameTreeline
  Vessels:
  - {{fileID: 11400000, guid: {EXISTING['Vessel_Squirrel']}, type: 2}}
  MinPlayersAllowed: 1
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 1
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 4
  ViewUserAction: 0
  PlayUserAction: 0
{STARTING}  ComebackRatePerScoreDeficit: {lib.num(COMEBACK_RATE)}
""")

# ── 5. Toasts ────────────────────────────────────────────────────────────────
if TOASTS:
  g.emit_asset("Assets/_SO_Assets/Game Toasts/GameToastConfig_Treeline.asset", G_ASSET["GameToastConfigTreeline"],
             lib.header_for(EXISTING["GameToastConfigSO"], "GameToastConfig_Treeline") +
             f"  gameMode: {MODE_ID}\n  toasts:\n" +
             lib.toast(TOAST_LEAD, "{0} takes the lead - {1} built and taken", tint_domain=1, domain_names=0) +
             lib.toast(TOAST_HINT, "Fly down the middle of an avenue - your skimmer steals both sides, and a rival "
                       "avenue counts double", domain_names=0) +
             lib.toast(30, "Comeback system is on", domain_names=0, alpha=0.9))
  g.register_toast_config(G_ASSET["GameToastConfigTreeline"])

# ── 6. The arena: a bare nucleus cell per rung (the platform's ladder adds Mass fauna at I4) ──
for r in RUNGS:
    i = r["i"]
    TH = ladder(r)
    g.emit_asset(f"{CELL_DIR}/Treeline Spawn Profile {i}.asset", G_ASSET[f"TreelineSpawnProfile{i}"],
                 lib.header_for(EXISTING["SpawnProfileSO"], f"Treeline Spawn Profile {i}") + """  FloraExcludeLocalDomain: 0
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
    bend = f"on a {int(r['arc'])} u bend" if r["arc"] > 0 else "straight"
    desc = (f"{r['label']} - intensity {i} of Treeline - {r['blurb']}. The standard {int(MEMBRANE_RADIUS)} u cell with "
            f"its nucleus (~{int(NUCLEUS_RADIUS)} u), no environment and no flora. The field ({r['avenues']} avenues of "
            f"{r['rails']} rails, {bend}, {r['prisms']:,} fins of {int(FIN_WIDTH)} x {int(FIN_DEPTH)} x {int(FIN_LENGTH)} u, {r['shielded']:,} of them "
            f"shielded) is laid by TreelineController. {r['omni']} omni crystals respawn inside the nucleus (the scene's "
            f"CrystalManager). Frenzy sits 25% above the full arena ({TH['maxCount']:,} prisms, {TH['maxVolume']:,} "
            f"volume). Authored by Tools/Build/author_treeline_assets.py - re-run it rather than hand-editing.")
    g.emit_asset(f"{CELL_DIR}/Treeline Cell Config {i}.asset", G_ASSET[f"TreelineCellConfig{i}"],
                 lib.header_for(EXISTING["CellConfigDataSO"], f"Treeline Cell Config {i}") + f"""  CellName: Treeline
  Description: {lib.wrap_yaml_scalar(desc)}
  Icon: {{fileID: 21300000, guid: {EXISTING['CellIcon']}, type: 3}}
  Difficulty: {i}
  CellEndGameScore: 0
  MembranePrefab: {{fileID: {MEMBRANE_FILEID}, guid: {EXISTING['CapsuleMembrane_prefab']}, type: 3}}
  NucleusPrefab: {{fileID: {NUCLEUS_FILEID}, guid: {EXISTING['Nucleus_prefab']}, type: 3}}
  CytoplasmPrefab: {{fileID: {CYTOPLASM_FILEID}, guid: {EXISTING['Cytoplasm_prefab']}, type: 3}}
  CytoplasmShardDistance: 0
  CellModifiers: []
  SpawnProfile: {{fileID: 11400000, guid: {G_ASSET[f'TreelineSpawnProfile{i}']}, type: 2}}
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

CELLS = [G_ASSET[f"TreelineCellConfig{i}"] for i in (1, 2, 3, 4)]


def cell_list(guids):
    return "".join(f"  - {{fileID: 11400000, guid: {gd}, type: 2}}\n" for gd in guids)


def monitor(script_guid):
    return (f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: \n  m_EditorClassIdentifier: \n  ShowTopMostFoldoutHeaderGroup: 1\n  _updateInterval: 1\n"
            f"  duration: {ROUND_SECONDS}\n")


def controller_tail(settings_guid, rule_guid):
    return (f"  settings: {{fileID: 11400000, guid: {settings_guid}, type: 2}}\n"
            f"  rule: {{fileID: 11400000, guid: {rule_guid}, type: 2}}\n"
            "  arenaCell: {fileID: 1700000065}\n"
            f"  balePrefab: {{fileID: {SPAWNABLE_PRISM_FILEID}, guid: {EXISTING['SpawnablePrism']}, type: 3}}\n"
            f"  nucleusRadius: {int(NUCLEUS_RADIUS)}\n"
            f"  membraneRadius: {int(MEMBRANE_RADIUS)}\n")


# The omni crystals are Haul's block unchanged (4 / 3 / 3 / 2 inside the nucleus); the Squirrel's bursts into a ring of
# shielded blocks, which is mass on the books.
OMNI = ("  noNucleusSpawnRadius: 200\n  crystalCountMode: 2\n  fixedCrystalCount: 1\n"
        "  extraCrystalsToSpawnBeyondPlayerCount: 0\n  crystalCountByIntensity:\n"
        + "".join(f"  - CrystalsPerPlayer: 0\n    ExtraCrystals: {r['omni']}\n" for r in RUNGS))
MONITOR = monitor(G_SCRIPT["TreelineTimeTurnMonitor"])
CONTROLLER_TAIL = controller_tail(G_ASSET["TreelineSettings"], G_ASSET["TreelineScoringRule"])
AI_DONOR = f"  - vesselClass: {THRESHER_ID}\n"
AI = f"  - vesselClass: {SQUIRREL_ID}\n"

# ── 7. Mode preview ──────────────────────────────────────────────────────────
g.emit_asset("Assets/_SO_Assets/Mode Previews/ModePreview_Treeline.asset", G_ASSET["ModePreviewTreeline"],
             lib.header_for(EXISTING["ModePreviewDefinitionSO"], "ModePreview_Treeline") + f"""  Mode: {MODE_ID}
  Notes: 'The bare nucleus cell at each intensity. OPEN-ENDED - the avenues are laid by TreelineController at match
    start, so a preview has none - it teaches the Boost Ring and the skim. Vessel pinned to Squirrel({SQUIRREL_ID}).'
  PreviewCell: {{fileID: 11400000, guid: {CELLS[0]}, type: 2}}
  PreviewCellsByIntensity:
{cell_list(CELLS)}  StructurePrefab: {{fileID: 0}}
  TrackSpawnablesByIntensity: []
  PreviewFauna: {{fileID: 0}}
  PreviewFaunaCount: 4
  Vessel: {SQUIRREL_ID}
  ObjectiveText: Fly down the avenues to steal them and lay Boost Rings - everything you build and take is score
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
g.register_preview(G_ASSET["ModePreviewTreeline"])

# ── 8. Scene: Haul's, with the identity, the monitor, the cells and the AI hulls swapped ──
errors = []


def build_clone():
    scene = g.read(DONOR_SCENE)
    scene = lib.replace_block(scene, monitor(DONOR["HaulTimeTurnMonitor"]), MONITOR, "turn monitor")
    scene = lib.replace_block(scene, controller_tail(DONOR["HaulSettings"], DONOR["HaulScoringRule"]),
                              CONTROLLER_TAIL, "controller fields")
    scene = lib.swap_guid(scene, DONOR["HaulController"], G_SCRIPT["TreelineController"], "controller")
    scene = lib.replace_block(scene, "  CellConfigs:\n" + cell_list(DONOR_CELLS) + "  cellTypeChoiceOptions: 1\n",
                              "  CellConfigs:\n" + cell_list(CELLS) + "  cellTypeChoiceOptions: 1\n", "cell list")
    n = scene.count(AI_DONOR)
    assert n == 4, f"donor scene has {n} Thresher AI seats, expected 4"
    assert OMNI in scene, "donor scene's omni crystal block has moved on"
    return scene.replace(AI_DONOR, AI)


AUTHORED_BLOCKS = ["  CellConfigs:\n" + cell_list(CELLS) + "  cellTypeChoiceOptions: 1\n", OMNI, MONITOR,
                   CONTROLLER_TAIL]
SCENE_REL = f"{lib.SCENES_DIR}/MinigameTreeline.unity"
scene, scene_errs = lib.committed_scene(SCENE_REL, build_clone, AUTHORED_BLOCKS)
errors += scene_errs
g.emit_scene("MinigameTreeline", G_ASSET["MinigameTreeline.unity"], scene)

# ── 9. Registries ────────────────────────────────────────────────────────────
g.register_arcade_card(G_ASSET["ArcadeGameTreeline"])
g.register_always_unlocked()
g.register_build_scene("MinigameHaul", "MinigameTreeline", G_ASSET["MinigameTreeline.unity"])
g.set_end_condition("treelineRoundSeconds", after="gorgeRoundSeconds", value=ROUND_SECONDS)

# ══ VALIDATE EVERYTHING BEFORE WRITING ANYTHING ═════════════════════════════
at_quarter = 0.25 * REFERENCE_DOMAIN_SCORE * COMEBACK_RATE
if at_quarter < 1.0:
    errors.append(f"comeback rate {COMEBACK_RATE} buys {at_quarter:.2f} levels a quarter of the reference "
                  f"({REFERENCE_DOMAIN_SCORE:.0f}) behind (< 1)")
volumes = [r["volume"] for r in RUNGS]
if any(b <= a for a, b in zip(volumes, volumes[1:])):
    errors.append(f"the field must be worth more every rung: {volumes}")
for r in RUNGS:
    if r["prisms"] > 3500:
        errors.append(f"I{r['i']}: {r['prisms']} rail prisms - keep the field under the collider budget")
    if r["min_radius"] < NUCLEUS_RADIUS + 40:
        errors.append(f"I{r['i']}: an avenue comes within {r['min_radius']:.0f} u of the centre - inside the nucleus")
    if r["min_radius"] < SPAWN_RING + 60:
        errors.append(f"I{r['i']}: an avenue at {r['min_radius']:.0f} u stands on the spawn ring ({SPAWN_RING} u)")
    if r["max_radius"] > MEMBRANE_RADIUS - 80:
        errors.append(f"I{r['i']}: an avenue reaches {r['max_radius']:.0f} u - into the membrane")
    if r["gap"] < 150:
        errors.append(f"I{r['i']}: two avenues pass {r['gap']:.0f} u apart - closer than a run-up")
    if r["arc"] > 0 and r["arc"] < 250:
        errors.append(f"I{r['i']}: a {r['arc']:.0f} u bend is tighter than a boosted Squirrel holds")
    if BORE_HALF_WIDTH >= 7.5:
        errors.append("a rail's inner face is out of the resting skimmer's reach (diameter 15)")
    if BORE_HALF_WIDTH < 4.5:
        errors.append("the bore is narrower than the hull")
    if r["plain_volume"] < 1.5 * REFERENCE_PILOTS * TRAIL_ROUND:
        errors.append(f"I{r['i']}: the field's {r['plain_volume']:,.0f} plain volume is under one and a half times "
                      f"{REFERENCE_PILOTS} pilots' cruise trail ({TRAIL_ROUND:,.0f} each) - the trail would decide")
if RING_VOLUME * 6 > RUNGS[0]["volume"] / 2:
    errors.append("six Boost Rings outweigh half the I1 field - the avenues would not matter")
RING_BORE = tube("radius") - tube("prismScale") / 2
if not RING_BORE - 1.0 <= BORE_HALF_WIDTH <= RING_BORE:
    errors.append(f"the Boost Ring's bore is {RING_BORE}, the avenue's {BORE_HALF_WIDTH}: an avenue is meant to be flown "
                  f"like the ring (re-derive TreelineGrove.BoreHalfWidth; do not edit the vessel)")
for name, (values, way) in LADDERS.items():
    pairs = list(zip(values, values[1:]))
    if any((b < a) if way == "up" else (b > a) for a, b in pairs):
        errors.append(f"AI ladder {name} must run {way} from Easy to Legendary")

# The twin and the C# agree: the ladder table and the constants.
grove_cs = g.read(SCRIPT_PATHS["TreelineGrove"])
for r in RUNGS:
    row = (f"{r['i'] if r['i'] < 4 else '_'} => new Rung({r['avenues']}, {r['rails']}, {lib.num(r['length'])}f, "
           f"{lib.num(r['arc'])}f, {r['band']:.2f}f, {r['sc']}, {r['cy']}),")
    if row not in grove_cs:
        errors.append(f"TreelineGrove.ForIntensity no longer has '{row}' - the generator's RUNGS and the C# disagree")
for needle in (f"FinWidth = {lib.num(FIN_WIDTH)}f;", f"FinDepth = {lib.num(FIN_DEPTH)}f;",
               f"FinLength = {lib.num(FIN_LENGTH)}f;", f"BoreHalfWidth = {lib.num(BORE_HALF_WIDTH)}f;",
               "RailOffset = BoreHalfWidth + 0.5f * FinDepth;", f"Pitch = {lib.num(PITCH)}f;",
               "new Vector3(FinWidth, FinDepth, FinLength);", f"NucleusMargin = {lib.num(NUCLEUS_MARGIN)}f;",
               f"MembraneMargin = {lib.num(MEMBRANE_MARGIN)}f;", "const float GoldenAngle = 2.39996323f;",
               "float turn = avenue * GoldenAngle * 1.7f;", "Mathf.FloorToInt(Length / Pitch) + 1"):
    if needle not in grove_cs:
        errors.append(f"TreelineGrove no longer has '{needle}' - re-derive the generator's twin")

# The settings asset and the C# agree on every field the generator writes.
settings_cs = g.read(SCRIPT_PATHS["TreelineSettingsSO"])
for field in [k for k, _ in SCALARS] + list(LADDERS):
    if not re.search(rf"public (?:int|float)(?:\[\])? {field} = ", settings_cs):
        errors.append(f"TreelineSettingsSO has no public field '{field}' - the asset and the C# disagree")
for name, (values, _) in LADDERS.items():
    init = "{ " + ", ".join(lib.num(float(v)) + "f" for v in values) + " }"
    if f"public float[] {name} = {init};" not in settings_cs:
        errors.append(f"TreelineSettingsSO.{name}'s initializer is not {init} - the asset and the C# disagree")
rule_cs = g.read(SCRIPT_PATHS["TreelineScoringRuleSO"])
for field in ("pilotScoreText", "pilotBooksLine", "teamBooksLine", "victoryHeader", "defeatHeader", "revealLabel"):
    if f"[SerializeField] string {field} = " not in rule_cs:
        errors.append(f"TreelineScoringRuleSO has no authored field '{field}'")

# The load-bearing assumptions about the Squirrel and the books. A change that breaks one breaks the mode.
if "PrismEffectHelper.Steal(prismImpactee, status, superSteal)" not in g.read(STEAL_CS):   # (destroys instead in a Frenzy cell)
    errors.append("SkimmerStealPrismEffectSO no longer steals on a skim - Treeline's Space verb is that steal")
stats_cs = g.read("Assets/_Scripts/Controller/Managers/StatsManager.cs")
for needle in ("ledger.AddCreated(thief.Name, volume);",
               "if (InBooks(prismStats)) gameData.VolumeLedger.AddCreated(roundStats.Name, prismStats.Volume);"):
    if needle not in stats_cs:
        errors.append(f"StatsManager no longer has '{needle}' - Treeline relies on the platform keeping the books")
controller = g.read(SCRIPT_PATHS["TreelineController"])
for banned in ("PerformShipControllerActions", "InputStatus", "R_VesselActionHandler", "SquirrelTubeAction"):
    if banned in controller:
        errors.append(f"TreelineController touches '{banned}' - its AI only steers and the mode changes no vessel")
for needle in ("SetExternalTargetProvider", "ClearExternalTargetProvider", "AIDifficultyFor", "TreelineGrove.Lay(",
               "gameData.VolumeLedger.Clear();", "gameData.VolumeLedger.CountLive(",
               *(["GameToastSituation.TreelineHint"] if TOASTS else []),
               "GameToastSituation.DomainRaceLeadChanged", "Domains.Blue"):
    if needle not in controller:
        errors.append(f"TreelineController no longer has '{needle}'")
if f"Treeline = {MODE_ID}," not in g.read("Assets/_Scripts/Data/Enums/GameModes.cs"):
    errors.append(f"GameModes.Treeline is not {MODE_ID}")
if TOASTS and f"TreelineHint = {TOAST_HINT}," not in g.read("Assets/_Scripts/Data/Enums/GameToastSituation.cs"):
    errors.append(f"GameToastSituation.TreelineHint is not {TOAST_HINT}")

# The scene: every new identity present, every donor one gone, four Squirrel AIs.
if scene is not None:
    for name, gd in {"controller": G_SCRIPT["TreelineController"], "monitor": G_SCRIPT["TreelineTimeTurnMonitor"],
                     "settings": G_ASSET["TreelineSettings"], "rule": G_ASSET["TreelineScoringRule"],
                     **{f"cell {i + 1}": c for i, c in enumerate(CELLS)}}.items():
        if gd not in scene:
            errors.append(f"scene is missing the {name} ({gd})")
    for name, gd in {**DONOR, **{f"Haul cell {i}": c for i, c in enumerate(DONOR_CELLS, 1)}}.items():
        if gd in scene:
            errors.append(f"scene still references the donor's {name}")
    if scene.count(AI) != 4 or AI_DONOR in scene:
        errors.append("scene does not seat exactly four Squirrel AIs")
    if f"  duration: {ROUND_SECONDS}\n" not in scene:
        errors.append("scene's monitor carries no duration")

for r in RUNGS:
    print(f"  I{r['i']} {r['label']}: {r['avenues']} avenues x {r['rails']} rails, {r['prisms']} prisms "
          f"({r['shielded']} shielded), {r['volume']:,.0f} volume on the books, avenues {r['min_radius']:.0f}-"
          f"{r['max_radius']:.0f} u out, nearest pair {r['gap']:.0f} u")
print(f"comeback {COMEBACK_RATE} against a reference domain score of {REFERENCE_DOMAIN_SCORE:.0f} "
      f"({at_quarter:.2f} levels a quarter behind); a rail prism is {RAIL_PRISM:.0f} volume, a pilot's cruise trail {TRAIL_ROUND:,.0f} a round, a Boost Ring "
      f"{RING_VOLUME:.0f}")

g.finish(errors, referenced=EXISTING,
         minted=list(G_SCRIPT.values()) + list(G_ASSET.values())
                + [guid(f"folder/{AR}/Treeline"), guid(f"folder/{CELL_DIR}"), guid(f"text/{AR}/TREELINE.md")])
