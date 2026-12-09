#!/usr/bin/env python3
"""
Authors every serialized asset the Undermine game mode needs (GameModes.Undermine = 129).

Undermine is the Meerkat's MASS-SPACE game: ONE game for both elements, replacing Warren (Mass, 106) and Cave-in
(Space, 107) under Yash's core game rule (2026-12-02) and Garrett's rulings 2, 3, 8 and 12
(Docs/ArcadeRestructure/PLAN.md). It follows Treeline's shape (the Squirrel's Mass-Space game): a timed team race on
the volume books (VolumeLedger), each pilot scoring VC + VD, the controller posting the books into each pilot's
replicated Score and the rule folding a domain from those.

CREATION AND DESTRUCTION, ONE PAIR. Warren was building (volume standing in your colour, exit portals) and Cave-in was
breaking (a soliton swallows plates, fired prisms annihilate). Here both go on one set of books:
  build - the trail and the EXIT PORTAL every soliton rings its way out with (VC);
  raid  - a soliton formed beside a rival's mass swallows it and fires it out; each fired prism that strikes another
          breaks both, credited to the maker: a rival's prism broken is VD. With Steal (Space 5) every swallowed prism
          becomes the maker's: a neutral plate is VC, a rival's prism VC and VD.
A NEUTRAL plate broken while neutral is on nobody's books (it was nobody's volume, VolumeLedger.BookLoss). The plates
are ammunition (tunnel the one lying between you and a rival) and, with Steal, loot.

THE LADDER takes the better arena pieces of both old ladders (Warren's bare Barren-nucleus cell, Cave-in's Shatterplane
plates, referenced read-only through this mode's own cell configs) and the card's own starting elements (a Mass-Space
game raises both elements; the card owns its whole table, ElementLadder):
  I1 Burrow    - the bare cell, six omni crystals, every hull at rest: learn the build and the raid on a rival.
  I2 Billboards- ten plates facing out (Shatterplane 1), Space 5 from the start: Steal makes a swallowed plate yours.
  I3 Shelves   - stacks of three plates (Shatterplane 3), Mass 5 and Space 5: every exit portal a Danger Portal; the
                 platform adds team Mass crystals.
  I4 Reliquary - ribbed plates behind super-shielded grilles (Shatterplane 4), Mass 5 and Space 5; the platform's I4
                 brood hatches in the cell's controlling colour (ruling 8, option A).

NOTHING ABOUT THE MEERKAT CHANGES (the LOCKED vessel rule). The AI only steers (MeerkatArcadeSteer); the hull's own
autopilot forms the solitons. The scene is cloned from Treeline's (a timed monitor, a books controller, a bare nucleus
cell, omni crystals in the nucleus), with its identity, monitor, controller fields, cells, crystals, spawn ring and AI
hulls swapped.

Idempotent and deterministic (arcade_mode_lib). Run from the repo root:
    python3 Tools/Build/author_undermine_assets.py [--check]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402
import meerkat_games_common as mk  # noqa: E402
import shatterplane_budget as sb  # noqa: E402

MODE_ID = 129                # highest id + 1 on every branch on 2026-12-03 (216 refs scanned; Treeline is 128)
TOAST_HINT = 211             # 210 is Treeline's; 203-209 are held for other sessions (author_treeline_assets.py)
TOAST_LEAD = 130             # DomainRaceLeadChanged, posted by the controller's own lead sampler
ROUND_SECONDS = 90           # Docs/ARCADE_MATCH_LENGTH.md; EndConditionOverridesSO.DefaultUndermineRoundSeconds
g = lib.Generator(MODE_ID, "Undermine")
guid = lib.guid

AR = "Assets/_Scripts/Controller/Arcade"
SCRIPT_PATHS = {
    "UndermineController":      f"{AR}/Undermine/UndermineController.cs",
    "UndermineSettingsSO":      f"{AR}/Undermine/UndermineSettingsSO.cs",
    "UndermineScoringRuleSO":   f"{AR}/Undermine/UndermineScoringRuleSO.cs",
    "UndermineTimeTurnMonitor": f"{AR}/TurnMonitors/UndermineTimeTurnMonitor.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPT_PATHS}
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Undermine Cell"
G_ASSET = {
    "ArcadeGameUndermine":      guid("asset/ArcadeGameUndermine"),
    "UndermineScoringRule":     guid("asset/UndermineScoringRule"),
    "UndermineSettings":        guid("asset/UndermineSettings"),
    "GameToastConfigUndermine": guid("asset/GameToastConfigUndermine"),
    "ModePreviewUndermine":     guid("asset/ModePreviewUndermine"),
    "MinigameUndermine.unity":  guid("asset/MinigameUndermine.unity"),
}
for i in (1, 2, 3, 4):
    G_ASSET[f"UndermineCellConfig{i}"] = guid(f"asset/UndermineCellConfig{i}")
    G_ASSET[f"UndermineSpawnProfile{i}"] = guid(f"asset/UndermineSpawnProfile{i}")

# ── What it reads (never edits) ──────────────────────────────────────────────
EXISTING = dict(lib.SCRIPT_GUIDS)
EXISTING.update(lib.CARD_ART)
EXISTING["Vessel_Meerkat"] = lib.VESSELS["Meerkat"]
EXISTING["CapsuleMembrane_prefab"] = "6e330f85972faf843b8a128e7166f7b5"   # the standard 1,200 u cell
EXISTING["Nucleus_prefab"] = "b9cf1833fa2493d4b8724ccb6740fb3a"          # Barren's nucleus (~392 u radius)
EXISTING["Cytoplasm_prefab"] = lib.CELL_VISUALS["Cytoplasm_prefab"] if "Cytoplasm_prefab" in lib.CELL_VISUALS \
    else lib.CELL_VISUALS["CytoplasmPrefab"]
EXISTING["CellIcon"] = lib.CELL_VISUALS["CellIcon"]
PLATE_PREFAB_FILEID = 8800000000000203
for k in (1, 3, 4):
    EXISTING[f"SpawnableShatterplane{k}"] = lib.existing_guid(f"Assets/_Prefabs/Spawnables/SpawnableShatterplane{k}.prefab")
MEERKAT_ID = lib.VESSEL_CLASS_ID["Meerkat"]
SQUIRREL_ID = lib.VESSEL_CLASS_ID["Squirrel"]
SPAWNABLE = "Assets/_Scripts/Controller/Environment/MiniGameObjects/SpawnableShatterplane.cs"
PLATES_CS = "Assets/_Scripts/Controller/Environment/MiniGameObjects/ShatterplanePlates.cs"
PRISM_MOTION = "Assets/_Scripts/Controller/Prisms/PrismMotion.cs"
STATS = "Assets/_Scripts/Controller/Managers/StatsManager.cs"
LEDGER = "Assets/_Scripts/Controller/Managers/VolumeLedger.cs"

DONOR_SCENE = f"{lib.SCENES_DIR}/MinigameTreeline.unity"
DONOR = {
    "TreelineController":      guid("script/TreelineController"),
    "TreelineTimeTurnMonitor": guid("script/TreelineTimeTurnMonitor"),
    "TreelineSettings":        guid("asset/TreelineSettings"),
    "TreelineScoringRule":     guid("asset/TreelineScoringRule"),
}
DONOR_CELLS = [guid(f"asset/TreelineCellConfig{i}") for i in (1, 2, 3, 4)]

MEMBRANE_FILEID = 346633111830028674
NUCLEUS_FILEID = 7555898194514117247
CYTOPLASM_FILEID = 639495419069806261
MEMBRANE_RADIUS = 1200.0
NUCLEUS_RADIUS = 392.0
SPAWN_RING = int(sb.SPAWN_RING)   # 780: Shatterplane's, clear of every plate layout (Cave-in's ring)
SPAWN_OUTSIDE = 40
PILOTS = 9
REFERENCE_PILOTS = 4

# ── The ladder ───────────────────────────────────────────────────────────────
CENSUS = {r["i"]: sb.census(r) for r in sb.RUNGS}
PRISM_VOLUME = sb.TILE * sb.FILL * sb.TILE * sb.FILL * sb.THICKNESS   # one plate prism (50)
RUNGS = [
    dict(i=1, label="Burrow", plates=None, omni=6, mass=0, space=0,
         blurb="the bare cell - nothing to score but what pilots lay and raid"),
    dict(i=2, label="Billboards", plates=1, omni=4, mass=0, space=5,
         blurb="ten plates facing out, and every pilot starts at Space 5 - a soliton STEALS what it swallows"),
    dict(i=3, label="Shelves", plates=3, omni=3, mass=5, space=5,
         blurb="stacks of three plates, Mass 5 and Space 5 - every exit portal a Danger Portal"),
    dict(i=4, label="Reliquary", plates=4, omni=2, mass=5, space=5,
         blurb="plates behind super-shielded grilles, Mass 5 and Space 5, and the brood hatches"),
]
for r in RUNGS:
    c = CENSUS[r["plates"]] if r["plates"] else None
    r["prisms"] = c["total"] if c else 0
    r["movable"] = c["breakable"] if c else 0          # super-shielded mass is never swallowed, so never stolen
    r["volume"] = r["movable"] * PRISM_VOLUME
    r["reach"] = c["reach"] if c else 0.0

# The trail model: what one Meerkat lays a second, read off the shipped hull (Warren's model, unchanged).
PREFAB = g.read(mk.PREFAB)


def one(src, pattern, what):
    m = re.search(pattern, src, re.M)
    assert m, f"{what} not found in {mk.PREFAB}"
    return float(m.group(1))


BASE = re.search(r"^  BaseScale: \{x: ([0-9.]+), y: ([0-9.]+), z: ([0-9.]+)\}", PREFAB, re.M)
assert BASE, "Meerkat.prefab BaseScale not found"
base_x, base_y, base_z = (float(v) for v in BASE.groups())
x_scaler = one(PREFAB, r"^  XScaler: ([0-9.]+)$", "XScaler")
wavelength = one(PREFAB, r"^  initialWavelength: ([0-9.]+)$", "initialWavelength")
cruise = one(PREFAB, r"^\s*DefaultMinimumSpeed:\s*([0-9.]+)$", "DefaultMinimumSpeed") \
    + one(PREFAB, r"^\s*DefaultThrottleScaler:\s*([0-9.]+)$", "DefaultThrottleScaler")
KEY_VOLUME = (base_x * x_scaler / 2.0) * base_y * base_z     # VesselPrismController.CreateBlock, x halved
LAY_RATE = KEY_VOLUME * cruise / wavelength                    # volume / second, one pilot at cruise
TRAIL_ROUND = LAY_RATE * ROUND_SECONDS                         # one pilot cruising the whole round

# A reference domain's score: two pilots laying half the round (Warren's reference) plus a third of the I2 plates
# taken (Treeline's). A quarter of it behind must buy at least one element level; the rate is chosen to buy 1.5.
REFERENCE_DOMAIN_SCORE = 2 * 0.5 * TRAIL_ROUND + RUNGS[1]["volume"] / 3
COMEBACK_RATE = round(1.5 / (0.25 * REFERENCE_DOMAIN_SCORE), 6)


def thresholds(r):
    """PhaseThresholds: the cell grows nothing; Frenzy sits 25 % above the whole arena plus nine pilots' whole-round
    trail and portals, generously bounded, and never fires; Restless at 7 % of it (Treeline's rule)."""
    laid = PILOTS * ROUND_SECONDS * 30
    count = r["prisms"] + laid
    volume = r["prisms"] * PRISM_VOLUME + laid * 100
    fe, fev = round(count * 1.25), round(volume * 1.25)
    return dict(RestlessEnter=round(fe * 0.07), RestlessExit=round(fe * 0.05), FrenzyEnter=fe,
                FrenzyExit=round(fe * 0.85), RestlessEnterVolume=round(fev * 0.07),
                RestlessExitVolume=round(fev * 0.05), FrenzyEnterVolume=fev, FrenzyExitVolume=round(fev * 0.85),
                maxCount=round(count), maxVolume=round(volume))


CARD_REL = "Assets/_SO_Assets/Games/ArcadeGameUndermine.asset"

# ── 1. .cs.meta, folders, doc ────────────────────────────────────────────────
for k, p in SCRIPT_PATHS.items():
    g.script_meta(p, G_SCRIPT[k])
g.folder_meta(f"{AR}/Undermine")
g.folder_meta(CELL_DIR)
g.text_meta(f"{AR}/UNDERMINE.md")
mk.shared_metas(g)

# ── 2. Scoring rule (Treeline's books rule; metric 12 names the element, the books are the score) ──
RULE_TEXT = {
    "pilotScoreText": "'{score}'",
    "pilotBooksLine": "'{total} = {built} built + {taken} taken'",
    "teamBooksLine": "'{built} built  {taken} taken  {total} total  {left} standing'",
    "victoryHeader": "VICTORY",
    "defeatHeader": "DEFEAT",
    "revealLabel": "BUILT AND TAKEN",
}
g.emit_asset("Assets/_SO_Assets/Scoring Rules/UndermineScoringRule.asset", G_ASSET["UndermineScoringRule"],
             lib.header_for(G_SCRIPT["UndermineScoringRuleSO"], "UndermineScoringRule")
             + "  metric: 12\n  golfRules: 0\n"
             + "".join(f"  {k}: {v}\n" for k, v in RULE_TEXT.items()))

# ── 3. Settings (AI ladders: index = AI difficulty - 1; Easy, Medium, Hard, Legendary) ──
LADDERS = {
    "aiRetargetSeconds":   ([3.5, 2.8, 2.1, 1.5], "down"),
    "aiRaidChance":        ([0.15, 0.25, 0.35, 0.45], "up"),
    "aiRaidRange":         ([300, 450, 600, 800], "up"),
    "aiRaidBehindSeconds": ([0.5, 1, 1.5, 2], "up"),
    "aiMineChance":        ([0.3, 0.45, 0.6, 0.7], "up"),
    "aiChoicesPerPlate":   ([2, 3, 4, 5], "up"),
    "aiAimAtRivalChance":  ([0.1, 0.3, 0.5, 0.7], "up"),
    "aiAimError":          ([100, 65, 35, 15], "down"),
}
HEAD = {"booksSampleSeconds": 0.5, "leadAnnounceAfterSeconds": 20, "leadAnnounceMinGapSeconds": 10}
SHARED = {"aiCrystalReach": 400, "aiFaceSpread": 0.8, "aiPlateRange": 900, "aiLayClearance": 120,
          "aiLayOuterFraction": 0.75}
g.emit_asset("Assets/_SO_Assets/Games/UndermineSettings.asset", G_ASSET["UndermineSettings"],
             lib.header_for(G_SCRIPT["UndermineSettingsSO"], "UndermineSettings")
             + "".join(f"  {k}: {lib.num(float(v))}\n" for k, v in HEAD.items())
             + "".join(mk.ladder_yaml(n, LADDERS) for n in LADDERS)
             + "".join(f"  {k}: {lib.num(float(v))}\n" for k, v in SHARED.items()))


# ── 4. Arcade card ───────────────────────────────────────────────────────────
def starting_rows():
    rows = ""
    for r in RUNGS:
        if not (r["mass"] or r["space"]):
            continue
        rows += (f"  - Class: {MEERKAT_ID}\n    Intensity: {r['i']}\n    Levels:\n"
                 f"      Mass: {lib.num(r['mass'] / 10)}\n      Charge: 0\n"
                 f"      Space: {lib.num(r['space'] / 10)}\n      Time: 0\n")
    return rows


# MinPlayers 2 / MinDomains 2: the raid needs a rival (Warren's rule); AI backfill seats the rest. 9 pilots, at most 3
# a team (ruling 3; SO_ArcadeGame.MaxPerTeam's default). No colons in the description (the Serpentine trap).
DESCRIPTION = ("Meerkats only - a timed team race to build and to break. Everything you lay is yours - your trail, "
               "and the exit portal every soliton rings its way out with. Form a soliton beside a rival's mass and it "
               "swallows it and fires it out, and every prism it fires breaks the next one it hits. Tunnel a plate "
               "that hangs between you and a rival and its prisms cave in their side. The team that has built and "
               "taken the most volume when the clock runs out wins. Higher intensities hang plates in the cell, start "
               "everyone at Space 5 (a soliton steals what it swallows) and Mass 5 (danger portals), and hatch the "
               "brood.")
g.emit_asset(CARD_REL, G_ASSET["ArcadeGameUndermine"],
             lib.header_for(EXISTING["SO_ArcadeGame"], "ArcadeGameUndermine") + f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: Undermine
  Description: {lib.wrap_yaml_scalar(DESCRIPTION)}
  IconActive: {{fileID: 21300000, guid: {EXISTING['IconActive']}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {EXISTING['IconInactive']}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {lib.card_background(CARD_REL)}, type: 3}}
  GolfScoring: 0
  SceneName: MinigameUndermine
  Vessels:
  - {{fileID: 11400000, guid: {EXISTING['Vessel_Meerkat']}, type: 2}}
  MinPlayersAllowed: 2
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 2
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 4
  ViewUserAction: 0
  PlayUserAction: 0
  StartingElements:
{starting_rows()}  ComebackRatePerScoreDeficit: {lib.num(COMEBACK_RATE)}
""")

# ── 5. Toasts ────────────────────────────────────────────────────────────────
g.emit_asset("Assets/_SO_Assets/Game Toasts/GameToastConfig_Undermine.asset", G_ASSET["GameToastConfigUndermine"],
             lib.header_for(EXISTING["GameToastConfigSO"], "GameToastConfig_Undermine") +
             f"  gameMode: {MODE_ID}\n  toasts:\n" +
             lib.toast(TOAST_LEAD, "{0} takes the lead - {1} built and taken", tint_domain=1, domain_names=0) +
             lib.toast(TOAST_HINT, "Your trail and portals are yours. Form a soliton beside their mass - it swallows "
                       "it and fires it back to break the rest", domain_names=0) +
             lib.toast(30, "Comeback system is on", domain_names=0, alpha=0.9))
g.register_toast_config(G_ASSET["GameToastConfigUndermine"])

# ── 6. The arena: a bare nucleus cell, with Shatterplane's plates from I2 ──
SPAWN_PROFILE_BODY = """  FloraExcludeLocalDomain: 0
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
"""
for r in RUNGS:
    i = r["i"]
    TH = thresholds(r)
    g.emit_asset(f"{CELL_DIR}/Undermine Spawn Profile {i}.asset", G_ASSET[f"UndermineSpawnProfile{i}"],
                 lib.header_for(EXISTING["SpawnProfileSO"], f"Undermine Spawn Profile {i}") + SPAWN_PROFILE_BODY)
    if r["plates"]:
        env = (f"{{fileID: {PLATE_PREFAB_FILEID}, guid: {EXISTING[f'SpawnableShatterplane{r['plates']}']}, type: 3}}")
        env_intensity = r["plates"]
        arena = (f"Shatterplane's plates (layout {r['plates']}, {r['prisms']:,} neutral prisms, {r['movable']:,} of them "
                 f"a soliton can move), read-only")
    else:
        env, env_intensity, arena = "{fileID: 0}", i, "no environment"
    desc = (f"{r['label']} - intensity {i} of Undermine - {r['blurb']}. The standard {int(MEMBRANE_RADIUS)} u cell "
            f"with its nucleus (~{int(NUCLEUS_RADIUS)} u), {arena}, no flora. {r['omni']} omni crystals respawn inside "
            f"the nucleus (the scene's CrystalManager). Frenzy sits 25% above the full arena ({TH['maxCount']:,} "
            f"prisms, {TH['maxVolume']:,} volume). Authored by Tools/Build/author_undermine_assets.py - re-run it "
            f"rather than hand-editing.")
    g.emit_asset(f"{CELL_DIR}/Undermine Cell Config {i}.asset", G_ASSET[f"UndermineCellConfig{i}"],
                 lib.header_for(EXISTING["CellConfigDataSO"], f"Undermine Cell Config {i}") + f"""  CellName: Undermine
  Description: {lib.wrap_yaml_scalar(desc)}
  Icon: {{fileID: 21300000, guid: {EXISTING['CellIcon']}, type: 3}}
  Difficulty: {i}
  CellEndGameScore: 0
  MembranePrefab: {{fileID: {MEMBRANE_FILEID}, guid: {EXISTING['CapsuleMembrane_prefab']}, type: 3}}
  NucleusPrefab: {{fileID: {NUCLEUS_FILEID}, guid: {EXISTING['Nucleus_prefab']}, type: 3}}
  CytoplasmPrefab: {{fileID: {CYTOPLASM_FILEID}, guid: {EXISTING['Cytoplasm_prefab']}, type: 3}}
  CytoplasmShardDistance: 0
  CellModifiers: []
  SpawnProfile: {{fileID: 11400000, guid: {G_ASSET[f'UndermineSpawnProfile{i}']}, type: 2}}
  EnvironmentPrefab: {env}
  EnvironmentIntensity: {env_intensity}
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

CELLS = [G_ASSET[f"UndermineCellConfig{i}"] for i in (1, 2, 3, 4)]


def cell_list(guids):
    return "".join(f"  - {{fileID: 11400000, guid: {gd}, type: 2}}\n" for gd in guids)


def monitor(script_guid):
    return (f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: \n  m_EditorClassIdentifier: \n  ShowTopMostFoldoutHeaderGroup: 1\n  _updateInterval: 1\n"
            f"  duration: {ROUND_SECONDS}\n")


TREELINE_TAIL = ("  settings: {{fileID: 11400000, guid: {s}, type: 2}}\n"
                 "  rule: {{fileID: 11400000, guid: {r}, type: 2}}\n"
                 "  arenaCell: {{fileID: 1700000065}}\n"
                 "  balePrefab: {{fileID: 4563009547826722997, guid: ed9defc56162b4b4588e61c20984b6d9, type: 3}}\n"
                 "  nucleusRadius: 392\n"
                 "  membraneRadius: 1200\n")
CONTROLLER_TAIL = (f"  settings: {{fileID: 11400000, guid: {G_ASSET['UndermineSettings']}, type: 2}}\n"
                   f"  rule: {{fileID: 11400000, guid: {G_ASSET['UndermineScoringRule']}, type: 2}}\n"
                   "  arenaCell: {fileID: 1700000065}\n")


def spawn_block(ring):
    return (f"  arrangeSpawnPointsAroundCell: 1\n  spawnDistanceOutsideNucleus: {SPAWN_OUTSIDE}\n"
            f"  spawnRingRadiusFloor: {ring}\n  spawnRingRadiusFloorByIntensity:\n"
            + "".join(f"  - {ring}\n" for _ in RUNGS) + "  spawnFormation: 0\n")


def omni_block(counts):
    return ("  noNucleusSpawnRadius: 200\n  crystalCountMode: 2\n  fixedCrystalCount: 1\n"
            "  extraCrystalsToSpawnBeyondPlayerCount: 0\n  crystalCountByIntensity:\n"
            + "".join(f"  - CrystalsPerPlayer: 0\n    ExtraCrystals: {n}\n" for n in counts))


SPAWN = spawn_block(SPAWN_RING)
DONOR_SPAWN = spawn_block(450)
OMNI = omni_block([r["omni"] for r in RUNGS])
DONOR_OMNI = omni_block([4, 3, 3, 2])
MONITOR = monitor(G_SCRIPT["UndermineTimeTurnMonitor"])
CELL_BLOCK = "  CellConfigs:\n" + cell_list(CELLS) + "  cellTypeChoiceOptions: 1\n"
AI_DONOR = f"  - vesselClass: {SQUIRREL_ID}\n"
AI = f"  - vesselClass: {MEERKAT_ID}\n"

# ── 7. Mode preview ──────────────────────────────────────────────────────────
g.emit_asset("Assets/_SO_Assets/Mode Previews/ModePreview_Undermine.asset", G_ASSET["ModePreviewUndermine"],
             lib.header_for(EXISTING["ModePreviewDefinitionSO"], "ModePreview_Undermine") + f"""  Mode: {MODE_ID}
  Notes: 'The bare nucleus cell at I1, Shatterplane''s plates from I2. OPEN-ENDED - it scores the volume books;
    a solo preview teaches the trail, the exit portal every soliton lays, and tunnelling a plate. Vessel pinned to
    Meerkat({MEERKAT_ID}).'
  PreviewCell: {{fileID: 11400000, guid: {CELLS[0]}, type: 2}}
  PreviewCellsByIntensity:
{cell_list(CELLS)}  StructurePrefab: {{fileID: 0}}
  TrackSpawnablesByIntensity: []
  PreviewFauna: {{fileID: 0}}
  PreviewFaunaCount: 4
  Vessel: {MEERKAT_ID}
  ObjectiveText: Lay your trail and form solitons - build your mass and tunnel through theirs
  ObjectiveMetric: 12
  ObjectiveTarget: 0
  DurationSeconds: 60
  SpawnFromCellRing: 1
  SpawnDistanceOutsideNucleus: {SPAWN_OUTSIDE}
  SpawnRingRadiusFloor: {SPAWN_RING}
  SpawnRingRadiusFloorByIntensity:
""" + "".join(f"  - {SPAWN_RING}\n" for _ in RUNGS) + """  SpawnFormation: 0
  SpawnPoints: []
""")
g.register_preview(G_ASSET["ModePreviewUndermine"])

# ── 8. Scene: Treeline's, with the identity, monitor, controller fields, cells, ring, crystals and AI hulls swapped ──
errors = []


def build_clone():
    scene = g.read(DONOR_SCENE)
    scene = lib.replace_block(scene, monitor(DONOR["TreelineTimeTurnMonitor"]), MONITOR, "turn monitor")
    scene = lib.replace_block(scene, TREELINE_TAIL.format(s=DONOR["TreelineSettings"], r=DONOR["TreelineScoringRule"]),
                              CONTROLLER_TAIL, "controller fields")
    scene = lib.swap_guid(scene, DONOR["TreelineController"], G_SCRIPT["UndermineController"], "controller")
    scene = lib.replace_block(scene, "  CellConfigs:\n" + cell_list(DONOR_CELLS) + "  cellTypeChoiceOptions: 1\n",
                              CELL_BLOCK, "cell list")
    scene = lib.replace_block(scene, DONOR_SPAWN, SPAWN, "spawn ring")
    scene = lib.replace_block(scene, DONOR_OMNI, OMNI, "omni crystals")
    n = scene.count(AI_DONOR)
    assert n == 4, f"donor scene has {n} Squirrel AI seats, expected 4"
    return scene.replace(AI_DONOR, AI)


SCENE_REL = f"{lib.SCENES_DIR}/MinigameUndermine.unity"
scene, scene_errs = lib.committed_scene(SCENE_REL, build_clone, [CELL_BLOCK, SPAWN, OMNI, MONITOR, CONTROLLER_TAIL])
errors += scene_errs
g.emit_scene("MinigameUndermine", G_ASSET["MinigameUndermine.unity"], scene)

# ── 9. Registries ────────────────────────────────────────────────────────────
g.register_arcade_card(G_ASSET["ArcadeGameUndermine"])
g.register_always_unlocked()
g.register_build_scene("MinigameTreeline", "MinigameUndermine", G_ASSET["MinigameUndermine.unity"])
g.set_end_condition("undermineRoundSeconds", after="treelineRoundSeconds", value=ROUND_SECONDS)

# ══ VALIDATE EVERYTHING BEFORE WRITING ANYTHING ═════════════════════════════
at_quarter = 0.25 * REFERENCE_DOMAIN_SCORE * COMEBACK_RATE
if at_quarter < 1.0:
    errors.append(f"comeback rate {COMEBACK_RATE} buys {at_quarter:.2f} levels a quarter of the reference "
                  f"({REFERENCE_DOMAIN_SCORE:.0f}) behind (< 1)")
if not (KEY_VOLUME > 0 and LAY_RATE > 0):
    errors.append("the trail model read a zero-volume trail off Meerkat.prefab")
for r in RUNGS[1:]:
    if not r["plates"]:
        errors.append(f"I{r['i']}: every rung above I1 hangs plates - the raid on neutral mass is the Space half")
    elif r["volume"] < REFERENCE_PILOTS * TRAIL_ROUND:
        errors.append(f"I{r['i']}: the plates a soliton can move ({r['volume']:,.0f}) are worth less than "
                      f"{REFERENCE_PILOTS} pilots' whole-round trail ({TRAIL_ROUND:,.0f} each) - the trail would decide")
    if r["plates"] and CENSUS[r["plates"]]["missed"]:
        errors.append(f"I{r['i']}: Shatterplane layout {r['plates']} could not place every structure")
    if r["reach"] > SPAWN_RING - sb.SPAWN_CLEAR:
        errors.append(f"I{r['i']}: a plate reaches {r['reach']:.0f} u, within {sb.SPAWN_CLEAR:.0f} u of the spawn ring")
    if r["prisms"] > 7000:
        errors.append(f"I{r['i']}: {r['prisms']} plate prisms - keep the arena under the collider budget")
if SPAWN_RING <= NUCLEUS_RADIUS + SPAWN_OUTSIDE:
    errors.append("the spawn ring is inside the nucleus - a 0 or small floor starts every pilot in the core")
# The ladder: fewer crystals each rung, starting levels never falling, a starting level is 0 or exactly 5 (an L5).
for name, values, direction in (("omni crystals", [r["omni"] for r in RUNGS], "down"),
                                ("starting Mass", [r["mass"] for r in RUNGS], "up"),
                                ("starting Space", [r["space"] for r in RUNGS], "up"),
                                ("plate layouts", [r["plates"] or 0 for r in RUNGS], "up")):
    pairs = list(zip(values, values[1:]))
    if direction == "up" and any(b < a for a, b in pairs) or direction == "down" and any(b > a for a, b in pairs):
        errors.append(f"the {name} ladder must run {direction} with intensity ({values})")
for r in RUNGS:
    for el in ("mass", "space"):
        if r[el] not in (0, 5):
            errors.append(f"I{r['i']}: a starting {el} of {r[el]} buys no L5 and is not the ladder's point")

# The load-bearing assumptions about the Meerkat, the arena and the books, read from the shipped code (never edited).
portal = g.read(mk.PORTAL)
for needle in ("prisms.PrismSpawnChannel", "LayOne(channel, prisms.SpawnPrismType"):
    if needle not in portal:
        errors.append(f"MeerkatExitPortal no longer has '{needle}' - a portal would not be the pilot's booked mass")
swallow = g.read(mk.SWALLOW)
for needle in ("(t.Kit & MeerkatSolitonKit.KitSteal) != 0", "b.Prism.Steal(maker.PlayerName, maker.Domain);",
               "PrismMotion.Annihilate("):
    if needle not in swallow:
        errors.append(f"MeerkatSwallow no longer has '{needle}' - Undermine's raid (and Steal's loot) rests on it")
kit = g.read(mk.KIT)
for needle in ("KitSteal", "KitDanger"):
    if needle not in kit:
        errors.append(f"MeerkatSolitonKit no longer has '{needle}' - the starting levels would buy nothing")
motion = g.read(PRISM_MOTION)
for needle in ("struck.DamageByCollision(impact, domain, playerName", "mover.DamageByCollision(-impact, domain, playerName"):
    if needle not in motion:
        errors.append(f"PrismMotion.Annihilate no longer has '{needle}' - a raid would not be credited to its maker")
spawnable = g.read(SPAWNABLE)
for needle in ("public void CollectStructures(List<ShatterplanePlates.Structure> into)", "public float FrontOffset",
               "public int PlatesPerStack", "public float ShelfGap", "public float PlateWorldRadius", "Domains.Blue"):
    if needle not in spawnable:
        errors.append(f"SpawnableShatterplane no longer has '{needle}' - the plates are neutral and the AI reads them")
if "public readonly bool Screen;" not in g.read(PLATES_CS):
    errors.append("ShatterplanePlates.Structure lost Screen - the AI would mine the super-shielded grilles")
stats_cs = g.read(STATS)
for needle in ("ledger?.AddCreated(thief.Name, ledgerVolume >= 0f ? ledgerVolume : volume);",
               "gameData.VolumeLedger.AddCreated(roundStats.Name, prismStats.Volume);",
               "gameData.VolumeLedger.BookLoss(victimPlayerStats.Name, victimPlayerStats.Domain,"):
    if needle not in stats_cs:
        errors.append(f"StatsManager no longer has '{needle}' - Undermine relies on the platform keeping the books")
if "if (!string.IsNullOrEmpty(actor) && actor != victim && actorDomain != victimDomain)" not in g.read(LEDGER):
    errors.append("VolumeLedger.BookLoss changed who earns VD - re-read what a raid is worth")

errors += mk.enum_errors(g, "Undermine", MODE_ID, "UndermineHint", TOAST_HINT)
eco = g.read("Assets/_Scripts/ScriptableObjects/EndConditionOverridesSO.cs")
for needle in (f"DefaultUndermineRoundSeconds = {ROUND_SECONDS};", f"public int undermineRoundSeconds = {ROUND_SECONDS};",
               f"public int undermineRoundSecondsBuild = {ROUND_SECONDS};", "public int GetUndermineRoundSeconds()"):
    if needle not in eco:
        errors.append(f"EndConditionOverridesSO does not carry '{needle}' (ROUND_SECONDS)")

settings_cs = g.read(SCRIPT_PATHS["UndermineSettingsSO"])
errors += mk.ladder_errors(settings_cs, "UndermineSettingsSO", LADDERS, {**SHARED, **HEAD})
for field in list(HEAD) + list(SHARED) + list(LADDERS):
    if not re.search(rf"public (?:int|float)(?:\[\])? {field} = ", settings_cs):
        errors.append(f"UndermineSettingsSO has no public field '{field}' - the asset and the C# disagree")
errors += mk.steer_errors(g, [SCRIPT_PATHS["UndermineController"]])
rule_cs = g.read(SCRIPT_PATHS["UndermineScoringRuleSO"])
if "class UndermineScoringRuleSO : TreelineScoringRuleSO" not in rule_cs:
    errors.append("UndermineScoringRuleSO is no longer Treeline's books rule - the asset's fields are Treeline's")
base_rule = g.read(f"{AR}/Treeline/TreelineScoringRuleSO.cs")
for field in RULE_TEXT:
    if f"[SerializeField] string {field} = " not in base_rule:
        errors.append(f"TreelineScoringRuleSO has no authored field '{field}' - the rule asset writes it")
controller = g.read(SCRIPT_PATHS["UndermineController"])
for banned in ("R_VesselActionHandler", "MeerkatSolitonConfig", "SetNucleusWorldRadius"):
    if banned in controller:
        errors.append(f"UndermineController touches '{banned}' - the mode changes no vessel and no arena")
for needle in ("_steer.Arm(gameData, (int)GameModes.Undermine", "gameData.VolumeLedger.Clear();",
               "gameData.VolumeLedger.CountLive(", "GameToastSituation.UndermineHint",
               "GameToastSituation.DomainRaceLeadChanged", "MeerkatArcadeSteer.CollectPlates(",
               "[SerializeField] UndermineSettingsSO settings;", "[SerializeField] ScoringRuleSO rule;",
               "[SerializeField] Cell arenaCell;"):
    if needle not in controller:
        errors.append(f"UndermineController no longer has '{needle}'")
if "case GameModes.Undermine:" not in g.read("Assets/_Scripts/UI/MiniGameHUD.cs"):
    errors.append("MiniGameHUD has no objective provider for Undermine")

# The scene: every new identity present, every donor one gone, four Meerkat AIs, the round's duration.
if scene is not None:
    for name, gd in {"controller": G_SCRIPT["UndermineController"], "monitor": G_SCRIPT["UndermineTimeTurnMonitor"],
                     "settings": G_ASSET["UndermineSettings"], "rule": G_ASSET["UndermineScoringRule"],
                     **{f"cell {i + 1}": c for i, c in enumerate(CELLS)}}.items():
        if gd not in scene:
            errors.append(f"scene is missing the {name} ({gd})")
    for name, gd in {**DONOR, **{f"Treeline cell {i}": c for i, c in enumerate(DONOR_CELLS, 1)}}.items():
        if gd in scene:
            errors.append(f"scene still references the donor's {name}")
    if scene.count(AI) != 4 or AI_DONOR in scene:
        errors.append("scene does not seat exactly four Meerkat AIs")
    if "balePrefab:" in scene:
        errors.append("scene still carries Treeline's balePrefab field - Undermine lays no field")

for r in RUNGS:
    print(f"  I{r['i']} {r['label']}: plates {r['plates'] or '-'}, {r['prisms']:,} prisms ({r['movable']:,} movable, "
          f"{r['volume']:,.0f} volume), {r['omni']} omni, Mass {r['mass']} Space {r['space']}")
print(f"trail {LAY_RATE:.0f}/s a pilot at cruise, {TRAIL_ROUND:,.0f} a round; comeback {COMEBACK_RATE} against a "
      f"reference domain score of {REFERENCE_DOMAIN_SCORE:,.0f} ({at_quarter:.2f} levels a quarter behind)")

g.finish(errors, referenced=EXISTING,
         minted=list(G_SCRIPT.values()) + list(G_ASSET.values())
                + [guid(f"folder/{AR}/Undermine"), guid(f"folder/{CELL_DIR}"), guid(f"text/{AR}/UNDERMINE.md")]
                + mk.shared_minted())
