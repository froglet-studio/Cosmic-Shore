#!/usr/bin/env python3
"""
Authors every serialized asset Hotseat needs (GameModes.Hotseat = 130), the one-nucleus PARTY game: three pilots, each
on a colour of their own, and only a pilot alone inside the nucleus scores. See
Assets/_Scripts/Controller/Arcade/HOTSEAT.md.

The arena is Brood Rush's, referenced and never forked: the same cell config, and a scene cloned from MinigameBroodRush
with the controller, the turn monitor and the spawn ring swapped. The card lists every hull some other card already
flies, in the class list's order, so a hull that is not playable yet (the Termite, the Starling) is not offered.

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
    "HotseatSettingsSO":    f"{ARCADE}/Hotseat/HotseatSettingsSO.cs",
    "HotseatTurnMonitor":   f"{ARCADE}/TurnMonitors/HotseatTurnMonitor.cs",
    "HotseatRulesTests":    "Assets/_Scripts/Tests/Editor/HotseatRulesTests.cs",
}
G_SCRIPT = {k: guid(f"script/{k}") for k in SCRIPT_PATHS}
G_ASSET = {k: guid(f"asset/{k}") for k in (
    "ArcadeGameHotseat", "HotseatScoringRule", "HotseatSettings", "GameToastConfigHotseat", "ModePreviewHotseat",
    "MinigameHotseat.unity")}

EXISTING = dict(lib.SCRIPT_GUIDS)
EXISTING.update(lib.CARD_ART)
EXISTING["BroodRushController"] = lib.existing_guid(f"{ARCADE}/BroodRushController.cs")
EXISTING["BroodRushWaveTurnMonitor"] = lib.existing_guid(f"{ARCADE}/TurnMonitors/BroodRushWaveTurnMonitor.cs")
EXISTING["BroodRushScoringRule"] = lib.existing_guid("Assets/_SO_Assets/Scoring Rules/BroodRushScoringRule.asset")
EXISTING["Event_OnFaunaWaveSpawned"] = lib.existing_guid("Assets/_SO_Assets/Cell Data/Event_OnFaunaWaveSpawned.asset")
EXISTING["NucleusRushCell"] = lib.existing_guid(
    "Assets/_SO_Assets/Cell Configs/Nucleus Rush Cell/Nucleus Rush Cell Config.asset")

POINT_TARGET = 30        # EndConditionOverridesSO.DefaultHotseatPointTarget
COMEBACK_RATE = 0.2
SEATS = 3                # one per colour: every pilot for themselves
FULL_RADIUS, SMALLEST_RADIUS = 440, 140   # doubled 2027-01-01 (Meshak2002)
SPAWN_FLOOR = 840        # the ring everyone starts on: the same dash to the seat for all three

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
  pilotScoreText: '{score}'
""")

g.emit_asset("Assets/_SO_Assets/Games/HotseatSettings.asset", G_ASSET["HotseatSettings"],
             lib.header_for(G_SCRIPT["HotseatSettingsSO"], "HotseatSettings") + f"""  fullRadius: {FULL_RADIUS}
  smallestRadius: {SMALLEST_RADIUS}
  shrinkPerSecond: 44
  growPerSecond: 24
  secondsPerPoint: 1
  colourEaseSeconds: 0.25
  flareGain: 1.5
  flareSeconds: 0.6
  takenToastSeconds: 4
  aiCircleShare: 0.45
  aiCircleLeadDegrees: 70
""")

flown = set()
for name in sorted(os.listdir(os.path.join(lib.ROOT, lib.CARDS_DIR))):
    if name.startswith("ArcadeGame") and name.endswith(".asset") and name != "ArcadeGameHotseat.asset":
        m = re.search(r"^  Vessels:\n((?:  - \{fileID[^\n]*\n)+)", g.read(f"{lib.CARDS_DIR}/{name}"), re.M)
        flown |= set(re.findall(r"guid: ([0-9a-f]{32})", m.group(1))) if m else set()
classes = re.findall(r"guid: ([0-9a-f]{32}), type: 2", g.read("Assets/_SO_Assets/Classes/SO_Classlist_All.asset"))
hulls = "".join(f"  - {{fileID: 11400000, guid: {c}, type: 2}}\n" for c in classes if c in flown)
g.emit_asset("Assets/_SO_Assets/Games/ArcadeGameHotseat.asset", G_ASSET["ArcadeGameHotseat"],
             lib.header_for(EXISTING["SO_ArcadeGame"], "ArcadeGameHotseat") + f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: Hotseat
  Description: 'One nucleus, three pilots, no teams. Be the ONLY one inside it to score a point every second. If a rival gets in, nobody scores and the nucleus shrinks until only one of you fits. First to {POINT_TARGET} wins. PARTY RULES: being inside is what counts, where the HyperSea counts the mass you lay, and no two pilots fly the same ship.'
  ShortDescription: Be the only one in the nucleus. First to {POINT_TARGET}.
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
  ComebackRatePerScoreDeficit: {lib.num(COMEBACK_RATE)}
""")

g.emit_asset("Assets/_SO_Assets/Game Toasts/GameToastConfig_Hotseat.asset", G_ASSET["GameToastConfigHotseat"],
             lib.header_for(EXISTING["GameToastConfigSO"], "GameToastConfig_Hotseat") + f"  gameMode: {MODE_ID}\n  toasts:\n" +
             lib.toast(212, "<b>{0}</b> has the nucleus", tint_domain=1, domain_names=0) +
             lib.toast(213, "Two inside: nobody scores, and it's shrinking", domain_names=0) +
             lib.toast(214, "Be the only one in the nucleus", domain_names=0) +
             lib.toast(30, "Comeback system is on", domain_names=0, alpha=0.9))
g.register_toast_config(G_ASSET["GameToastConfigHotseat"])

g.emit_asset("Assets/_SO_Assets/Mode Previews/ModePreview_Hotseat.asset", G_ASSET["ModePreviewHotseat"],
             lib.header_for(EXISTING["ModePreviewDefinitionSO"], "ModePreview_Hotseat") + f"""  Mode: {MODE_ID}
  Notes: 'OPEN-ENDED: a solo preview has no rival to push out, so it shows the arena and the nucleus.'
  PreviewCell: {{fileID: 11400000, guid: {EXISTING['NucleusRushCell']}, type: 2}}
  PreviewCellsByIntensity: []
  StructurePrefab: {{fileID: 0}}
  TrackSpawnablesByIntensity: []
  Vessel: -1
  ObjectiveText: Hold the nucleus alone.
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
    s = lib.replace_block(s, OLD_FIELDS, NEW_FIELDS, "controller fields")
    return lib.replace_block(s, OLD_RING, NEW_RING, "spawn ring")


scene, errors = lib.committed_scene(SCENE, clone, authored_blocks=(NEW_FIELDS, NEW_RING))
g.emit_scene("MinigameHotseat", G_ASSET["MinigameHotseat.unity"], scene)

g.register_arcade_card(G_ASSET["ArcadeGameHotseat"])
g.register_always_unlocked()
g.register_build_scene("MinigameBroodRush", "MinigameHotseat", G_ASSET["MinigameHotseat.unity"])
g.set_end_condition("hotseatPointTarget", after="nucleusRushWaveTarget", value=POINT_TARGET)

if 0.25 * POINT_TARGET * COMEBACK_RATE < 1:
    errors.append(f"comeback rate {COMEBACK_RATE}: a quarter-of-target deficit buys under one element level")
if hulls.count("guid:") < SEATS:
    errors.append("fewer hulls than seats: no-repeat ships could not fill the match")
if SPAWN_FLOOR <= FULL_RADIUS:
    errors.append("pilots would start inside the seat")
for name in ("BroodRushController", "BroodRushWaveTurnMonitor", "BroodRushScoringRule"):
    if EXISTING[name] in scene:
        errors.append(f"the scene still references {name}")
for name in ("HotseatController", "HotseatTurnMonitor"):
    if G_SCRIPT[name] not in scene:
        errors.append(f"the scene is missing {name}")

g.finish(errors, referenced=EXISTING,
         minted=list(G_SCRIPT.values()) + list(G_ASSET.values())
                + [guid(f"folder/{ARCADE}/Hotseat"), guid(f"text/{ARCADE}/HOTSEAT.md")])
