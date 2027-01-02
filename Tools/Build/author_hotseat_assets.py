#!/usr/bin/env python3
"""
Authors every serialized asset Hotseat needs (GameModes.Hotseat = 130), the one-nucleus PARTY game: three pilots, each
on a colour of their own, and whoever is inside the nucleus and nearest its centre scores. See
Assets/_Scripts/Controller/Arcade/HOTSEAT.md.

The arena is a wide cell of its own (the nucleus travels), in a scene cloned from MinigameBroodRush
with the controller, the turn monitor and the spawn ring swapped. The card lists every hull some other card already
flies, in the class list's order, bar the tiny ones (TOO_SMALL) and the slow ones (TOO_SLOW), so a hull that is not playable yet (the Termite, the Starling) is not offered.

Run from the repo root:  python3 Tools/Build/author_hotseat_assets.py [--check]
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402

MODE_ID = 130
g = lib.Generator(MODE_ID, "Hotseat")
guid = lib.guid
ARCADE = "Assets/_Scripts/Controller/Arcade"

SCRIPT_PATHS = {
    "HotseatController":    f"{ARCADE}/Hotseat/HotseatController.cs",
    "HotseatRules":         f"{ARCADE}/Hotseat/HotseatRules.cs",
    "HotseatScoringRuleSO": f"{ARCADE}/Hotseat/HotseatScoringRuleSO.cs",
    "HotseatCactusSO":      f"{ARCADE}/Hotseat/HotseatCactusSO.cs",
    "HotseatSettingsSO":    f"{ARCADE}/Hotseat/HotseatSettingsSO.cs",
    "HotseatTurnMonitor":   f"{ARCADE}/TurnMonitors/HotseatTurnMonitor.cs",
    "HotseatRulesTests":    "Assets/_Scripts/Tests/Editor/HotseatRulesTests.cs",
    "HotseatCourse":        f"{ARCADE}/Hotseat/HotseatCourse.cs",
    "HotseatControllerCourse": f"{ARCADE}/Hotseat/HotseatController.Course.cs",
    "HotseatFlight":        f"{ARCADE}/Hotseat/HotseatFlight.cs",
    "HotseatControllerAI":  f"{ARCADE}/Hotseat/HotseatController.AI.cs",
    "HotseatScenery":       f"{ARCADE}/Hotseat/HotseatScenery.cs",
    "HotseatPreview":       f"{ARCADE}/Hotseat/HotseatPreview.cs",
    "IModePreviewStage":    f"{ARCADE}/Preview/IModePreviewStage.cs",
    "HotseatFlightTests":   "Assets/_Scripts/Tests/Editor/HotseatFlightTests.cs",
    "HotseatCourseTests":   "Assets/_Scripts/Tests/Editor/HotseatCourseTests.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPT_PATHS}
G_ASSET = {k: guid(f"asset/{k}") for k in (
    "ArcadeGameHotseat", "HotseatScoringRule", "HotseatSettings", "GameToastConfigHotseat", "ModePreviewHotseat",
    "MinigameHotseat.unity", "HotseatCellConfig", "HotseatPreview.prefab")}

EXISTING = dict(lib.SCRIPT_GUIDS)
EXISTING.update(lib.CARD_ART)
EXISTING["BroodRushController"] = lib.existing_guid(f"{ARCADE}/BroodRushController.cs")
EXISTING["BroodRushWaveTurnMonitor"] = lib.existing_guid(f"{ARCADE}/TurnMonitors/BroodRushWaveTurnMonitor.cs")
EXISTING["BroodRushScoringRule"] = lib.existing_guid("Assets/_SO_Assets/Scoring Rules/BroodRushScoringRule.asset")
EXISTING["Event_OnFaunaWaveSpawned"] = lib.existing_guid("Assets/_SO_Assets/Cell Data/Event_OnFaunaWaveSpawned.asset")
EXISTING["NucleusRushCell"] = lib.existing_guid(
    "Assets/_SO_Assets/Cell Configs/Nucleus Rush Cell/Nucleus Rush Cell Config.asset")

ROUND_SECONDS = 180      # EndConditionOverridesSO.DefaultHotseatRoundSeconds
COMEBACK_RATE = 0.1
SEATS = 3                # one per colour: every pilot for themselves
RADIUS = 440             # it never changes during a match (Meshak2002, 2027-01-01)
SPAWN_FLOOR = 840        # the ring everyone starts on: the same dash to the seat for all three

START_CLEAR = 900        # no obstacle nearer the start than this

for k, p in SCRIPT_PATHS.items():
    g.script_meta(p, G_SCRIPT[k])
g.folder_meta(f"{ARCADE}/Hotseat")
g.text_meta(f"{ARCADE}/HOTSEAT.md")

g.emit_asset("Assets/_SO_Assets/Scoring Rules/HotseatScoringRule.asset", G_ASSET["HotseatScoringRule"],
             lib.header_for(G_SCRIPT["HotseatScoringRuleSO"], "HotseatScoringRule") + """  metric: 15
  golfRules: 0
  victoryHeader: VICTORY
  defeatHeader: DEFEAT
  revealWonLine: WON BY {diff}
  revealLostLine: LOST BY {diff}
  revealWonTieLine: TIED - YOU WERE CLOSER
  revealLostTieLine: TIED - THEY WERE CLOSER
  pilotScoreText: '{score}'
""")

CELL_DIR = "Assets/_SO_Assets/Cell Configs/Hotseat Cell"
g.folder_meta(CELL_DIR)
g.emit_asset(f"{CELL_DIR}/Hotseat Cell Config.asset", G_ASSET["HotseatCellConfig"],
             lib.header_for("01f934d50526431a9392a6ceca1dc33d", "Hotseat Cell Config") + """  CellName: Hotseat
  Description: Hotseat arena cell. The nucleus travels a loop, and the controller
    lays the obstacles. Membrane radius 3600. No flora and no fauna, which would graze
    the obstacles away.
  Icon: {fileID: 21300000, guid: 6aa1c06e11b265744a5f9fa8858ac72a, type: 3}
  Difficulty: 2
  CellEndGameScore: 0
  MembranePrefab: {fileID: 346633111830028674, guid: 6eb45784f9024cbb879f94c23ae46bd9, type: 3}
  NucleusPrefab: {fileID: 7555898194514117247, guid: b9cf1833fa2493d4b8724ccb6740fb3a, type: 3}
  CytoplasmPrefab: {fileID: 639495419069806261, guid: 9cacd903fcf4643459f5f14ac811bb20, type: 3}
  CytoplasmShardDistance: 360
  CellModifiers: []
  SpawnProfile: {fileID: 11400000, guid: 024051436d39c1790b13abcbe0d4d445, type: 2}
  SenseRadiusOverride: 0
  PhaseThresholds:
    RestlessEnter: 5000
    RestlessExit: 4800
    FrenzyEnter: 8000
    FrenzyExit: 7400
    RestlessEnterVolume: 200000000
    RestlessExitVolume: 190000000
    FrenzyEnterVolume: 300000000
    FrenzyExitVolume: 290000000
""")

g.emit_asset("Assets/_SO_Assets/Games/HotseatSettings.asset", G_ASSET["HotseatSettings"],
             lib.header_for(G_SCRIPT["HotseatSettingsSO"], "HotseatSettings") + f"""  nucleusRadius: {RADIUS}
  cactusShape: {{fileID: 11400000, guid: 90646d1cf73f3765166ef5ecaf859aaa, type: 2}}
  cactusBlock: {{fileID: 4300000, guid: 8f4a329b97818584886f68265bb01988, type: 2}}
  cactusBlockMaterial: {{fileID: 2100000, guid: 5140ec1c42866e849927f442d5965f7f, type: 2}}
  cactusStalk: {{fileID: 4001295183539655222, guid: f7ec1bbfe690a184b935434a6e0dcb7a, type: 3}}
  cactusScale: 1
  cactusRim: 0.8
  cactusFace: 0.2
  startSpeed: 50
  topSpeed: 160
  secondsToTopSpeed: 180
  pathReach: 1800
  obstaclePrefab: {{fileID: 4563009547826722997, guid: ed9defc56162b4b4588e61c20984b6d9, type: 3}}
  obstacleKind: 1
  obstacleCount: 60
  obstacleNearPath: 450
  obstacleScatter: 1000
  startClearRadius: {START_CLEAR}
  secondsPerPoint: 1
  lookSeconds: 0.5
  freeGlow: 1.2
  heldGlow: 2
  colourEaseSeconds: 0.25
  flareGain: 1.5
  flareSeconds: 0.6
  takenToastSeconds: 10
  aiLeadSeconds: 90
  aiCatchUpSeconds: 1.3
  aiSlowest: 30
  aiThrottleBand: 40
  aiMisjudgeSeconds: 3
  easy:
    seesLate: 1
    misjudges: 0.8
    looksAhead: 0.5
  medium:
    seesLate: 0.5
    misjudges: 0.45
    looksAhead: 0.9
  hard:
    seesLate: 0.2
    misjudges: 0.2
    looksAhead: 1.2
  legendary:
    seesLate: 0
    misjudges: 0
    looksAhead: 1.5
""")

flown = set()
for name in sorted(os.listdir(os.path.join(lib.ROOT, lib.CARDS_DIR))):
    if name.startswith("ArcadeGame") and name.endswith(".asset") and name != "ArcadeGameHotseat.asset":
        m = re.search(r"^  Vessels:\n((?:  - \{fileID[^\n]*\n)+)", g.read(f"{lib.CARDS_DIR}/{name}"), re.M)
        flown |= set(re.findall(r"guid: ([0-9a-f]{32})", m.group(1))) if m else set()
classes = re.findall(r"guid: ([0-9a-f]{32}), type: 2", g.read("Assets/_SO_Assets/Classes/SO_Classlist_All.asset"))
# Hulls under 10 units long are too hard to see from across this arena (Meshak2002, 2027-01-01); the next one up is 13.
TOO_SMALL = {lib.existing_guid(f"Assets/_SO_Assets/Classes/SO_Class_{n}.asset") for n in (
    "Urchin", "Manta", "Stoat", "Meerkat", "Squirrel", "Goby", "Dolphin", "Angler", "Thresher")}
# Slower than the nucleus even as it sets off (18 to 43 units a second in AI hands, 2027-01-01).
TOO_SLOW = {lib.existing_guid(f"Assets/_SO_Assets/Classes/SO_Class_{n}.asset") for n in ("Wrasse", "Shrike", "Honeyguide", "Jacks")}
# Taken off the card by Meshak2002, 2027-01-01.
REMOVED = {lib.existing_guid(f"Assets/_SO_Assets/Classes/SO_Class_{n}.asset") for n in (
    "Swordfish", "Serpent", "BrittleStar", "Rhino", "TigerMoth")}
# The hulls an AI can fight for a nucleus that outruns most of the fleet with (measured over 20 AI matches, 2027-01-01).
# Three, because with two a person flying one would leave both AIs the same ship. Not the Jewel Wasp (1 to 14 points a
# match in AI hands) or the Orca (4).
ai_hulls = "".join(f"  - {{fileID: 11400000, guid: {lib.existing_guid(f'Assets/_SO_Assets/Classes/SO_Class_{n}.asset')}, type: 2}}\n"
                   for n in ("Scarab", "Sparrow", "Grizzly"))
hulls = "".join(f"  - {{fileID: 11400000, guid: {c}, type: 2}}\n" for c in classes if c in flown - TOO_SMALL - TOO_SLOW - REMOVED)
g.emit_asset("Assets/_SO_Assets/Games/ArcadeGameHotseat.asset", G_ASSET["ArcadeGameHotseat"],
             lib.header_for(EXISTING["SO_ArcadeGame"], "ArcadeGameHotseat") + f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: Hotseat
  Description: 'One moving nucleus, up to three pilots, no teams. It flies a winding loop through walls and rocks that slow you down. Get inside and stay closest to its center. Every second, whoever is closest scores a point. Most points after 3 minutes wins, and a tie goes to whoever is closest at the end. PARTY RULES: the nucleus moves, being inside it is what counts where the HyperSea counts the mass you lay, and no two pilots fly the same ship.'
  ShortDescription: Chase the nucleus, stay closest to its center.
  IconActive: {{fileID: 21300000, guid: {EXISTING['IconActive']}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {EXISTING['IconInactive']}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {lib.card_background('Hotseat')}, type: 3}}
  GolfScoring: 0
  SceneName: MinigameHotseat
  Vessels:
{hulls}  MinPlayersAllowed: {SEATS}
  MaxPlayersAllowed: {SEATS}
  MinDomainsAllowed: {SEATS}
  MaxDomainsAllowed: {SEATS}
  MinIntensity: 2
  MaxIntensity: 2
  ArenaRules: 1
  ViewUserAction: 0
  PlayUserAction: 0
  AIVessels:
{ai_hulls}  ComebackRatePerScoreDeficit: {lib.num(COMEBACK_RATE)}
""")

g.emit_asset("Assets/_SO_Assets/Game Toasts/GameToastConfig_Hotseat.asset", G_ASSET["GameToastConfigHotseat"],
             lib.header_for(EXISTING["GameToastConfigSO"], "GameToastConfig_Hotseat") + f"  gameMode: {MODE_ID}\n  toasts:\n" +
             lib.toast(212, "<b>{0}</b> has the nucleus", tint_domain=1, domain_names=0) +
             lib.toast(213, "Rival inside: the closest to the center scores", domain_names=0) +
             lib.toast(214, "Get in the nucleus and stay closest to its center", domain_names=0) +
             lib.toast(30, "Comeback system is on", domain_names=0, alpha=0.9))
g.register_toast_config(G_ASSET["GameToastConfigHotseat"])

# The card's preview: the match in small, then the real nucleus once it is tapped (HotseatPreview.cs).
def ref(path, file_id, kind):
    return f"{{fileID: {file_id}, guid: {lib.existing_guid(path)}, type: {kind}}}"


g.emit_prefab("Assets/_Prefabs/Environment/HotseatPreview.prefab", G_ASSET["HotseatPreview.prefab"], f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!1 &1300000000000000001
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: 1300000000000000002}}
  - component: {{fileID: 1300000000000000003}}
  m_Layer: 0
  m_Name: HotseatPreview
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!4 &1300000000000000002
Transform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 1300000000000000001}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: 0}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
--- !u!114 &1300000000000000003
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 1300000000000000001}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {G_SCRIPT['HotseatPreview']}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
  settings: {{fileID: 11400000, guid: {G_ASSET['HotseatSettings']}, type: 2}}
  gameData: {ref('Assets/_SO_Assets/Game Data/Runtime GameData.asset', 11400000, 2)}
  vessels: {ref('Assets/_SO_Assets/Vessel Prefab Container.asset', 11400000, 2)}
  nucleusPrefab: {ref('Assets/_Prefabs/Environment/Nucleus.prefab', 7555898194514117247, 3)}
  trailMaterial: {ref('Assets/Resources/BallTrail.mat', 2100000, 2)}
""")

g.emit_asset("Assets/_SO_Assets/Mode Previews/ModePreview_Hotseat.asset", G_ASSET["ModePreviewHotseat"],
             lib.header_for(EXISTING["ModePreviewDefinitionSO"], "ModePreview_Hotseat") + f"""  Mode: {MODE_ID}
  Notes: 'OPEN-ENDED: the card plays the match in small; tapped, the player scores a point a second inside the nucleus.'
  PreviewCell: {{fileID: 11400000, guid: {G_ASSET['HotseatCellConfig']}, type: 2}}
  PreviewCellsByIntensity: []
  StructurePrefab: {{fileID: 1300000000000000001, guid: {G_ASSET['HotseatPreview.prefab']}, type: 3}}
  TrackSpawnablesByIntensity: []
  Vessel: -1
  ObjectiveText: Stay closest to the center of the nucleus.
  ObjectiveMetric: 15
  ObjectiveTarget: 0
  DurationSeconds: 60
  SpawnFromCellRing: 1
  SpawnDistanceOutsideNucleus: 40
  SpawnRingRadiusFloor: {SPAWN_FLOOR}
  SpawnFormation: 0
  SpawnPoints: []
""")
g.register_preview(G_ASSET["ModePreviewHotseat"])

OLD_FIELDS = (f"  rule: {{fileID: 11400000, guid: {EXISTING['BroodRushScoringRule']}, type: 2}}\n"
              f"  onFaunaWaveSpawned: {{fileID: 11400000, guid: {EXISTING['Event_OnFaunaWaveSpawned']}, type: 2}}\n")
NEW_FIELDS = (f"  settings: {{fileID: 11400000, guid: {G_ASSET['HotseatSettings']}, type: 2}}\n"
              f"  rule: {{fileID: 11400000, guid: {G_ASSET['HotseatScoringRule']}, type: 2}}\n"
              "  arenaCell: {fileID: 1700000065}\n")
OLD_RING = "  spawnDistanceOutsideNucleus: 40\n  spawnRingRadiusFloor: 0\n  spawnFormation: 0\n"
NEW_RING = f"  spawnDistanceOutsideNucleus: 40\n  spawnRingRadiusFloor: {SPAWN_FLOOR}\n  spawnFormation: 0\n"
SCENE = f"{lib.SCENES_DIR}/MinigameHotseat.unity"


def clone():
    s = g.read(f"{lib.SCENES_DIR}/MinigameBroodRush.unity")
    s = lib.swap_guid(s, EXISTING["BroodRushWaveTurnMonitor"], G_SCRIPT["HotseatTurnMonitor"], "turn monitor")
    s = lib.swap_guid(s, EXISTING["BroodRushController"], G_SCRIPT["HotseatController"], "controller")
    s = lib.swap_guid(s, EXISTING["NucleusRushCell"], G_ASSET["HotseatCellConfig"], "cell")
    s = s.replace("  - vesselClass: 6", "  - vesselClass: 0")   # AI seats draw a hull; Brood Rush names the Squirrel
    s = lib.replace_block(s, OLD_FIELDS, NEW_FIELDS, "controller fields")
    return lib.replace_block(s, OLD_RING, NEW_RING, "spawn ring")


scene, errors = lib.committed_scene(SCENE, clone, authored_blocks=(NEW_FIELDS, NEW_RING))
g.emit_scene("MinigameHotseat", G_ASSET["MinigameHotseat.unity"], scene)

g.register_arcade_card(G_ASSET["ArcadeGameHotseat"])
g.register_always_unlocked()
g.register_build_scene("MinigameBroodRush", "MinigameHotseat", G_ASSET["MinigameHotseat.unity"])
g.set_end_condition("hotseatRoundSeconds", after="nucleusRushWaveTarget", value=ROUND_SECONDS)

if 0.25 * ROUND_SECONDS / SEATS * COMEBACK_RATE < 1:
    errors.append(f"comeback rate {COMEBACK_RATE}: a deficit of a quarter of an even share buys under one element level")
if hulls.count("guid:") < SEATS:
    errors.append("fewer hulls than seats: no-repeat ships could not fill the match")
if START_CLEAR <= SPAWN_FLOOR:
    errors.append("an obstacle could stand on the start ring")
if SPAWN_FLOOR <= RADIUS:
    errors.append("pilots would start inside the seat")
if "  - vesselClass: 6" in scene:
    errors.append("an AI seat names a hull this card does not have: every AI would fly the card's first one")
for name in ("BroodRushController", "BroodRushWaveTurnMonitor", "BroodRushScoringRule"):
    if EXISTING[name] in scene:
        errors.append(f"the scene still references {name}")
for name in ("HotseatController", "HotseatTurnMonitor"):
    if G_SCRIPT[name] not in scene:
        errors.append(f"the scene is missing {name}")

g.finish(errors, referenced=EXISTING,
         minted=list(G_SCRIPT.values()) + list(G_ASSET.values())
                + [guid(f"folder/{CELL_DIR}"), guid(f"folder/{ARCADE}/Hotseat"), guid(f"text/{ARCADE}/HOTSEAT.md")])
