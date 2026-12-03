#!/usr/bin/env python3
"""
Authors every serialized asset the Salvo game mode needs (GameModes.Salvo = 44).

Salvo is the Sparrow-only demolition race in the Boneyard - Dog Fight's inverse: there the
wreckage is cover and shooting it scores nothing; here tearing it apart IS the score
(ScoringMetric.PrismsDestroyed, the Rampage/Cleave metric). The arena SCRIPT, the spawn profiles
and the scavengers are Dog Fight's Boneyard, reused. Since 2026-12-01 the four YARDS are Salvo's
own (SALVO_YARDS below): until then Salvo flew the Boneyard's four cell configs, whose cover
grows 3.8x from I1 to I4 - right for a duel, and upside down for a demolition race, where more
wreckage is more to score on. Those configs are shared by nine scenes (Broadside's arena among
them), so Salvo's ladder is its own files and the Boneyard's are not touched. What this script
authors:

  - the arcade card + scoring rule
  - the scene (cloned from MinigameDogFight, mode wiring swapped)
  - the four yards: SpawnableSalvoYard{1..4}.prefab (the Boneyard recipe, Salvo's counts) and
    Salvo Cell Config {1..4} (PhaseThresholds from boneyard_budget, the mirror of the C#)
  - the crystal ladder (IntensityScaled, players + 5 / + 3 / + 1 / + 0) - an omni crystal
    reloads the whole team's missile bays here
  - the registrations (game list, progression, build settings, end-condition target)

Idempotent and deterministic: every GUID is md5("CosmicShore/<stable name>"), so re-running
produces byte-identical output. Validates the whole result in memory and only then writes.

Run from the repo root:  python3 Tools/Build/author_salvo_assets.py [--check]

--check validates without writing (CI / pre-commit use).

See Assets/_Scripts/Controller/Arcade/SALVO.md for what these numbers mean.
"""
import hashlib
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as aml  # noqa: E402  - card background + retired-key checks
import boneyard_budget as budget  # noqa: E402  - the yard's prism counts and volume, as the C# lays it

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK_ONLY = "--check" in sys.argv


def guid(name: str) -> str:
    """Deterministic GUID for a stable asset name (asset-surgery: generator-authored family)."""
    return hashlib.md5(f"CosmicShore/{name}".encode()).hexdigest()


# ── New script GUIDs (the .cs.meta files this script also writes) ─────────────
G_SCRIPT = {
    "SalvoController":       guid("script/SalvoController"),
    "SalvoPrismTurnMonitor": guid("script/SalvoPrismTurnMonitor"),
    "SalvoScoringRuleSO":    guid("script/SalvoScoringRuleSO"),
}

# ── New asset GUIDs ──────────────────────────────────────────────────────────
G_ASSET = {
    "ArcadeGameSalvo":      guid("asset/ArcadeGameSalvo"),
    "SalvoScoringRule":     guid("asset/SalvoScoringRule"),
    "MinigameSalvo.unity":  guid("asset/MinigameSalvo.unity"),
    "folder/SalvoCell":     guid("folder/SalvoCell"),
}
for _i in (1, 2, 3, 4):
    G_ASSET[f"SpawnableSalvoYard{_i}.prefab"] = guid(f"asset/SpawnableSalvoYard{_i}.prefab")
    G_ASSET[f"SalvoCellConfig{_i}"] = guid(f"asset/SalvoCellConfig{_i}")

# ── Existing GUIDs we reference (read from the repo, never invented) ──────────
EXISTING = {
    # script types
    "SO_ArcadeGame":    "fe040efad3307fb449b6b72ad15362da",
    # donor scene wiring to swap out (all minted deterministically by
    # author_dogfight_assets.py, so they are recomputable here)
    "DogFightController":       guid("script/DogFightController"),
    "DogFightPointTurnMonitor": guid("script/DogFightPointTurnMonitor"),
    "DogFightScoringRule":      guid("asset/DogFightScoringRule"),
    # the omni crystal's collection channel - the crystal prefab raises it server-side with
    # the collector's name; StatsManager and (now) SalvoController subscribe to it
    "EventOnCrystalCollected": "3664bc230593b734aa52dd67e3caa21c",
    # shared content
    "Vessel_Sparrow": "7b7053dd065edb54baa3b831b90f4985",
    # arcade card art - shared with Rampage and Dog Fight, the other aggression party games
    "IconActive":     "1dc25875d7cbd3e478fc5a133e65eedb",
    "IconInactive":   "fa9b62abd1b217b4ba3d7c5a4a2c0916",
    "CardBackground": "587d2203114c8004c9985d0112c89585",
}

# The prism target - the race metric. Lower than Rampage's 2000 because the Sparrow's salvos
# are crystal-rationed: a skyburst costs half the missile tank, the tank does not regenerate,
# and the only refuel is an omni crystal - so destruction comes in bought bursts rather than a
# Dolphin's continuous graze-and-blast loop. Retuned down from the unmeasured 1500 launch value
# to 700 for a shorter match. Kept in sync with EndConditionOverridesSO.DefaultSalvoPrismTarget.
SALVO_PRISM_TARGET = 700

# The comeback strength - a FUNCTION OF THE TARGET (`bonusLevels = deficit x rate`; see the
# Dog Fight generator for the drift story this guards against). At 0.013 a quarter-of-target
# deficit (175 prisms) buys ~2.3 element levels - comfortably above the "must clear a whole
# level" floor the generator asserts, and still legible against Rampage's 0.01 against 2000.
# All four elements rise together (equal-elements is the law); Mass is the one a Sparrow feels
# through its guns, since it stretches the fired prisms AND their hit sphere.
COMEBACK_RATE = 0.013

# The crystal economy - the mode's reason to play together. Every omni crystal collected reloads
# the missile bays of every pilot on the collector's domain
# (SalvoController.RefuelDomainMissiles_ClientRpc); the Sparrow's own crystal effect is an 8 s
# ward since 2026-09, and rockets otherwise come back 1 % of a rack per prism shot with the guns.
#
# A LADDER since 2026-12-01 (it was players + 5 on every rung): CrystalCountMode.IntensityScaled
# (2), the mode Rampage's ladder uses, `max(1, round(players x CrystalsPerPlayer) + ExtraCrystals)`.
# Abundant on the intro rung, where a full rack every few seconds teaches the rocket; one a pilot
# at the top, where a reload is a thing two teams race for and the guns have to earn the rest.
#   (CrystalsPerPlayer, ExtraCrystals) for I1..I4
CRYSTALS_BY_INTENSITY = [(1, 5), (1, 3), (1, 1), (1, 0)]
EXTRA_CRYSTALS_BEYOND_PLAYERS = CRYSTALS_BY_INTENSITY[0][1]   # the legacy field, kept at I1's value

# ── The four yards (Salvo's intensity ladder, 2026-12-01) ────────────────────────────────────
# (name, density, hulks, spires, frames, overpasses) - the same five dials the Boneyard's four
# variants set, on the same SpawnableBoneyard script, seed and scatter. What changes by rung is
# WHAT THERE IS TO SHOOT, and it runs the other way from Dog Fight's cover:
#
#   I1 Stockpile  hull-heavy. A hulk is 594 prisms in one place, so a rocket into one is a big
#                 number on the board: the rung that teaches "rockets level hulks, guns restock".
#   I2 Yard       the Boneyard's own intensity-2 counts, the level that arena was tuned at.
#   I3 Lattice    girders and broken spans. Thin, see-through targets: a blast finds less in its
#                 sphere, so aim and the level-5 piercing rounds do the work. Three hulks are the
#                 prizes.
#   I4 Pickings   under half the Yard. Two hulks in the whole arena, so every domain converges on
#                 the same wreck, and the scavengers (most at this rung) are a real share of what
#                 is left to shoot.
#
# Each rung must hold several targets' worth of wreckage (checked below), and the hulk count - the
# easy points - must fall rung by rung, or the ladder has no direction.
SALVO_YARDS = [
    ("Stockpile", 0.90, 12, 8, 3, 2),
    ("Yard",      0.90, 8, 12, 5, 4),
    ("Lattice",   0.70, 3, 12, 14, 9),
    ("Pickings",  0.45, 2, 5, 4, 3),
]
# A rung holds at least this many times the prism target: three domains can each reach it, with
# what the scavengers eat and the rubble nobody aims at left over.
MIN_YARD_TARGETS = 8

# The donor's authored anchorless spawn ball (the Boneyard has no nucleus); kept verbatim so
# the crystals hide among the hulks instead of stacking on the arena centre.
OMNI_SPAWN_RADIUS = 420

_HEADER_TMPL = """%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!114 &11400000
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 0}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: __GUID__, type: 3}
  m_Name: __NAME__
  m_EditorClassIdentifier:
"""


def HEADER_FOR(script_guid: str, name: str) -> str:
    return _HEADER_TMPL.replace("__GUID__", script_guid).replace("__NAME__", name)


def meta(g: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {g}\nMonoImporter:\n  externalObjects: {{}}\n"
            f"  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n"
            f"  icon: {{instanceID: 0}}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")


def asset_meta(g: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n"
            f"  mainObjectFileID: 11400000\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")


def scene_meta(g: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {g}\nDefaultImporter:\n  externalObjects: {{}}\n"
            f"  userData:\n  assetBundleName:\n  assetBundleVariant:\n")


files: "dict[str, str]" = {}


def emit(rel: str, content: str):
    files[rel] = content


def read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


# ── 1. .cs.meta for the scripts assets/scenes point at ───────────────────────
SCRIPT_PATHS = {
    "SalvoController":       "Assets/_Scripts/Controller/Arcade/SalvoController.cs",
    "SalvoPrismTurnMonitor": "Assets/_Scripts/Controller/Arcade/TurnMonitors/SalvoPrismTurnMonitor.cs",
    "SalvoScoringRuleSO":    "Assets/_Scripts/Controller/Arcade/Scoring/SalvoScoringRuleSO.cs",
}
for k, p in SCRIPT_PATHS.items():
    emit(p + ".meta", meta(G_SCRIPT[k]))


# ── 2. Scoring rule ──────────────────────────────────────────────────────────
# metric 5 = ScoringMetric.PrismsDestroyed. Golf: the winning domain's pilots carry a finish
# time, everyone else a remaining-prisms sentinel, so lower is better - identical to Rampage
# (the class inherits RampageScoringRuleSO and overrides only the reveal label).
emit("Assets/_SO_Assets/Scoring Rules/SalvoScoringRule.asset",
     HEADER_FOR(G_SCRIPT["SalvoScoringRuleSO"], "SalvoScoringRule") +
     "  metric: 5\n  golfRules: 1\n")
emit("Assets/_SO_Assets/Scoring Rules/SalvoScoringRule.asset.meta",
     asset_meta(G_ASSET["SalvoScoringRule"]))


# ── 3. Arcade game config ────────────────────────────────────────────────────
# SPARROW ONLY: a single entry in Vessels drives all three enforcement layers (the launcher
# clamp, the server-side spawn clamp, and the AI clamp).
#
# MinDomainsAllowed 2 because a race needs a rival: destruction sums per DOMAIN, and a lobby
# that launched with everyone on one colour would be a co-op timer with no opponent.
emit("Assets/_SO_Assets/Games/ArcadeGameSalvo.asset",
     HEADER_FOR(EXISTING["SO_ArcadeGame"], "ArcadeGameSalvo") + f"""  Mode: 44
  IsMultiplayer: 1
  DisplayName: Salvo
  Description: Sparrows only, and this time the Boneyard is the target. Guns chip,
    rockets level whole hulks, and every omni crystal you grab reloads the missile
    bays of your WHOLE team - so somebody fly the crystal line while somebody rains
    the salvos. First domain to tear down the prism target wins.
  IconActive: {{fileID: 21300000, guid: {EXISTING['IconActive']}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {EXISTING['IconInactive']}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {aml.card_background('Salvo')}, type: 3}}
  GolfScoring: 1
  SceneName: MinigameSalvo
  Vessels:
  - {{fileID: 11400000, guid: {EXISTING['Vessel_Sparrow']}, type: 2}}
  MinPlayersAllowed: 2
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 2
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 4
  ViewUserAction: 0
  PlayUserAction: 0
  ComebackRatePerScoreDeficit: {COMEBACK_RATE}
""")
emit("Assets/_SO_Assets/Games/ArcadeGameSalvo.asset.meta",
     asset_meta(G_ASSET["ArcadeGameSalvo"]))


# ── 4. Scene: clone MinigameDogFight, swap the mode-specific wiring ──────────
# The donor already IS the Boneyard scene this mode wants - Sparrow AI templates, spawn sphere
# at r=700, IntensityWise Boneyard cell configs, noNucleusSpawnRadius 420 - so the clone only
# swaps the mode identity: controller, turn monitor, rule, and the crystal economy.
# NEW_FIELDS wraps onOmniCrystalCollected the way the Editor saves a long reference (~80
# columns) - otherwise the committed scene could never contain the block verbatim.
OLD_FIELDS = f"""  rule: {{fileID: 11400000, guid: {EXISTING['DogFightScoringRule']}, type: 2}}
  arenaCell: {{fileID: 1700000065}}
  firstMilestoneFraction: 0.25
  secondMilestoneFraction: 0.5
  progressSampleSeconds: 0.5
  elementalCrystalCount: 14
  crystalScatterRadius: 400
  crystalScatterSeed: 41
  aiRetargetSeconds: 1.5
  aiLeadSeconds: 0.6
  aiBreakOffDistance: 120
  aiExtendDistanceMultiplier: 3
  aiMaxExtendSeconds: 4
"""
NEW_FIELDS = f"""  rule: {{fileID: 11400000, guid: {G_ASSET['SalvoScoringRule']}, type: 2}}
  arenaCell: {{fileID: 1700000065}}
  onOmniCrystalCollected: {{fileID: 11400000, guid: {EXISTING['EventOnCrystalCollected']},
    type: 2}}
  missileResourceIndex: 0
  elementalCrystalCount: 14
  crystalScatterRadius: 400
  crystalScatterSeed: 42
"""
OLD_CRYSTALS = ("  noNucleusSpawnRadius: 420\n  crystalCountMode: 0\n"
                "  fixedCrystalCount: 4\n  extraCrystalsToSpawnBeyondPlayerCount: 0\n"
                "  crystalCountByIntensity: []\n")
# What the scene carried until 2026-12-01 (players + 5 on every rung): migrate_scene swaps it.
LEGACY_CRYSTALS = (f"  noNucleusSpawnRadius: {OMNI_SPAWN_RADIUS}\n  crystalCountMode: 1\n"
                   f"  fixedCrystalCount: 4\n"
                   f"  extraCrystalsToSpawnBeyondPlayerCount: {EXTRA_CRYSTALS_BEYOND_PLAYERS}\n"
                   "  crystalCountByIntensity: []\n")
NEW_CRYSTALS = (f"  noNucleusSpawnRadius: {OMNI_SPAWN_RADIUS}\n  crystalCountMode: 2\n"
                f"  fixedCrystalCount: 4\n"
                f"  extraCrystalsToSpawnBeyondPlayerCount: {EXTRA_CRYSTALS_BEYOND_PLAYERS}\n"
                "  crystalCountByIntensity:\n"
                + "".join(f"  - CrystalsPerPlayer: {per}\n    ExtraCrystals: {extra}\n"
                          for per, extra in CRYSTALS_BY_INTENSITY))

# The Cell's four configs. The clone inherits the Boneyard's; Salvo's own replace them.
BONEYARD_CELL_DIR = "Assets/_SO_Assets/Cell Configs/Boneyard Cell"
BONEYARD_CONFIG_GUIDS = [aml.existing_guid(f"{BONEYARD_CELL_DIR}/Boneyard Cell Config {i}.asset")
                         for i in (1, 2, 3, 4)]


def _cell_list(guids) -> str:
    return "  CellConfigs:\n" + "".join(f"  - {{fileID: 11400000, guid: {g}, type: 2}}\n" for g in guids)


OLD_CELLS = _cell_list(BONEYARD_CONFIG_GUIDS)
NEW_CELLS = _cell_list([G_ASSET[f"SalvoCellConfig{i}"] for i in (1, 2, 3, 4)])


def migrate_scene(scene: str) -> str:
    """The 2026-12-01 ladder, applied to a scene authored before it: Salvo's own four cell configs
    in place of the Boneyard's, and the crystal ladder in place of players + 5. Each swap stands
    down once it is in the scene, so this is idempotent and never aborts (the spent one-shot
    rule); the blocks are then held by `authored_blocks`-style checks below."""
    for old, new in ((OLD_CELLS, NEW_CELLS), (LEGACY_CRYSTALS, NEW_CRYSTALS)):
        if new not in scene and old in scene:
            scene = scene.replace(old, new, 1)
    return scene


def clone_scene() -> str:
    scene = read("Assets/_Scenes/Multiplayer Scenes/MinigameDogFight.unity")

    # 4a. turn monitor script swap (field set is identical - base TurnMonitor fields only)
    scene, n = re.subn(EXISTING["DogFightPointTurnMonitor"], G_SCRIPT["SalvoPrismTurnMonitor"], scene)
    assert n == 1, f"turn monitor guid appeared {n} times"

    # 4b. controller script swap + its serialized field block. Salvo has no milestone sampler and
    # no AI dogfighter loop (the platform-default AI seeks the crystals, which here ARE its ammo
    # line), so those fields go; in their place the controller is wired to the omni crystal's
    # collection channel for the wingman reload.
    scene, n = re.subn(EXISTING["DogFightController"], G_SCRIPT["SalvoController"], scene)
    assert n == 1, f"controller guid appeared {n} times"

    assert OLD_FIELDS in scene, "controller field block not found in donor scene"
    scene = scene.replace(OLD_FIELDS, NEW_FIELDS)

    # 4c. THE CRYSTAL ABUNDANCE - the one gameplay dial this mode moves on the donor.
    # PlayerCountPlusExtra (+5): the Scurry shape, because in Salvo the omni crystal is the
    # missile economy - a Sparrow with an empty tank and no crystal in reach is a pilot with
    # nothing to do. noNucleusSpawnRadius stays 420 (this cell has no nucleus; without the
    # fallback every crystal stacks on the arena's exact centre).
    assert OLD_CRYSTALS in scene, "donor crystal-count block not found"
    scene = scene.replace(OLD_CRYSTALS, NEW_CRYSTALS, 1)

    # 4d. THE YARDS - Salvo's own four cell configs in place of the Boneyard's.
    assert OLD_CELLS in scene, "donor Cell does not list the four Boneyard configs"
    scene = scene.replace(OLD_CELLS, NEW_CELLS, 1)
    return scene


# The clone is a one-shot: once MinigameSalvo.unity is committed the Editor owns its fileIDs and
# GlobalObjectIdHash values (a re-clone of Dog Fight reported ~330 lines of drift, every one an
# Editor-minted id). The committed scene is adopted, the blocks this script authors must still
# be in it, and the checks below run on it. See aml.committed_scene.
scene, _scene_errors = aml.committed_scene(
    "Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity", clone_scene,
    authored_blocks=(NEW_FIELDS,))
scene = migrate_scene(scene)
for _block in (NEW_CRYSTALS, NEW_CELLS):
    if _block not in scene:
        _scene_errors.append("MinigameSalvo.unity: authored block no longer in the committed scene:\n" + _block)
emit("Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity", scene)
emit("Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity.meta",
     scene_meta(G_ASSET["MinigameSalvo.unity"]))


# ── 4e. The four yards: an arena prefab and a cell config per intensity ──────────────────────
# Each is the Boneyard's own file for that intensity with Salvo's numbers written over its dials,
# so everything else (the script, seed, prism, radius, scatter, membrane, cytoplasm, the spawn
# profile and its scavengers, the sense radius) is the Boneyard's by construction and follows it.
SALVO_CELL_DIR = "Assets/_SO_Assets/Cell Configs/Salvo Cell"


def _set(text: str, key: str, value, indent: str = "  ") -> str:
    out, n = re.subn(rf"^{indent}{key}: .*$", f"{indent}{key}: {value}", text, count=1, flags=re.M)
    assert n == 1, f"key {key} not found in the Boneyard template"
    return out


def prefab_meta(g: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {g}\nPrefabImporter:\n  externalObjects: {{}}\n"
            f"  userData:\n  assetBundleName:\n  assetBundleVariant:\n")


def folder_meta(g: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {g}\nfolderAsset: yes\nDefaultImporter:\n"
            f"  externalObjects: {{}}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n")


emit(SALVO_CELL_DIR + ".meta", folder_meta(G_ASSET["folder/SalvoCell"]))
yard_rows = []
for i, (yard_name, density, hulks, spires, frames, overpasses) in enumerate(SALVO_YARDS, start=1):
    row = budget.budget(density, hulks, spires, frames, overpasses)
    yard_rows.append(row)

    prefab = read(f"Assets/_Prefabs/Spawnables/SpawnableBoneyard{i}.prefab")
    for key, value in (("m_Name", "SpawnableSalvoYard"), ("density", density), ("hulkCount", hulks),
                       ("spireCount", spires), ("frameCount", frames), ("overpassCount", overpasses)):
        prefab = _set(prefab, key, value)
    emit(f"Assets/_Prefabs/Spawnables/SpawnableSalvoYard{i}.prefab", prefab)
    emit(f"Assets/_Prefabs/Spawnables/SpawnableSalvoYard{i}.prefab.meta",
         prefab_meta(G_ASSET[f"SpawnableSalvoYard{i}.prefab"]))

    config = read(f"{BONEYARD_CELL_DIR}/Boneyard Cell Config {i}.asset")
    description = aml.wrap_yaml_scalar(
        f"Salvo's yard at intensity {i}, the {yard_name} - {row['total']} prisms of wreckage inside "
        f"r={budget.ARENA_RADIUS:.0f}: {hulks} hulks, {spires} spires, {frames} girder cages and "
        f"{overpasses} broken overpasses. The wreckage is the score here, and the hulks (the easy "
        "points) thin out as the rungs climb. The Boneyard's recipe with Salvo's counts; the "
        "Boneyard's own four configs are shared by other modes and are not Salvo's to change. "
        "Regenerate with Tools/Build/author_salvo_assets.py rather than hand-editing.")
    config, n = re.subn(r"^  Description: '.*?'\n(?=  Icon:)", f"  Description: {description}\n", config,
                        count=1, flags=re.M | re.S)
    assert n == 1, "Description not found in the Boneyard cell config template"
    config = _set(config, "m_Name", f"Salvo Cell Config {i}")
    config = _set(config, "CellName", "Salvo Yard")
    config = _set(config, "EnvironmentPrefab",
                  f"{{fileID: 5260000000000503, guid: {G_ASSET[f'SpawnableSalvoYard{i}.prefab']}, type: 3}}")
    for key, value in budget.phase_thresholds(row["total"], row["volume"]).items():
        config = _set(config, key, value, indent="    ")
    emit(f"{SALVO_CELL_DIR}/Salvo Cell Config {i}.asset", config)
    emit(f"{SALVO_CELL_DIR}/Salvo Cell Config {i}.asset.meta", asset_meta(G_ASSET[f"SalvoCellConfig{i}"]))


# ── 5. Register the card in the party-games list ────────────────────────────
LIST_PATH = "Assets/_SO_Assets/Games/GameLists/OrganicRematchGames.asset"
games = read(LIST_PATH)
entry = f"  - {{fileID: 11400000, guid: {G_ASSET['ArcadeGameSalvo']}, type: 2}}\n"
if entry not in games:
    assert games.endswith("\n")
    games = games + entry
emit(LIST_PATH, games)


# ── 6. Always-unlocked so the card is clickable on a fresh account ──────────
PROG_PATH = "Assets/_SO_Assets/GameModeQuest/ProgressionConfig.asset"
prog = read(PROG_PATH)
if re.search(r"^  alwaysUnlockedModes:\n(?:  - \d+\n)*  - 44\n", prog, re.M) is None:
    prog, n = re.subn(r"(  alwaysUnlockedModes:\n(?:  - \d+\n)*)", r"\g<1>  - 44\n", prog, count=1)
    assert n == 1, "alwaysUnlockedModes block not found"
emit(PROG_PATH, prog)


# ── 7. Build settings ───────────────────────────────────────────────────────
BUILD_PATH = "ProjectSettings/EditorBuildSettings.asset"
build = read(BUILD_PATH)
if "MinigameSalvo.unity" not in build:
    anchor = re.search(
        r"(  - enabled: 1\n    path: Assets/_Scenes/Multiplayer Scenes/MinigameDogFight\.unity\n"
        r"    guid: [0-9a-f]{32}\n)", build)
    assert anchor, "Dog Fight scene entry not found in EditorBuildSettings"
    build = build.replace(anchor.group(1), anchor.group(1) +
                          "  - enabled: 1\n    path: Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity\n"
                          f"    guid: {G_ASSET['MinigameSalvo.unity']}\n")
emit(BUILD_PATH, build)


# ── 8. End-game condition target ────────────────────────────────────────────
# SET semantics, not add-if-absent (the Dog Fight generator's lesson: an insert-only key
# left the asset on a stale number after a target retune).
END_PATH = "Assets/Resources/EndConditionOverrides.asset"
endcond = read(END_PATH)
for live_key, new_key in (("dogFightPointTarget", "salvoPrismTarget"),
                          ("dogFightPointTargetBuild", "salvoPrismTargetBuild")):
    existing = re.search(rf"^  {new_key}: \d+\n", endcond, re.M)
    if existing:
        endcond = endcond.replace(existing.group(0),
                                  f"  {new_key}: {SALVO_PRISM_TARGET}\n", 1)
        continue
    m = re.search(rf"^  {live_key}: (\d+)\n", endcond, re.M)
    assert m, f"{live_key} not found in {END_PATH} - run author_dogfight_assets.py first"
    endcond = endcond.replace(m.group(0), m.group(0) + f"  {new_key}: {SALVO_PRISM_TARGET}\n", 1)
emit(END_PATH, endcond)


# ══ VALIDATE EVERYTHING BEFORE WRITING ANYTHING ═════════════════════════════
errors = list(_scene_errors)

all_new = list(G_SCRIPT.values()) + list(G_ASSET.values())
if len(set(all_new)) != len(all_new):
    errors.append("minted GUID collision within this script")

# .meta files THIS script owns are excluded from the collision sweep - otherwise a second run
# flags its own (byte-identical) output as a collision and the script stops being idempotent.
owned_metas = {os.path.normpath(os.path.join(ROOT, rel)) for rel in files if rel.endswith(".meta")}

existing_guids = set()
for dirpath, _, filenames in os.walk(os.path.join(ROOT, "Assets")):
    for fn in filenames:
        if not fn.endswith(".meta"):
            continue
        full = os.path.normpath(os.path.join(dirpath, fn))
        if full in owned_metas:
            continue
        try:
            with open(full, encoding="utf-8", errors="ignore") as fh:
                m = re.search(r"^guid: ([0-9a-f]{32})", fh.read(), re.M)
            if m:
                existing_guids.add(m.group(1))
        except OSError:
            pass
for g in all_new:
    if g in existing_guids:
        errors.append(f"minted GUID {g} collides with an asset this script does not own")

for name, g in EXISTING.items():
    if g not in existing_guids:
        errors.append(f"referenced GUID for {name} ({g}) does not resolve to any asset")

# the scene must no longer mention the donor's mode-specific guids
sc = files["Assets/_Scenes/Multiplayer Scenes/MinigameSalvo.unity"]
for name in ("DogFightController", "DogFightPointTurnMonitor", "DogFightScoringRule"):
    if EXISTING[name] in sc:
        errors.append(f"cloned scene still references {name}")
for name in ("SalvoController", "SalvoPrismTurnMonitor"):
    if G_SCRIPT[name] not in sc:
        errors.append(f"cloned scene missing {name}")
if G_ASSET["SalvoScoringRule"] not in sc:
    errors.append("cloned scene missing the scoring rule reference")
if EXISTING["EventOnCrystalCollected"] not in sc:
    errors.append("cloned scene does not wire the omni crystal collection channel onto the "
                  "controller - the wingman reload (the mode's reason to play together) would "
                  "never fire")
if "  cellTypeChoiceOptions: 1\n" not in sc:
    errors.append("scene Cell is not on CellTypeChoiceOptions.IntensityWise")
if sc.count("vesselClass: 11") != 4:
    errors.append("scene does not author 4 Sparrow AI templates")
if "  crystalCountMode: 2\n" not in sc:
    errors.append("scene is not on CrystalCountMode.IntensityScaled - the crystal ladder "
                  "(players + 5 / + 3 / + 1 / + 0) would not apply")
# The crystal ladder: never more crystals on a higher rung, and never none (a team with no
# reload in reach and an empty rack has only the guns' 1 % a prism).
_two_player = [max(1, round(2 * per) + extra) for per, extra in CRYSTALS_BY_INTENSITY]
if any(b > a for a, b in zip(_two_player, _two_player[1:])):
    errors.append(f"the crystal ladder rises with intensity: {_two_player} in a 2-pilot lobby")
if len(CRYSTALS_BY_INTENSITY) != 4:
    errors.append("the crystal ladder needs one row per intensity")
# The yards: Salvo's own four, each with several targets' worth to shoot, the easy points (hulks)
# falling rung by rung, and the Boneyard's shared configs no longer in this scene.
for _g in BONEYARD_CONFIG_GUIDS:
    if _g in sc:
        errors.append("scene still lists a Boneyard cell config - Salvo flies its own yards")
_hulks = [y[2] for y in SALVO_YARDS]
if any(b >= a for a, b in zip(_hulks, _hulks[1:])):
    errors.append(f"the hulk count must fall rung by rung (the ladder's direction): {_hulks}")
for _i, _row in enumerate(yard_rows, start=1):
    if _row["total"] < MIN_YARD_TARGETS * SALVO_PRISM_TARGET:
        errors.append(f"yard {_i} holds {_row['total']} prisms: under {MIN_YARD_TARGETS}x the "
                      f"{SALVO_PRISM_TARGET}-prism target")
    if _row["total"] > 34654:
        errors.append(f"yard {_i} holds {_row['total']} prisms: more than the heaviest Boneyard "
                      "variant (34,654), which is the most this arena has been asked to carry")
if yard_rows[1]["total"] != budget.all_intensities()[1]["total"]:
    errors.append("the Yard (I2) no longer matches the Boneyard's intensity 2, the level the arena was tuned at")
if f"  noNucleusSpawnRadius: {OMNI_SPAWN_RADIUS}\n" not in sc:
    errors.append("scene lost noNucleusSpawnRadius - this cell has no nucleus, so every omni "
                  "crystal would stack on the arena's exact centre")
if "  missileResourceIndex: 0\n" not in sc:
    errors.append("scene does not author the missile resource index for the wingman reload")

# Sparrow-only must be a SINGLE entry, or the clamps let another hull through
arcade = files["Assets/_SO_Assets/Games/ArcadeGameSalvo.asset"]
vessels = re.search(r"^  Vessels:\n((?:  - .*\n)*)", arcade, re.M)
if not vessels or vessels.group(1).count("- {fileID") != 1:
    errors.append("ArcadeGameSalvo must author EXACTLY ONE vessel (Sparrow)")
elif EXISTING["Vessel_Sparrow"] not in vessels.group(1):
    errors.append("ArcadeGameSalvo's single vessel is not Sparrow")
if "MinDomainsAllowed: 2" not in arcade:
    errors.append("ArcadeGameSalvo must require at least TWO domains - a one-domain lobby is "
                  "a race with no rival")

# The comeback rate only means anything relative to the TARGET (see the Dog Fight generator's
# drift story). A quarter-of-target deficit must buy at least one whole element level.
_quarter_deficit_levels = (SALVO_PRISM_TARGET * 0.25) * COMEBACK_RATE
if _quarter_deficit_levels < 1.0:
    errors.append(f"ComebackRatePerScoreDeficit {COMEBACK_RATE} is too small for a "
                  f"{SALVO_PRISM_TARGET}-prism target: a quarter-of-target deficit buys only "
                  f"{_quarter_deficit_levels:.2f} element levels, which is invisible")


# serialized MonoBehaviour keys must exist on the C# class (asset-surgery §3)
def cs_fields(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        src = fh.read()
    out = set()
    TYPE = r"[\w<>,\[\]\?\.]+"
    MODS = (r"(?:(?:public|protected|private|internal|static|const|readonly|new|virtual|"
            r"override|abstract|sealed|partial)\s+)+")
    for m in re.finditer(MODS + TYPE + r"\s+(\w+)\s*(?:=|;|\{|=>|\()", src):
        out.add(m.group(1))
    for m in re.finditer(r"\[SerializeField[^\]]*\]\s*(?:\[[^\]]*\]\s*)*"
                         r"(?:(?:public|protected|private|internal)\s+)?"
                         + TYPE + r"\s+(\w+)\s*(?:=|;)", src):
        out.add(m.group(1))
    for m in re.finditer(r"^\s{4,}" + TYPE + r"\s+(\w+)\s*\{\s*get;", src, re.M):
        out.add(m.group(1))
    return out


SO_BASE = {"Mode", "IsMultiplayer", "DisplayName", "Description", "IconActive", "IconInactive",
           "CardBackground", "GolfScoring", "SceneName"}
CHECKS = [
    ("Assets/_SO_Assets/Games/ArcadeGameSalvo.asset",
     "Assets/_Scripts/ScriptableObjects/SO_ArcadeGame.cs"),
    ("Assets/_SO_Assets/Scoring Rules/SalvoScoringRule.asset",
     "Assets/_Scripts/Controller/Arcade/Scoring/SalvoScoringRuleSO.cs"),
]
for asset_path, cs_path in CHECKS:
    keys = set(re.findall(r"^  (\w+):", files[asset_path], re.M)) - {
        "m_ObjectHideFlags", "m_CorrespondingSourceObject", "m_PrefabInstance", "m_PrefabAsset",
        "m_GameObject", "m_Enabled", "m_EditorHideFlags", "m_Script", "m_Name",
        "m_EditorClassIdentifier"}
    known = cs_fields(cs_path) | SO_BASE
    for extra in ("Assets/_Scripts/ScriptableObjects/SO_Game.cs",
                  "Assets/_Scripts/Controller/Arcade/Scoring/ScoringRuleSO.cs",
                  "Assets/_Scripts/Controller/Arcade/Scoring/RampageScoringRuleSO.cs"):
        if os.path.exists(os.path.join(ROOT, extra)):
            known |= cs_fields(extra)
    unknown = keys - known
    if unknown:
        errors.append(f"{os.path.basename(asset_path)}: keys not found on "
                      f"{os.path.basename(cs_path)}: {sorted(unknown)}")

# every serialized key the scene's controller block authors must exist on SalvoController.cs
CONTROLLER_CS = "Assets/_Scripts/Controller/Arcade/SalvoController.cs"
controller_keys = {"rule", "arenaCell", "onOmniCrystalCollected", "missileResourceIndex",
                   "elementalCrystalCount", "crystalScatterRadius", "crystalScatterSeed"}
missing = controller_keys - cs_fields(CONTROLLER_CS)
if missing:
    errors.append(f"SalvoController.cs is missing serialized fields the scene authors: "
                  f"{sorted(missing)}")

# the C# default target and this script's must agree, or the tool window's "(default)" lies
endcond_cs = read("Assets/_Scripts/ScriptableObjects/EndConditionOverridesSO.cs")
m = re.search(r"DefaultSalvoPrismTarget = (\d+);", endcond_cs)
if not m:
    errors.append("EndConditionOverridesSO.cs has no DefaultSalvoPrismTarget")
elif int(m.group(1)) != SALVO_PRISM_TARGET:
    errors.append(f"DefaultSalvoPrismTarget ({m.group(1)}) != this script's "
                  f"SALVO_PRISM_TARGET ({SALVO_PRISM_TARGET}) - the two must move together")

# GameModes.Salvo must exist with the value this card authors
gamemodes_cs = read("Assets/_Scripts/Data/Enums/GameModes.cs")
if not re.search(r"^\s*Salvo = 44,", gamemodes_cs, re.M):
    errors.append("GameModes.cs has no 'Salvo = 44' - the card would launch nothing")

# The card's CardBackground is the /cardart render and no retired key rides on it - the
# shared check every arcade generator runs (arcade_mode_lib.card_errors).
errors += aml.check_cards(files)

if errors:
    print("VALIDATION FAILED - nothing written:")
    for e in errors:
        print("  x", e)
    sys.exit(1)

print(f"Validation passed ({len(files)} files).")
for rel in sorted(files):
    print("  ", rel)

if CHECK_ONLY:
    # Diff against disk. This used to print "no files written" and exit 0 - a --check that
    # never compares is a false green (a retired key and the placeholder CardBackground sat behind it).
    _changed = aml.drift(files)
    if _changed:
        print(f"\n--check: {len(_changed)} file(s) differ from the authored output:")
        for _c in sorted(_changed):
            print("  -", _c)
        sys.exit(1)
    print(f"\n--check: no files written; all {len(files)} files match what this script authors.")
    sys.exit(0)

for rel, content in files.items():
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
print(f"\nWrote {len(files)} files.")
