#!/usr/bin/env python3
"""
Authors the assets of DolphinMassSpace (GameModes 130), an UNRELEASED intensity-1 prototype of the Dolphin's
Mass-Space game. Design, number sources and merge blockers: Assets/_Scripts/Controller/Arcade/DOLPHINMASSSPACE.md.

It reuses BroodRushController, BroodRushWaveTurnMonitor and the BroodRushScoringRuleSO class unchanged. This script owns
the mode's own scene, cell config, spawn profile, species, rule, card, toasts and preview, plus one entry in each list.

Every value is written out here, copied from Brood Rush, so no other game's asset has to exist for --check. The scene is
cloned from MinigameBroodRush ONCE. After that the committed scene is kept as it is, and the donor is never opened
(scene_text). The checks always run on the mode's own files.

It stays off the Arcade and Arena grids. Its EditorBuildSettings row is a known merge blocker.

    python3 Tools/Build/author_dolphin_mass_space_assets.py              write
    python3 Tools/Build/author_dolphin_mass_space_assets.py --check      validate and compare; writes nothing
    python3 Tools/Build/author_dolphin_mass_space_assets.py --self-test  break each check and prove it fails; uses
                                                                         temporary folders, writes nothing in the repo
"""
import math
import os
import re
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arcade_mode_lib as lib  # noqa: E402

MODE_ID = 130
MODE = "DolphinMassSpace"
TITLE = "Dolphin Mass-Space (prototype)"
DOLPHIN = lib.VESSEL_CLASS_ID["Dolphin"]
GOALS = 4          # ScoringMetric.Goals, Brood Rush's metric
BROOD_TOAST = 40   # GameToastSituation.BroodWaveScored
COMEBACK = 1       # SO_ArcadeGame's default, which Brood Rush's card uses. Copied, not tuned.

SCENE = "Minigame" + MODE
SCENE_REL = f"{lib.SCENES_DIR}/{SCENE}.unity"
DONOR_REL = f"{lib.SCENES_DIR}/MinigameBroodRush.unity"
CELL_DIR = "Assets/_SO_Assets/Cell Configs/Dolphin Mass Space Cell"
CONFIG_REL = f"{CELL_DIR}/Dolphin Mass Space Cell Config.asset"
PROFILE_REL = f"{CELL_DIR}/Dolphin Mass Space Spawn Profile.asset"
SPECIES_REL = f"{CELL_DIR}/Dolphin Mass Space Tadpole Fauna Config Data.asset"
RULE_REL = f"Assets/_SO_Assets/Scoring Rules/{MODE}ScoringRule.asset"
CARD_REL = f"Assets/_SO_Assets/Games/ArcadeGame{MODE}.asset"
TOAST_REL = f"Assets/_SO_Assets/Game Toasts/GameToastConfig_{MODE}.asset"
PREVIEW_REL = f"Assets/_SO_Assets/Mode Previews/ModePreview_{MODE}.asset"
TESTS_REL = f"Assets/_Scripts/Tests/Editor/{MODE}Tests.cs"
DOC_REL = "Assets/_Scripts/Controller/Arcade/DOLPHINMASSSPACE.md"

OWN = {rel: lib.guid(f"{MODE}/{os.path.basename(rel)}") for rel in (
    SCENE_REL, CONFIG_REL, PROFILE_REL, SPECIES_REL, RULE_REL, CARD_REL, TOAST_REL, PREVIEW_REL, TESTS_REL)}

# What the scene reuses, unchanged.
SCRIPTS = {
    "controller": "d3553a6ec46f459eb0556f90ef582e5d",   # BroodRushController
    "monitor": "f437a47833d1408baa789e0274881dff",      # BroodRushWaveTurnMonitor
    "cell": "349be5718d2f4654f95293618dd77a71",         # Cell
    "rule class": "29acd9e2f34e49229f984bc0cb71a8c7",   # BroodRushScoringRuleSO
    "species class": "c778cfbe4dfc4c5c8401e40c17802311",  # FaunaConfigurationSO
}
WAVE_EVENT = "e54a4036a4024f58839d0d88a2e7e57e"         # Event_OnFaunaWaveSpawned
TADPOLE = "c7fd418d426de8740ac888dcc23a5d24"            # TadPoleFauna.prefab
TADPOLE_MATERIAL = "5140ec1c42866e849927f442d5965f7f"
ICONS = ("ff915aad644c07144a1d02cc4723b015", "1917088452678c8449563992f4132c7e")   # Brood Rush's card icons

# Every script and prefab the scene may hold. Nothing else is allowed in, so no authored prism can be.
SCENE_SCRIPTS = {
    "01614664b831546d2ae94a42149d80ac", "112c623451eca5647a6ad4742a4f18aa", "349be5718d2f4654f95293618dd77a71",
    "46ca9ae8ce99408c800f5e10c8691427", "5535b71527dab68459f2dfb3005a7a4b", "5d1250cee23043d4affa7a4a1e734646",
    "6dc248f311f840449b1976241e718871", "76c392e42b5098c458856cdf6ecaaaa1", "8ba10f34c79941419769e0d4e66d795e",
    "90215a90a50249e8a32f1bd48fb31fb1", "ab5bb3a7e3f94a54c9f2436c5d375c16", "cd605915d949420294fdcc57ff983807",
    "d3553a6ec46f459eb0556f90ef582e5d", "d5a57f767e5e46a458fc5d3c628d0cbb", "d93ba61543949824db31c7cb89b4f009",
    "f437a47833d1408baa789e0274881dff", "fc7ff967d6770d241a956a121fdcfa63", "fe3ee84986ce454998c1bb1673f72450",
}
SCENE_PREFABS = {
    "65bf1ed35b752374ca46ae214710e41c",   # GameCanvas
    "e8e93793df963174bb54c51ec8b0ace4",   # ContainerScope
}

# Other games' assets this mode must never use.
DONOR_CONFIG = "6d6a9a4d9989498780367424e85848a4"       # Nucleus Rush Cell Config
DONOR_RULE = "25b19679987c42989adea3f3cb3cceca"         # BroodRushScoringRule
RAMPAGE_CONFIGS = ("fc20698b2b983f9e1e9c20733ea92760", "398abbfc433510307e154b76aa4191b4",
                   "789e13b3381f614d997ba4b7a830ff22", "c6959b0e548d4f26bdde820ca48ac26e")


def ref(guid: str) -> str:
    return f"{{fileID: 11400000, guid: {guid}, type: 2}}"


def asset(script: str, rel: str, body: str) -> str:
    return lib.header_for(script, os.path.splitext(os.path.basename(rel))[0]) + body


# ── The mode's own assets ───────────────────────────────────────────────────
def species_text() -> str:
    """Brood Rush's tadpole, value for value: no band, 90 s starvation, 6 a wave, 24 alive at most, no births."""
    return asset(SCRIPTS["species class"], SPECIES_REL, f"""  FaunaPrefab: {{fileID: 5945480239701989318, guid: {TADPOLE}, type: 3}}
  InitialSpawnCount: 6
  PopulationSize: 6
  SpawnProbability: 1
  FeedsPerOffspring: 0
  OffspringPerBirth: 1
  ReproductionCooldownSeconds: 6
  MaxLivePopulation: 24
  Element: 2
  Variant:
    Enabled: 1
    HeartWorldScale: 1.737
    BaseBodyScale: 0.8175
    BodyPrismScale: {{x: 0.8, y: 0.8, z: 7}}
    BodyMaterial: {{fileID: 2100000, guid: {TADPOLE_MATERIAL}, type: 2}}
    StarvationSeconds: 90
    Forager: 1
    CohesionRadius: 102.2
    BehaviorUpdateRate: 1.5
    TrailBlockInteractionRadius: 91.97
    SeparationRadius: 30.66
    FeedingClusterRadius: 20.44
    GoalWeight: 3
    MinSpeed: 10
    MaxSpeed: 15
    OverrideAudio: 0
    AudioLoopEvent:
      Guid:
        Data1: 0
        Data2: 0
        Data3: 0
        Data4: 0
      Path: 
    AudioMinDistance: -1
    AudioMaxDistance: -1
  SpreadElements: 1
  ElementPalette: []
""")


def profile_text() -> str:
    """Brood Rush's spawn profile: no flora, one species, a 30 s first wait and a nominal 30 s between waves."""
    return asset(lib.SCRIPT_GUIDS["SpawnProfileSO"], PROFILE_REL, f"""  FloraExcludeLocalDomain: 0
  FloraSpawnVolumeCeiling: 0
  FloraInitialDelaySeconds: 0
  FloraSpawnIntervalSeconds: 0
  SupportedFloras: []
  FaunaExcludeLocalDomain: 0
  InitialFaunaSpawnWaitTime: 30
  FaunaSpawnVolumeThreshold: 1
  BaseFaunaSpawnTime: 30
  SeedFullWaveEveryTick: 1
  FaunaFoodFloor: 0
  FaunaInitialDelaySeconds: 0
  FaunaSpawnIntervalSeconds: 0.5
  SupportedFaunas:
  - {ref(OWN[SPECIES_REL])}
""")


def config_text() -> str:
    """Brood Rush's cell config with this mode's name, text and spawn profile. No environment, no modifiers."""
    v = lib.CELL_VISUALS
    text = ("Unreleased prototype arena. The nucleus decides control. Outside it, the fauna waves graze, and each wave "
            "hatches in the colour that controls the cell.")
    return asset(lib.SCRIPT_GUIDS["CellConfigDataSO"], CONFIG_REL, f"""  CellName: Dolphin Mass-Space
  Description: {lib.wrap_yaml_scalar(text)}
  Icon: {{fileID: 21300000, guid: {v['CellIcon']}, type: 3}}
  Difficulty: 2
  CellEndGameScore: 0
  MembranePrefab: {{fileID: 346633111830028674, guid: {v['MembranePrefab']}, type: 3}}
  NucleusPrefab: {{fileID: 7555898194514117247, guid: {v['NucleusPrefab']}, type: 3}}
  CytoplasmPrefab: {{fileID: 639495419069806261, guid: {v['CytoplasmPrefab']}, type: 3}}
  CellModifiers: []
  SpawnProfile: {ref(OWN[PROFILE_REL])}
  SenseRadiusOverride: 1000
  PhaseThresholds:
    RestlessEnter: 500
    RestlessExit: 400
    FrenzyEnter: 1500
    FrenzyExit: 1200
    RestlessEnterVolume: 400
    RestlessExitVolume: 300
    FrenzyEnterVolume: 1500
    FrenzyExitVolume: 1200
""")


def rule_text() -> str:
    return asset(SCRIPTS["rule class"], RULE_REL, f"  metric: {GOALS}\n  golfRules: 0\n")


def card_text() -> str:
    """Brood Rush's seats and teams, Dolphins only, intensity 1 only, arena rules off."""
    text = ("Prototype. Lay your trail inside the nucleus to hold it, and blast rival trail out of it. Each brood that "
            "hatches while your team holds it scores a point. First team to three wins.")
    return asset(lib.SCRIPT_GUIDS["SO_ArcadeGame"], CARD_REL, f"""  Mode: {MODE_ID}
  IsMultiplayer: 1
  DisplayName: {TITLE}
  Description: {lib.wrap_yaml_scalar(text)}
  IconActive: {{fileID: 21300000, guid: {ICONS[0]}, type: 3}}
  IconInactive: {{fileID: 21300000, guid: {ICONS[1]}, type: 3}}
  CardBackground: {{fileID: 21300000, guid: {lib.card_background(MODE)}, type: 3}}
  GolfScoring: 0
  SceneName: {SCENE}
  Vessels:
  - {ref(lib.VESSELS['Dolphin'])}
  MinPlayersAllowed: 2
  MaxPlayersAllowed: 9
  MinDomainsAllowed: 2
  MaxDomainsAllowed: 3
  MinIntensity: 1
  MaxIntensity: 1
  ArenaRules: 0
  ViewUserAction: 0
  PlayUserAction: 0
  StartingElements: []
  ComebackRatePerScoreDeficit: {COMEBACK}
""")


def toast_text() -> str:
    """Brood Rush's one toast, with the same words."""
    return asset(lib.SCRIPT_GUIDS["GameToastConfigSO"], TOAST_REL, f"""  gameMode: {MODE_ID}
  toasts:
  - situation: {BROOD_TOAST}
    messageTemplate: '<b>{{0}}</b> brood hatched - {{1}}/{{2}}'
    tintWithDomainColor: 1
    useDomainColoredNames: 0
    alpha: 1
    isIdleHint: 0
    resetOnSituation: 0
    idleSeconds: 60
    repeatWhileIdle: 1
""")


def preview_text() -> str:
    """Brood Rush's preview with this mode's cell. The metric stays Goals; ModeGenre's row makes it Mass and Space."""
    notes = ("Unreleased prototype. The preview shows the cell with its nucleus and fauna waves; the controller scores "
             "the broods in a match.")
    return asset(lib.SCRIPT_GUIDS["ModePreviewDefinitionSO"], PREVIEW_REL, f"""  Mode: {MODE_ID}
  Notes: {lib.wrap_yaml_scalar(notes)}
  PreviewCell: {ref(OWN[CONFIG_REL])}
  PreviewCellsByIntensity: []
  StructurePrefab: {{fileID: 0}}
  TrackSpawnablesByIntensity: []
  Vessel: -1
  ObjectiveText: Claim the nucleus. Hatch the Broods.
  ObjectiveMetric: {GOALS}
  ObjectiveTarget: 0
  DurationSeconds: 60
  SpawnFromCellRing: 1
  SpawnDistanceOutsideNucleus: 40
  SpawnRingRadiusFloor: 0
  SpawnFormation: 0
  SpawnPoints: []
""")


# ── The scene ───────────────────────────────────────────────────────────────
def read_text(root: str, rel: str) -> str:
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()


def clone_scene(donor: str) -> str:
    """Brood Rush's scene with this mode's rule, its cell config, and Dolphins in all four AI templates."""
    scene = lib.swap_guid(donor, DONOR_RULE, OWN[RULE_REL], "scoring rule")
    scene = lib.swap_guid(scene, DONOR_CONFIG, OWN[CONFIG_REL], "cell config")
    return lib.swap_guid(scene, "  - vesselClass: 6\n", f"  - vesselClass: {DOLPHIN}\n", "AI templates", expected=4)


def scene_text(root: str) -> str:
    """The mode's own scene once it exists, unopened donor or not. Only the first run clones the donor."""
    if os.path.exists(os.path.join(root, SCENE_REL)):
        return read_text(root, SCENE_REL)
    if not os.path.exists(os.path.join(root, DONOR_REL)):
        raise FileNotFoundError(f"neither {SCENE_REL} nor its one-time donor {DONOR_REL} exists")
    return clone_scene(read_text(root, DONOR_REL))


# ── Checks (pure: text in, problems out) ────────────────────────────────────
def field(text: str, key: str):
    m = re.search(rf"^  {key}: *(.*?) *$", text, re.M)
    return m.group(1) if m else None


def list_guids(text: str, key: str):
    """The guids in a top-level list, [] when it is empty, or None when the key is missing."""
    m = re.search(rf"^  {key}:(?: \[\])?\n((?:  - [^\n]*\n)*)", text, re.M)
    return re.findall(r"guid: ([0-9a-f]{32})", m.group(1)) if m else None


def scene_errors(scene: str) -> "list[str]":
    errs = []

    def script_count(guid):
        return scene.count(f"m_Script: {{fileID: 11500000, guid: {guid}")

    for name in ("controller", "monitor", "cell"):
        if script_count(SCRIPTS[name]) != 1:
            errs.append(f"scene: {script_count(SCRIPTS[name])} {name} components, expected 1")
    if scene.count(WAVE_EVENT) != 1:
        errs.append(f"scene: the wave event is wired {scene.count(WAVE_EVENT)} times, expected 1")
    if f"  rule: {ref(OWN[RULE_REL])}\n" not in scene or scene.count(OWN[RULE_REL]) != 1:
        errs.append("scene: the controller does not use this mode's own rule")
    cell = re.search(r"^  CellConfigs:\n((?:  - [^\n]*\n)*)  cellTypeChoiceOptions: (\d+)\n", scene, re.M)
    if not cell:
        errs.append("scene: the Cell's config block was not found")
    else:
        if cell.group(2) != "0":
            errs.append("scene: the cell is not Random (0)")
        if re.findall(r"guid: ([0-9a-f]{32})", cell.group(1)) != [OWN[CONFIG_REL]]:
            errs.append("scene: the cell does not have exactly this mode's one config")
    for guid in (DONOR_RULE, DONOR_CONFIG) + RAMPAGE_CONFIGS:
        if guid in scene:
            errs.append(f"scene: uses another game's asset {guid}")
    hulls = re.findall(r"^  - vesselClass: (-?\d+)$", scene, re.M)
    if hulls != [str(DOLPHIN)] * 4:
        errs.append(f"scene: AI template hulls are {hulls}, expected four Dolphins")
    strangers = set(re.findall(r"m_Script: \{fileID: \d+, guid: ([0-9a-f]{32})", scene)) - SCENE_SCRIPTS
    if strangers:
        errs.append(f"scene: scripts that are not on the allowed list (a prism could be one): {sorted(strangers)}")
    prefabs = set(re.findall(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", scene)) - SCENE_PREFABS
    if prefabs:
        errs.append(f"scene: prefabs that are not on the allowed list: {sorted(prefabs)}")
    return errs


def asset_errors(files: "dict[str, str]") -> "list[str]":
    errs = []
    config, profile, species = files[CONFIG_REL], files[PROFILE_REL], files[SPECIES_REL]
    card, rule, preview, toasts = files[CARD_REL], files[RULE_REL], files[PREVIEW_REL], files[TOAST_REL]

    def want(text, name, key, value):
        if field(text, key) != str(value):
            errs.append(f"{name}: {key} is {field(text, key)!r}, expected {str(value)!r}")

    if lib.CELL_VISUALS["NucleusPrefab"] not in (field(config, "NucleusPrefab") or ""):
        errs.append("config: no standard nucleus, so there would be no claim")
    if field(config, "EnvironmentPrefab") not in (None, "{fileID: 0}"):
        errs.append("config: has an environment, which lays prisms no pilot owns")
    want(config, "config", "CellModifiers", "[]")
    want(config, "config", "SpawnProfile", ref(OWN[PROFILE_REL]))

    if list_guids(profile, "SupportedFloras") != []:
        errs.append("profile: has flora")
    if list_guids(profile, "SupportedFaunas") != [OWN[SPECIES_REL]]:
        errs.append("profile: does not have exactly this mode's one species")
    for key, value in (("InitialFaunaSpawnWaitTime", 30), ("BaseFaunaSpawnTime", 30), ("SeedFullWaveEveryTick", 1),
                       ("FaunaFoodFloor", 0)):
        want(profile, "profile", key, value)
    if TADPOLE not in (field(species, "FaunaPrefab") or ""):
        errs.append("species: is not the tadpole")

    for key, value in (("Mode", MODE_ID), ("SceneName", SCENE), ("MinIntensity", 1), ("MaxIntensity", 1),
                       ("ArenaRules", 0), ("GolfScoring", 0), ("MinPlayersAllowed", 2), ("MaxPlayersAllowed", 9),
                       ("MinDomainsAllowed", 2), ("MaxDomainsAllowed", 3), ("StartingElements", "[]")):
        want(card, "card", key, value)
    if list_guids(card, "Vessels") != [lib.VESSELS["Dolphin"]]:
        errs.append("card: is not Dolphin-only")

    want(rule, "rule", "metric", GOALS)
    want(rule, "rule", "golfRules", 0)
    want(preview, "preview", "Mode", MODE_ID)
    want(preview, "preview", "ObjectiveMetric", GOALS)
    want(preview, "preview", "PreviewCell", ref(OWN[CONFIG_REL]))
    want(toasts, "toasts", "gameMode", MODE_ID)
    if re.findall(r"^  - situation: (\d+)$", toasts, re.M) != [str(BROOD_TOAST)]:
        errs.append("toasts: the brood toast is missing or is not the only one")
    return errs


def comeback_errors(end_conditions: str) -> "list[str]":
    """Broods are whole numbers, so the smallest deficit worth a quarter of the target is rounded up to a whole one."""
    target = int(field(end_conditions, "nucleusRushWaveTarget") or 0)
    if target <= 0:
        return ["end conditions: the shared brood target was not found"]
    if math.ceil(target / 4) * COMEBACK < 1:
        return [f"card: comeback {COMEBACK} buys no level at a quarter of the target {target}"]
    return []


def grid_errors(arcade: str, arena: str) -> "list[str]":
    return [f"{name}: lists the unreleased prototype" for name, text in (("ArcadeGames", arcade), ("ArenaGames", arena))
            if OWN[CARD_REL] in text]


def own_assets() -> "dict[str, str]":
    return {SPECIES_REL: species_text(), PROFILE_REL: profile_text(), CONFIG_REL: config_text(), RULE_REL: rule_text(),
            CARD_REL: card_text(), TOAST_REL: toast_text(), PREVIEW_REL: preview_text()}


# ── Write or --check ────────────────────────────────────────────────────────
def main():
    g = lib.Generator(MODE_ID, MODE)
    assets = own_assets()
    g.folder_meta(CELL_DIR)
    for rel, text in assets.items():
        g.emit_asset(rel, OWN[rel], text)
    scene = scene_text(lib.ROOT)
    g.emit_scene(SCENE, OWN[SCENE_REL], scene)
    g.script_meta(TESTS_REL, OWN[TESTS_REL])
    g.text_meta(DOC_REL)

    g.register_game_list(OWN[CARD_REL], lib.GAME_LIST)   # the master list only, never a grid
    g.register_always_unlocked()
    g.register_toast_config(OWN[TOAST_REL])
    g.register_preview(OWN[PREVIEW_REL])
    g.register_build_scene("MinigameBroodRush", SCENE, OWN[SCENE_REL])

    errors = (scene_errors(scene) + asset_errors(assets) + comeback_errors(g.read(lib.END_CONDITIONS))
              + grid_errors(g.read(lib.ARCADE_GRID), g.read(lib.ARENA_GRID)))
    referenced = dict(SCRIPTS)
    referenced.update({"wave event": WAVE_EVENT, "tadpole": TADPOLE, "tadpole material": TADPOLE_MATERIAL,
                       "icon active": ICONS[0], "icon inactive": ICONS[1], "Dolphin": lib.VESSELS["Dolphin"],
                       "card background": lib.card_background(MODE)})
    referenced.update(lib.CELL_VISUALS)
    for name in ("SO_ArcadeGame", "CellConfigDataSO", "SpawnProfileSO", "GameToastConfigSO", "ModePreviewDefinitionSO"):
        referenced[name] = lib.SCRIPT_GUIDS[name]
    g.finish(errors, referenced=referenced, minted=list(OWN.values()))


# ── --self-test ─────────────────────────────────────────────────────────────
def self_test() -> int:
    failures, count = [], 0

    def expect(ok, what):
        nonlocal count
        count += 1
        if not ok:
            failures.append(what)

    scene, assets = scene_text(lib.ROOT), own_assets()
    expect(scene_errors(scene) == [], f"the real scene passes: {scene_errors(scene)}")
    expect(asset_errors(assets) == [], f"the real assets pass: {asset_errors(assets)}")

    def breaks_scene(old, new, says):
        expect(old in scene, f"probe text is in the scene: {old!r}")
        errs = scene_errors(scene.replace(old, new, 1))
        expect(any(says in e for e in errs), f"a broken scene is caught ({says}): {errs}")

    def script_line(guid):
        return f"  m_Script: {{fileID: 11500000, guid: {guid}, type: 3}}\n"

    config_row = f"  - {ref(OWN[CONFIG_REL])}\n"
    stranger = "f366d272ab4f79e419d678fc6ca23512"   # Prism.cs
    breaks_scene("  cellTypeChoiceOptions: 0\n", "  cellTypeChoiceOptions: 1\n", "not Random")
    breaks_scene(config_row, config_row * 2, "exactly this mode's one config")
    breaks_scene(config_row, "", "exactly this mode's one config")
    breaks_scene(OWN[CONFIG_REL], RAMPAGE_CONFIGS[0], "another game's asset")
    breaks_scene(OWN[RULE_REL], DONOR_RULE, "own rule")
    breaks_scene(script_line(SCRIPTS["controller"]), script_line(SCRIPTS["controller"]) * 2, "2 controller components")
    breaks_scene(script_line(SCRIPTS["monitor"]), "", "0 monitor components")
    breaks_scene(script_line(SCRIPTS["cell"]), script_line(SCRIPTS["cell"]) * 2, "2 cell components")
    breaks_scene(WAVE_EVENT, WAVE_EVENT + WAVE_EVENT, "wave event is wired 2 times")
    breaks_scene(f"  - vesselClass: {DOLPHIN}\n", "  - vesselClass: 6\n", "expected four Dolphins")
    breaks_scene(script_line(SCRIPTS["cell"]), script_line(SCRIPTS["cell"]) + script_line(stranger), "allowed list")
    prefab = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", scene).group(1)
    breaks_scene(f"m_SourcePrefab: {{fileID: 100100000, guid: {prefab}", f"m_SourcePrefab: {{fileID: 100100000, guid: {stranger}",
                 "prefabs that are not on the allowed list")

    def breaks_asset(rel, old, new, says):
        expect(old in assets[rel], f"probe text is in {os.path.basename(rel)}: {old!r}")
        errs = asset_errors(dict(assets, **{rel: assets[rel].replace(old, new, 1)}))
        expect(any(says in e for e in errs), f"a broken asset is caught ({says}): {errs}")

    nucleus = lib.CELL_VISUALS["NucleusPrefab"]
    species_row = f"  - {ref(OWN[SPECIES_REL])}\n"
    breaks_asset(CONFIG_REL, f"{{fileID: 7555898194514117247, guid: {nucleus}, type: 3}}", "{fileID: 0}", "no standard nucleus")
    breaks_asset(CONFIG_REL, "  CellModifiers: []\n", f"  CellModifiers: []\n  EnvironmentPrefab: {ref(nucleus)}\n", "environment")
    breaks_asset(CONFIG_REL, "  CellModifiers: []\n", "  CellModifiers:\n  - 1\n", "CellModifiers")
    breaks_asset(CONFIG_REL, OWN[PROFILE_REL], nucleus, "SpawnProfile")
    breaks_asset(PROFILE_REL, "  SupportedFloras: []\n", "  SupportedFloras:\n" + species_row, "has flora")
    breaks_asset(PROFILE_REL, species_row, species_row * 2, "one species")
    breaks_asset(PROFILE_REL, species_row, "", "one species")
    breaks_asset(PROFILE_REL, "SeedFullWaveEveryTick: 1", "SeedFullWaveEveryTick: 0", "SeedFullWaveEveryTick")
    breaks_asset(SPECIES_REL, TADPOLE, nucleus, "not the tadpole")
    breaks_asset(CARD_REL, "MaxIntensity: 1", "MaxIntensity: 4", "MaxIntensity")
    breaks_asset(CARD_REL, "MinIntensity: 1", "MinIntensity: 2", "MinIntensity")
    breaks_asset(CARD_REL, "ArenaRules: 0", "ArenaRules: 1", "ArenaRules")
    breaks_asset(CARD_REL, lib.VESSELS["Dolphin"], lib.VESSELS["Squirrel"], "Dolphin-only")
    breaks_asset(RULE_REL, f"metric: {GOALS}", "metric: 5", "metric")
    breaks_asset(PREVIEW_REL, f"ObjectiveMetric: {GOALS}", "ObjectiveMetric: 5", "ObjectiveMetric")
    breaks_asset(PREVIEW_REL, OWN[CONFIG_REL], DONOR_CONFIG, "PreviewCell")
    breaks_asset(TOAST_REL, f"situation: {BROOD_TOAST}", "situation: 90", "brood toast")

    expect(comeback_errors("  nucleusRushWaveTarget: 3\n") == [], "comeback passes at 3 broods")
    expect(comeback_errors("nothing here\n") != [], "a missing brood target is caught")
    expect(grid_errors("", "") == [], "off both grids passes")
    expect(len(grid_errors(OWN[CARD_REL], OWN[CARD_REL])) == 2, "a card on either grid is caught")

    # The scene guard, in temporary folders.
    def put(root, rel, text):
        full = os.path.join(root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    donor = (f"  rule: {ref(DONOR_RULE)}\n  CellConfigs:\n  - {ref(DONOR_CONFIG)}\n" + "  - vesselClass: 6\n" * 4)
    with tempfile.TemporaryDirectory() as root:
        put(root, DONOR_REL, donor)
        cloned = scene_text(root)
        expect(OWN[CONFIG_REL] in cloned and OWN[RULE_REL] in cloned and DONOR_CONFIG not in cloned
               and cloned.count(f"  - vesselClass: {DOLPHIN}\n") == 4, "no scene yet: the donor is cloned once")
    with tempfile.TemporaryDirectory() as root:
        put(root, SCENE_REL, "the committed scene\n")
        expect(scene_text(root) == "the committed scene\n", "a committed scene is used with the donor deleted")
    with tempfile.TemporaryDirectory() as root:
        put(root, SCENE_REL, "the committed scene\n")
        put(root, DONOR_REL, "a donor that no longer matches\n")
        expect(scene_text(root) == "the committed scene\n", "a committed scene is used when the donor has changed")
    with tempfile.TemporaryDirectory() as root:
        put(root, DONOR_REL, donor.replace("  - vesselClass: 6\n", "", 1))
        try:
            scene_text(root)
            expect(False, "a first clone from a changed donor stops")
        except AssertionError:
            expect(True, "a first clone from a changed donor stops")
    with tempfile.TemporaryDirectory() as root:
        try:
            scene_text(root)
            expect(False, "no scene and no donor is an error")
        except FileNotFoundError:
            expect(True, "no scene and no donor is an error")

    for what in failures:
        print("FAIL", what)
    print(f"self-test: {count - len(failures)} of {count} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    main()
