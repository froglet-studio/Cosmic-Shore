#!/usr/bin/env python3
"""Author the Bloomrush mode set (GameModes.Bloomrush = 52): the Manta's Mass-Space game.

Brood Rush's rule (Docs/ArcadeRestructure/PLAN.md) in four reefs of Bloomrush's own, which bloomrush_cells.py
derives from Rampage's arena model. It replaced the 90 s hostile-volume race on 2026-12-01.

The scene is COMMITTED and the Editor owns it (its fileIDs, its GlobalObjectIdHash values, every later edit), so it
is adopted as-is, never cloned. What this script still owns in it - the controller and its fields, the wave turn
monitor, the four cells, the crystal ladder - must appear there verbatim, and what was retired must not, so a change
here without the scene fails --check by name.

Deterministic guids (md5 of a stable name), idempotent, --check compares.
"""
import hashlib
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as aml  # noqa: E402  - card background + retired-key checks
import bloomrush_cells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = "--check" in sys.argv


def guid_for(name: str) -> str:
    return hashlib.md5(f"CosmicShore/Bloomrush/{name}".encode()).hexdigest()


SCENE_GUID = guid_for("MinigameBloomrush.unity")
CARD_GUID = guid_for("ArcadeGameBloomrush.asset")
RULE_GUID = guid_for("BloomrushScoringRule.asset")
TOAST_CONFIG_GUID = guid_for("GameToastConfig_Bloomrush.asset")

BLOOMRUSH_CONTROLLER_SCRIPT = "69368ea7f6e0e391ec445493af126df4"
BROOD_RULE_SCRIPT = aml.existing_guid("Assets/_Scripts/Controller/Arcade/Scoring/BroodRushScoringRuleSO.cs")
WAVE_MONITOR_SCRIPT = aml.existing_guid(
    "Assets/_Scripts/Controller/Arcade/TurnMonitors/BroodRushWaveTurnMonitor.cs")
WAVE_EVENT = aml.existing_guid("Assets/_SO_Assets/Cell Data/Event_OnFaunaWaveSpawned.asset")
NETWORK_TIME_MONITOR_SCRIPT = "30f5bd573bfc4a29891fc9a175083c37"   # retired: must not come back
SO_ARCADE_GAME_SCRIPT = "fe040efad3307fb449b6b72ad15362da"
GAME_TOAST_CONFIG_SCRIPT = "86d1715b8f104fcc87cb60e015d4b563"
MANTA_CLASS_GUID = "b0e6ec5495dbfb6419332830d585f364"


def sub(t: str, old: str, new: str, label: str) -> str:
    assert old in t, f"DONOR DRIFT ({label}): anchor missing — see the module docstring"
    assert t.count(old) == 1, f"DONOR DRIFT ({label}): anchor ambiguous"
    return t.replace(old, new)


CONTROLLER_SCRIPT_LINE = "  m_Script: {fileID: 11500000, guid: %s, type: 3}" % BLOOMRUSH_CONTROLLER_SCRIPT
CONTROLLER_FIELDS = """  rule: {fileID: 11400000, guid: %s, type: 2}
  onFaunaWaveSpawned: {fileID: 11400000, guid: %s, type: 2}
  arenaCell: {fileID: 1700000065}
  aiLayRadiusFraction: 0.7
  aiLayArriveDistance: 60
  aiLayRepickSeconds: 5""" % (RULE_GUID, WAVE_EVENT)
MONITOR_SCRIPT_LINE = "  m_Script: {fileID: 11500000, guid: %s, type: 3}" % WAVE_MONITOR_SCRIPT
CRYSTAL_LADDER = """  - CrystalsPerPlayer: 3
    ExtraCrystals: 2
  - CrystalsPerPlayer: 2
    ExtraCrystals: 1
  - CrystalsPerPlayer: 1
    ExtraCrystals: 0"""
SCENE_REL = "Assets/_Scenes/Multiplayer Scenes/MinigameBloomrush.unity"


CELL_FILES, CELL_GUIDS, CELL_ERRORS = bloomrush_cells.build(ROOT, guid_for)
CELL_LIST = "  CellConfigs:\n" + "".join(
    "  - {fileID: 11400000, guid: %s, type: 2}\n" % g for g in CELL_GUIDS)


def build_scene() -> "tuple[str, list[str]]":
    """The committed scene, and an error for every owned block it lost or retired one it still has."""
    with open(os.path.join(ROOT, SCENE_REL), encoding="utf-8") as fh:
        scene = fh.read()
    errors = ["MinigameBloomrush.unity: authored block missing:\n" + block
              for block in (CONTROLLER_SCRIPT_LINE, CONTROLLER_FIELDS, MONITOR_SCRIPT_LINE, CELL_LIST, CRYSTAL_LADDER)
              if block not in scene]
    errors += ["MinigameBloomrush.unity: retired content is back: " + old
               for old in (NETWORK_TIME_MONITOR_SCRIPT, "fuseSecondsByIntensity", "elementalCrystalCount")
               if old in scene]
    return scene, errors


SCENE_META = """fileFormatVersion: 2
guid: {guid}
DefaultImporter:
  externalObjects: {{}}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
""".format(guid=SCENE_GUID)

ASSET_META = """fileFormatVersion: 2
guid: {guid}
NativeFormatImporter:
  externalObjects: {{}}
  mainObjectFileID: 11400000
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

RULE_ASSET = """%%YAML 1.1
%%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 0}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: %s, type: 3}
  m_Name: BloomrushScoringRule
  m_EditorClassIdentifier:
  metric: 4
  golfRules: 0
""" % BROOD_RULE_SCRIPT

# Comeback: bonusLevels = deficit x rate, read in what the mode scores (broods). A quarter of the target must buy
# at least one whole element level; at 2, one brood behind buys two. The target is Brood Rush's own setting.
WAVE_TARGET = 3
COMEBACK_RATE = 2
assert 1.0 <= WAVE_TARGET / 4 * COMEBACK_RATE <= 3.0, "comeback rate is off the fleet's curve"

CARD_ASSET = """%%YAML 1.1
%%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 0}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: %(script)s, type: 3}
  m_Name: ArcadeGameBloomrush
  m_EditorClassIdentifier:
  Mode: 52
  IsMultiplayer: 1
  DisplayName: Bloomrush
  Description: Hold the nucleus. Lay trail inside it to claim it, and bloom rival mass
    out of it - skim the reef to arm your bombs, graze rivals and wildlife to plant
    them, then reach a crystal to set them all off. Every brood that hatches in your
    color scores your team a point, and the first team to three wins. Mantas only.
  IconActive: {fileID: 21300000, guid: 1dc25875d7cbd3e478fc5a133e65eedb, type: 3}
  IconInactive: {fileID: 21300000, guid: fa9b62abd1b217b4ba3d7c5a4a2c0916, type: 3}
  CardBackground: {fileID: 21300000, guid: %(bg)s, type: 3}
  GolfScoring: 0
  SceneName: MinigameBloomrush
  Vessels:
  - {fileID: 11400000, guid: %(manta)s, type: 2}
  MinPlayersAllowed: 2
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 2
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 4
  ViewUserAction: 0
  PlayUserAction: 0
  ComebackRatePerScoreDeficit: %(rate)s
""" % {"script": SO_ARCADE_GAME_SCRIPT, "manta": MANTA_CLASS_GUID, "rate": COMEBACK_RATE,
       # the /cardart render, never a literal - see aml.card_background
       "bg": aml.card_background("Bloomrush")}


TOAST_CONFIG = """%%YAML 1.1
%%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 0}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: %s, type: 3}
  m_Name: GameToastConfig_Bloomrush
  m_EditorClassIdentifier:
  gameMode: 52
  toasts:
  - situation: 40
    messageTemplate: '<b>{0}</b> brood hatched - {1}/{2}'
    tintWithDomainColor: 1
    useDomainColoredNames: 0
    alpha: 1
    isIdleHint: 0
    resetOnSituation: 0
    idleSeconds: 60
    repeatWhileIdle: 1
  - situation: 90
    messageTemplate: '<b>{0}</b> KABLOOM - {1} bombs'
    tintWithDomainColor: 1
    useDomainColoredNames: 0
    alpha: 1
    isIdleHint: 0
    resetOnSituation: 0
    idleSeconds: 60
    repeatWhileIdle: 1
  - situation: 91
    messageTemplate: 'Lay trail in the nucleus to claim it - tag rivals, then grab a crystal to bloom their mass away'
    tintWithDomainColor: 0
    useDomainColoredNames: 0
    alpha: 0.85
    isIdleHint: 1
    resetOnSituation: 90
    idleSeconds: 25
    repeatWhileIdle: 1
""" % GAME_TOAST_CONFIG_SCRIPT
# The mode is BUTTONLESS, so a pilot who has not been told has nothing to press and no
# reason to guess. The hint resets on the cash-out toast: once you have Kabloomed, you know.


def main() -> int:
    scene, scene_errors = build_scene()
    writes = {
        **CELL_FILES,
        "Assets/_SO_Assets/Game Toasts/GameToastConfig_Bloomrush.asset": TOAST_CONFIG,
        "Assets/_SO_Assets/Game Toasts/GameToastConfig_Bloomrush.asset.meta":
            ASSET_META.format(guid=TOAST_CONFIG_GUID),
        SCENE_REL: scene,
        "Assets/_Scenes/Multiplayer Scenes/MinigameBloomrush.unity.meta": SCENE_META,
        "Assets/_SO_Assets/Scoring Rules/BloomrushScoringRule.asset": RULE_ASSET,
        "Assets/_SO_Assets/Scoring Rules/BloomrushScoringRule.asset.meta": ASSET_META.format(guid=RULE_GUID),
        "Assets/_SO_Assets/Games/ArcadeGameBloomrush.asset": CARD_ASSET,
        "Assets/_SO_Assets/Games/ArcadeGameBloomrush.asset.meta": ASSET_META.format(guid=CARD_GUID),
    }

    # Registrations (append-if-absent, SET semantics on re-run).
    # Both rosters (Docs/HomeHub/ARCHITECTURE.md §3.1): OrganicRematchGames is the MASTER
    # the injected list resolves a guest's card through; ArcadeGames is the Arcade grid's
    # rosterOverride, "the master minus the arena cards". Master-only = launchable but not
    # visible in the arcade.
    entry = "  - {fileID: 11400000, guid: %s, type: 2}\n" % CARD_GUID
    for rel in ("Assets/_SO_Assets/Games/GameLists/OrganicRematchGames.asset",
                "Assets/_SO_Assets/Games/GameLists/ArcadeGames.asset"):
        gl = open(os.path.join(ROOT, rel)).read()
        if entry not in gl:
            assert gl.endswith("type: 2}\n"), "game list tail moved: " + rel
            writes[rel] = gl + entry
        assert (gl + entry).count(entry) <= 2 and gl.count(entry) <= 1, "card listed twice in " + rel

    # Toast library: without this row the mode's situations resolve to nothing and the
    # cash-out announces itself nowhere.
    lib = os.path.join(ROOT, "Assets/_SO_Assets/Game Toasts/GameToastLibrary.asset")
    lb = open(lib).read()
    lib_entry = "  - {fileID: 11400000, guid: %s, type: 2}\n" % TOAST_CONFIG_GUID
    if TOAST_CONFIG_GUID not in lb:
        m = re.search(r"(  modeConfigs:\n(?:  - \{fileID: 11400000, guid: [0-9a-f]+, type: 2\}\n)+)", lb)
        assert m, "GameToastLibrary.asset modeConfigs block moved"
        lb = lb[:m.end(1)] + lib_entry + lb[m.end(1):]
    writes["Assets/_SO_Assets/Game Toasts/GameToastLibrary.asset"] = lb

    prog = os.path.join(ROOT, "Assets/_SO_Assets/GameModeQuest/ProgressionConfig.asset")
    pg = open(prog).read()
    if re.search(r"^  - 52$", pg, re.M) is None:
        pg2 = sub(pg, "  - 51\n  firstQuestAlwaysUnlocked:", "  - 51\n  - 52\n  firstQuestAlwaysUnlocked:",
                  "progression unlock")
        writes["Assets/_SO_Assets/GameModeQuest/ProgressionConfig.asset"] = pg2

    build = os.path.join(ROOT, "ProjectSettings/EditorBuildSettings.asset")
    bs = open(build).read()
    if "MinigameBloomrush.unity" not in bs:
        anchor = ("  - enabled: 1\n"
                  "    path: Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity\n"
                  "    guid: 313d5cf05253dc4d163a58dc415a07da\n")
        new = anchor + ("  - enabled: 1\n"
                        "    path: Assets/_Scenes/Multiplayer Scenes/MinigameBloomrush.unity\n"
                        "    guid: %s\n" % SCENE_GUID)
        bs2 = sub(bs, anchor, new, "build settings")
        writes["ProjectSettings/EditorBuildSettings.asset"] = bs2

    errors = scene_errors + CELL_ERRORS + aml.check_cards(writes)
    if errors:
        print("VALIDATION FAILED - nothing written:\n  " + "\n  ".join(errors))
        return 1

    drift = []
    for rel, want in writes.items():
        p = os.path.join(ROOT, rel)
        have = open(p).read() if os.path.exists(p) else None
        if have != want:
            drift.append(rel)
            if not CHECK:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "w").write(want)
    if CHECK:
        if drift:
            print("DRIFT:\n  " + "\n  ".join(drift))
            return 1
        print("check clean")
        return 0
    print(f"wrote {len(drift)} file(s)" if drift else "idempotent: nothing to write")
    return 0


if __name__ == "__main__":
    sys.exit(main())
