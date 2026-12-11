#!/usr/bin/env python3
"""Author the Honeyguide and Ratel (the Sparrow hull with the Ratel's Dynamo seat) and register it, then prove the shipped set.

    python3 Tools/Build/author_honeyguide_assets.py             # author what is missing, then check
    python3 Tools/Build/author_honeyguide_assets.py --check     # validate the SHIPPED assets, write nothing
    python3 Tools/Build/author_honeyguide_assets.py --self-test # prove every check fires

"Bring it to Unity" means the Toybox's Vessel Changer offers it (Garrett, 2026-10-17). The changer offers what
ToyVesselRoster.Default names AND the Vessel Prefab Container can spawn, so the Ratel - a SEAT on a hull - ships as its own
hull class, the Wrasse's way (author_wrasse_assets.py is the pattern; this tool is that one without the Wrasse's retrofits).

WHAT IT MAKES (the design: Assets/_Scripts/Controller/Vessel/Crew/HONEYGUIDE.md; the lab: Docs/Studios/HoneyguideLab.html)
    Assets/_Prefabs/Spacevessels/Honeyguide.prefab (+ .meta)   a text clone of Sparrow.prefab with:
        - the root GameObject and VesselStatus renamed, `vesselType: 23` (VesselClassType.Honeyguide)
        - a FRESH Netcode GlobalObjectIdHash for this guid, InScenePlacedSourceGlobalObjectIdHash cleared
        - HoneyguideCrew on the root, wired to HoneyguideConfig.asset
        - the triggers retargeted (lab round 6): RightStickAction -> HoneyguideRTAction, LeftStickAction -> HoneyguideLTAction,
          and nothing else (round 8: no boost button; the turret-stance toggle and the guns are gone); its AIPilot presses
          nothing of its own (the crew presses the AI's triggers itself). Applied to the shipped prefab too: not a one-shot.
      Everything else is the Sparrow's: the lab flies the Sparrow's airframe.
    Assets/_SO_Assets/VesselActions/Honeyguide/: HoneyguidePeckAction.asset (RT's Peck, a FullAutoActionSO: the lab's peckRate
      and peckRange through the Sparrow's gun, no spread, no growth) and HoneyguideRTAction / HoneyguideLTAction.asset (the
      two HoneyguideTriggerActionSO the input maps).
    Assets/_SO_Assets/VesselActions/Honeyguide/HoneyguideConfig.asset (+ .meta): every number, card and word, READ FROM THE
      LAB (CARDS, CARD_EFFECTS, EFFECTS, ACTIVES8, ENGINES, ABILITY_TEXT, ESKILL, SHIPPED) with the C# initializers for the effect
      numbers the lab keeps in code. No card is parked (round 6: the trigger cards are the upgrades).
    SO_Class_Honeyguide (the Sparrow's icons, owned from the start, its card reads "Honeyguide and Ratel") + its entry in
    SO_Classlist_All / _Classes; one entry each in `Vessel Prefab Container.asset` (the root TRANSFORM) and
    `DefaultNetworkPrefabs.asset` (the root GAMEOBJECT); Resources/ElementalAbilityMaps/Honeyguide.asset (MAP_ENTRIES, round 8:
    Charge Flit on LT, Mass the hive, Space Peck on RT, Time the Slip; written whenever it differs); and four
    CrystalHullFusionConfig entries (the Sparrow's: it draws the Sparrow's mesh).
    The toybox roster (ToyVesselRoster.Default) is CODE and is not written here.

THE CLONE AND THE CONFIG ARE SPENT ONE-SHOTS ONCE COMMITTED (CLAUDE.md): each is written only while absent, and `--check`
validates the SHIPPED files. The config check holds the lab's tables (cards, shapes, effects, engines, ability words) to
the asset - the lab is the record for those - and leaves the numbers to the team's inspector after the first write.
To re-author from scratch, delete the file and its .meta and run again.
"""
import os
import hashlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from author_stoat_assets import global_object_id_hash, replace_once  # noqa: E402  (the shared Netcode hash)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VESSELS = os.path.join(ROOT, "Assets", "_Prefabs", "Spacevessels")
DONOR = os.path.join(VESSELS, "Sparrow.prefab")
PREFAB = os.path.join(VESSELS, "Honeyguide.prefab")
CONTAINER = os.path.join(ROOT, "Assets", "_SO_Assets", "Vessel Prefab Container.asset")
NETWORK_PREFABS = os.path.join(ROOT, "Assets", "DefaultNetworkPrefabs.asset")
CLASSES = os.path.join(ROOT, "Assets", "_SO_Assets", "Classes")
DONOR_CLASS = os.path.join(CLASSES, "SO_Class_Sparrow.asset")
CLASS_ASSET = os.path.join(CLASSES, "SO_Class_Honeyguide.asset")
CLASS_LISTS = [os.path.join(CLASSES, "SO_Classlist_All.asset"), os.path.join(CLASSES, "SO_Classlist_Classes.asset")]
MAPS = os.path.join(ROOT, "Assets", "Resources", "ElementalAbilityMaps")
DONOR_MAP = os.path.join(MAPS, "Sparrow.asset")
MAP = os.path.join(MAPS, "Honeyguide.asset")
FUSION = os.path.join(ROOT, "Assets", "Resources", "CrystalHullFusionConfig.asset")
CREW_DIR = os.path.join(ROOT, "Assets", "_Scripts", "Controller", "Vessel", "Crew")
SEAT_SCRIPT_META = os.path.join(CREW_DIR, "HoneyguideCrew.cs.meta")
CONFIG_SCRIPT = os.path.join(CREW_DIR, "HoneyguideConfigSO.cs")
CONFIG_DIR = os.path.join(ROOT, "Assets", "_SO_Assets", "VesselActions", "Honeyguide")
CONFIG = os.path.join(CONFIG_DIR, "HoneyguideConfig.asset")
# The native bee hive the Ratel's left hive plants (Bee Hive Flora Mass, written by Tools/Build/author_bee_assets.py).
BEE_HIVE_MASS_GUID = "ecbd6d53cbd0ad77e60b2ab91b9310b1"
LAB = os.path.join(ROOT, "Docs", "Studios", "HoneyguideLab.html")
GAME_DATA_GUID = "b35f33752bb10a44cb5033b5670f50aa"   # GameData.asset (KiteNavigatorConfig wires the same)
# Hive mode (Garrett 2026-10-31): an Omni crystal the Honeyguide collects becomes a hive. The hull's VesselImpactor gets its
# own container - the Sparrow's, plus HoneyguideOmniCrystalEffect in its omni list (the Wrasse's pattern,
# author_wrasse_assets.py). Not a one-shot for the prefab: the retarget is held to it.
CONTAINERS = os.path.join(ROOT, "Assets", "_SO_Assets", "Effects", "Effect Containers", "VesselContainers")
DONOR_CONTAINER = os.path.join(CONTAINERS, "SparrowImpactorDataContainer.asset")
HONEYGUIDE_CONTAINER = os.path.join(CONTAINERS, "HoneyguideImpactorDataContainer.asset")
HIVE_EFFECT = os.path.join(ROOT, "Assets", "_SO_Assets", "Effects", "Vessel Crystal Effects", "HoneyguideOmniCrystalEffect.asset")
HIVE_SCRIPT_META = os.path.join(ROOT, "Assets", "_Scripts", "Controller", "ImpactEffects", "EffectsSO", "Vessel Crystal Effects",
                                "HoneyguideOmniCrystalEffectSO.cs.meta")
DONOR_CONTAINER_GUID = "bd2b4a654fb302e47a23cf303280df2d"
HONEYGUIDE_CONTAINER_GUID = "b2bc4391e7b140e481bb8923269a8a24"
HIVE_EFFECT_GUID = "3ab296496c38413dabd5fbf6955d17f6"

# 19 is the Wrasse, 20 the Orca, 21 the Starling, 22 the Marlin, now the Jacks (all on bleeding-edge, 2026-10-21): the Honeyguide is 23.
HONEYGUIDE_CLASS_ID = 23
SPARROW_CLASS_ID = 11
PREFAB_GUID = "f6abe5afafae41909d25da175bc23493"
CLASS_GUID = "7fcf1c753fc8440198a6dc26e5d5d63a"
MAP_GUID = "ad162ad2c1c9459592213a738c424fb8"
CONFIG_GUID = "f39120e072fe4d5e9de0ca6e6180d575"
CONFIG_DIR_GUID = "59ab63c3bba049f3b27c75eba5071b21"
ROOT_GO = "8279817603024118164"              # the Sparrow's root GameObject
ROOT_TRANSFORM_ID = "4853044355858455827"
NETWORK_OBJECT_ID = "2386735669300085014"    # the NetworkObject component on it
SEAT_ID = "2121000000000000021"              # HoneyguideCrew on the root
TRIGGER_SCRIPT_META = os.path.join(CREW_DIR, "HoneyguideTriggerActionSO.cs.meta")
DONOR_PECK = os.path.join(ROOT, "Assets", "_SO_Assets", "VesselActions", "Sparrow", "FullAutoAction.asset")
PECK = os.path.join(CONFIG_DIR, "HoneyguidePeckAction.asset")
RT_ACTION = os.path.join(CONFIG_DIR, "HoneyguideRTAction.asset")
LT_ACTION = os.path.join(CONFIG_DIR, "HoneyguideLTAction.asset")
PECK_GUID = "0b7f3c1e5a2d4e6f8a9b1c2d3e4f5a6b"
RT_GUID = "1c8e4d2f6b3e4f7a9b0c2d3e4f5a6b7c"
LT_GUID = "2d9f5e3a7c4f4a8b8c1d3e4f5a6b7c8d"
BOOST_GUID = "8346bd7ce3239e541830985234265532"   # Common Vessel Action/BoostAction.asset
# The Sparrow's: RT ModeSwitchingFire, LT SkyBurstGun, Button1 the turret-stance toggle, and its AIPilot's FullAutoAction
SPARROW_TRIGGER_GUIDS = ["c23cd2f2729292e468689b36e50be258", "7c369aa0e2711144b9ca8c1eccfda538",
                         "af52deeb6df808440a057ec5db100610", "072a19a85e76fe34ab83b891e8536d4d"]

# Cards that are never drawn. Round 6 parks none: the trigger cards are the triggers' upgrades.
PARKED = []

# The lab's ACTIVES8 pv (round 8: what a pull previews) -> HoneyguidePreview
PREVIEWS = {"line": 0, "lob": 1, "cone": 2, "ring": 3, "thrust": 4, "hook": 5, "land": 6, "hops": 7, "dart": 8}


def guid_of(meta_path: str) -> str:
    with open(meta_path, encoding="utf-8") as fh:
        m = re.search(r"^guid: ([0-9a-f]{32})$", fh.read(), re.M)
    if not m:
        raise RuntimeError(f"{os.path.relpath(meta_path, ROOT)}: no guid")
    return m.group(1)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote", os.path.relpath(path, ROOT))


# ----------------------------------------------------------------------------- the lab's tables
JS_STR = r"'((?:[^'\\]|\\.)*)'"


def js_unescape(s: str) -> str:
    return re.sub(r"\\(.)", r"\1", s)


def lab_block(html: str, name: str) -> str:
    m = re.search(r"^  const %s = [\[{].*\n((?:.*\n)*?)^  [\]}];\n" % name, html, re.M)
    if not m:
        raise RuntimeError(f"HoneyguideLab.html: const {name} not found")
    return m.group(1)


def read_lab(html: str):
    """The lab's tables, as plain Python."""
    lab = {}
    lab["abilities"] = re.findall(r"'(\w+)'", re.search(r"^  const ABILITIES = \[(.*)\];", html, re.M).group(1))
    lab["retired"] = re.findall(r"'(\w+)'", re.search(r"^  const RETIRED_ABILITIES = \[(.*)\];", html, re.M).group(1))
    lab["cardEffects"] = re.findall(r"'(\w+)'", re.search(r"^  const CARD_EFFECTS = \[((?:.|\n)*?)\];", html, re.M).group(1))
    lab["cards"] = [(js_unescape(m.group(1)), int(m.group(2)), m.group(3)) for m in re.finditer(
        r"^    \[%s, (\d), '([MCS0-9, ]+)', %s" % (JS_STR, JS_STR), lab_block(html, "CARDS"), re.M)]
    lab["effects"] = {m.group(1): js_unescape(m.group(2)) for m in re.finditer(
        r"^    (\w+): \{.*text: %s \},$" % JS_STR, lab_block(html, "EFFECTS"), re.M)}
    lab["abilityText"] = {m.group(1): (js_unescape(m.group(2)), js_unescape(m.group(3))) for m in re.finditer(
        r"^    (\w+): \[%s, %s\],$" % (JS_STR, JS_STR), lab_block(html, "ABILITY_TEXT"), re.M)}
    lab["engines"] = [(js_unescape(m.group(2)), re.findall(r"'([^']*)'", m.group(3))) for m in re.finditer(
        r"^    (\w+): \{ label: %s, ports: parseEngine\(\[(.*)\]\) \},$" % JS_STR, lab_block(html, "ENGINES"), re.M)]
    lab["eskill"] = [(float(m.group(2)), int(m.group(3)), float(m.group(4))) for m in re.finditer(
        r"^    (easy|medium|hard): \{ think: ([\d.]+), top: (\d+), blunder: ([\d.]+)", lab_block(html, "ESKILL"), re.M)]
    lab["shipped"] = {m.group(1): m.group(2) for m in re.finditer(r"^    (\w+): (-?[\d.]+),", lab_block(html, "SHIPPED"), re.M)}
    # round 8 (Garrett 2026-11-01): ACTIVES8 - the trigger each upgrade banks on, its reach and what its pull previews
    active_rows = list(re.finditer(r"^    (\w+): \{ btn: (\d), reach: ([\d.]+), glyph: '\w+', pv: '(\w+)', text: %s \},$" % JS_STR,
                                   lab_block(html, "ACTIVES8"), re.M))
    lab["actives"] = [(m.group(1), int(m.group(2)), m.group(3), m.group(4)) for m in active_rows]
    # an upgrade card's words are its ACTIVES8 text (EFFECTS names it: `text: ACTIVES8.lasso.text`)
    for m in active_rows:
        if re.search(r"^    %s: \{.*text: ACTIVES8\.%s\.text \},$" % (m.group(1), m.group(1)), lab_block(html, "EFFECTS"), re.M):
            lab["effects"][m.group(1)] = js_unescape(m.group(5))
    return lab


def effect_members(cs: str):
    """HoneyguideEffect's members, value by lab key (Plow -> plow, BigRed -> bigred, Printer5D -> printer5d)."""
    body = re.search(r"public enum HoneyguideEffect\s*\{((?:.|\n)*?)\}", cs).group(1)
    return {name.lower(): int(v) for name, v in re.findall(r"^\s*(\w+) = (\d+),", body, re.M)}


# ----------------------------------------------------------------------------- the config asset
def cs_defaults(cs: str):
    """The serialized scalar fields of HoneyguideConfigSO with their C# initializers, in declaration order."""
    out = []
    for m in re.finditer(r"^        \[SerializeField[^\]]*\] (float|int|bool|string|HoneyguideAILevel|HoneyguideBoardOrientation) (\w+) = (.*);$",
                         cs, re.M):
        t, name, v = m.groups()
        if t == "float":
            v = v.rstrip("f")
        elif t == "bool":
            v = "1" if v == "true" else "0"
        elif t == "HoneyguideAILevel":
            v = {"Easy": "0", "Medium": "1", "Hard": "2"}[v.split(".")[-1]]
        elif t == "HoneyguideBoardOrientation":
            v = {"PortraitOnPhone": "0", "Portrait": "1", "Landscape": "2"}[v.split(".")[-1]]
        elif t == "string":
            v = yaml_str(js_unescape(v[1:-1].replace("\\n", "\n")))
        out.append((name, t, v))
    return out


def yaml_str(text: str) -> str:
    if "\n" in text:   # a single-quoted YAML scalar folds a line break into a space
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    return "'" + text.replace("'", "''") + "'"


def num(v: str) -> str:
    f = float(v)
    return str(int(f)) if f == int(f) else repr(f)


EMPTY_EVENT = "    Guid:\n      Data1: 0\n      Data2: 0\n      Data3: 0\n      Data4: 0\n    Path: \n"
SFX = ("patternMadeSfx", "slipSfx", "jumpSfx", "flitSfx", "upgradeSfx", "spinSfx", "revealSfx",
       "hiveEnterSfx", "hiveChainSfx", "hiveStingSfx", "hiveColourSfx", "hiveLeaveSfx")


def upgrades_yaml(lab, effects) -> str:
    """The lab's ACTIVES8 as HoneyguideConfigSO.upgrades (each sfx slot ships empty)."""
    text = "  upgrades:\n"
    for key, btn, reach, pv in lab["actives"]:
        text += (f"  - effect: {effects[key]}\n    trigger: {btn}\n    reach: {num(reach)}\n    preview: {PREVIEWS[pv]}\n"
                 f"    sfx:\n" + EMPTY_EVENT.replace("\n    ", "\n      ").replace("    Guid", "      Guid", 1))
    return text


# Each Ratel upgrade's card picture (HoneyguideUpgrade.icon; the roster audit, 2026-11-13): the trigger's card shows it while
# the ability is the newest banked on that trigger. The lab's ACTIVES8 key -> the icon kit's sprite (specs/honeyguide.py).
UPGRADE_ICONS_DIR = os.path.join(ROOT, "Assets", "_Graphics", "Icons", "AbilityIcons", "Honeyguide", "Upgrades")
UPGRADE_ICONS = {"lance": "Honeyguide_GenesisLance", "littlebang": "Honeyguide_LittleBangGrenade",
                 "harmonizer": "Honeyguide_ParticleHarmonizer", "fugacity": "Honeyguide_FugacityDischarger",
                 "sepia": "Honeyguide_SepiaDrone", "thruster": "Honeyguide_ThrusterSwarm", "eyelet": "Honeyguide_HexapodEyeletJet",
                 "lasso": "Honeyguide_HardLightLasso", "blink": "Honeyguide_BlinkDrive", "portals": "Honeyguide_AllTerrainPortals",
                 "rosen": "Honeyguide_RosenBridge", "ftl": "Honeyguide_FTLChromatool", "monte": "Honeyguide_MonteCannon"}


def upgrade_icon_line(key: str) -> str:
    guid = guid_of(os.path.join(UPGRADE_ICONS_DIR, UPGRADE_ICONS[key] + ".png.meta"))
    return f"    icon: {{fileID: 21300000, guid: {guid}, type: 3}}\n"


UPGRADE_ENTRY = r"^  - effect: (\d+)\n    trigger: \d\n    reach: [\d.]+\n    preview: \d+\n    sfx:\n(?:      .*\n)+"


def upgrade_icons_retrofit(text: str, lab, cs: str) -> str:
    """Each upgrade entry carries its card picture, keyed by its effect (the committed config is a one-shot). Idempotent."""
    effects = effect_members(cs)
    by_effect = {effects[key]: key for key, *_ in lab["actives"]}
    return re.sub("(" + UPGRADE_ENTRY[1:] + ")(?:    icon: .*\\n)?",
                  lambda m: m.group(1) + upgrade_icon_line(by_effect[int(m.group(2))]), text, flags=re.M)


def check_upgrade_icons(text: str, lab, cs: str):
    effects = effect_members(cs)
    errs = []
    for key, *_ in lab["actives"]:
        m = re.search(r"^  - effect: %d\n    trigger: \d\n    reach: [\d.]+\n    preview: \d+\n    sfx:\n(?:      .*\n)+(    icon: .*\n)?"
                      % effects[key], text, re.M)
        if not m or m.group(1) != upgrade_icon_line(key):
            errs.append(f"HoneyguideConfig: upgrade {key} does not carry its card picture {UPGRADE_ICONS[key]}")
    return errs


def config_asset(lab, cs: str, script_guid: str) -> str:
    fields = cs_defaults(cs)
    effects = effect_members(cs)
    text = ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: HoneyguideConfig\n  m_EditorClassIdentifier: \n")
    for name, t, v in fields:
        if name in lab["shipped"] and t in ("float", "int"):
            v = num(lab["shipped"][name])
        if name == "leftBeeHiveBehind":
            text += f"  leftBeeHive: {{fileID: 11400000, guid: {BEE_HIVE_MASS_GUID}, type: 2}}\n"
        if name == "peckRange":
            text += f"  peckAction: {{fileID: 11400000, guid: {PECK_GUID}, type: 2}}\n"
        text += f"  {name}: {v}\n"
        if name == "postFireCooldown":
            text += upgrades_yaml(lab, effects)
        if name == "upgradeToastTemplate":
            text += "  triggerNames:\n  - RT\n  - LT\n  basePowerNames:\n  - Peck\n  - Flit\n"
        if name == "engineerLevel":
            text += "  engineerSkills:\n" + "".join(f"  - think: {num(str(th))}\n    top: {top}\n    blunder: {num(str(b))}\n"
                                                   for th, top, b in lab["eskill"])
        if name == "aiCrewEngineers":
            text += ("  engineerRect:\n    serializedVersion: 2\n    x: 0.18\n    y: 0.04\n    width: 0.64\n    height: 0.92\n"
                     "  pilotRect:\n    serializedVersion: 2\n    x: 0.01\n    y: 0.3\n    width: 0.2\n    height: 0.42\n"
                     "  colours:\n  - {r: 1, g: 0, b: 0.976, a: 1}\n  - {r: 0.075, g: 1, b: 0.949, a: 1}\n  - {r: 1, g: 0.655, b: 0, a: 1}\n")
        if name == "rotatable":
            text += "  retiredAbilities:" + ("".join(f"\n  - {lab['abilities'].index(k)}" for k in lab["retired"]) or " ") + "\n"
        if name == "boardOrientation":
            text += "  portraitRect:\n    serializedVersion: 2\n    x: 0.03\n    y: 0.02\n    width: 0.94\n    height: 0.86\n"
        if name == "ratelLabel":
            text += "  colourNames:\n  - Ruby\n  - Jade\n  - Gold\n"
        if name == "madeLineTemplate":
            text += "  dynamoLineColour: {r: 0.66, g: 1, b: 0.18, a: 1}\n"
    text += "  patterns:\n"
    for (cname, family, shape), key in zip(lab["cards"], lab["cardEffects"]):
        text += (f"  - name: {yaml_str(cname)}\n    family: {family}\n    shape: {shape}\n    effect: {effects[key]}\n"
                 f"    effectText: {yaml_str(lab['effects'][key])}\n    parked: {1 if key in PARKED else 0}\n")
    text += "  engines:\n"
    for label, rows in lab["engines"]:
        text += f"  - label: {yaml_str(label)}\n    rows:\n" + "".join(f"    - {yaml_str(r)}\n" for r in rows)
    text += "  abilities:\n"
    for k, key in enumerate(lab["abilities"]):
        n, t = lab["abilityText"][key]
        text += f"  - ability: {k}\n    name: {yaml_str(n)}\n    text: {yaml_str(t)}\n"
    for sfx in SFX:
        text += f"  {sfx}:\n" + EMPTY_EVENT
    text += f"  gameData: {{fileID: 11400000, guid: {GAME_DATA_GUID}, type: 2}}\n"
    return text


def yaml_unquote(v: str) -> str:
    v = v.strip()
    return v[1:-1].replace("''", "'") if v.startswith("'") else v


def config_tables(text: str):
    """(patterns [(name, family, shape, effect, effectText, parked)], engines [(label, rows)], abilities [(ability, name, text)])."""
    pats = [(yaml_unquote(m.group(1)), int(m.group(2)), m.group(3).strip(), int(m.group(4)), yaml_unquote(m.group(5)), m.group(6) == "1")
            for m in re.finditer(r"^  - name: (.*)\n    family: (\d)\n    shape: (.*)\n    effect: (\d+)\n    effectText: (.*)\n"
                                 r"    parked: (\d)\n", text, re.M)]
    engines = [(yaml_unquote(m.group(1)), [yaml_unquote(r) for r in re.findall(r"^    - (.*)$", m.group(2), re.M)])
               for m in re.finditer(r"^  - label: (.*)\n    rows:\n((?:    - .*\n)+)", text, re.M)]
    abilities = [(int(m.group(1)), yaml_unquote(m.group(2)), yaml_unquote(m.group(3)))
                 for m in re.finditer(r"^  - ability: (\d)\n    name: (.*)\n    text: (.*)\n", text, re.M)]
    return pats, engines, abilities


def check_config(text: str, lab, cs: str, script_guid: str):
    errs = []
    def want(cond, msg):
        if not cond:
            errs.append(msg)
    effects = effect_members(cs)
    want(f"m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}" in text, "HoneyguideConfig: does not name HoneyguideConfigSO")
    pats, engines, abilities = config_tables(text)
    want(len(lab["cards"]) == 39 and len(lab["cardEffects"]) == 39, f"HoneyguideLab.html: {len(lab['cards'])} cards read, not 39 (the lab moved: fix this reader)")
    want(len(pats) == len(lab["cards"]), f"HoneyguideConfig: {len(pats)} patterns, the lab has {len(lab['cards'])}")
    for k, ((cname, family, shape), key) in enumerate(zip(lab["cards"], lab["cardEffects"])):
        if k >= len(pats):
            break
        p = pats[k]
        want(p[0] == cname and p[1] == family, f"HoneyguideConfig pattern {k}: '{p[0]}' ({p[1]}), the lab's is '{cname}' ({family})")
        want(p[2] == shape, f"HoneyguideConfig pattern {k} ({cname}): shape '{p[2]}', the lab's is '{shape}'")
        want(p[3] == effects.get(key), f"HoneyguideConfig pattern {k} ({cname}): effect {p[3]}, the lab's is {key}")
        want(p[4] == lab["effects"].get(key), f"HoneyguideConfig pattern {k} ({cname}): the effect text is not the lab's")
        want(p[5] == (key in PARKED), f"HoneyguideConfig pattern {k} ({cname}): parked is {p[5]}, should be {key in PARKED}")
    want(f"  leftBeeHive: {{fileID: 11400000, guid: {BEE_HIVE_MASS_GUID}, type: 2}}" in text,
         "HoneyguideConfig: leftBeeHive is not the Bee Hive Flora Mass config (the left hive would plant no bees)")
    want(engines == lab["engines"], "HoneyguideConfig: the engines are not the lab's ENGINES (the port sets would differ)")
    want(len(abilities) == len(lab["abilities"]) and all(
        a == (k, *lab["abilityText"][key]) for k, (a, key) in enumerate(zip(abilities, lab["abilities"]))),
        "HoneyguideConfig: the Ratel's ability words are not the lab's ABILITY_TEXT, in DynamoAbility order")
    want(f"  gameData: {{fileID: 11400000, guid: {GAME_DATA_GUID}, type: 2}}" in text, "HoneyguideConfig: gameData is not wired")
    retired = re.search(r"^  retiredAbilities:((?:\n  - \d+)*)", text, re.M)
    want(retired is not None and [int(v) for v in re.findall(r"\d+", retired.group(1))] == [lab["abilities"].index(k) for k in lab["retired"]],
         f"HoneyguideConfig: retiredAbilities is not the lab's RETIRED_ABILITIES ({', '.join(lab['retired']) or 'none'})")
    for sfx in SFX:
        want(f"  {sfx}:\n" in text, f"HoneyguideConfig: no {sfx} slot")
    want(f"  peckAction: {{fileID: 11400000, guid: {PECK_GUID}, type: 2}}" in text,
         "HoneyguideConfig: peckAction is not HoneyguidePeckAction.asset (RT would do nothing until an upgrade)")
    want(len(lab["actives"]) == 13, f"HoneyguideLab.html: {len(lab['actives'])} ACTIVES8 read, not 13 (the lab moved: fix this reader)")
    ups = [(int(m.group(1)), int(m.group(2)), float(m.group(3)), int(m.group(4))) for m in re.finditer(
        r"^  - effect: (\d+)\n    trigger: (\d)\n    reach: ([\d.]+)\n    preview: (\d)\n", text, re.M)]
    want(ups == [(effects[k], b, float(r), PREVIEWS[pv]) for k, b, r, pv in lab["actives"]],
         "HoneyguideConfig: the upgrades are not the lab's ACTIVES8 (card, trigger, reach, preview)")
    for key, *_ in lab["actives"]:
        want(key in lab["cardEffects"], f"HoneyguideLab.html: ACTIVES8.{key} is no card's effect")
    want(re.search(r"^  usesPerCard: (\d+)\n", text, re.M) is not None, "HoneyguideConfig: no usesPerCard (round 8 banks uses)")
    return errs


# ----------------------------------------------------------------------------- the prefab
def seat_block(script_guid: str) -> str:
    return (f"--- !u!114 &{SEAT_ID}\n"
            "MonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n"
            "  m_CorrespondingSourceObject: {fileID: 0}\n"
            "  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n"
            f"  m_GameObject: {{fileID: {ROOT_GO}}}\n"
            "  m_Enabled: 1\n"
            "  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: \n"
            "  m_EditorClassIdentifier: \n"
            f"  config: {{fileID: 11400000, guid: {CONFIG_GUID}, type: 2}}\n")


def build_clone(donor: str, script_guid: str) -> str:
    text = donor
    text = replace_once(text, "  m_Name: Sparrow\n", "  m_Name: Honeyguide\n", "root GameObject name")
    text = replace_once(text, "  _name: Sparrow\n", "  _name: Honeyguide\n", "VesselStatus _name")
    text = replace_once(text, f"  vesselType: {SPARROW_CLASS_ID}\n", f"  vesselType: {HONEYGUIDE_CLASS_ID}\n", "vesselType")
    text = re.sub(r"(--- !u!114 &%s\n(?:.*\n)*?  GlobalObjectIdHash: )\d+\n" % NETWORK_OBJECT_ID,
                  lambda m: f"{m.group(1)}{global_object_id_hash(PREFAB_GUID, NETWORK_OBJECT_ID)}\n", text, count=1)
    text = re.sub(r"(--- !u!114 &%s\n(?:.*\n)*?  InScenePlacedSourceGlobalObjectIdHash: )\d+\n" % NETWORK_OBJECT_ID,
                  lambda m: f"{m.group(1)}0\n", text, count=1)
    root = re.search(r"--- !u!1 &%s\nGameObject:\n(?:.*\n)*?  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)+)" % ROOT_GO, text)
    if not root:
        raise RuntimeError("donor drifted: the root GameObject's m_Component list was not found")
    text = text[:root.end(1)] + f"  - component: {{fileID: {SEAT_ID}}}\n" + text[root.end(1):]
    if not text.endswith("\n"):
        text += "\n"
    return text + seat_block(script_guid)


INPUT_BLOCK = ("  _inputEventShipActions:\n"
               "  - InputEvent: 1\n    ShipActions:\n    - {fileID: 11400000, guid: %s, type: 2}\n"
               "  - InputEvent: 2\n    ShipActions:\n    - {fileID: 11400000, guid: %s, type: 2}\n") % (RT_GUID, LT_GUID)
# Round 8 has no boost button ("a card's boost burns at once"), so the AIPilot presses nothing of its own either.
AI_BLOCK = "  abilities: []\n"


def retarget_triggers(text: str) -> str:
    """RT and LT to the crew's trigger actions and nothing else (round 8: no boost button); the crew presses the AI's triggers."""
    text, n = re.subn(r"  _inputEventShipActions:\n(?:  - InputEvent: \d+\n    ShipActions:\n(?:    - \{[^\n]*\}\n)*)+",
                      lambda m: INPUT_BLOCK, text, count=1)
    if n != 1:
        raise RuntimeError("Honeyguide.prefab: _inputEventShipActions not found")
    text, n = re.subn(r"  abilities:(?: \[\]\n|\n(?:  - Ability: \{[^\n]*\}\n    Duration: [\d.]+\n    Cooldown: [\d.]+\n)+)",
                      lambda m: AI_BLOCK, text, count=1)
    if n != 1:
        raise RuntimeError("Honeyguide.prefab: the AIPilot's abilities list not found")
    return text


def prefab_meta() -> str:
    return ("fileFormatVersion: 2\n"
            f"guid: {PREFAB_GUID}\n"
            "PrefabImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def native_meta(guid: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {guid}\n"
            "NativeFormatImporter:\n  externalObjects: {}\n  mainObjectFileID: 11400000\n"
            "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def folder_meta(guid: str) -> str:
    return (f"fileFormatVersion: 2\nguid: {guid}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n"
            "  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


# ----------------------------------------------------------------------------- the class asset
DESCRIPTION = ("  Description: Two seats, one hull, like the honeyguide bird and the honey badger it leads.\n"
               "    The Honeyguide flies the hull and rides trails: touch a trail of a domain the battery holds,\n"
               "    nose along it, and slip to its end. The Ratel plays the Dynamo, a hex puzzle: every pattern\n"
               "    made charges the battery and fires its own card. D-pad left or right swaps seats; the AI\n"
               "    takes the empty one.\n")
CREW = "  CrewNames:\n  - Honeyguide\n  - Ratel\n  CrewNameTemplate: '{0} and {1}'\n"


# The card set, rendered from Honeyguide.fbx by Tools/Build/vessel_model/render_cards.py, which names a new PNG
# md5("cosmic-shore-card:" + its repo path): this generator computes the same guids, so its write never reverts the wiring.
def _model_card(rel):
    return hashlib.md5(("cosmic-shore-card:" + rel).encode()).hexdigest()
CARD_ICON = _model_card("Assets/_Graphics/CardImages/Honeyguide.png")
CARD_FIELDS = {
    "IconActive": CARD_ICON,
    "IconInactive": _model_card("Assets/_Graphics/CardImages/Honeyguide_Inactive.png"),
    "PreviewImage": _model_card("Assets/_Graphics/Design Assests/Hangar/Honeyguide_Hangar_Preview.png"),
    "SquadImage": _model_card("Assets/_Graphics/CardImages/Honeyguide_large.png"),
    "CardSilohoutteActive": CARD_ICON,
    "CardSilohoutteInactive": _model_card("Assets/_Graphics/CardImages/Honeyguide_silhouette.png"),
}


def card_retrofit(text: str) -> str:
    """The class asset's six card images are the model's renders (not the Sparrow's). Idempotent."""
    for field, guid in CARD_FIELDS.items():
        text = re.sub(r"(  %s: \{fileID: 21300000, guid: )[0-9a-f]{32}(, type: 3\})" % field, lambda m: m.group(1) + guid + m.group(2), text)
    return text


def class_asset(donor_class: str) -> str:
    text = replace_once(donor_class, "  m_Name: SO_Class_Sparrow\n", "  m_Name: SO_Class_Honeyguide\n", "class m_Name")
    text = replace_once(text, f"  Class: {SPARROW_CLASS_ID}\n", f"  Class: {HONEYGUIDE_CLASS_ID}\n", "class Class")
    text = replace_once(text, "  Name: Sparrow\n", "  Name: Honeyguide\n", "class Name")
    text, n = re.subn(r"  Description: .*\n(?:    .*\n)*", lambda m: DESCRIPTION + CREW, text, count=1)
    if n != 1:
        raise RuntimeError("donor drifted: the class Description was not found")
    text, n = re.subn(r"  isLocked: \d\n", "  isLocked: 0\n  ownedFromStart: 1\n", text, count=1)
    if n != 1:
        raise RuntimeError("donor drifted: the class isLocked line was not found")
    return card_retrofit(text)


def register_class_list(text: str) -> str:
    if CLASS_GUID in text:
        return text
    m = re.search(r"  VesselList:\n((?:  - \{fileID: 11400000, guid: [0-9a-f]{32}, type: 2\}\n)+)", text)
    if not m:
        raise RuntimeError("class list: VesselList not found")
    return text[:m.end(1)] + f"  - {{fileID: 11400000, guid: {CLASS_GUID}, type: 2}}\n" + text[m.end(1):]


# ----------------------------------------------------------------------------- registrations
def register_container(text: str) -> str:
    if PREFAB_GUID in text:
        return text
    m = re.search(r"  _shipPrefabs:\n((?:  - \{fileID: -?\d+, guid: [0-9a-f]{32}, type: 3\}\n)+)", text)
    if not m:
        raise RuntimeError("Vessel Prefab Container: _shipPrefabs list not found")
    return text[:m.end(1)] + f"  - {{fileID: {ROOT_TRANSFORM_ID}, guid: {PREFAB_GUID}, type: 3}}\n" + text[m.end(1):]


def register_network(text: str) -> str:
    if PREFAB_GUID in text:
        return text
    if not text.endswith("\n"):
        text += "\n"
    return text + ("  - Override: 0\n"
                   f"    Prefab: {{fileID: {ROOT_GO}, guid: {PREFAB_GUID}, type: 3}}\n"
                   "    SourcePrefabToOverride: {fileID: 0}\n"
                   "    SourceHashToOverride: 0\n"
                   "    OverridingTargetPrefab: {fileID: 0}\n")


# The four cards, charge -> mass -> space -> time (the LOCKED four-icon row), lab round 8 (Garrett 2026-11-01): Charge is LT,
# Flit and its banked upgrades (they strike vessels and creatures); Mass is the hive to fly to; Space is RT, Peck and its banked
# upgrades (they cut opposing prism volume); Time is the Slip, the base the others build on.
MAP_ENTRIES = [
    (1, "Flit", "Hold LT to see the dart, let go to fly it: 18 u ahead, striking every rival vessel and creature within 8 u "
                "of its lane, every 2 s. Each Charge card the Ratel makes (Hard Light Lasso, Blink Drive, All Terrain "
                "Portals, Rosen Bridge, FTL Chromatool, Monte Cannon) banks three uses on LT; the newest fires first.", 2,
     "Relentless", "A Flit that strikes a vessel or creature is ready again at once."),
    (2, "Hive", "Every 45 s (sooner as Time rises) a hive appears somewhere in the cell. Fly to it to open hive mode. "
                "Mass makes the hive bigger: its comb is laid in prisms up to 1.5 times the size at level 10, and it opens "
                "from further away.",
     0, "Hive Chain", "Reaching a hive plants the next one at once."),
    (3, "Peck", "Hold RT to see the aim line, let go for three quick shots, every 1 s. Each Space card the Ratel makes "
                "(Genesis Lance, Little Bang Grenade, Particle Harmonizer, Fugacity Discharger, Sepia Drone, Thruster Swarm, "
                "Hexapod Eyelet Jet) banks three uses on RT; the newest fires first. Hold both triggers to cancel.", 1,
     "Piercing Pecks", "Pecks pierce through prisms instead of stopping at the first."),
    (4, "Slip", "Touch a trail of a domain the battery holds with your nose along it and ride it to its end, fast: the "
                "charge is spent. The Ratel charges the battery by making patterns on the Dynamo. Time makes the slip faster and "
                "the next hive come sooner.", 0,
     "Slipstream", "A slip carries twice the boost out."),
]


def build_map(donor_map: str) -> str:
    """The Honeyguide's four cards (MAP_ENTRIES) on the Sparrow's map's header."""
    text = replace_once(donor_map, "  m_Name: Sparrow\n", "  m_Name: Honeyguide\n", "map name")
    text = replace_once(text, f"  vesselClass: {SPARROW_CLASS_ID}\n", f"  vesselClass: {HONEYGUIDE_CLASS_ID}\n", "map vesselClass")
    head = text[:text.index("  entries:\n")]
    body = "  entries:\n" + "".join(
        f"  - Element: {el}\n    AbilityLabel: {yaml_str(label)}\n    AbilityDescription: {yaml_str(desc)}\n    Input: {inp}\n"
        f"    UnlockLevel: 5\n    RelockBelowLevel: 4\n    LatchPolicy: 0\n    UpgradeLabel: {yaml_str(ul) if ul else ''}\n"
        f"    UpgradeDescription: {yaml_str(ud) if ud else ''}\n" for el, label, desc, inp, ul, ud in MAP_ENTRIES)
    return head + body


def peck_asset(donor: str) -> str:
    """The Sparrow's FullAutoAction with the lab's Peck: peckRate shots a second, a range of peckRange (range = speed x
    2T/pi), no growth and no spread (a zero cap and growth is GunSpreadProfile's sanctioned opt-out)."""
    text = replace_once(donor, "  m_Name: FullAutoAction\n", "  m_Name: HoneyguidePeckAction\n", "peck name")
    text = re.sub(r"  firingRate: [\d.]+\n", "  firingRate: 10\n", text, count=1)   # round 8: a release's burst, 0.1 s apart
    text = re.sub(r"  projectileTime: [\d.]+\n", "  projectileTime: 0.3\n", text, count=1)
    text = re.sub(r"  speedValue: [\d.]+\n", "  speedValue: 236\n", text, count=1)
    text = re.sub(r"  growthFactorAtRestingMass: [\d.]+\n", "  growthFactorAtRestingMass: 1\n", text, count=1)
    text = re.sub(r"  growthFactorAtFullMass: [\d.]+\n", "  growthFactorAtFullMass: 1\n", text, count=1)
    text = re.sub(r"    growthDegreesPerSecond: [\d.]+\n", "    growthDegreesPerSecond: 0\n", text, count=1)
    text = re.sub(r"    maxHalfAngleDegrees: [\d.]+\n", "    maxHalfAngleDegrees: 0\n", text, count=1)
    return replace_once(text, "  ammoCost: 0\n", "  ammoCost: 0\n", "peck ammoCost")


def trigger_asset(script_guid: str, name: str, k: int) -> str:
    return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            f"  m_Name: {name}\n  m_EditorClassIdentifier: \n  trigger: {k}\n")


def check_actions(peck: str, rt: str, lt: str, trigger_guid: str):
    errs = []
    def want(cond, msg):
        if not cond:
            errs.append(msg)
    want("guid: 3e69e441921845c0809b6c506eee66e0" in peck, "HoneyguidePeckAction: not a FullAutoActionSO")
    for key, v in (("firingRate", "10"), ("projectileTime", "0.3"), ("speedValue", "236"), ("growthFactorAtRestingMass", "1"),
                   ("growthFactorAtFullMass", "1"), ("ammoCost", "0"), ("maxHalfAngleDegrees", "0")):
        want(f"  {key}: {v}\n" in peck or f"    {key}: {v}\n" in peck, f"HoneyguidePeckAction: {key} is not {v} (the lab's Peck: a burst 0.1 s apart, 45 u, no growth)")
    for name, text, k in (("HoneyguideRTAction", rt, 0), ("HoneyguideLTAction", lt, 1)):
        want(f"guid: {trigger_guid}, type: 3" in text and f"  trigger: {k}\n" in text, f"{name}: not HoneyguideTriggerActionSO trigger {k}")
    return errs


def fusion_entries(text: str, vessel: int):
    return re.findall(r"  - vessel: %d\n(?:    .*\n)+" % vessel, text)


def register_fusion(text: str) -> str:
    if fusion_entries(text, HONEYGUIDE_CLASS_ID):
        return unbake_fusion(text)
    donor = fusion_entries(text, SPARROW_CLASS_ID)
    if len(donor) != 4:
        raise RuntimeError(f"CrystalHullFusionConfig: expected 4 Sparrow entries, found {len(donor)}")
    last = None
    for m in re.finditer(r"  - vessel: \d+\n(?:    .*\n)+", text):
        last = m
    added = "".join(e.replace(f"  - vessel: {SPARROW_CLASS_ID}\n", f"  - vessel: {HONEYGUIDE_CLASS_ID}\n", 1) for e in donor)
    return unbake_fusion(text[:last.end()] + added + text[last.end():])


def sparrow_bakes(text: str):
    return set(re.findall(r"  - vessel: %d\n    element: \d+\n    bake: (\{[^}]*\})\n" % SPARROW_CLASS_ID, text)) - {"{fileID: 0}"}


def unbake_fusion(text: str) -> str:
    """No Honeyguide entry keeps a SPARROW bake: those were of the Sparrow's mesh, and the hull now draws Honeyguide.fbx,
    so the fusion solves on a worker (CRYSTAL_HULL_FUSION.md) until the editor's baker writes the Honeyguide's own (which
    this keeps). Idempotent."""
    bakes = sparrow_bakes(text)
    return re.sub(r"(  - vessel: %d\n    element: \d+\n    bake: )(\{[^}]*\})\n" % HONEYGUIDE_CLASS_ID,
                  lambda m: m.group(1) + ("{fileID: 0}" if m.group(2) in bakes else m.group(2)) + "\n", text)



# ----------------------------------------------------------------------------- the hull model (Honeyguide.fbx)
# The Honeyguide's own model (Tools/Build/vessel_model/specs/honeyguide.py) nested under the root, the Wrasse's pattern
# (author_wrasse_assets.bodies_retrofit): it is the ship geometry, the Sparrow's mesh is switched off (its bones, jets,
# colliders and Animator stay - the hull still flies on them), and HoneyguideBody puppets its bones by name.
MODEL_FBX = os.path.join(ROOT, "Assets", "_Models", "Vessel Models", "Honeyguide.fbx")
MODEL_FBX_GUID = "4f1c2a9e7b3d4e5f8a6b0c1d2e3f4a5b"
SPARROW_FBX_GUID = "151e3f0352963624abf4da579618e66d"
SPARROW_INSTANCE_ID = "3134011750752858212"      # the Sparrow model nested under the root
SPARROW_SMR_SOURCE = "2692722512241470911"       # its SkinnedMeshRenderer, in the FBX
SPARROW_MODEL_GO = "2864103291091619125"         # its root GameObject (stripped): the ship geometry until the model
MODEL_ROOT_GO = "919132149155446097"             # a model's root GameObject / Transform: constants of the importer
MODEL_ROOT_TRANSFORM = "-8679921383154817045"
MODEL_INSTANCE_ID = "2121000000000000041"
MODEL_TRANSFORM_ID = "2121000000000000042"
MODEL_GO_ID = "2121000000000000043"
BODY_ID = "2121000000000000044"                  # HoneyguideBody on the root
BODY_SCRIPT_META = os.path.join(CREW_DIR, "HoneyguideBody.cs.meta")
# HoneyguideBody's serialized fields at the C# initializers, written once (the team tunes them in the inspector after)
BODY_FIELDS = (
    "  modelName: Honeyguide\n  cruiseSpeed: 60\n  fullYawRate: 110\n  fullPitchRate: 90\n  fullFlareDeceleration: 120\n"
    "  wingBankDegrees: 22\n  wingFlareDegrees: 30\n  wingBeatDegrees: 10\n  wingBeatHz: 1.6\n  tailSteerDegrees: 14\n"
    "  tailLiftDegrees: 16\n  turretStepDegrees: 60\n  smoothing: 8\n")
SPARROW_SMR_OFF = (f"    - target: {{fileID: {SPARROW_SMR_SOURCE}, guid: {SPARROW_FBX_GUID},\n        type: 3}}\n"
                   "      propertyPath: m_Enabled\n      value: 0\n      objectReference: {fileID: 0}\n")


def model_instance() -> str:
    """Honeyguide.fbx nested under the root in its own frame (the fleet's: nose +Z, up +Y, where the Sparrow's sits)."""
    mods = [(MODEL_ROOT_GO, "m_Name", "Honeyguide")] + [(MODEL_ROOT_TRANSFORM, k, v) for k, v in (
        ("m_LocalPosition.x", "0"), ("m_LocalPosition.y", "0"), ("m_LocalPosition.z", "0"), ("m_LocalRotation.w", "1"),
        ("m_LocalRotation.x", "0"), ("m_LocalRotation.y", "0"), ("m_LocalRotation.z", "0"),
        ("m_LocalEulerAnglesHint.x", "0"), ("m_LocalEulerAnglesHint.y", "0"), ("m_LocalEulerAnglesHint.z", "0"))]
    return (f"--- !u!1001 &{MODEL_INSTANCE_ID}\nPrefabInstance:\n  m_ObjectHideFlags: 0\n  serializedVersion: 2\n"
            f"  m_Modification:\n    serializedVersion: 3\n    m_TransformParent: {{fileID: {ROOT_TRANSFORM_ID}}}\n"
            "    m_Modifications:\n" +
            "".join(f"    - target: {{fileID: {fid}, guid: {MODEL_FBX_GUID},\n        type: 3}}\n      propertyPath: {path}\n"
                    f"      value: {v}\n      objectReference: {{fileID: 0}}\n" for fid, path, v in mods) +
            "    m_RemovedComponents: []\n    m_RemovedGameObjects: []\n    m_AddedGameObjects: []\n    m_AddedComponents: []\n"
            f"  m_SourcePrefab: {{fileID: 100100000, guid: {MODEL_FBX_GUID}, type: 3}}\n"
            f"--- !u!4 &{MODEL_TRANSFORM_ID} stripped\nTransform:\n"
            f"  m_CorrespondingSourceObject: {{fileID: {MODEL_ROOT_TRANSFORM}, guid: {MODEL_FBX_GUID},\n    type: 3}}\n"
            f"  m_PrefabInstance: {{fileID: {MODEL_INSTANCE_ID}}}\n  m_PrefabAsset: {{fileID: 0}}\n"
            f"--- !u!1 &{MODEL_GO_ID} stripped\nGameObject:\n"
            f"  m_CorrespondingSourceObject: {{fileID: {MODEL_ROOT_GO}, guid: {MODEL_FBX_GUID},\n    type: 3}}\n"
            f"  m_PrefabInstance: {{fileID: {MODEL_INSTANCE_ID}}}\n  m_PrefabAsset: {{fileID: 0}}\n")


def body_block(script_guid: str) -> str:
    return (f"--- !u!114 &{BODY_ID}\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n"
            f"  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n  m_GameObject: {{fileID: {ROOT_GO}}}\n"
            f"  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: \n  m_EditorClassIdentifier: \n" + BODY_FIELDS)


def model_retrofit(text: str, script_guid: str) -> str:
    """The Honeyguide as its own model. Idempotent: every step looks before it writes."""
    if f"--- !u!1001 &{MODEL_INSTANCE_ID}\n" not in text:
        text += model_instance()
    if f"--- !u!114 &{BODY_ID}\n" not in text:
        text += body_block(script_guid)
    m = re.search(r"(--- !u!1 &%s\nGameObject:\n(?:.*\n)*?  m_Component:\n(?:  - component: \{fileID: -?\d+\}\n)+)" % ROOT_GO, text)
    if m and f"  - component: {{fileID: {BODY_ID}}}\n" not in m.group(1):
        text = text[:m.end(1)] + f"  - component: {{fileID: {BODY_ID}}}\n" + text[m.end(1):]
    m = re.search(r"(--- !u!4 &%s\nTransform:\n(?:.*\n)*?  m_Children:\n(?:  - \{fileID: -?\d+\}\n)*)" % ROOT_TRANSFORM_ID, text)
    if m and f"  - {{fileID: {MODEL_TRANSFORM_ID}}}\n" not in m.group(1):
        text = text[:m.end(1)] + f"  - {{fileID: {MODEL_TRANSFORM_ID}}}\n" + text[m.end(1):]
    # the model is the drawn hull: the domain paint lands on it (slot 0 of a skinned mesh), the Sparrow's mesh is off
    text = text.replace(f"  _shipGeometries:\n  - {{fileID: {SPARROW_MODEL_GO}}}\n", f"  _shipGeometries:\n  - {{fileID: {MODEL_GO_ID}}}\n")
    m = re.search(r"--- !u!1001 &%s\nPrefabInstance:\n(?:.*\n)*?    m_Modifications:\n" % SPARROW_INSTANCE_ID, text)
    if m and SPARROW_SMR_OFF not in text:
        text = text[:m.end()] + SPARROW_SMR_OFF + text[m.end():]
    return text


def check_model(text: str, script_guid: str):
    errs = []
    def want(cond, msg):
        if not cond:
            errs.append(msg)
    inst = re.search(r"--- !u!1001 &%s\n((?:.*\n)*?)(?=--- !u!|\Z)" % MODEL_INSTANCE_ID, text)
    want(inst and f"m_SourcePrefab: {{fileID: 100100000, guid: {MODEL_FBX_GUID}, type: 3}}" in inst.group(1)
         and f"m_TransformParent: {{fileID: {ROOT_TRANSFORM_ID}}}" in inst.group(1) and "      value: Honeyguide\n" in inst.group(1),
         "Honeyguide.prefab: Honeyguide.fbx is not nested under the root as 'Honeyguide' (HoneyguideBody finds it by that name)")
    root_t = re.search(r"--- !u!4 &%s\nTransform:\n((?:.*\n)*?)(?=--- !u!|\Z)" % ROOT_TRANSFORM_ID, text)
    want(root_t and f"  - {{fileID: {MODEL_TRANSFORM_ID}}}\n" in root_t.group(1),
         "Honeyguide.prefab: the root's children do not list the model")
    root = re.search(r"--- !u!1 &%s\nGameObject:\n(?:.*\n)*?  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)+)" % ROOT_GO, text)
    want(root and f"{{fileID: {BODY_ID}}}" in root.group(1), "Honeyguide.prefab: HoneyguideBody is not on the root's component list")
    body = re.search(r"--- !u!114 &%s\n((?:.*\n)*?)(?=--- !u!|\Z)" % BODY_ID, text)
    want(body and f"guid: {script_guid}, type: 3" in body.group(1),
         "Honeyguide.prefab: the HoneyguideBody document is missing or names another script")
    want(f"  _shipGeometries:\n  - {{fileID: {MODEL_GO_ID}}}\n" in text,
         "Honeyguide.prefab: the ship geometry is not the model (the domain colour would paint the hidden Sparrow)")
    want(SPARROW_SMR_OFF in text, "Honeyguide.prefab: the Sparrow's mesh still draws (a Sparrow inside the Honeyguide)")
    return errs

# ----------------------------------------------------------------------------- checks
def retarget_container(text: str) -> str:
    """The hull's VesselImpactor on HoneyguideImpactorDataContainer (an Omni crystal opens hive mode). Idempotent."""
    return text.replace(f"guid: {DONOR_CONTAINER_GUID},", f"guid: {HONEYGUIDE_CONTAINER_GUID},")


# The last of the Sparrow's DATA the clone carried (roster audit, 2026-11-13): three Sparrow executors left on the hull still
# named the Sparrow's SkyBurstGunAction / FullAutoAction, so a Sparrow tune reached the Honeyguide. The input never presses
# them (retarget_triggers), but GunSprayAccuracy shapes every shot the hull's gun fires, Peck's included, and the rearm
# refilled the Sparrow's missile tank on every prism a Peck broke. Now: the spray reads the Honeyguide's own Peck, the
# missile executor names no weapon (it never fires one; null-safe), and the rearm is off (Peck spends no ammo).
SPARROW_SKYBURST, SPARROW_FULLAUTO = SPARROW_TRIGGER_GUIDS[1], SPARROW_TRIGGER_GUIDS[3]
SPRAY_SCRIPT = "a50adf365dbc4ea4b3bb8194dcf030d5"    # GunSprayAccuracy
FIREGUN_SCRIPT = "69aa8012f6e74f26b97a2e11699eda45"  # FireGunActionExecutor
REARM_SCRIPT = "bc361300eda44e80938f736f649ace19"    # VesselRearmOnPrismDestruction


def _with_doc(text: str, script: str, edit) -> str:
    """Apply `edit` to the one MonoBehaviour document whose m_Script is `script`."""
    docs = [m for m in re.finditer(r"--- !u!114 &\d+\n(?:(?!--- ).*\n)*", text) if f"guid: {script}, type: 3}}" in m.group(0)]
    if len(docs) != 1:
        raise RuntimeError(f"Honeyguide.prefab: expected one component with script {script}, found {len(docs)}")
    m = docs[0]
    return text[:m.start()] + edit(m.group(0)) + text[m.end():]


def sparrow_data_retrofit(text: str) -> str:
    """Cut the hull's last links to the Sparrow's weapon data (above). Idempotent."""
    text = _with_doc(text, SPRAY_SCRIPT, lambda d: d.replace(
        f"  profileSource: {{fileID: 11400000, guid: {SPARROW_FULLAUTO}, type: 2}}",
        f"  profileSource: {{fileID: 11400000, guid: {PECK_GUID}, type: 2}}"))
    text = _with_doc(text, FIREGUN_SCRIPT, lambda d: d.replace(
        f"  defaultAction: {{fileID: 11400000, guid: {SPARROW_SKYBURST}, type: 2}}", "  defaultAction: {fileID: 0}"))
    text = _with_doc(text, REARM_SCRIPT, lambda d: d.replace(
        f"  weaponAction: {{fileID: 11400000, guid: {SPARROW_SKYBURST}, type: 2}}", "  weaponAction: {fileID: 0}")
        .replace("  m_Enabled: 1\n", "  m_Enabled: 0\n", 1))
    return text


def check_sparrow_data(text: str):
    errs = []
    for g in (SPARROW_SKYBURST, SPARROW_FULLAUTO):
        if f"guid: {g}," in text:
            errs.append(f"Honeyguide.prefab: still names the Sparrow's weapon asset {g} (a Sparrow tune would reach it)")
    if f"  profileSource: {{fileID: 11400000, guid: {PECK_GUID}, type: 2}}" not in text:
        errs.append("Honeyguide.prefab: GunSprayAccuracy's profileSource is not HoneyguidePeckAction")
    rearm = [m.group(0) for m in re.finditer(r"--- !u!114 &\d+\n(?:(?!--- ).*\n)*", text) if f"guid: {REARM_SCRIPT}, type: 3}}" in m.group(0)]
    if not rearm or "  m_Enabled: 0\n" not in rearm[0]:
        errs.append("Honeyguide.prefab: VesselRearmOnPrismDestruction is on (it refills the Sparrow's missile tank)")
    return errs


# The omni crystal breaks into the hive comb's heart (R_VesselActions/HONEYGUIDE_CRYSTAL_MORPH.md).
HIVE_MORPH_GUID = "4db7ae5535d24e6eac9db5e1cd906a75"   # HoneyguideCrystalMorphByCrystal.asset
HIVE_MORPH_LINE = f"  omniCrystalRetirement: {{fileID: 11400000, guid: {HIVE_MORPH_GUID}, type: 2}}\n"


def container_asset(donor: str) -> str:
    text = replace_once(donor, "  m_Name: SparrowImpactorDataContainer\n", "  m_Name: HoneyguideImpactorDataContainer\n", "container name")
    m = re.search(r"  vesselCrystalEffects:\n((?:  - \{fileID: 11400000, guid: [0-9a-f]{32}, type: 2\}\n)*)", text)
    if not m:
        raise RuntimeError("donor drifted: the Sparrow container's vesselCrystalEffects list was not found")
    text = text[:m.end(1)] + f"  - {{fileID: 11400000, guid: {HIVE_EFFECT_GUID}, type: 2}}\n" + text[m.end(1):]
    text = re.sub(r"^  omniCrystalRetirement: .*\n", "", text, flags=re.M)
    return text.rstrip("\n") + "\n" + HIVE_MORPH_LINE


def hive_effect_asset(script_guid: str) -> str:
    return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n"
            "  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n"
            "  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n"
            "  m_Name: HoneyguideOmniCrystalEffect\n  m_EditorClassIdentifier: \n")


def check_container(container: str, effect: str, hive_script_guid: str):
    errs = []
    if f"  - {{fileID: 11400000, guid: {HIVE_EFFECT_GUID}, type: 2}}\n" not in container.split("  vesselElementalCrystalEffects:")[0]:
        errs.append("HoneyguideImpactorDataContainer: HoneyguideOmniCrystalEffect is not in its omni (vesselCrystalEffects) list "
                    "(an Omni crystal would not open hive mode)")
    if HIVE_MORPH_LINE not in container:
        errs.append("HoneyguideImpactorDataContainer: the omni crystal does not break into the hive comb "
                    "(omniCrystalRetirement is not HoneyguideCrystalMorphByCrystal)")
    if "  m_Name: HoneyguideImpactorDataContainer\n" not in container:
        errs.append("HoneyguideImpactorDataContainer: is not named HoneyguideImpactorDataContainer")
    if f"guid: {hive_script_guid}, type: 3" not in effect:
        errs.append("HoneyguideOmniCrystalEffect.asset: does not name HoneyguideOmniCrystalEffectSO")
    return errs


def check_prefab(text: str, script_guid: str):
    errs = []
    def want(cond, msg):
        if not cond:
            errs.append(msg)
    want("  m_Name: Honeyguide\n" in text, "Honeyguide.prefab: the root is not named Honeyguide")
    want("  _name: Honeyguide\n" in text, "Honeyguide.prefab: VesselStatus _name is not Honeyguide")
    want(f"  vesselType: {HONEYGUIDE_CLASS_ID}\n" in text, f"Honeyguide.prefab: vesselType is not {HONEYGUIDE_CLASS_ID}")
    want(f"  vesselType: {SPARROW_CLASS_ID}\n" not in text, "Honeyguide.prefab: still carries the Sparrow's vesselType")
    h = re.search(r"--- !u!114 &%s\n(?:.*\n)*?  GlobalObjectIdHash: (\d+)\n" % NETWORK_OBJECT_ID, text)
    want(h and int(h.group(1)) == global_object_id_hash(PREFAB_GUID, NETWORK_OBJECT_ID),
         "Honeyguide.prefab: GlobalObjectIdHash is not this guid's (a copied hash collides with the donor in Netcode)")
    ip = re.search(r"--- !u!114 &%s\n(?:.*\n)*?  InScenePlacedSourceGlobalObjectIdHash: (\d+)\n" % NETWORK_OBJECT_ID, text)
    want(ip and ip.group(1) == "0", "Honeyguide.prefab: InScenePlacedSourceGlobalObjectIdHash is not cleared")
    root = re.search(r"--- !u!1 &%s\nGameObject:\n(?:.*\n)*?  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)+)" % ROOT_GO, text)
    want(root and f"{{fileID: {SEAT_ID}}}" in root.group(1), "Honeyguide.prefab: HoneyguideCrew is not on the root's component list")
    seat = re.search(r"--- !u!114 &%s\n((?:.*\n)*?)(?=--- !u!|\Z)" % SEAT_ID, text)
    want(seat and f"guid: {script_guid}" in seat.group(1), "Honeyguide.prefab: the HoneyguideCrew document is missing or names another script")
    want(seat and f"  config: {{fileID: 11400000, guid: {CONFIG_GUID}, type: 2}}" in seat.group(1),
         "Honeyguide.prefab: HoneyguideCrew.config is not HoneyguideConfig.asset (a null config never seats the Ratel)")
    want(INPUT_BLOCK in text, "Honeyguide.prefab: RT / LT are not the Honeyguide's triggers (or a boost button is back)")
    want(AI_BLOCK in text, "Honeyguide.prefab: the AIPilot presses abilities of its own (round 8 has none; it would fire the Sparrow's guns)")
    want(f"guid: {HONEYGUIDE_CONTAINER_GUID}," in text and f"guid: {DONOR_CONTAINER_GUID}," not in text,
         "Honeyguide.prefab: the VesselImpactor is not on HoneyguideImpactorDataContainer (an Omni crystal would not open hive mode)")
    for g in SPARROW_TRIGGER_GUIDS:   # its executors may still point at them (default actions, profiles): the input may not
        want(f"  - Ability: {{fileID: 11400000, guid: {g}, type: 2}}" not in text and f"    - {{fileID: 11400000, guid: {g}, type: 2}}" not in text,
             f"Honeyguide.prefab: the input or the AIPilot still names the Sparrow's action {g}")
    return errs


def check_registrations(container: str, network: str, lists, cls: str, kmap: str, fusion: str):
    errs = []
    def want(cond, msg):
        if not cond:
            errs.append(msg)
    want(f"{{fileID: {ROOT_TRANSFORM_ID}, guid: {PREFAB_GUID}, type: 3}}" in container,
         "Vessel Prefab Container: no Honeyguide entry on its root TRANSFORM (the Vessel Changer offers only what is here)")
    want(f"Prefab: {{fileID: {ROOT_GO}, guid: {PREFAB_GUID}, type: 3}}" in network,
         "DefaultNetworkPrefabs: no Honeyguide entry on its root GAMEOBJECT (a swap to it cannot spawn)")
    for name, text in lists:
        want(text.count(CLASS_GUID) == 1, f"{name}: SO_Class_Honeyguide listed {text.count(CLASS_GUID)} times, not once")
    want(f"  Class: {HONEYGUIDE_CLASS_ID}\n" in cls and "  ownedFromStart: 1\n" in cls and "  isLocked: 0\n" in cls,
         "SO_Class_Honeyguide: wrong class, locked, or not owned from the start")
    want(CREW in cls, "SO_Class_Honeyguide: the card does not name both seats (CrewNames Honeyguide, Ratel)")
    for field, guid in CARD_FIELDS.items():
        want(f"  {field}: {{fileID: 21300000, guid: {guid}, type: 3}}\n" in cls,
             f"SO_Class_Honeyguide: {field} is not the model's render (run render_cards.py Honeyguide, then this tool)")
    want(f"  vesselClass: {HONEYGUIDE_CLASS_ID}\n" in kmap and "  m_Name: Honeyguide\n" in kmap,
         "ElementalAbilityMaps/Honeyguide: wrong class or name")
    want(kmap == build_map(read(DONOR_MAP)), "ElementalAbilityMaps/Honeyguide: its cards are not MAP_ENTRIES (Flit, Hive, Peck, Slip)")
    hg, sparrow = fusion_entries(fusion, HONEYGUIDE_CLASS_ID), fusion_entries(fusion, SPARROW_CLASS_ID)
    want(len(hg) == 4, f"CrystalHullFusionConfig: {len(hg)} Honeyguide entries, not 4 (CrystalHullFusionConfigTests needs one per element)")
    nobake = lambda e: re.sub(r"    bake: \{[^}]*\}\n", "", e.split("\n", 1)[1])
    want([nobake(e) for e in hg] == [nobake(e) for e in sparrow], "CrystalHullFusionConfig: the Honeyguide's timings are not the Sparrow's")
    want(not any(b in "".join(hg) for b in sparrow_bakes(fusion)),
         "CrystalHullFusionConfig: a Honeyguide entry keeps a Sparrow-mesh bake (it lands the crystal off Honeyguide.fbx)")
    return errs


def config_script_guid():
    return guid_of(CONFIG_SCRIPT + ".meta")


def check_all():
    script_guid = guid_of(SEAT_SCRIPT_META)
    errs = []
    if not os.path.exists(PREFAB) or not os.path.exists(PREFAB + ".meta"):
        return ["Honeyguide.prefab (+ .meta) is missing: run Tools/Build/author_honeyguide_assets.py"]
    errs += [] if guid_of(PREFAB + ".meta") == PREFAB_GUID else ["Honeyguide.prefab.meta: guid is not PREFAB_GUID"]
    errs += check_prefab(read(PREFAB), script_guid)
    errs += check_sparrow_data(read(PREFAB))
    for path, guid in ((HONEYGUIDE_CONTAINER, HONEYGUIDE_CONTAINER_GUID), (HIVE_EFFECT, HIVE_EFFECT_GUID)):
        if not os.path.exists(path) or not os.path.exists(path + ".meta"):
            return errs + [f"{os.path.relpath(path, ROOT)} (+ .meta) is missing: run Tools/Build/author_honeyguide_assets.py"]
        if guid_of(path + ".meta") != guid:
            errs.append(f"{os.path.relpath(path, ROOT)}.meta: guid is not the tool's")
    errs += check_container(read(HONEYGUIDE_CONTAINER), read(HIVE_EFFECT), guid_of(HIVE_SCRIPT_META))
    if not os.path.exists(MODEL_FBX) or not os.path.exists(MODEL_FBX + ".meta") or guid_of(MODEL_FBX + ".meta") != MODEL_FBX_GUID:
        errs.append("Honeyguide.fbx (+ .meta, guid MODEL_FBX_GUID) is missing: run Tools/Build/vessel_model/build.py "
                    "Tools/Build/vessel_model/specs/honeyguide.py")
    errs += check_model(read(PREFAB), guid_of(BODY_SCRIPT_META))
    for path in (CLASS_ASSET, MAP, CONFIG):
        if not os.path.exists(path) or not os.path.exists(path + ".meta"):
            return errs + [f"{os.path.relpath(path, ROOT)} (+ .meta) is missing: run the tool"]
    errs += [] if guid_of(CONFIG + ".meta") == CONFIG_GUID else ["HoneyguideConfig.asset.meta: guid is not CONFIG_GUID"]
    errs += check_config(read(CONFIG), read_lab(read(LAB)), read(CONFIG_SCRIPT), config_script_guid())
    errs += check_upgrade_icons(read(CONFIG), read_lab(read(LAB)), read(CONFIG_SCRIPT))
    for path, guid in ((PECK, PECK_GUID), (RT_ACTION, RT_GUID), (LT_ACTION, LT_GUID)):
        if not os.path.exists(path) or not os.path.exists(path + ".meta"):
            return errs + [f"{os.path.relpath(path, ROOT)} (+ .meta) is missing: run the tool"]
        if guid_of(path + ".meta") != guid:
            errs.append(f"{os.path.relpath(path, ROOT)}.meta: guid is not the tool's")
    errs += check_actions(read(PECK), read(RT_ACTION), read(LT_ACTION), guid_of(TRIGGER_SCRIPT_META))
    errs += check_registrations(read(CONTAINER), read(NETWORK_PREFABS),
                                [(os.path.basename(p), read(p)) for p in CLASS_LISTS],
                                read(CLASS_ASSET), read(MAP), read(FUSION))
    return errs


def author():
    script_guid = guid_of(SEAT_SCRIPT_META)
    if not os.path.exists(PREFAB):   # the spent one-shots stand down once committed
        write(PREFAB, build_clone(read(DONOR), script_guid))
        write(PREFAB + ".meta", prefab_meta())
    old = read(PREFAB); new = sparrow_data_retrofit(retarget_container(model_retrofit(retarget_triggers(old), guid_of(BODY_SCRIPT_META))))   # not one-shots: held to them
    if new != old:
        write(PREFAB, new)
    if not os.path.isdir(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
        write(CONFIG_DIR + ".meta", folder_meta(CONFIG_DIR_GUID))
    if not os.path.exists(CONFIG):
        write(CONFIG, config_asset(read_lab(read(LAB)), read(CONFIG_SCRIPT), config_script_guid()))
        write(CONFIG + ".meta", native_meta(CONFIG_GUID))
    old = read(CONFIG); new = upgrade_icons_retrofit(old, read_lab(read(LAB)), read(CONFIG_SCRIPT))
    if new != old:
        write(CONFIG, new)
    if not os.path.exists(CLASS_ASSET):
        write(CLASS_ASSET, class_asset(read(DONOR_CLASS))); write(CLASS_ASSET + ".meta", native_meta(CLASS_GUID))
    old = read(CLASS_ASSET); new = card_retrofit(old)
    if new != old:
        write(CLASS_ASSET, new)
    if not os.path.exists(MAP) or read(MAP) != build_map(read(DONOR_MAP)):   # the cards are this tool's
        write(MAP, build_map(read(DONOR_MAP)))
        if not os.path.exists(MAP + ".meta"):
            write(MAP + ".meta", native_meta(MAP_GUID))
    if not os.path.exists(HIVE_EFFECT):
        write(HIVE_EFFECT, hive_effect_asset(guid_of(HIVE_SCRIPT_META))); write(HIVE_EFFECT + ".meta", native_meta(HIVE_EFFECT_GUID))
    if not os.path.exists(HONEYGUIDE_CONTAINER):
        write(HONEYGUIDE_CONTAINER, container_asset(read(DONOR_CONTAINER)))
        write(HONEYGUIDE_CONTAINER + ".meta", native_meta(HONEYGUIDE_CONTAINER_GUID))
    if not os.path.exists(PECK):
        write(PECK, peck_asset(read(DONOR_PECK))); write(PECK + ".meta", native_meta(PECK_GUID))
    trigger_guid = guid_of(TRIGGER_SCRIPT_META)
    for path, guid, name, k in ((RT_ACTION, RT_GUID, "HoneyguideRTAction", 0), (LT_ACTION, LT_GUID, "HoneyguideLTAction", 1)):
        if not os.path.exists(path):
            write(path, trigger_asset(trigger_guid, name, k)); write(path + ".meta", native_meta(guid))
    for path, fn in [(CONTAINER, register_container), (NETWORK_PREFABS, register_network), (FUSION, register_fusion)] + \
                    [(p, register_class_list) for p in CLASS_LISTS]:
        old = read(path); new = fn(old)
        if new != old:
            write(path, new)


def self_test():
    """Every check must fire on a broken copy of the set (negative controls), and pass on it intact."""
    script_guid = guid_of(SEAT_SCRIPT_META)
    good = retarget_container(retarget_triggers(build_clone(read(DONOR), script_guid)))
    fails = []
    def expect(errs, n_min, what):
        if not ((len(errs) == 0) if n_min == 0 else (len(errs) >= n_min)):
            fails.append(f"{what}: {errs}")
    expect(check_prefab(good, script_guid), 0, "a fresh clone passes")
    expect(check_prefab(good.replace(HONEYGUIDE_CONTAINER_GUID, DONOR_CONTAINER_GUID), script_guid), 1, "the Sparrow's impactor container")
    hc, he, hs = container_asset(read(DONOR_CONTAINER)), hive_effect_asset(guid_of(HIVE_SCRIPT_META)), guid_of(HIVE_SCRIPT_META)
    expect(check_container(hc, he, hs), 0, "a fresh container and effect pass")
    expect(check_container(read(DONOR_CONTAINER), he, hs), 1, "the Sparrow's container")
    expect(check_container(hc, he.replace(hs, "0" * 32), hs), 1, "the effect names another script")
    expect(check_prefab(good.replace(f"  vesselType: {HONEYGUIDE_CLASS_ID}\n", f"  vesselType: {SPARROW_CLASS_ID}\n"), script_guid), 1, "the Sparrow's vesselType")
    expect(check_prefab(re.sub(r"(  GlobalObjectIdHash: )\d+", r"\g<1>1124080984", good, count=1), script_guid), 1, "the donor's hash")
    expect(check_prefab(good.replace(f"  - component: {{fileID: {SEAT_ID}}}\n", ""), script_guid), 1, "the seat off the root")
    expect(check_prefab(good.replace(f"guid: {CONFIG_GUID}, type: 2", "guid: 00000000000000000000000000000000, type: 2"), script_guid), 1, "the seat's config unwired")
    expect(check_prefab(read(DONOR), script_guid), 3, "the Sparrow itself")
    expect(check_prefab(build_clone(read(DONOR), script_guid), script_guid), 3, "a clone that still carries the Sparrow's triggers")
    expect(check_prefab(good.replace(RT_GUID, SPARROW_TRIGGER_GUIDS[0], 1), script_guid), 2, "RT back on the Sparrow's fire")
    if retarget_triggers(good) != good:
        fails.append("retarget_triggers is not idempotent")
    lab, cs = read_lab(read(LAB)), read(CONFIG_SCRIPT)
    bare = config_asset(lab, cs, config_script_guid())
    iconed = upgrade_icons_retrofit(bare, lab, cs)
    expect(check_upgrade_icons(bare, lab, cs), 13, "a config whose upgrades carry no card picture")
    expect(check_upgrade_icons(iconed, lab, cs), 0, "a config with every upgrade's card picture")
    expect(check_config(iconed, lab, cs, config_script_guid()), 0, "the pictures leave the lab's table intact")
    if upgrade_icons_retrofit(iconed, lab, cs) != iconed:
        fails.append("upgrade_icons_retrofit is not idempotent")
    cut = sparrow_data_retrofit(good)
    expect(check_sparrow_data(cut), 0, "a clone cut from the Sparrow's weapon data passes")
    expect(check_sparrow_data(good), 3, "a clone still on the Sparrow's SkyBurstGun / FullAuto, its rearm on")
    if sparrow_data_retrofit(cut) != cut:
        fails.append("sparrow_data_retrofit is not idempotent")
    bg = guid_of(BODY_SCRIPT_META)
    modelled = model_retrofit(good, bg)
    expect(check_model(modelled, bg), 0, "a retrofitted clone passes")
    expect(check_model(good, bg), 4, "the Sparrow's own mesh")
    expect(check_model(modelled.replace(SPARROW_SMR_OFF, ""), bg), 1, "the Sparrow's mesh left on")
    expect(check_model(modelled.replace(f"  _shipGeometries:\n  - {{fileID: {MODEL_GO_ID}}}\n",
                                        f"  _shipGeometries:\n  - {{fileID: {SPARROW_MODEL_GO}}}\n"), bg), 1, "the paint on the Sparrow")
    expect(check_model(modelled.replace("      value: Honeyguide\n", "      value: Sparrow\n"), bg), 1, "the model renamed")
    expect(check_model(modelled.replace(f"  - component: {{fileID: {BODY_ID}}}\n", ""), bg), 1, "HoneyguideBody off the root")
    if model_retrofit(modelled, bg) != modelled:
        fails.append("model_retrofit is not idempotent")
    expect(check_prefab(modelled, script_guid), 0, "a retrofitted clone still passes the prefab checks")
    tg = guid_of(TRIGGER_SCRIPT_META)
    peck, rt, lt = peck_asset(read(DONOR_PECK)), trigger_asset(tg, "HoneyguideRTAction", 0), trigger_asset(tg, "HoneyguideLTAction", 1)
    expect(check_actions(peck, rt, lt, tg), 0, "fresh trigger actions pass")
    expect(check_actions(read(DONOR_PECK), rt, lt, tg), 3, "the Sparrow's full-auto as Peck")
    expect(check_actions(peck, lt, rt, tg), 2, "RT and LT swapped")
    if "    maxHalfAngleDegrees: 0\n" not in peck or "    growthDegreesPerSecond: 0\n" not in peck:
        fails.append("the Peck's spread is not off")

    lab, cs, cg = read_lab(read(LAB)), read(CONFIG_SCRIPT), config_script_guid()
    if len(lab["cards"]) != 39 or len(lab["effects"]) != 39 or len(lab["engines"]) != 4 or len(lab["abilityText"]) != 9 or len(lab["eskill"]) != 3:
        fails.append(f"the lab reader: {len(lab['cards'])} cards, {len(lab['effects'])} effects, {len(lab['engines'])} engines, "
                     f"{len(lab['abilityText'])} ability texts, {len(lab['eskill'])} skills (39, 39, 4, 9, 3)")
    if set(lab["cardEffects"]) - set(effect_members(cs)):
        fails.append(f"HoneyguideEffect lacks {sorted(set(lab['cardEffects']) - set(effect_members(cs)))}")
    cfg = config_asset(lab, cs, cg)
    expect(check_config(cfg, lab, cs, cg), 0, "a fresh config passes")
    expect(check_config(cfg.replace("shape: C2,0 M1,1 S0,2 M0,3\n", "shape: C2,0 M1,1 S0,2\n", 1), lab, cs, cg), 1, "a card's shape changed")
    expect(check_config(re.sub(r"(    parked: )0", r"\g<1>1", cfg, count=1), lab, cs, cg), 1, "a live card parked")
    expect(check_config(re.sub(r"(    reach: )90\n", r"\g<1>91\n", cfg, count=1), lab, cs, cg), 1, "an upgrade's reach drifted")
    expect(check_config(re.sub(r"^  usesPerCard: \d+\n", "", cfg, count=1, flags=re.M), lab, cs, cg), 1, "no uses banked")
    expect(check_config(re.sub(r"(    trigger: )0\n", r"\g<1>1\n", cfg, count=1), lab, cs, cg), 1, "an attack upgrade on LT")
    expect(check_config(cfg.replace(PECK_GUID, "0" * 32), lab, cs, cg), 1, "Peck unwired")
    if len(lab["actives"]) != 13 or sum(1 for a in lab["actives"] if a[1] == 0) != 7:
        fails.append(f"the lab reader: {len(lab['actives'])} ACTIVES8 (13: 7 on RT, 6 on LT)")
    expect(check_config(re.sub(r"(    preview: )5\n", r"\g<1>6\n", cfg, count=1), lab, cs, cg), 1, "the lasso previews a landing")
    expect(check_config(re.sub(r"(    effect: )1\n", r"\g<1>2\n", cfg, count=1), lab, cs, cg), 1, "a card's effect swapped")
    expect(check_config(cfg.replace("    - '. M C C .'\n", "    - '. M C . .'\n", 1), lab, cs, cg), 1, "an engine port dropped")
    expect(check_config(cfg.replace("name: 'Overclock'", "name: 'Overclocked'"), lab, cs, cg), 1, "an ability renamed")
    expect(check_config(cfg.replace(GAME_DATA_GUID, "0" * 32), lab, cs, cg), 1, "gameData unwired")
    expect(check_config(cfg.replace(BEE_HIVE_MASS_GUID, "0" * 32), lab, cs, cg), 1, "the left hive plants no bees")
    expect(check_config(cfg.replace("  retiredAbilities:\n  - 2\n", "  retiredAbilities: \n", 1), lab, cs, cg), 1, "Printer drawn again")
    for key in ("tickSeconds: 15\n", "apBank: 6\n", "abilityChoices: 3\n", "pickSeconds: 20\n", "usesPerPattern: 3\n", "patternsPerShuffle: 4\n", "aimCone: 45\n", "revealAbility: 3.5\n",
                "peckRange: 45\n", "flitDistance: 18\n", "flitCooldown: 2\n", "usesPerCard: 3\n", "peckBurst: 3\n", "peckCooldown: 1\n",
                "flitStrikeRadius: 8\n", "strikeRadius: 12\n", "massHiveSeconds: 45\n", "hiveReach: 25\n"):
        if f"  {key}" not in cfg:
            fails.append(f"the fresh config does not carry the lab's {key.strip()}")

    container, network, fusion = register_container(read(CONTAINER)), register_network(read(NETWORK_PREFABS)), register_fusion(read(FUSION))
    lists = [(os.path.basename(p), register_class_list(read(p))) for p in CLASS_LISTS]
    cls, kmap = class_asset(read(DONOR_CLASS)), build_map(read(DONOR_MAP))
    expect(check_registrations(container, network, lists, cls, kmap, fusion), 0, "a registered set passes")
    expect(check_registrations(read(CONTAINER).replace(PREFAB_GUID, "x"), network, lists, cls, kmap, fusion), 1, "no container entry")
    expect(check_registrations(container, read(NETWORK_PREFABS).replace(PREFAB_GUID, "x"), lists, cls, kmap, fusion), 1, "no network entry")
    expect(check_registrations(container, network, [(n, t.replace(CLASS_GUID, "x")) for n, t in lists], cls, kmap, fusion), 1, "no class list entry")
    expect(check_registrations(container, network, lists, cls.replace("  isLocked: 0\n", "  isLocked: 1\n"), kmap, fusion), 1, "a locked class")
    expect(check_registrations(container, network, lists, cls.replace(CREW, ""), kmap, fusion), 1, "a card without its crew names")
    expect(check_registrations(container, network, lists, cls, kmap, fusion.replace(f"  - vessel: {HONEYGUIDE_CLASS_ID}\n", "  - vessel: 99\n", 1)), 1, "a missing fusion entry")
    expect(check_registrations(container, network, lists, cls, read(DONOR_MAP), fusion), 1, "the Sparrow's own map")
    expect(check_registrations(container, network, lists, cls.replace(CARD_FIELDS["SquadImage"], "0" * 32), kmap, fusion), 1,
           "a card image back on the Sparrow's")
    sp_bake = re.search(r"  - vessel: %d\n    element: \d+\n    bake: (\{[^}]*\})\n" % SPARROW_CLASS_ID, fusion).group(1)
    expect(check_registrations(container, network, lists, cls, kmap,
                               re.sub(r"(  - vessel: %d\n    element: \d+\n    bake: )\{fileID: 0\}" % HONEYGUIDE_CLASS_ID,
                                      lambda m: m.group(1) + sp_bake, fusion, count=1)), 1, "a Sparrow-mesh bake on the Honeyguide")
    expect(check_registrations(container, network, lists, cls, kmap.replace("AbilityLabel: 'Peck'", "AbilityLabel: 'Pulsefire'"), fusion), 1,
           "a card renamed")
    if register_container(container) != container or register_fusion(fusion) != fusion or register_network(network) != network:
        fails.append("registration is not idempotent")
    for f in fails:
        print("SELF-TEST FAIL:", f)
    print("author_honeyguide_assets self-test:", "ok" if not fails else f"{len(fails)} failure(s)")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--check" not in argv:
        author()
    errs = check_all()
    for e in errs:
        print("FAIL:", e)
    print("author_honeyguide_assets:", "ok" if not errs else f"{len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
