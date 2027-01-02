#!/usr/bin/env python3
"""learn_drives_from_flights.py - teach the Regatta AIs of the OTHER racing hulls from people's editor flights.

Yash, 2026-10-17: "move forward with doing the same for the other 5 AIs that are allocated for Regatta. I will play those
as well and record data of their flight styles." The Squirrel learns its skim line with learn_from_flights.py; the other
Regatta six (REGATTA_AI_ROADMAP.md: Stoat, Manta, Rhino, Urchin, Dolphin) fly the shared gate steering plus ONE drive per
hull that decides when to spend its speed verb. This script learns each drive's numbers from how a person spends the same
verb, measured exactly as the AI measures it (AIBoostContext):

    angle   = the angle between the direction of travel (course) and the target ring          (AngleToTarget)
    stick   = the larger of the yaw and pitch sticks, max(|xSum|, |ySum|)                      (Stick)
    runway  = distance to the ring / speed                                                     (RunwaySeconds)

    Rhino   ramp     (state bit "boosting")     -> RhinoAIBoostPolicy_Regatta: when to start and stop the ramp, how much
                                                   steering while ramping, the shortest ramp and rest
    Dolphin discharge (state bit "discharging") -> DolphinAIBoostPolicy_Regatta: when to discharge, at what charge
    Manta   Soar     (both triggers)            -> MantaSoarAITuning_Regatta: the stick band it Soars flat inside, the
                                                   yaw band past which it splits the triggers (fitted to the executor's
                                                   own formula, MantaAnalogTurnBoostExecutor.AutopilotTriggers)
    Urchin  rail ride (state bit "attached")    -> report only: its Regatta riding numbers live in the scene
    Stoat   pair     (state bit "boosting")     -> StoatModeAction/StoatDipoleConfig/StoatSlingConfig_Regatta (AIModeTuning):
                                                   when it switches to Time mode, how it presses and holds its pair

Everything is written as a REGATTA-ONLY variant under Assets/Resources/AIBoostPolicies/ (AIBoostPolicySO.ForMode,
MantaSoarAITuningSO.LoadForMode): the hull's own assets, and every other mode, are untouched. A variant copies the hull's
asset and overrides only the fields that asset has. Nothing is written for a hull below MIN_FINISHED finished flights;
it learns from its fastest MIN_FINISHED finished races, like the Squirrel. Seconds the AI held the hull (held = 1) are
not the person's: they are measured separately as "the AI today" for comparison.

    python3 Tools/Build/learn_drives_from_flights.py                 # every Regatta flight on every origin branch
    python3 Tools/Build/learn_drives_from_flights.py --dir <folder>  # ...or local folders (repeatable)
    python3 Tools/Build/learn_drives_from_flights.py --write         # + the Regatta variants and LEARNED_DRIVES.md
    python3 Tools/Build/learn_drives_from_flights.py --check         # the written variants are well formed
    python3 Tools/Build/learn_drives_from_flights.py --self-test     # synthetic flights with known answers
    python3 Tools/Build/learn_drives_from_flights.py --mode Switchback [--write]   # any other racing mode, same rules

**Any racing mode** (Yash, 2026-10-26: the AIs are trained in each vessel's own racing minigame at its four intensities,
not in Regatta: "in case of Dolphin, we should keep playing that Dolphin minigame, Switchback"). `--mode <GameModes name>`
reads that mode's flights and writes `<asset>_<mode>` variants, which AIBoostPolicySO.ForMode loads in that mode only;
the report goes to LEARNED_DRIVES_<mode>.md and counts the flights per intensity. The race lines are Regatta's alone.

**Per intensity** (PER_INTENSITY_MODES, 2026-10-26): in a mode whose intensity IS its course (Switchback: 72 u mouths at
I1, 20 u at I4) a drive hull's policy is also learned from each intensity's own races alone and written as
`<policy>_<mode>_I<n>` (AIBoostPolicySO.ForMode(policy, mode, intensity)), started from the mode's variant. The mode-wide
variant is learned from the fastest races, which are the easiest intensity's, and its numbers threw the I4 mouths
(switchback_dolphin_sim.py: 232 s and 31 missed mouths on the I4 course, 148 s and 12 with the I4 races' own numbers).
An intensity learns only from its CURRENT course (on_current_course: the newest flight's mouth radius), never from the
course a retuned ladder replaced; the mode-wide variant, which the intensities without their own fly, learns from the
fastest race of each intensity (fastest_each_intensity), not the easiest intensity's three.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

POLICY_DIR = os.path.join(REPO, "Assets", "_SO_Assets", "AI Boost Policies")
STOAT_DIR = os.path.join(REPO, "Assets", "_SO_Assets", "VesselActions", "Stoat")
STOAT_ASSETS = ("StoatModeAction", "StoatDipoleConfig", "StoatSlingConfig")   # read through AIModeTuning by its executors
TRIGGER_ON = 0.15     # a trigger squeezed past this is a press (the Stoat's two triggers lay its pair)
OUT_DIR = os.path.join(REPO, "Assets", "Resources", "AIBoostPolicies")   # AIBoostPolicySO.ModeVariantFolder
MANTA_SCRIPT = os.path.join(REPO, "Assets", "_Scripts", "Controller", "AI", "Boost", "MantaSoarAITuningSO.cs")
REPORT_DOC = os.path.join(REPO, "Docs", "AI_SYSTEM", "LEARNED_DRIVES.md")
MODE = "Regatta"   # --mode sets it: the GameModes name whose flights are read and whose variants are written
MIN_FINISHED = 3
PER_INTENSITY_MODES = {"Switchback"}   # modes whose intensity is the course: one drive per intensity (the header)
MIN_EPISODES = 6
MIN_MEAN_SOAR = 0.05   # the Manta: a person who barely Soars has no band to learn
STATE_BOOSTING, STATE_DISCHARGING, STATE_DRIFTING, STATE_ATTACHED = 1, 2, 4, 16
PLATEAU = 0.3   # StraightLineGesture.EngageThreshold: the Rhino ramp's full-power steering plateau

HULLS = {
    "Rhino": {"verb": "ramp", "bit": STATE_BOOSTING, "policy": "RhinoAIBoostPolicy"},
    "Dolphin": {"verb": "discharge", "bit": STATE_DISCHARGING, "policy": "DolphinAIBoostPolicy"},
    "Manta": {"verb": "Soar", "bit": STATE_BOOSTING, "tuning": "MantaSoarAITuning"},
    "Urchin": {"verb": "rail ride", "bit": STATE_ATTACHED},
    "Stoat": {"verb": "pair (Mass dipole / Time sling)", "bit": STATE_BOOSTING, "assets": STOAT_ASSETS},
}

# ---------------------------------------------------------------- every other hull: read from its prefab
#
# Yash, 2026-10-26: "build learners for all the other vessels". A hull not in HULLS is learned through the boost policy its
# prefab's AIPilot names (`boostPolicy`), by the policy's CLASS: which recorded signal is the verb, and which of the
# policy's fields that verb's measures write. A new vessel with a boost policy is learned from its first races with no
# edit here; a policy class missing below is reported ("no measure for <class> yet"), never guessed.
#
#   signal ("bit", b)       the verb is a run of recorded state bit b (the hull is boosting / discharging)
#   signal ("press", cls)   the verb is a press of the input bound to an ability of class cls (buttonEvents)
#   signal ("doubletap",)   the Scarab's Snap Dash: two rising throttle edges inside doubleTapWindowSeconds at TIME 5
#   fields                  {policy field: measured key}; "drives" is the ability class the policy presses (must be bound)
POLICY_CLASSES = {
    "HoldBoostAIPolicySO": {"verb": "boost (held)", "signal": ("bit", STATE_BOOSTING), "drives": "BoostActionSO",
                            "fields": {"alignDegrees": "alignDegrees", "stickBand": "stickBand",
                                       "engageRunwaySeconds": "engageRunwaySeconds", "releaseAlignDegrees": "releaseAlignDegrees",
                                       "releaseStickBand": "releaseStickBand", "releaseRunwaySeconds": "releaseRunwaySeconds",
                                       "minHoldSeconds": "minHoldSeconds", "minRestSeconds": "minRestSeconds"},
                            # The "clear the way" rocket (2026-10-26, Yash: shoot the station open to race through it):
                            # presses of the input bound to the hull's SkyBurst rocket, measured at the press against the
                            # next ring. Read from EVERY race of the person's (rockets are rare), not only the fastest.
                            "extra": {"verb": "rocket (clear the way)", "signal": ("press", "FireGunActionSO", "SkyBurst"),
                                      "fields": {"rocketMinRange": "pressDistLow", "rocketMaxRange": "pressDistHigh",
                                                 "rocketAimDegrees": "pressNoseMedian"}}},
    "PelletBoostAIPolicySO": {"verb": "pellet", "signal": ("press", "ConsumeBoostActionSO"), "drives": "ConsumeBoostActionSO",
                              "fields": {"alignDegrees": "alignDegrees", "stickBand": "stickBand",
                                         "engageRunwaySeconds": "engageRunwaySeconds",
                                         "minSecondsBetweenPellets": "minRestSeconds"}},
    "SnapDashAIPolicySO": {"verb": "snap dash", "signal": ("doubletap",), "drives": None,
                           "fields": {"alignDegrees": "alignDegrees", "stickBand": "stickBand",
                                      "engageRunwaySeconds": "engageRunwaySeconds", "dashCooldownSeconds": "minRestSeconds"}},
    "SkimRingAIPolicySO": {"verb": "boost ring", "signal": ("press", "SquirrelTubeActionSO"), "drives": "SquirrelTubeActionSO",
                           "fields": {"ringAlignDegrees": "alignDegrees", "ringStickBand": "stickBand"}},
    # The Thresher's sling (2026-10-26): a press of its PLANT trigger (a ThresherActionSO whose asset is the Plant one).
    # "aimed" (2026-11-02): each plant is also read for the AIMED launch (aimed_launch), which people mostly fly it with.
    "ThresherSlingAIPolicySO": {"verb": "sling (plant)", "signal": ("press", "ThresherActionSO", "Plant"),
                                "drives": "ThresherActionSO", "aimed": True,
                                "fields": {"plantMinTurnDegrees": "engageAngleLow", "plantMinDistance": "engageDistanceLow",
                                           "releaseConeDegrees": "releaseAngleMedian", "maxPlantSeconds": "holdHigh",
                                           "slingIntervalSeconds": "minRestSeconds", "aimedLaunch": "aimedLaunch",
                                           "aimedHoldSeconds": "aimedHoldMedian"}},
    # ChargeBoost (Dolphin) and RampBoost (Rhino) are HULLS entries above, with their own extra measures.
}
PREFAB_DIR = os.path.join(REPO, "Assets", "_Prefabs", "Spacevessels")
SCARAB_DOUBLE_TAP = 0.3       # ScarabVesselTransformer.doubleTapWindowSeconds (its initializer: the prefab is silent)
THROTTLE_EDGE = 0.05          # ScarabVesselTransformer.TriggerDeadzone
UPGRADE_LEVEL = 5             # a level-5 upgrade gates the Snap Dash (IsUpgradeActive(Element.Time))
_GUIDS = None


def guid_paths():
    """{guid: asset path} for every .meta under Assets (read once)."""
    global _GUIDS
    if _GUIDS is None:
        _GUIDS = {}
        for root, _, files in os.walk(os.path.join(REPO, "Assets")):
            for fn in files:
                if fn.endswith(".meta"):
                    try:
                        m = re.search(r"^guid: ([0-9a-f]{32})", open(os.path.join(root, fn), encoding="utf-8", errors="ignore").read(), re.M)
                    except OSError:
                        continue
                    if m:
                        _GUIDS[m.group(1)] = os.path.join(root, fn[:-5])
    return _GUIDS


def script_class(asset_path):
    """The C# class of a .asset (its m_Script's file name)."""
    try:
        m = re.search(r"m_Script: \{fileID: 11500000, guid: ([0-9a-f]{32})", open(asset_path, encoding="utf-8", errors="ignore").read())
    except OSError:
        return None
    s = guid_paths().get(m.group(1)) if m else None
    return os.path.basename(s)[:-3] if s and s.endswith(".cs") else None


def bindings(prefab_text):
    """{InputEvent int: [(ability class, asset name), ...]} from the vessel's action handler: the base list and the pad's."""
    out = {}
    for block in ("_inputEventShipActions", "_gamepadActionOverrides"):
        m = re.search(block + r":\n((?:  - InputEvent: \d+\n    ShipActions:\n(?:    - \{[^}]*\}\n)*)*)", prefab_text)
        if not m:
            continue
        for ie, acts in re.findall(r"  - InputEvent: (\d+)\n    ShipActions:\n((?:    - \{[^}]*\}\n)*)", m.group(1)):
            for g in re.findall(r"guid: ([0-9a-f]{32})", acts):
                path = guid_paths().get(g)
                cls = script_class(path) if path and path.endswith(".asset") else None
                if cls:
                    out.setdefault(int(ie), []).append((cls, os.path.basename(path)[:-6]))
    return out


def resolve_hull(hull):
    """A hull's learnable drive from its prefab, or None when it has no boost policy: {verb, policy, class, signal,
    fields, input, why}. why is set when the drive cannot be learned (the reason is reported)."""
    prefab = os.path.join(PREFAB_DIR, hull + ".prefab")
    if not os.path.exists(prefab):
        return None
    text = open(prefab, encoding="utf-8", errors="ignore").read()
    m = re.search(r"boostPolicy: \{fileID: \d+, guid: ([0-9a-f]{32})", text)
    path = guid_paths().get(m.group(1)) if m else None
    if not path:
        return None
    policy, cls = os.path.basename(path)[:-6], script_class(path)
    spec = {"verb": cls or "?", "policy": policy, "class": cls, "why": None, "input": None}
    if cls not in POLICY_CLASSES:
        spec["why"] = f"no measure for {cls} yet (its policy {policy})"
        return spec
    spec.update({k: v for k, v in POLICY_CLASSES[cls].items()})
    bound = bindings(text)
    drives = spec.get("drives")
    if drives and not any(drives == cls for v in bound.values() for cls, _ in v):
        spec["why"] = f"its boost policy {policy} ({cls}) presses {drives}, which this hull does not bind - the drive cannot act"
    def press_input(signal):
        want_cls, want_name = signal[1], (signal[2] if len(signal) > 2 else "")
        return next((ie for ie, v in sorted(bound.items()) if any(c == want_cls and want_name in n for c, n in v)), None)

    if spec["signal"][0] == "press":
        spec["input"] = press_input(spec["signal"])
    if spec.get("extra"):
        spec["extra"] = dict(spec["extra"], input=press_input(spec["extra"]["signal"]))
    return spec


def measure_presses(flights, extra, held=False):
    """A press verb's moment: where the next ring was when the button went down - its distance (low and high) and how
    far it sat off the NOSE (a round leaves along the nose)."""
    eps = []
    for f, S in flights:
        e, _ = verb_episodes(f, S, extra, held)
        eps += [ep[0] for ep in e]
    m = {"episodes": len(eps)}
    if len(eps) >= MIN_EPISODES:
        m["pressDistLow"] = pct([x["dist"] for x in eps], 0.1)
        m["pressDistHigh"] = pct([x["dist"] for x in eps], 0.9)
        m["pressNoseMedian"] = pct([x["nose"] for x in eps], 0.5)
    return m


def all_hulls():
    """{hull: spec} for HULLS plus every prefab hull with a boost policy."""
    out = dict(HULLS)
    if os.path.isdir(PREFAB_DIR):
        for fn in sorted(os.listdir(PREFAB_DIR)):
            hull = fn[:-7] if fn.endswith(".prefab") else None
            if hull and hull not in out:
                spec = resolve_hull(hull)
                if spec:
                    out[hull] = spec
    return out


def mode_id(mode):
    """The GameModes value of a mode name, or None."""
    try:
        text = open(os.path.join(REPO, "Assets", "_Scripts", "Data", "Enums", "GameModes.cs"), encoding="utf-8").read()
    except OSError:
        return None
    m = re.search(rf"^\s*{re.escape(mode)}\s*=\s*(\d+)", text, re.M)
    return int(m.group(1)) if m else None


def policy_off_in_mode(policy, mode):
    """True when the policy asset lists this mode in disabledInModes (the AI never runs the drive there)."""
    path = os.path.join(POLICY_DIR, policy + ".asset")
    if not os.path.exists(path):
        return False
    m = re.search(r"(?m)^  disabledInModes:\n((?:  - \d+\n)*)", open(path, encoding="utf-8").read())
    ids = [int(x) for x in re.findall(r"\d+", m.group(1))] if m else []
    mid = mode_id(mode)
    return mid is not None and mid in ids


# Hulls whose AI has no boost policy to learn into: reported with the reason (ai_learn.py shows it), never guessed.
REPORT_ONLY = {
    "Wrasse": "its boost is the crew's: KiteNavigator spends a saved boost while the next ring is aiBoostRingDistance "
              "away (AIPilotWantsBoost, KiteNavigatorConfig), which does not load per mode; its AIPilot names no policy",
    "Grizzly": "its AI bombs through GrizzlyTriggerBombConfigSO's autopilot fields, which do not load per mode, and "
               "jtgjones's grizzly-v3 is reworking the bomb triggers (15 unmerged commits): learn it once that lands",
    "Butterfly": "its AI's one choice, Mass or Dust, is made by each Butterfly mode's controller "
                 "(ButterflyAutopilotModeDriver) in code, and the recorder logs no Dust-mode bit: nothing to learn into yet",
    "Stoat": "its ability is still being made (Yash, 2026-11-10: \"The stoat is not ready, ignore its AI, I'm trying to "
             "make the Stoat ability better\"): reported, never written, until Yash says the kit is ready",
}

# A hull's drive in ONE mode that is reported, not written: the mode's own AI decides what the learner would measure
# against something else. Serpent Gulag (Shombith's mode, GameModes 77) flies its Serpents with SerpentGulagMarksman, which
# steers to a sniper POST (SetExternalTargetProvider), so the pellet drive's angle and runway are to that post; the
# learner measures a mode without rings against the nearest CRYSTAL, so its numbers (the person lit pellets 127 deg off
# the crystal, written clamped as alignDegrees 90 on 2026-11-08) would retune his AI with a measure it does not read.
# The same holds for every mode whose controller steers the AI itself: Hood (Serpent Gulag rebuilt in place as Hood,
# GameModes 77, #1865) and Jackstraw (#1864, JackstrawHunter steers each Thresher at its rival and leaves the plant to
# the shipped ~70 deg sling; its first learned variant, plantMinTurnDegrees 39.8 measured against the nearest crystal,
# was held back on 2026-11-11). Both are Shombith's.
_STEERED = ("its controller steers the AI ({}: SetExternalTargetProvider), not at the crystal the learner measures "
            "against, and the mode's AI is Shombith's: reported, never written")
REPORT_ONLY_MODES = {
    ("Serpent", "SerpentGulag"): _STEERED.format("SerpentGulagMarksman, to a sniper post"),
    ("Serpent", "SerpentHood"): _STEERED.format("SerpentHoodMarksman, round the rim to a perch"),
    ("Thresher", "Jackstraw"): _STEERED.format("JackstrawHunter, at its rival"),
    # Landslide (the Rhino's Space game) is a CleaveController: its AI cage-breakers steer each Rhino to stations
    # OUTSIDE the arena and every 4th beat to a raid target (SetExternalTargetProvider), never at a crystal. Its first
    # learned variant (2026-12-16: alignDegrees 113.7 off the crystal, clamped to 90) was held back by the sweep.
    ("Rhino", "Landslide"): ("its controller steers the AI (CleaveController's cage-breakers: SetExternalTargetProvider, "
                             "to stations outside the arena and raid targets), not at the crystal the learner measures "
                             "against: reported, never written"),
}


def coverage(hull, mode):
    """What learns this hull in this mode: ("drives", why-or-None), ("report", reason) or (None, None)."""
    if hull in REPORT_ONLY:
        return "report", REPORT_ONLY[hull]
    if (hull, mode) in REPORT_ONLY_MODES:
        return "report", REPORT_ONLY_MODES[(hull, mode)]
    spec = HULLS.get(hull) or resolve_hull(hull)
    if not spec:
        return None, None
    if hull == "Urchin":
        return "report", "the Urchin's riding is its modes' scene fields, not a drive asset (reported)"
    if spec.get("why"):
        return "report", spec["why"]
    if "policy" in spec and policy_off_in_mode(spec["policy"], mode):
        return "report", f"{spec['policy']} is switched off in {mode} (disabledInModes)"
    return "drives", None


# Modes whose AI chases a RIVAL rather than a crystal (their controllers' SetExternalTargetProvider); every other mode
# without rings is measured against the nearest crystal, which is what AIPilot's own seeking flies at.
RIVAL_TARGET_MODES = {"DogFight", "Bends", "Undertow", "Joust", "GrizzlyCharge", "Broadside"}


# The C# ranges ([Range] / [Min]) every written value is held inside.
RANGES = {
    "alignDegrees": (0.0, 90.0), "releaseAlignDegrees": (0.0, 120.0), "stickBand": (0.0, 1.0),
    "releaseStickBand": (0.0, 1.0), "engageRunwaySeconds": (0.0, 6.0), "releaseRunwaySeconds": (0.0, 6.0),
    "steeringShareOfPlateau": (0.1, 1.0), "minHoldSeconds": (0.0, 5.0), "minRestSeconds": (0.0, 5.0),
    "minRearmSeconds": (0.0, 5.0), "spendAtCharge01": (0.05, 1.0), "cornerSpeed": (100.0, 1200.0),
    "BoostStickBand": (0.0, 1.0), "YawsteryStickBand": (0.0, 1.0),
    # the Stoat's autopilot (StoatModeActionSO, StoatDipoleConfigSO, StoatSlingConfigSO)
    "autopilotTimeModeDegrees": (0.0, 180.0), "autopilotModeIntervalSeconds": (0.5, 20.0),
    "autopilotHold01": (0.0, 1.0), "autopilotMinDistance": (0.0, 2000.0), "autopilotIntervalSeconds": (0.0, 20.0),
    "autopilotMinHoldSeconds": (0.0, 3.0), "autopilotMaxHoldSeconds": (1.0, 60.0), "autopilotMaxOrbitDegrees": (0.0, 1080.0),
    "aiSlingMinTurnDegrees": (0.0, 180.0), "aiSlingMinDistance": (0.0, 2000.0), "aiSlingIntervalSeconds": (0.5, 20.0),
    "aiReleaseConeDegrees": (1.0, 90.0),
    # the generic policies (POLICY_CLASSES)
    "ringAlignDegrees": (0.5, 10.0), "ringStickBand": (0.0, 1.0), "minSecondsBetweenPellets": (0.0, 5.0),
    "dashCooldownSeconds": (0.2, 10.0),
    "plantMinTurnDegrees": (0.0, 180.0), "plantMinDistance": (0.0, 2000.0), "releaseConeDegrees": (1.0, 90.0),
    "maxPlantSeconds": (0.2, 20.0), "slingIntervalSeconds": (0.0, 20.0),
    "aimedLaunch": (0, 1), "aimedHoldSeconds": (0.0, 20.0),   # ints keep the bool a 0 / 1 in the YAML
    "rocketMinRange": (0.0, 2000.0), "rocketMaxRange": (1.0, 2000.0), "rocketAimDegrees": (0.0, 45.0),
}


# Floors a learned value never goes under in one mode, each measured offline. Breakwater's Sparrow: a boosted hull that lets
# go under 0.9 s from a station reaches it too fast to line up on the 18 u eye and clips the danger weave
# (switchback_dolphin_sim.py --mode Breakwater, 2026-10-26); people hold the boost all race and steer it by hand.
FLOORS = {("Sparrow", "Breakwater"): {"releaseRunwaySeconds": 1.25}}


# What --check holds an existing asset to, where the C# bound is wider than the learner's write clamp above: a
# hand-authored mode tuning may sit outside what the learner would write (SwordfishAIBoostPolicy_Riposte flies
# cornerSpeed 2000 so the duel never brakes for a corner; RampBoostAIPolicySO.cornerSpeed is [Min(1f)], no maximum).
CHECK_RANGES = {**RANGES, "cornerSpeed": (1.0, float("inf"))}


def apply_floors(hull, mode, learned):
    for field, floor in FLOORS.get((hull, mode), {}).items():
        if field in learned and learned[field] < floor:
            learned[field] = floor
    return learned


def clamp(key, v):
    lo, hi = RANGES[key]
    return round(min(max(v, lo), hi), 3)


def pct(vals, q):
    vals = sorted(v for v in vals if v is not None)
    if not vals:
        return None
    k = (len(vals) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def yaw_off_nose(fwd, up, to):
    """The target's bearing off the nose on the hull's own horizontal, in degrees: StoatSlingMath.TryAutopilotSide's
    |atan2(local.x, local.z)|, with local.x along the hull's right (Unity's up x forward) and local.z along its nose."""
    right = (up[1] * fwd[2] - up[2] * fwd[1], up[2] * fwd[0] - up[0] * fwd[2], up[0] * fwd[1] - up[1] * fwd[0])
    x, z = sum(a * b for a, b in zip(to, right)), sum(a * b for a, b in zip(to, fwd))
    return abs(math.degrees(math.atan2(x, z))) if abs(x) + abs(z) > 1e-9 else 0.0


def angle(a, b):
    la, lb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    if la < 1e-9 or lb < 1e-9:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (la * lb)))))


def guid(key):
    return hashlib.md5(("cosmic-shore/" + key).encode()).hexdigest()


# ---------------------------------------------------------------- one flight -> samples the AI's way

def ring_index(k, n, target):
    """The ring a pilot on k crossings flies at, for a course of n rings raced over target crossings
    (GateRaceController.RingIndexFor): a lapped course loops (Regatta: 24 = 3 x 8); a course with ONE lead-in ring raced
    1 + (n - 1) x laps times loops past it (Breakwater: 29 = 1 + 14 x 2, station 0 once); an open course is in order."""
    if n <= 1:
        return 0
    if target > n and target % n != 0 and (target - 1) % (n - 1) == 0:
        return 0 if k == 0 else 1 + (k - 1) % (n - 1)
    return k % n


def rings_of(f):
    """{ring index: (position, radius)} from the flight's own ringList, else the course generator's rings."""
    rl = f.get("ringList") or []
    if rl:
        return {int(r[0]): ((r[1], r[2], r[3]), r[7]) for r in rl}
    import situation_features as sf
    C = sf.course_from(sf.load_course_js(), int(f.get("intensity") or 1))
    return {i: (tuple(g["p"]), g["r"]) for i, g in enumerate(C["gates"])} if C else {}


def nearest(p, flat, stride):
    """The nearest point of a flat [x, y, z, ...] * n list, or None."""
    best, bd = None, 1e18
    for k in range(0, len(flat) - 2, stride):
        q = (flat[k], flat[k + 1], flat[k + 2])
        d = sum((a - b) ** 2 for a, b in zip(p, q))
        if d < bd:
            best, bd = q, d
    return best


def mouth_of(f):
    """The course's mouth radius (the median ring radius of the flight's ringList, to 0.1 u), or None without one."""
    radii = sorted(r[7] for r in (f.get("ringList") or []) if len(r) > 7)
    return round(radii[len(radii) // 2], 1) if radii else None


def on_current_course(flights):
    """The flights flown on the newest course of their intensity: those whose mouth matches the newest flight's. A
    retuned ladder (Switchback's I2 mouth went from 28 to 48 u and its I4 from 4.3 to 20 on 2026-10-26) is a different
    race, so an intensity's own variant is never learned from the course it replaced. Flights without a ringList stay."""
    if not flights:
        return flights
    newest = max(flights, key=lambda fs: (str(fs[0].get("date") or ""), fs[0].get("name") or ""))
    mouth = mouth_of(newest[0])
    return [fs for fs in flights if mouth is None or mouth_of(fs[0]) in (None, mouth)]


# A mode whose course FAMILY changed learns its drives from the shipped family only. Switchback flew five "fun types"
# side by side (Yash 2026-10-28); since 2026-10-29 ("Keep Blast Run, remove all other intensity types") it is Blast Run
# only, and Blast Run's block fields make a race about twice as long as a Classic one, so a Classic race teaches the
# wrong drive. A flight names its family in "funType" (HumanFlightRecorder, 2026-10-29; Switchback now always records
# "BlastRun"); one without it flew the old Classic ladder ("Baseline"), except the flights below, flown after the
# families landed and before the recorder named them, that the sweep judged were Blast Run
# (Docs/Reports/AI_LEARNING.md, 2026-10-29 03:30 UTC).
SHIPPED_FAMILY = {"Switchback": "BlastRun"}
UNTAGGED_FAMILY = "Baseline"
JUDGED_FAMILY = {
    # Yash, I2, on Ys-bleeding-edge 2d1e8726c6 (the Blast Run's block fields, 6b1bd2f5d1): 288 s where his I2 races take
    # 120-144 s, and the AIs threaded 1.6 rings a minute where they thread 7-9.
    "flight_Switchback_Dolphin_20261029_081918.json": "BlastRun",
}


def on_shipped_family(f):
    """True when the flight raced its mode's shipped course family (or the mode has no families)."""
    shipped = SHIPPED_FAMILY.get(f.get("mode"))
    if not shipped:
        return True
    family = f.get("funType") or JUDGED_FAMILY.get(os.path.basename(f.get("name") or ""), UNTAGGED_FAMILY)
    return family == shipped


# A hull whose KIT changed learns from the races flown on the new kit only: a race on the old kit measures presses the
# hull no longer makes the same way, and writing it would undo the owner's tuning of the new one. The Stoat's Time mode
# became the trampoline (Yash, 8abe1fe83b, 2026-11-04 02:13 IST: no orbit, a white hole's soft shell you bounce off),
# and the sweep held back the orbit races' numbers twice (Docs/Reports/AI_LEARNING.md, 2026-11-03 and 2026-11-06).
# A race counts only when its BUILD had the kit: the flight's "gitCommitHash" (HumanFlightRecorder, 2026-11-07) must
# contain "commit" (git merge-base --is-ancestor). The date cannot say it: the trampoline reached bleeding-edge two days
# after it was committed and development still lacks it, so 9 Stoat Regatta races flown after the commit raced the orbit
# (the review of 2026-11-07). A flight from before the recorder named its build is judged by hand in JUDGED_KIT (the
# nearest load report before it names the build); any other flight without a known build is left out.
# "unread": the fields the new kit's AI no longer reads, never written (StoatSlingExecutor.AutopilotTrampoline reads
# aiSlingMinTurnDegrees, aiSlingMinDistance and aiSlingIntervalSeconds, and its press squeezes at autopilotHold01; it
# presses and lets go at once, so it has no release cone).
KIT_SINCE = {
    "Stoat": {"commit": "8abe1fe83b", "kit": "the trampoline (8abe1fe83b)",
              "unread": {"StoatSlingConfig": ("aiReleaseConeDegrees",)}},
}
JUDGED_KIT = {
    # Yash, I3, 2026-11-07 02:08 IST: the nearest Slingshot load before it is on Ys-bleeding-edge after 8abe1fe83b, and
    # its presses swept 129 deg where the orbit races' swept 54-81.
    "flight_Slingshot_Stoat_20261107_020837.json": True,
}
_KIT_CACHE = {}


def build_has(commit, build):
    """True / False when the build is known to contain / lack the commit; None when this clone cannot tell."""
    if not build or build == "unknown":
        return None
    key = (commit, build)
    if key not in _KIT_CACHE:
        import subprocess
        git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).returncode
        if git("cat-file", "-e", f"{build}^{{commit}}") != 0 or git("cat-file", "-e", f"{commit}^{{commit}}") != 0:
            _KIT_CACHE[key] = None
        else:
            _KIT_CACHE[key] = git("merge-base", "--is-ancestor", commit, build) == 0
    return _KIT_CACHE[key]


def on_current_kit(f):
    """True when the flight was flown on a build with its hull's current kit (or the hull's kit never changed)."""
    kit = KIT_SINCE.get(f.get("hull"))
    if not kit:
        return True
    has = build_has(kit["commit"], f.get("gitCommitHash"))
    if has is not None:
        return has
    return bool(JUDGED_KIT.get(os.path.basename(f.get("name") or "")))


def is_race(f):
    """A race: its flight carries the course's rings (or is Regatta, whose old flights have the course generator)."""
    return bool(f.get("ringList")) or f.get("mode") == "Regatta"


def samples_of(f):
    """Each sample with the AI's own measures. None when the flight cannot be read that way. A race measures against the
    next ring; any other mode against the nearest crystal, or the nearest rival in a duel (RIVAL_TARGET_MODES)."""
    cols = f.get("columns") or []
    ix = {c: i for i, c in enumerate(cols)}
    if not all(k in ix for k in ("t", "x", "y", "z", "speed", "xSum", "ySum")):
        return None
    if is_race(f):
        if "rings" not in ix:
            return None
        rings = rings_of(f)
        if not rings:
            return None
    else:
        rings = None
        pool = f.get("rivals") if f.get("mode") in RIVAL_TARGET_MODES else f.get("crystals")
        stride = 4
        if not pool:
            return None
    n = len(rings) if rings else 1
    has_course = all(k in ix for k in ("cx", "cy", "cz"))
    boost_meter = f.get("boostMeter", -1)
    meter = f"m{boost_meter}" if isinstance(boost_meter, int) and 0 <= boost_meter <= 3 else None
    out = []
    for j, r in enumerate(f.get("samples") or []):
        g = lambda k, d=0.0: float(r[ix[k]]) if k in ix and ix[k] < len(r) and r[ix[k]] is not None else d
        p = (g("x"), g("y"), g("z"))
        if rings:
            ring = rings.get(ring_index(int(g("rings")), n, int(f.get("raceTarget") or n)))
            if ring is None:
                continue
            aim = ring[0]
        else:
            aim = nearest(p, pool[j] if j < len(pool) and pool[j] else [], stride)
            if aim is None:
                continue
        to = tuple(a - b for a, b in zip(aim, p))
        course = (g("cx"), g("cy"), g("cz")) if has_course else (g("fx"), g("fy"), g("fz"))
        dist = math.sqrt(sum(x * x for x in to))
        speed = g("speed")
        fwd = (g("fx"), g("fy"), g("fz"))
        up = (g("ux"), g("uy", 1.0), g("uz"))
        out.append({
            "nose": angle(fwd, to), "noseYaw": yaw_off_nose(fwd, up, to), "dist": dist, "fwd": fwd, "trig": max(g("lt"), g("rt")), "tm": int(g("timeMode", -1)),
            "t": g("t"), "angle": angle(course, to), "stick": max(abs(g("xSum")), abs(g("ySum"))),
            "steer": abs(g("xSum")) + abs(g("ySum")) + abs(g("yDiff")), "yaw": g("xSum"),
            "runway": dist / max(speed, 1.0), "speed": speed, "ring": int(g("rings")), "state": int(g("state")), "held": g("held") > 0.5,
            "throttle": g("throttle"), "lvT": g("lvT", -1.0),
            "lt": g("lt"), "rt": g("rt"), "meter": (min(1.0, max(0.0, g(meter, -1.0))) if meter and g(meter, -1.0) >= 0 else None),
        })
    return out


def episodes(S, bit, held):
    """Runs of samples with the verb's state bit on: (engage sample, release sample, seconds), plus the rests between."""
    eps, rests, start, last_end = [], [], None, None
    for i, s in enumerate(S):
        on = bool(s["state"] & bit) and s["held"] == held
        if on and start is None:
            start = i
            if last_end is not None:
                rests.append(S[i]["t"] - S[last_end]["t"])
        elif not on and start is not None:
            eps.append((S[start], S[i - 1], S[i - 1]["t"] - S[start]["t"], start, i - 1))
            last_end, start = i - 1, None
    return eps, rests


def verb_episodes(f, S, spec, held=False):
    """(episodes, rests) of a generic hull's verb in one flight (POLICY_CLASSES "signal"), in episodes()'s shape."""
    kind = spec["signal"][0]
    if kind == "bit":
        return episodes(S, spec["signal"][1], held)
    if not S:
        return [], []
    times = [s["t"] for s in S]

    def at(t):
        lo, hi = 0, len(times) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if times[mid] < t:
                lo = mid + 1
            else:
                hi = mid
        return lo

    eps, starts = [], []
    if kind == "press":
        ie = spec.get("input")
        if ie is None:
            return [], []
        down = None
        for t, k, pressed in f.get("buttonEvents") or []:
            if int(k) != ie:
                continue
            if pressed and down is None:
                down = t
            elif not pressed and down is not None:
                a, b = at(down), at(t)
                if S[a]["held"] == held:
                    eps.append((S[a], S[b], max(0.0, t - down), a, b))
                    starts.append(down)
                down = None
    elif kind == "doubletap":
        last_edge, was = -1e9, False
        for i, s_ in enumerate(S):
            on = s_["throttle"] > THROTTLE_EDGE
            if on and not was and s_["held"] == held:
                if s_["t"] - last_edge <= SCARAB_DOUBLE_TAP + 0.1 and (s_["lvT"] < 0 or s_["lvT"] >= UPGRADE_LEVEL):
                    eps.append((s_, s_, 0.0, i, i))
                    starts.append(s_["t"])
                    last_edge = -1e9          # a triple tap is not two dashes
                else:
                    last_edge = s_["t"]
            was = on
    rests = [b - a for a, b in zip(starts, starts[1:])]
    return eps, rests


# The Thresher's AIMED launch (ThresherSlingAIPolicySO.aimedLaunch, 2026-11-02): both triggers full as the plant lets go,
# then the armed launch leaves within AIMED_WAIT s at the launch boost (ThresherConfig launchBoost x4.8); an unaimed let-go
# leaves at the orbit's own speed. In Garrett's Thresher Time races the jump was x2.6-x25 within 0.05-1.35 s.
FULL_PULL = 0.97            # ThresherConfig fullPull
AIMED_JUMP, AIMED_JUMP_MIN, AIMED_WAIT = 2.5, 150.0, 3.0
AIMED_SHARE = 0.5           # the person launches aimed on at least this share of plants: the AI does too


def aimed_launch(S, ep):
    """Did this plant episode (verb_episodes' shape) end in an AIMED launch?"""
    rel, a, b = ep[1], ep[3], ep[4]
    if S[max(a, b - 1)]["rt"] < FULL_PULL:
        return False
    v0 = rel["speed"]
    for s in S[b:]:
        if s["t"] - rel["t"] > AIMED_WAIT:
            break
        if s["speed"] >= max(AIMED_JUMP * v0, v0 + AIMED_JUMP_MIN):
            return True
    return False


def measure_generic(flights, spec, held=False):
    """measure_policy's numbers for a generic hull, the verb found per flight (presses are events, not samples)."""
    eps, rests, within = [], [], []
    aimed_eps, plain_eps = [], []
    for f, S in flights:
        e, r = verb_episodes(f, S, spec, held)
        eps += e
        rests += r
        within += [x["steer"] for ep in e for x in S[ep[3]:ep[4] + 1]]
        if spec.get("aimed"):
            for ep in e:
                (aimed_eps if aimed_launch(S, ep) else plain_eps).append(ep)
    m = {"episodes": len(eps), "seconds": round(sum(e[2] for e in eps), 1)}
    if len(eps) < MIN_EPISODES:
        return m
    eng, rel = [e[0] for e in eps], [e[1] for e in eps]
    m["alignDegrees"] = pct([x["angle"] for x in eng], 0.8)
    m["stickBand"] = pct([x["stick"] for x in eng], 0.8)
    m["engageRunwaySeconds"] = pct([x["runway"] for x in eng], 0.2)
    if spec["signal"][0] == "bit":
        m["releaseAlignDegrees"] = pct([x["angle"] for x in rel], 0.5)
        m["releaseStickBand"] = pct([x["stick"] for x in rel], 0.5)
        m["releaseRunwaySeconds"] = pct([x["runway"] for x in rel], 0.5)
        m["minHoldSeconds"] = pct([e[2] for e in eps], 0.1)
    m["minRestSeconds"] = pct(rests, 0.1) if rests else None
    # Threshold measures (a verb started once the target is AT LEAST this far off / this far away) and the let-go.
    m["engageAngleLow"] = pct([x["angle"] for x in eng], 0.2)
    m["engageDistanceLow"] = pct([x["dist"] for x in eng], 0.2)
    m["releaseAngleMedian"] = pct([x["angle"] for x in rel], 0.5)
    m["holdHigh"] = pct([e[2] for e in eps], 0.95)
    if spec.get("aimed"):
        m["aimedShare"] = round(len(aimed_eps) / len(eps), 2)
        m["aimedLaunch"] = 1 if m["aimedShare"] >= AIMED_SHARE else 0
        if len(aimed_eps) >= 3:
            m["aimedHoldMedian"] = pct([e[2] for e in aimed_eps], 0.5)
        if m["aimedLaunch"]:
            # An aimed let-go ARMS the launch (the solver leaves later, from the point facing the aim), so its angle is
            # not where the hull leaves, and a person who launches aimed lets go plain only to brake or to abort (Garrett's
            # six in Thresher Time: a 103 degree median, LT taps with the winch slack). Neither is the plain sling's cone,
            # so it is not learned from them: the variant keeps the one it has (the 62.8 learned before 2026-11-02 came
            # from his arms and was reset to the base's 15).
            m["releaseAngleMedian"] = None
    return m


# What the recorder wrote before its 2026-10-24 fix for every match short of a ring target, run out or not. The fixed
# recorder writes "left before the end", and only when the person quit. The words name the build; the date does not
# (a 2026-10-25 flight still came from the old one).
OLD_RECORDER_LEFT = "race left before the finish"


def completed(f):
    """A race finished, or a match without rings that ran to its end (ended "race over"). Flights before the recorder's
    2026-10-24 fix called every match without rings "left" (OLD_RECORDER_LEFT), so one of those of a minute or more
    counts too. The fixed recorder's "left before the end" never does: a match someone abandoned teaches nothing."""
    from learn_from_flights import finished_of
    if is_race(f):
        return finished_of(f)
    if f.get("result") or f.get("ended") == "race over":
        return True
    rows = f.get("samples") or []
    return bool(rows) and f.get("ended") == OLD_RECORDER_LEFT and (rows[-1][0] - rows[0][0]) >= 60.0


# ---------------------------------------------------------------- what each hull's numbers are, measured

def measure_policy(S, bit, held=False):
    """The AIBoostPolicySO numbers from one set of samples: when the verb starts and stops."""
    eps, rests = episodes(S, bit, held)
    m = {"episodes": len(eps), "seconds": round(sum(e[2] for e in eps), 1)}
    if len(eps) < MIN_EPISODES:
        return m
    eng = [e[0] for e in eps]
    rel = [e[1] for e in eps]
    m["alignDegrees"] = pct([s["angle"] for s in eng], 0.8)        # it starts once lined up this well (80% of starts)
    m["stickBand"] = pct([s["stick"] for s in eng], 0.8)
    m["engageRunwaySeconds"] = pct([s["runway"] for s in eng], 0.2)  # ...with at least this much straight left
    m["releaseAlignDegrees"] = pct([s["angle"] for s in rel], 0.5)  # it lets go here
    m["releaseStickBand"] = pct([s["stick"] for s in rel], 0.5)
    m["releaseRunwaySeconds"] = pct([s["runway"] for s in rel], 0.5)
    within = [s["steer"] for e in eps for s in S[e[3]:e[4] + 1]]
    m["steeringShareOfPlateau"] = (pct(within, 0.9) or 0) / PLATEAU
    m["minHoldSeconds"] = pct([e[2] for e in eps], 0.1)
    m["minRestSeconds"] = m["minRearmSeconds"] = pct(rests, 0.1) if rests else None
    meters = [s["meter"] for s in eng if s["meter"] is not None]
    m["spendAtCharge01"] = statistics.median(meters) if len(meters) >= MIN_EPISODES // 2 else None
    return m


def ring_passage_speeds(S, held=False):
    """The speed at each ring a pilot threaded (the sample where the ring count goes up) - the Rhino's corner speed."""
    return [b["speed"] for a, b in zip(S, S[1:]) if b["ring"] > a["ring"] and b["held"] == held]


def redrift_shares(S, held=False):
    """For each discharge followed by a drift: the speed the drift froze / the top speed of that discharge. 1.0 is
    drifting again at the PEAK (ChargeBoostAIPolicySO's rule); lower is waiting while the speed slid back."""
    out, top, in_dis = [], 0.0, False
    for a, b in zip(S, S[1:]):
        if b["held"] != held:
            in_dis, top = False, 0.0
            continue
        dis, drift = bool(b["state"] & STATE_DISCHARGING), bool(b["state"] & STATE_DRIFTING)
        if dis:
            in_dis, top = True, max(top, b["speed"])
        elif in_dis and drift and not (a["state"] & STATE_DRIFTING) and top > 0:
            out.append(b["speed"] / top)
            in_dis, top = False, 0.0
        elif not dis:
            in_dis = in_dis and not drift
    return out


def measure_stoat(S, held=False):
    """The Stoat's autopilot numbers, per asset, measured the way its executors decide (hull FORWARD to the ring - the
    executors use the nose, not the course):
      StoatModeAction   - where you switch to Time mode (the ring this far off the nose) and how often you switch
      StoatDipoleConfig - Mass mode's pair: your squeeze, how far the ring is when you press, how long you hold, how
                          often you press, and how far round you let it carry you (heading swept while held)
      StoatSlingConfig  - Time mode's catch sling: the turn and distance you sling at, how often, your squeeze, and
                          where the ring is when you let go"""
    # S may join several flights; each restarts its clock, so a "t" that goes back starts a new flight (seg): an open
    # press closes at the flight's end and no gap or switch is measured across two flights (a gap there is negative).
    seg = [0] * len(S)
    for i in range(1, len(S)):
        seg[i] = seg[i - 1] + (1 if S[i]["t"] < S[i - 1]["t"] else 0)
    eps, start, peak, swept = [], None, 0.0, 0.0

    def close(end):
        eps.append({"press": S[start], "release": S[end], "dur": S[end]["t"] - S[start]["t"], "peak": peak,
                    "swept": swept, "tm": S[start]["tm"], "seg": seg[start]})

    for i, s in enumerate(S):
        if start is not None and seg[i] != seg[start]:
            close(i - 1)
            start = None
        on = s["trig"] > TRIGGER_ON and s["held"] == held
        if on and start is None:
            start, peak, swept = i, s["trig"], 0.0
        elif on:
            peak = max(peak, s["trig"])
            swept += angle(S[i - 1]["fwd"], s["fwd"])
        elif start is not None:
            close(i - 1)
            start = None
    if start is not None:
        close(len(S) - 1)
    # timeMode: 0 Mass, 1 Time (the catch sling), 2 Drive (the warp pair, its own mode: its squeezes are not slings)
    switches = [dict(S[i], seg=seg[i]) for i in range(1, len(S))
                if seg[i] == seg[i - 1] and S[i]["held"] == held and S[i]["tm"] != S[i - 1]["tm"] and S[i - 1]["tm"] >= 0]
    into_time = [s for s in switches if s["tm"] == 1]

    def gaps(evts):
        return [b["t"] - a["t"] for a, b in zip(evts, evts[1:]) if a.get("seg") == b.get("seg")]

    out = {"StoatModeAction": {"switches": len(switches)}, "StoatDipoleConfig": {}, "StoatSlingConfig": {}}
    if len(into_time) >= MIN_EPISODES // 2 + 1:
        # a THRESHOLD ("switch once the ring is at least this far off"): the low edge of where you switch, like the sling's
        out["StoatModeAction"]["autopilotTimeModeDegrees"] = pct([s["nose"] for s in into_time], 0.2)
        out["StoatModeAction"]["autopilotModeIntervalSeconds"] = pct(gaps(switches), 0.1)
    mass = [e for e in eps if e["tm"] == 0]
    out["StoatDipoleConfig"]["presses"] = len(mass)
    if len(mass) >= MIN_EPISODES:
        out["StoatDipoleConfig"].update({
            "autopilotHold01": statistics.median(e["peak"] for e in mass),
            "autopilotMinDistance": pct([e["press"]["dist"] for e in mass], 0.2),
            "autopilotIntervalSeconds": pct(gaps([dict(e["press"], seg=e["seg"]) for e in mass]), 0.1),
            "autopilotMinHoldSeconds": pct([e["dur"] for e in mass], 0.1),
            "autopilotMaxHoldSeconds": pct([e["dur"] for e in mass], 0.95),
            "autopilotMaxOrbitDegrees": pct([e["swept"] for e in mass], 0.9),
        })
    sling = [e for e in eps if e["tm"] == 1]
    out["StoatSlingConfig"]["presses"] = len(sling)
    if len(sling) >= MIN_EPISODES:
        out["StoatSlingConfig"].update({
            "autopilotHold01": statistics.median(e["peak"] for e in sling),
            # the bearing TryAutopilotSide gates on: off the nose on the hull's horizontal, not the 3D angle (a ring
            # above the nose is no turn to it)
            "aiSlingMinTurnDegrees": pct([e["press"].get("noseYaw", e["press"]["nose"]) for e in sling], 0.2),
            "aiSlingMinDistance": pct([e["press"]["dist"] for e in sling], 0.2),
            "aiSlingIntervalSeconds": pct(gaps([dict(e["press"], seg=e["seg"]) for e in sling]), 0.1),
            "aiReleaseConeDegrees": statistics.median(e["release"]["nose"] for e in sling),
        })
    return out


def autopilot_triggers(yaw, stick, boost_band, yawstery_band):
    """MantaAnalogTurnBoostExecutor.AutopilotTriggers, line for line."""
    if boost_band <= 0:
        hold = 0.0
    elif abs(stick) <= boost_band:
        hold = 1.0
    else:
        hold = min(1.0, max(0.0, 1 - (abs(stick) - boost_band) / max(1e-4, 1 - boost_band)))
    lt = rt = hold
    a = abs(yaw)
    if a > yawstery_band:
        excess = min(1.0, max(0.0, (a - yawstery_band) / max(1e-4, 1 - yawstery_band)))
        outer = min(1.0, hold + excess)
        if yaw > 0:
            rt = outer
        else:
            lt = outer
    return lt, rt


def measure_manta(S, held=False):
    """The two Soar bands that make the executor's own trigger formula match the person's triggers best."""
    pts = [s for s in S if s["held"] == held and s["speed"] > 5]
    m = {"samples": len(pts)}
    if len(pts) < 50:
        return m
    grid = [i / 40 for i in range(1, 40)]
    best_b = min(grid, key=lambda b: sum((min(s["lt"], s["rt"]) - autopilot_triggers(0, s["stick"], b, 1.0)[0]) ** 2 for s in pts))
    best_y = min([y for y in grid if y >= best_b] or [1.0],
                 key=lambda y: sum(((s["rt"] - s["lt"]) - (lambda t: t[1] - t[0])(autopilot_triggers(s["yaw"], s["stick"], best_b, y))) ** 2 for s in pts))
    m["BoostStickBand"], m["YawsteryStickBand"] = best_b, best_y
    m["meanSoar"] = statistics.mean(min(s["lt"], s["rt"]) for s in pts)
    return m


def measure_urchin(f, S, held=False):
    """How a person rides: share of the race on a rail, and on their OWN rail."""
    own = f.get("ownRail", -1)
    rails = f.get("rails") or []
    cols = f.get("columns") or []
    ix = {c: i for i, c in enumerate(cols)}
    on, own_n, n = 0, 0, 0
    for s, r in zip(S, f.get("samples") or []):
        if s["held"] != held:
            continue
        n += 1
        if s["state"] & STATE_ATTACHED:
            on += 1
            if rails and own >= 0:
                p = (r[ix["x"]], r[ix["y"]], r[ix["z"]])
                near = min(range(len(rails)), key=lambda k: min(sum((a - b) ** 2 for a, b in zip(p, q[:3])) for q in rails[k]["prisms"][::4]))
                own_n += near == own
    return {"samples": n, "rideShare": on / n if n else None, "ownRailShare": own_n / on if on else None}


# ---------------------------------------------------------------- learning per hull

def fastest_each_intensity(done):
    """Finished races, fastest first, but the fastest race of EVERY intensity before the second of any. Times are only
    comparable on one course: ranked plainly, the easiest intensity's races always win. In a PER_INTENSITY_MODES mode the
    mode-wide variant is what the intensities without their own fly, and learned that way it was how a person flies I1 -
    in Switchback, a full-charge spend that misses I4's 20 u mouths (2026-10-26). Only those modes rank this way."""
    seen, firsts, rest = set(), [], []
    for fs in done:   # already fastest first
        n = int(fs[0].get("intensity") or 0)
        (rest if n in seen else firsts).append(fs)
        seen.add(n)
    return firsts + rest


def learn_hull(hull, flights, each_intensity=False):
    """flights: [(flight, samples)]. The person's numbers from the fastest MIN_FINISHED finished races (each_intensity:
    the fastest of every intensity first, fastest_each_intensity), the AI's (held) from all of them, and what would be
    written."""
    spec = HULLS[hull]
    done = sorted([fs for fs in flights if completed(fs[0])], key=lambda fs: fs[0].get("raceSeconds") or 1e9)
    # A race learns from its fastest MIN_FINISHED. A match without rings has no time to rank by: it learns from the
    # matches the person WON (the flight's "result", recorded since 2026-10-26) once there are MIN_FINISHED of them,
    # else from every complete one.
    if all(is_race(f) for f, _ in done):
        used = (fastest_each_intensity(done) if each_intensity else done)[:MIN_FINISHED]
    else:
        won = [fs for fs in done if (fs[0].get("result") or {}).get("youWon")]
        used = won if len(won) >= MIN_FINISHED else done
    every = [s for _, S in flights for s in S]
    learned, person, ai, why = {}, {}, {}, None
    if hull == "Manta":
        person = measure_manta([s for _, S in used for s in S])
        ai = measure_manta(every, held=True)
        if person.get("meanSoar") is not None and person["meanSoar"] < MIN_MEAN_SOAR:
            # A person who never Soars here fits a degenerate band that would switch the AI's Soar off.
            why = f"too little Soar in the races (mean {person['meanSoar']:.2f}, need {MIN_MEAN_SOAR})"
        else:
            for k in ("BoostStickBand", "YawsteryStickBand"):
                if k in person:
                    learned[k] = clamp(k, person[k])
    elif hull == "Urchin":
        person = {"flights": len(flights)}
        rides = [measure_urchin(f, S) for f, S in flights]
        person["rideShare"] = pct([r["rideShare"] for r in rides], 0.5)
        person["ownRailShare"] = pct([r["ownRailShare"] for r in rides], 0.5)
        why = "report only: the Urchin's Regatta riding is RegattaController's (its scene fields), not a drive asset"
    elif "signal" in spec:
        if spec.get("why"):
            why = spec["why"]
        elif policy_off_in_mode(spec["policy"], MODE):
            why = f"{spec['policy']} is switched off in {MODE} (its disabledInModes): the AI never runs this drive here"
        person = measure_generic(used, spec)
        ai = measure_generic(flights, spec, held=True)
        for field, key in spec["fields"].items():
            if person.get(key) is not None:
                learned[field] = clamp(field, person[key])
        extra = spec.get("extra")
        if extra and extra.get("input") is not None:
            mine = [(f, S) for f, S in flights]
            pr, ai_pr = measure_presses(mine, extra), measure_presses(flights, extra, held=True)
            person.update({"rocket " + k: v for k, v in pr.items()})
            ai.update({"rocket " + k: v for k, v in ai_pr.items()})
            for field, key in extra["fields"].items():
                if pr.get(key) is not None:
                    learned[field] = clamp(field, pr[key])
            if "rocketMinRange" in learned and "rocketMaxRange" in learned:
                learned["rocketMaxRange"] = max(learned["rocketMaxRange"], learned["rocketMinRange"] + 1.0)
        if "releaseAlignDegrees" in learned:   # hysteresis, as below
            learned["releaseAlignDegrees"] = max(learned["releaseAlignDegrees"], learned.get("alignDegrees", 0))
            learned["releaseStickBand"] = max(learned.get("releaseStickBand", 0), learned.get("stickBand", 0))
            learned["releaseRunwaySeconds"] = min(learned["releaseRunwaySeconds"], learned.get("engageRunwaySeconds", 6))
    elif "verb" in spec and "bit" not in spec and hull not in ("Manta", "Urchin", "Stoat"):
        why = spec.get("why") or f"no measure for {spec.get('class')} yet"
    elif hull == "Stoat":
        person = measure_stoat([s for _, S in used for s in S])
        ai = measure_stoat(every, held=True)
        unread = (KIT_SINCE.get(hull) or {}).get("unread", {})
        for asset, m in person.items():
            got = {k: clamp(k, v) for k, v in m.items()
                   if k in RANGES and v is not None and k not in unread.get(asset, ())}
            if got:
                learned[asset] = got
    else:
        person = measure_policy([s for _, S in used for s in S], spec["bit"])
        ai = measure_policy(every, spec["bit"], held=True)
        keys = ["alignDegrees", "stickBand", "engageRunwaySeconds"]
        if hull == "Rhino":
            keys += ["releaseAlignDegrees", "releaseStickBand", "releaseRunwaySeconds", "steeringShareOfPlateau",
                     "minHoldSeconds", "minRestSeconds", "minRearmSeconds", "cornerSpeed"]
            # The speed people thread a ring at: the drive brakes on the ramp to it (RampBoostAIPolicySO).
            passes = [v for _, S in used for v in ring_passage_speeds(S)]
            if len(passes) >= MIN_EPISODES:
                person["cornerSpeed"] = statistics.median(passes)
            ai_passes = ring_passage_speeds(every, held=True)
            if len(ai_passes) >= MIN_EPISODES:
                ai["cornerSpeed"] = statistics.median(ai_passes)
        if hull == "Dolphin":
            # Report only: the AI drifts again at the discharge's peak by design (the drift freezes that speed).
            shares = [v for _, S in used for v in redrift_shares(S)]
            if len(shares) >= MIN_EPISODES:
                person["redriftShareOfPeak"] = statistics.median(shares)
            ai_shares = redrift_shares(every, held=True)
            if len(ai_shares) >= MIN_EPISODES:
                ai["redriftShareOfPeak"] = statistics.median(ai_shares)
            keys += ["spendAtCharge01"]   # a discharge ends itself when the bank is spent: its release is not a choice
        for k in keys:
            if person.get(k) is not None:
                learned[k] = clamp(k, person[k])
        if "releaseAlignDegrees" in learned:   # the release band is the WIDER one (hysteresis)
            learned["releaseAlignDegrees"] = max(learned["releaseAlignDegrees"], learned.get("alignDegrees", 0))
            learned["releaseStickBand"] = max(learned.get("releaseStickBand", 0), learned.get("stickBand", 0))
            learned["releaseRunwaySeconds"] = min(learned["releaseRunwaySeconds"], learned.get("engageRunwaySeconds", 6))
    apply_floors(hull, MODE, learned)
    if why is None and hull in REPORT_ONLY:
        why = "report only: " + REPORT_ONLY[hull]
    if why is None and (hull, MODE) in REPORT_ONLY_MODES:
        why = "report only: " + REPORT_ONLY_MODES[(hull, MODE)]
    if why is None and len(done) < MIN_FINISHED:
        why = f"{len(done)} finished race(s) or complete match(es); nothing is written below {MIN_FINISHED}"
    elif why is None and not learned:
        why = f"too few {spec['verb']} moments in the fastest {MIN_FINISHED} races (need {MIN_EPISODES})"
    return {"hull": hull, "flights": len(flights), "finished": len(done), "used": [f.get("name", "") for f, _ in used],
            "person": person, "ai": ai, "learned": learned if why is None else {}, "proposed": learned, "why": why}


# ---------------------------------------------------------------- writing the Regatta variants

def asset_header(script_guid, name):
    return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n"
            "  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n"
            "  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n"
            f"  m_Script: {{fileID: 11500000, guid: {script_guid}, type: 3}}\n  m_Name: {name}\n  m_EditorClassIdentifier: \n")


def native_meta(g):
    return f"fileFormatVersion: 2\nguid: {g}\nNativeFormatImporter:\n  externalObjects: {{}}\n  mainObjectFileID: 11400000\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"


def ensure_folder():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = OUT_DIR + ".meta"
    if not os.path.exists(meta):
        open(meta, "w").write(f"fileFormatVersion: 2\nguid: {guid('folder/Resources/AIBoostPolicies')}\nfolderAsset: yes\n"
                              "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")


def copy_with(base_path, name, learned, fallback=None):
    """A mode copy of an asset: its own text, renamed, with only the fields it HAS overridden. An existing variant is
    the start, so a field someone set there by hand (SparrowAIBoostPolicy_Breakwater's rocket) is kept; else the
    fallback variant (an intensity's variant starts from its mode's), else the base."""
    existing = os.path.join(OUT_DIR, name + ".asset")
    start = next((c for c in (existing, fallback and os.path.join(OUT_DIR, fallback + ".asset")) if c and os.path.exists(c)), base_path)
    base = open(start, encoding="utf-8").read()
    text = re.sub(r"(?m)^  m_Name: .*$", f"  m_Name: {name}", base, count=1)
    for k, v in learned.items():
        text, n = re.subn(rf"(?m)^  {re.escape(k)}: [^\n]*$", f"  {k}: {v}", text, count=1)
        if not n:
            UNWRITTEN.add((name, k))
    return os.path.join(OUT_DIR, name + ".asset"), text


# (variant, field) a learner measured but could not write: the asset does not serialize the field (a field still at
# its code default is not in the YAML until Unity saves it). Reported, so a number never vanishes silently
# (StoatDipoleConfig.autopilotMaxOrbitDegrees, 2026-10-26).
UNWRITTEN = set()


def variant_texts(hull, learned):
    """[(path, text)] of the hull's Regatta variants: its own asset(s) with the learned fields, or the Manta's tuning."""
    spec = HULLS[hull]
    if "assets" in spec:
        return [copy_with(os.path.join(STOAT_DIR, a + ".asset"), f"{a}_{MODE}", learned[a]) for a in spec["assets"] if a in learned]
    return [variant_text(hull, learned)]


def variant_text(hull, learned, intensity=None):
    """(path, text) of the hull's Regatta variant: its own asset with the learned fields, or the Manta's tuning.
    intensity: the policy's <policy>_<mode>_I<n> variant instead (policy hulls only)."""
    spec = HULLS[hull]
    if "policy" in spec:
        name = f"{spec['policy']}_{MODE}"
        if intensity:
            return copy_with(os.path.join(POLICY_DIR, spec["policy"] + ".asset"), f"{name}_I{intensity}", learned, fallback=name)
        return copy_with(os.path.join(POLICY_DIR, spec["policy"] + ".asset"), name, learned)
    name = f"{spec['tuning']}_{MODE}"
    script_guid = re.search(r"guid: ([0-9a-f]{32})", open(MANTA_SCRIPT + ".meta").read()).group(1)
    body = "".join(f"  {k}: {v}\n" for k, v in learned.items())
    return os.path.join(OUT_DIR, name + ".asset"), asset_header(script_guid, name) + body


# A variant that holds a TRAINED drive (a search's winner, written by promote_trained_drives.py for the AI plan's
# time-arcade step, c39317a6b6 on 2026-11-08) is never overwritten by numbers learned from people's races: the sweep's
# relearn of 2026-11-10 would have put the imitation numbers back over four of them. Its learned numbers are reported.
HELD_BACK = []


def promoted_variants():
    """The variant names promote_trained_drives.py owns (its ROWS), or none when it is not in this checkout."""
    try:
        import promote_trained_drives
        return set(promote_trained_drives.ROWS)
    except Exception:   # a checkout without it, or its shared results folder missing: nothing is promoted
        return set()


def write_variant(hull, learned, intensity=None):
    ensure_folder()
    paths = []
    promoted = promoted_variants()
    for path, text in ([variant_text(hull, learned, intensity)] if intensity else variant_texts(hull, learned)):
        if os.path.basename(path)[:-len(".asset")] in promoted:
            HELD_BACK.append(os.path.basename(path))
            continue
        open(path, "w", encoding="utf-8").write(text)
        meta = path + ".meta"
        if not os.path.exists(meta):
            open(meta, "w").write(native_meta(guid("asset/AIBoostPolicies/" + os.path.basename(path))))
        paths.append(path)
    return paths


def base_asset_of(variant_file):
    """The base asset of a variant: <asset>_<mode>.asset, any mode, or <asset>_<mode>_I<n>.asset (an intensity's)."""
    stem = re.sub(r"_I\d+$", "", variant_file[:-len(".asset")])
    return stem[:stem.rfind("_")] + ".asset"


# A mode variant whose engage runway is this never engages: the mode stands the hull's own boost policy down because
# something else drives Speed (BrittleStarAIBoostPolicy_BrittleStarTime, whose BrittleStarTimeCoach is the only writer).
STAND_DOWN_RUNWAY_S = 999.0


def check():
    """The written variants: each policy variant has its base's script and fields, every value inside its range."""
    problems = []
    if not os.path.isdir(OUT_DIR):
        print("check: no Regatta variants written yet (OK)")
        return 0
    for fn in sorted(os.listdir(OUT_DIR)):
        if not fn.endswith(".asset"):
            continue
        text = open(os.path.join(OUT_DIR, fn), encoding="utf-8").read()
        if not os.path.exists(os.path.join(OUT_DIR, fn + ".meta")):
            problems.append(f"{fn}: no .meta")
        base = base_asset_of(fn)
        base_path = next((os.path.join(d, base) for d in (POLICY_DIR, STOAT_DIR) if os.path.exists(os.path.join(d, base))), None)
        if base_path:
            bt = open(base_path, encoding="utf-8").read()
            if re.search(r"m_Script: [^\n]*", bt).group(0) != re.search(r"m_Script: [^\n]*", text).group(0):
                problems.append(f"{fn}: a different script from {base} (AIBoostPolicySO.ForMode would ignore it)")
            extra = set(re.findall(r"(?m)^  (\w+):", text)) - set(re.findall(r"(?m)^  (\w+):", bt))
            if extra:
                problems.append(f"{fn}: fields its base does not have: {sorted(extra)}")
        for k, v in re.findall(r"(?m)^  (\w+): ([-0-9.eE]+)$", text):
            if k == "engageRunwaySeconds" and float(v) == STAND_DOWN_RUNWAY_S:
                continue                       # a mode that stands the hull's boost down (BrittleStarTime: its coach drives)
            if k in CHECK_RANGES and not CHECK_RANGES[k][0] <= float(v) <= CHECK_RANGES[k][1]:
                problems.append(f"{fn}: {k} {v} outside {CHECK_RANGES[k]}")
    for p in problems:
        print("check:", p)
    print(f"check: {'OK' if not problems else 'FAILED'}")
    return 1 if problems else 0


# ---------------------------------------------------------------- report

def fmt(v):
    return "-" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))


def written_cell(hull, learned, measure):
    """The Written cell of a measure's row. A policy's field often has another name than the measure that sets it
    (POLICY_CLASSES "fields": the boost ring's ringAlignDegrees is the measure alignDegrees), so the row looks its
    fields up through that map and names each one that differs."""
    spec = HULLS[hull]
    if "fields" not in spec:
        return fmt(learned.get(measure))
    fields = [f for f, k in spec["fields"].items() if k == measure]
    fields += [f for f, k in (spec.get("extra") or {}).get("fields", {}).items() if "rocket " + k == measure]
    return ", ".join(fmt(learned[f]) + ("" if f == measure else f" (`{f}`)") for f in fields if f in learned) or "-"


def report(results, wrote):
    lines = []
    for R in results:
        lines.append(f"### {R['hull']}{' at ' + R['label'] + ' alone' if R.get('label') else ''} ({HULLS[R['hull']]['verb']})\n")
        lines.append(f"{R['flights']} editor flight(s), {R['finished']} finished; learned from: "
                     + (", ".join(os.path.basename(u) for u in R["used"]) or "-") + "\n")
        if R.get("retired"):
            lines.append(f"{R['retired']} more race(s) here were flown on a retired course (another mouth radius) and are "
                         "left out; the variant already written stays until this course has its own.\n")
        if R.get("old_kit"):
            lines.append(f"{R['old_kit']} more race(s) here were flown on a build without {KIT_SINCE[R['hull']]['kit']} (or "
                         "on one no record names) and are left out: they measure presses it no longer makes.\n")
        if R.get("other_family"):
            lines.append(f"{R['other_family']} more race(s) here were flown on another course family (one other than "
                         f"{SHIPPED_FAMILY.get(MODE)}) and are left out: every family is its own world.\n")
        if R.get("intensities"):
            lines.append("By intensity (flights / finished): " + ", ".join(
                f"I{i} {n} / {d}" for i, (n, d) in sorted(R["intensities"].items())) + "\n")
        if R["why"]:
            lines.append(f"Nothing written: {R['why']}.\n")
        flat = lambda d: {f"{a}.{k}": v for a, m in d.items() for k, v in m.items()} if R["hull"] == "Stoat" else d
        person, ai, learned = flat(R["person"]), flat(R["ai"]), flat(R["learned"])
        keys = sorted(set(person) | set(ai))
        if keys:
            lines += ["| Measure | You (fastest finished races) | The AI today (seconds it held your hull) | Written |", "|---|---:|---:|---:|"]
            for k in keys:
                lines.append(f"| `{k}` | {fmt(person.get(k))} | {fmt(ai.get(k))} | {written_cell(R['hull'], learned, k)} |")
            lines.append("")
    lines.append("Written: " + (", ".join(os.path.relpath(p, REPO) for p in wrote) if wrote else "nothing") + ".")
    if UNWRITTEN:
        lines.append("\nNot written, the asset has no such serialized field (serialize it at its code default first): "
                     + ", ".join(f"`{n}.{k}`" for n, k in sorted(UNWRITTEN)) + ".")
    return "\n".join(lines)


RAIL_OFFSET = 22.0   # RegattaCourse.DefaultRails.LaneOffset
MIN_CROSSINGS = 12


def ring_crossings(f):
    """(radius from the ring's centre, the ring's mouth) at every ring the PERSON threaded (AI-held samples skipped):
    where in the mouth this hull is flown. The crossing is interpolated onto the ring's plane."""
    cols = {c: i for i, c in enumerate(f.get("columns") or [])}
    if not all(k in cols for k in ("x", "y", "z", "rings")) or not f.get("ringList"):
        return []
    rings = {int(r[0]): (r[1:4], r[4:7], r[7]) for r in f["ringList"]}
    n = len(rings)
    out, prev = [], None
    for row in f.get("samples") or []:
        p = (row[cols["x"]], row[cols["y"]], row[cols["z"]])
        if "held" in cols and row[cols["held"]] and row[cols["held"]] > 0.5:
            prev = None
            continue
        k = int(row[cols["rings"]])
        if prev is not None and k > prev[0] and (prev[0] % n) in rings:
            c, a, R = rings[prev[0] % n]
            d0 = sum((prev[1][i] - c[i]) * a[i] for i in range(3))
            d1 = sum((p[i] - c[i]) * a[i] for i in range(3))
            t = d0 / (d0 - d1) if d0 != d1 else 0.5
            x = [prev[1][i] + (p[i] - prev[1][i]) * t for i in range(3)]
            rel = [x[i] - c[i] for i in range(3)]
            along = sum(rel[i] * a[i] for i in range(3))
            out.append((math.sqrt(max(0.0, sum((rel[i] - along * a[i]) ** 2 for i in range(3)))), R))
        prev = (k, p)
    return out


def lane_share(radius, mouth, clearance):
    """One crossing on the style's scale, against ITS OWN ring's mouth (RaceLineStyleSO.LaneRadius run backwards): the
    line is laid per course from that course's mouth, so an I1 crossing (110 u mouth) measured against an I3 mouth (72 u)
    reads as flying far wider than it was."""
    return (radius - RAIL_OFFSET) / max(1.0, mouth - clearance - RAIL_OFFSET)


def learn_race_lines(parsed):
    """{hull: {"LaneShare": x}} from the fastest MIN_FINISHED finished races of each hull that races a line
    (author_race_lines.HULLS): its median ring-crossing radius, put on the style's own scale (0 = the rails' radius,
    1 = that ring's mouth less the hull's room at its risk): the median of every crossing's own share."""
    from learn_from_flights import finished_of
    import author_race_lines as arl
    learned, report = {}, {}
    for hull in arl.HULLS:
        done = sorted([f for f in parsed if f.get("hull") == hull and finished_of(f)],
                      key=lambda f: f.get("raceSeconds") or 1e9)[:MIN_FINISHED]
        cross = [c for f in done for c in ring_crossings(f)]
        report[hull] = {"finished": len(done), "crossings": len(cross)}
        if len(done) < MIN_FINISHED or len(cross) < MIN_CROSSINGS:
            continue
        v = arl.values(hull)
        clearance = v["HullClearance"] * (1.5 + (0.75 - 1.5) * v["Risk"])
        tightest = min(R for _, R in cross)
        median = statistics.median(r for r, _ in cross)
        share = min(1.0, max(0.0, statistics.median(lane_share(r, R, clearance) for r, R in cross)))
        report[hull].update({"medianCrossing": round(median, 1), "tightestMouth": tightest, "LaneShare": round(share, 3)})
        learned[hull] = {"LaneShare": round(share, 3)}
    return learned, report


def write_race_lines(learned):
    """Merge the learned shares into race_lines_learned.json and re-run author_race_lines (the one writer)."""
    import author_race_lines as arl
    data = json.load(open(arl.LEARNED, encoding="utf-8")) if os.path.exists(arl.LEARNED) else {"hulls": {}}
    for hull, v in learned.items():
        data.setdefault("hulls", {}).setdefault(hull, {}).update(v)
    data["note"] = "Written by learn_drives_from_flights.py --write from people's Regatta flights; read by author_race_lines.py."
    json.dump(data, open(arl.LEARNED, "w", encoding="utf-8"), indent=2, sort_keys=True)
    open(arl.LEARNED, "a", encoding="utf-8").write("\n")
    import subprocess
    return subprocess.call([sys.executable, os.path.join(HERE, "author_race_lines.py")])


def run(sources, write):
    from learn_from_flights import parse
    HULLS.update({h: v for h, v in all_hulls().items() if h not in HULLS})
    by_hull = {h: [] for h in HULLS}
    other_family = {}
    old_kit = {}
    parsed = []
    for name, text in sources:
        f, err = parse(name, text)
        if err or f.get("mode") != MODE:
            continue
        parsed.append(f)
        if f.get("hull") not in HULLS:
            continue
        S = samples_of(f)
        if not on_shipped_family(f):
            other_family[f["hull"]] = other_family.get(f["hull"], 0) + 1
            continue
        if not on_current_kit(f):
            old_kit[f["hull"]] = old_kit.get(f["hull"], 0) + 1
            continue
        if S:
            by_hull[f["hull"]].append((f, S))
    if MODE == "Regatta":
        lines, line_report = learn_race_lines([f for f in parsed if on_shipped_family(f) and on_current_kit(f)])
        print("race lines (where each hull crosses the rings; Resources/RaceLines):")
        for hull, r in line_report.items():
            print(f"  {hull}: {r}")
        if write and lines:
            write_race_lines(lines)
    from learn_from_flights import finished_of
    results = []
    for h, fl in by_hull.items():
        if not fl and not old_kit.get(h) and (MODE != "Regatta" or "signal" in HULLS[h] or HULLS[h].get("why")):
            continue   # a hull with no flights here: no section
        R = learn_hull(h, fl)
        R["other_family"] = other_family.get(h, 0)
        R["old_kit"] = old_kit.get(h, 0)
        R["intensities"] = {}
        for f, _ in fl:
            n, d = R["intensities"].get(int(f.get("intensity") or 0), (0, 0))
            R["intensities"][int(f.get("intensity") or 0)] = (n + 1, d + (1 if completed(f) else 0))
        results.append(R)
    if MODE in PER_INTENSITY_MODES:
        # The mode-wide variant is what the intensities WITHOUT their own fly, so it learns from the fastest race of each
        # intensity (fastest_each_intensity), not the three fastest overall, which are always the easiest intensity's.
        for k, R in enumerate(results):
            if "policy" in HULLS[R["hull"]] and by_hull.get(R["hull"]):
                spread = learn_hull(R["hull"], by_hull[R["hull"]], each_intensity=True)
                spread["intensities"] = R["intensities"]
                spread["other_family"] = R["other_family"]
                spread["old_kit"] = R["old_kit"]
                results[k] = spread
    wrote = [p for R in results if write and R["learned"] for p in write_variant(R["hull"], R["learned"])]
    if MODE in PER_INTENSITY_MODES:
        for h, fl in by_hull.items():
            if "policy" not in HULLS[h]:
                continue
            for i in sorted({int(f.get("intensity") or 0) for f, _ in fl} - {0}):
                at_i = [(f, S) for f, S in fl if int(f.get("intensity") or 0) == i]
                current = on_current_course(at_i)   # never the course a retuned ladder replaced
                R = learn_hull(h, current)
                R["hull"], R["label"] = h, f"I{i}"
                R["retired"] = len(at_i) - len(current)
                R["intensities"] = {}
                results.append(R)
                if write and R["learned"]:
                    wrote += write_variant(h, R["learned"], intensity=i)
    text = report(results, wrote)
    if HELD_BACK:
        text += ("\nNot written: " + ", ".join(f"`{n}`" for n in sorted(set(HELD_BACK))) + " hold a trained drive "
                 "(promote_trained_drives.py, the AI plan's searched winner); numbers learned from races never "
                 "overwrite one. The learned numbers are in the tables above.\n")
    print(text)
    if write:
        doc = REPORT_DOC if MODE == "Regatta" else REPORT_DOC.replace("LEARNED_DRIVES", f"LEARNED_DRIVES_{MODE}")
        flag = "" if MODE == "Regatta" else f" --mode {MODE}"
        open(doc, "w", encoding="utf-8").write(
            f"# What the {MODE} AIs learned from editor flights\n\n"
            f"Generated by `python3 Tools/Build/learn_drives_from_flights.py{flag} --write` ({datetime.date.today().isoformat()}). "
            f"Each hull's numbers are written as a {MODE}-only variant in `Assets/Resources/AIBoostPolicies/` "
            "(`AIBoostPolicySO.ForMode`, `MantaSoarAITuningSO.LoadForMode`, `AIModeTuning` for the Stoat's three); the hull's own assets and every other mode are "
            "untouched. How it works: the script's header; the plan: `SITUATION_RECORDING_PLAN.md` §9.\n\n" + text + "\n")
        print(f"wrote {os.path.relpath(doc, REPO)}")
    return 0


# ---------------------------------------------------------------- self-test

def self_test_rocket_and_rings():
    """ring_index on a lead-in course and the rocket's press measure (2026-10-26)."""
    assert [ring_index(k, 15, 29) for k in (0, 1, 14, 15, 28)] == [0, 1, 14, 1, 14], "Breakwater: station 0 once, then 1-14 twice"
    assert [ring_index(k, 8, 24) for k in (0, 7, 8, 23)] == [0, 7, 0, 7], "Regatta: three laps of eight"
    assert base_asset_of("DolphinAIBoostPolicy_Switchback_I4.asset") == "DolphinAIBoostPolicy.asset", "intensity variant"
    assert base_asset_of("SparrowAIBoostPolicy_Breakwater.asset") == "SparrowAIBoostPolicy.asset", "mode variant"
    ring = lambda r: [[0, 0, 0, 0, 0, 0, 1, r], [1, 0, 0, 500, 0, 0, 1, r]]
    old = [({"date": f"2026-10-26T01:0{i}", "name": f"old{i}", "ringList": ring(4.29)}, None) for i in range(3)]
    new = [({"date": "2026-10-26T04:09", "name": "new", "ringList": ring(20.0)}, None)]
    assert on_current_course(old + new) == new, "a retired ladder's races are left out of the intensity's variant"
    assert on_current_course(old) == old, "no newer course: every race is the current one"
    races = [({"intensity": i, "raceSeconds": t}, None) for i, t in ((1, 60), (1, 69), (1, 75), (2, 80), (4, 120))]
    assert [fs[0]["raceSeconds"] for fs in fastest_each_intensity(races)][:3] == [60, 80, 120], \
        "the mode's variant learns from the fastest race of each intensity, not three I1 races"
    assert on_current_course(old + [({"date": "2026-10-27", "name": "bare"}, None)]) == old + [({"date": "2026-10-27", "name": "bare"}, None)], \
        "a flight with no ringList never decides the course"
    assert not on_shipped_family({"mode": "Switchback", "name": "a.json"}), "no funType: the retired Classic ladder"
    assert not on_shipped_family({"mode": "Switchback", "name": "a.json", "funType": "Baseline"}), "a retired family"
    assert on_shipped_family({"mode": "Switchback", "name": "a.json", "funType": "BlastRun"}), "the shipped family"
    assert on_shipped_family({"mode": "Switchback", "name": "x/flight_Switchback_Dolphin_20261029_081918.json"}), \
        "a judged Blast Run race without the field"
    assert on_shipped_family({"mode": "Regatta", "name": "a.json", "funType": "BlastRun"}), \
        "negative control: a mode without families keeps every race"
    # The kit is the BUILD's (KIT_SINCE): 76c6835e69 is claude/regatta-overnight-balance, where Yash flew 8 Stoat Regatta
    # races on 2026-11-06, two days after the trampoline was committed and without it; c459f4423f has it.
    if build_has("8abe1fe83b", "c459f4423f") is not None:
        assert on_current_kit({"hull": "Stoat", "gitCommitHash": "c459f4423f"}), "a build with the trampoline"
        assert not on_current_kit({"hull": "Stoat", "gitCommitHash": "8abe1fe83b~1", "name": "x/flight_Slingshot_Stoat_20261107_020837.json"}), \
            "a build without it, whatever the flight's date or name says"
    assert not on_current_kit({"hull": "Stoat", "date": "2026-11-07 03:00:00", "name": "a.json"}), \
        "a Stoat race with no known build cannot show it flew the trampoline"
    assert not on_current_kit({"hull": "Stoat", "gitCommitHash": "unknown", "name": "a.json"}), "an unknown build is no build"
    assert on_current_kit({"hull": "Stoat", "name": "x/flight_Slingshot_Stoat_20261107_020837.json"}), "a judged race"
    assert on_current_kit({"hull": "Dolphin", "date": "2026-10-01 00:00:00"}), \
        "negative control: a hull whose kit never changed keeps every race"
    assert abs(yaw_off_nose((0, 0, 1), (0, 1, 0), (0, 50, 100)) - 0.0) < 1e-6, "a ring above the nose is no turn"
    assert abs(yaw_off_nose((0, 0, 1), (0, 1, 0), (100, 0, 100)) - 45.0) < 1e-6, "a ring 45 deg to the right"
    assert abs(yaw_off_nose((0, 0, 1), (0, 1, 0), (-1, 0, -100)) - 180.0) < 1.0, "a ring behind is a full turn"
    if promoted_variants():
        assert "DolphinAIBoostPolicy_Switchback" in promoted_variants(), "the promoted Switchback drive is known"
    assert coverage("Stoat", "Slingshot")[0] == "report", "the Stoat is not ready (Yash, 2026-11-10): reported, never written"
    assert coverage("Serpent", "SerpentGulag")[0] == "report", "Serpent Gulag's marksman is reported, never written"
    assert coverage("Serpent", "SerpentHood")[0] == "report" and coverage("Thresher", "Jackstraw")[0] == "report", \
        "Hood's marksman and Jackstraw's hunter steer their AIs: reported, never written"
    assert coverage("Thresher", "ThresherTime")[0] == "drives", "negative control: Thresher Time still learns"
    assert coverage("Serpent", "SerpentTime")[0] == "drives", "negative control: Serpent Time still learns"
    assert [ring_index(k, 20, 20) for k in (0, 19)] == [0, 19], "Switchback: open, in order"
    S = [{"t": i * 0.1, "held": False, "dist": 100.0 + 10 * i, "nose": float(i % 10)} for i in range(100)]
    events = [[i * 0.1, 2, 1] for i in range(0, 100, 10)] + [[i * 0.1 + 0.05, 2, 0] for i in range(0, 100, 10)]
    events.sort()
    extra = {"signal": ("press", "FireGunActionSO", "SkyBurst"), "input": 2}
    m = measure_presses([({"buttonEvents": events}, S)], extra)
    assert m["episodes"] == 10 and abs(m["pressDistLow"] - 190) < 1e-6 and abs(m["pressDistHigh"] - 910) < 1e-6, m
    assert m["pressNoseMedian"] == 0.0, m
    few = measure_presses([({"buttonEvents": events[:6]}, S)], extra)
    assert "pressDistHigh" not in few, "under MIN_EPISODES presses nothing is learned"
    self_test_aimed_launch()
    self_test_written_column()


def self_test_written_column():
    """The report's Written column shows each number under the measure it came from (Codex on #3010: the Scurry report
    read "-" for a boost ring whose asset had both numbers written)."""
    def rows(hull, spec, person, learned):
        HULLS[hull] = spec
        try:
            text = report([{"hull": hull, "flights": 3, "finished": 3, "used": [], "why": None, "person": person, "ai": {},
                            "learned": learned}], [])
        finally:
            del HULLS[hull]
        return {r.split("`")[1]: r.split(" | ")[-1].rstrip(" |") for r in text.splitlines() if r.startswith("| `")}

    ring = rows("SelfTestRing", dict(POLICY_CLASSES["SkimRingAIPolicySO"]),
                {"alignDegrees": 73.27, "stickBand": 0.862, "minRestSeconds": 3.68}, {"ringAlignDegrees": 10.0, "ringStickBand": 0.862})
    assert ring == {"alignDegrees": "10.00 (`ringAlignDegrees`)", "stickBand": "0.86 (`ringStickBand`)", "minRestSeconds": "-"}, ring
    hold = rows("SelfTestHold", dict(POLICY_CLASSES["HoldBoostAIPolicySO"]),
                {"alignDegrees": 36.0, "engageAngleLow": 5.0, "rocket pressDistLow": 47.0}, {"alignDegrees": 36.0, "rocketMinRange": 47.0})
    assert hold == {"alignDegrees": "36.00", "engageAngleLow": "-", "rocket pressDistLow": "47.00 (`rocketMinRange`)"}, hold
    held = rows("SelfTestRing", dict(POLICY_CLASSES["SkimRingAIPolicySO"]), {"alignDegrees": 73.27}, {})
    assert held == {"alignDegrees": "-"}, ("negative control: nothing written reads -", held)


def self_test_aimed_launch():
    """The Thresher's aimed launch (2026-11-02): found from the let-go's triggers and the boost's jump, and learned."""
    S = [{"t": i * 0.1, "rt": 1.0, "speed": 200.0} for i in range(80)]
    for s in S[25:35]:
        s["speed"] = 900.0                       # the launch, 0.5 s after the let-go at sample 20
    ep = (S[10], S[20], 1.0, 10, 20)
    assert aimed_launch(S, ep), "both triggers full at the let-go, then the launch boost's jump: aimed"
    assert not aimed_launch([dict(s, rt=0.0) for s in S], ep), "negative control: the winch not full is never aimed"
    assert not aimed_launch([dict(s, speed=200.0) for s in S], ep), "negative control: no jump is a plain let-go"
    late = [dict(s, speed=900.0 if s["t"] > 2.0 + AIMED_WAIT + 0.5 else 200.0) for s in S]
    assert not aimed_launch(late, ep), "negative control: a jump long after the let-go is not this plant's"

    def flight(aimed):
        """Eight plants of 1.2 s every 5 s; the first `aimed` of them end in a launch 0.5 s after the let-go."""
        S = [{"t": i * 0.1, "rt": 1.0, "speed": 200.0, "angle": 30.0, "stick": 0.2, "runway": 2.0, "dist": 400.0,
              "steer": 0.2, "held": False} for i in range(420)]
        events = []
        for k in range(8):
            events += [[5.0 * k, 2, 1], [5.0 * k + 1.2, 2, 0]]
            if k < aimed:
                for s in S[int(50 * k + 17):int(50 * k + 27)]:
                    s["speed"] = 1000.0
        return {"buttonEvents": events}, S

    spec = {"signal": ("press", "ThresherActionSO", "Plant"), "input": 2, "aimed": True}
    m = measure_generic([flight(7)], spec)
    assert m["aimedLaunch"] == 1 and m["aimedShare"] == 0.88, m
    assert abs(m["aimedHoldMedian"] - 1.2) < 1e-6, m
    assert m["releaseAngleMedian"] is None, "an aimed launcher's let-gos are arms: the plain cone is not learned from them"
    m = measure_generic([flight(0)], spec)
    assert m["aimedLaunch"] == 0 and m["aimedShare"] == 0.0 and "aimedHoldMedian" not in m, m
    assert m["releaseAngleMedian"] == 30.0, "negative control: a person who never aims keeps the plain cone"
    assert clamp("aimedLaunch", m["aimedLaunch"]) == 0 and clamp("aimedLaunch", 1) == 1, "the bool stays a 0 / 1"


def self_test():
    """Synthetic Regatta flights whose pilots follow KNOWN rules: the learner must recover them, and a pilot that
    ignores the rule must not produce the same numbers (negative control)."""
    self_test_rocket_and_rings()
    import random
    rng = random.Random(7)
    ring_list = [[i, 600.0 * (i + 1), 0.0, 0.0, 1, 0, 0, 60.0] for i in range(40)]   # ring k is the one ahead after k threaded

    def flight(hull, rule, seconds=100.0, finished=True, held=False):
        rows, x, ring, on, since = [], 0.0, 1, False, 0.0
        for k in range(int(seconds * 10)):
            t = k / 10
            speed = 200.0
            x += speed / 10
            if x >= 600.0 * ring:
                ring += 1
            dist = 600.0 * ring - x
            ang = abs(30 * math.sin(t * 0.7)) + rng.random() * 2         # the course swings off the ring and back
            yaw = 0.8 * math.sin(t * 0.9)
            stick = abs(yaw)
            runway = dist / speed
            lt = rt = 0.0
            state = 0
            if rule == "policy":   # engage when lined up within 10 deg, stick < 0.3, runway > 1.2 s; release at 20 / 0.5 s
                if on and (ang > 20 or runway < 0.5):
                    on, since = False, t
                elif not on and ang <= 10 and stick <= 0.3 and runway >= 1.2 and t - since > 0.3:
                    on = True
                state = (STATE_BOOSTING if hull == "Rhino" else STATE_DISCHARGING) if on else 0
            elif rule == "random":
                on = rng.random() < 0.3
                state = (STATE_BOOSTING if hull == "Rhino" else STATE_DISCHARGING) if on else 0
            elif rule == "manta":
                lt, rt = autopilot_triggers(yaw, stick, 0.5, 0.8)
            meter = 0.8 + 0.01 * rng.random()
            # The course swings ang degrees off the ring (which lies straight down +x): the learner measures that angle.
            cx, cy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            rows.append([t, x, 0, 0, 1, 0, 0, 0, 1, 0, speed, 1, yaw, 0, 0, 0, 1, ring - 1, lt, rt, cx, cy, 0, state, 1 if held else 0, meter])
        return {"schema": "cosmic-shore.flight/3", "mode": MODE, "hull": hull, "ended": "race over", "finished": finished,
                "raceSeconds": seconds, "raceTarget": 24, "rings": 24 if finished else 3, "ringList": ring_list, "boostMeter": 0,
                "columns": ["t", "x", "y", "z", "fx", "fy", "fz", "ux", "uy", "uz", "speed", "boost", "xSum", "ySum", "xDiff", "yDiff",
                            "throttle", "rings", "lt", "rt", "cx", "cy", "cz", "state", "held", "m0"], "samples": rows}

    def learned(hull, rule, n=3, finished=True):
        fl = [flight(hull, rule, 100 + i, finished) for i in range(n)]
        return learn_hull(hull, [(f, samples_of(f)) for f in fl])

    rh = learned("Rhino", "policy")["learned"]
    assert rh and rh["alignDegrees"] <= 10.5 and rh["stickBand"] <= 0.31 and rh["engageRunwaySeconds"] >= 1.15, rh
    assert rh["releaseAlignDegrees"] >= rh["alignDegrees"] and rh["releaseRunwaySeconds"] <= rh["engageRunwaySeconds"], rh
    assert abs(rh["cornerSpeed"] - 200.0) < 1e-6, ("the synthetic pilot threads every ring at 200 u/s", rh)
    # Drift -> discharge climbing 100..300 -> drift again at 300 (the peak), then a discharge sliding back to 200 first.
    seq = [(4, 100)] + [(2, v) for v in (150, 250, 300)] + [(4, 300)] + [(2, v) for v in (320, 260, 200)] + [(4, 200)]
    S = [{"state": st, "speed": v, "held": False} for st, v in seq]
    shares = redrift_shares(S)
    assert [round(x, 3) for x in shares] == [1.0, 0.625], shares
    # Race lines: a pilot threading ring 0 (centre (0,0,0), axis +x, mouth 110) 60 u off its centre, every time.
    def line_flight(radius, seconds):
        rows = []
        for k in range(40):
            x = -50.0 + 5.0 * k
            rows.append([x, radius, 0.0, 1 if x >= 0 else 0, 0])   # threads ring 0 as it crosses x = 0
        return {"mode": MODE, "hull": "Rhino", "finished": True, "ended": "race over", "raceSeconds": seconds, "raceTarget": 24,
                "rings": 24, "ringList": [[0, 0, 0, 0, 1, 0, 0, 110], [1, 5000, 0, 0, 1, 0, 0, 110]],
                "columns": ["x", "y", "z", "rings", "held"], "samples": rows}
    cr = ring_crossings(line_flight(60.0, 100))
    assert cr and abs(cr[0][0] - 60.0) < 1e-6 and cr[0][1] == 110, cr
    # One line flown at two intensities is one share: each crossing is scaled by its own ring's mouth.
    assert abs(lane_share(66.0, 110, 21.6) - lane_share(41.0, 72, 21.6)) < 0.02, "an I1 crossing must not read as wider"
    ctrl = learned("Rhino", "random")["learned"]
    assert ctrl["alignDegrees"] > rh["alignDegrees"] + 5, ("negative control: a pilot ignoring the rule must not look lined up", ctrl)
    do = learned("Dolphin", "policy")["learned"]
    assert do and abs(do["spendAtCharge01"] - 0.805) < 0.02 and "releaseAlignDegrees" not in do, do
    mt = learned("Manta", "manta")["learned"]
    assert abs(mt["BoostStickBand"] - 0.5) < 0.03 and abs(mt["YawsteryStickBand"] - 0.8) < 0.03, mt
    assert not learned("Rhino", "policy", n=2)["learned"], "fewer than 3 finished races writes nothing"
    assert not learned("Rhino", "policy", finished=False)["learned"], "unfinished races write nothing"
    held = flight("Rhino", "policy", held=True)
    assert not learn_hull("Rhino", [(held, samples_of(held))] * 3)["person"].get("alignDegrees"), "AI-held seconds are not the person's"
    # A variant overrides only the base's own fields and keeps its script.
    path, text = variant_text("Rhino", {"alignDegrees": 9.5, "notAField": 1})
    assert "alignDegrees: 9.5" in text and "notAField" not in text and "m_Name: RhinoAIBoostPolicy_Regatta" in text, text
    assert ("RhinoAIBoostPolicy_Regatta", "notAField") in UNWRITTEN and \
        ("RhinoAIBoostPolicy_Regatta", "alignDegrees") not in UNWRITTEN, "a dropped number is reported, a written one is not"
    path, text = variant_text("Rhino", {"alignDegrees": 9.5}, intensity=4)
    assert path.endswith(f"RhinoAIBoostPolicy_{MODE}_I4.asset") and f"m_Name: RhinoAIBoostPolicy_{MODE}_I4" in text, path
    path, text = variant_text("Manta", {"BoostStickBand": 0.5, "YawsteryStickBand": 0.8})
    assert "MantaSoarAITuning_Regatta" in text and "BoostStickBand: 0.5" in text
    # The Stoat: a pilot in Time mode slings when the ring is 40+ deg off the nose and 200+ u away, squeezes 0.7, lets
    # go once the ring is within 15 deg; switches into Time mode when the ring is 35 deg off. Recovered from flights.
    def stoat_flight(seconds=120.0, sloppy=False):
        rows, t, ring = [], 0.0, 1
        tm, held_trig, last_sling, last_switch, nose = 0, 0.0, -9.0, -9.0, 0.0
        for k in range(int(seconds * 10)):
            t = k / 10
            nose = 80 * abs(math.sin(t * 0.35))                          # the ring swings round the nose and back
            dist = 150 + 300 * abs(math.cos(t * 0.2))
            if not sloppy:
                if tm == 0 and nose >= 35 and t - last_switch > 0.3:
                    tm, last_switch = 1, t
                elif tm == 1 and nose < 17 and held_trig == 0 and t - last_switch > 0.3:
                    tm, last_switch = 0, t
                if held_trig == 0 and tm == 1 and nose >= 40 and dist >= 200 and t - last_sling > 1.5:
                    held_trig, last_sling = 0.7, t
                elif held_trig > 0 and nose <= 15:
                    held_trig = 0.0
            else:
                held_trig = 0.7 if rng.random() < 0.2 else 0.0
                tm = 1 if rng.random() < 0.5 else 0
            fx, fz = math.cos(math.radians(nose)), math.sin(math.radians(nose))
            # the ring lies straight down +x from the pilot: the forward vector swings nose degrees off it, on the
            # hull's horizontal (up is +y), so the bearing the AI gates on is the nose angle
            rows.append([t, 0, 0, 0, fx, 0, fz, 0, 1, 0, 100, 1, 0, 0, 0, 0, 1, 0, held_trig, 0, 1, 0, 0, 0, 0, tm, dist])
        return {"schema": "cosmic-shore.flight/3", "mode": MODE, "hull": "Stoat", "ended": "race over", "finished": True,
                "raceSeconds": seconds, "raceTarget": 24, "rings": 24, "ringList": [[0, 1000.0, 0, 0, 1, 0, 0, 60.0]],
                "columns": ["t", "x", "y", "z", "fx", "fy", "fz", "ux", "uy", "uz", "speed", "boost", "xSum", "ySum", "xDiff", "yDiff",
                            "throttle", "rings", "lt", "rt", "cx", "cy", "cz", "state", "held", "timeMode", "ringDist"], "samples": rows}

    def stoat_samples(f):
        S = samples_of(f)
        for s_, r in zip(S, f["samples"]):     # one ring that never moves: give each sample its scripted distance
            s_["dist"] = r[-1]
        return S

    R = learn_hull("Stoat", [(f, stoat_samples(f)) for f in [stoat_flight(120 + i) for i in range(3)]])
    # The Stoat is REPORT_ONLY while its ability is made (Yash, 2026-11-10): nothing written, the measure still checked
    assert R["learned"] == {} and R["why"] and R["why"].startswith("report only"), R["why"]
    st = R["proposed"]
    sl, md = st.get("StoatSlingConfig", {}), st.get("StoatModeAction", {})
    assert sl and 38 <= sl["aiSlingMinTurnDegrees"] <= 50 and sl["aiSlingMinDistance"] >= 195 and abs(sl["autopilotHold01"] - 0.7) < 1e-6, st
    # the last held sample, a tenth of a second before the 15 deg let-go: still MEASURED (the report shows it) ...
    assert R["person"]["StoatSlingConfig"]["aiReleaseConeDegrees"] <= 18, R["person"]
    # ... and never written: the trampoline's AI lets go at once and reads no release cone (KIT_SINCE "unread")
    assert "aiReleaseConeDegrees" not in sl, st
    assert md and 34 <= md["autopilotTimeModeDegrees"] <= 40, st
    # Three flights pooled: each restarts its clock, and no gap is measured across two of them (it would be negative and
    # pin the interval to its floor). The pilot above presses at most every 1.5 s, and its gaps are 2 s or more.
    assert sl["aiSlingIntervalSeconds"] >= 1.5, ("a gap across two flights", sl)
    short = [{"t": i / 10, "held": False, "trig": 0.7 if i % 50 < 10 else 0.0, "tm": 1, "fwd": (0, 0, 1), "nose": 40.0,
              "noseYaw": 40.0, "dist": 300.0} for _ in range(3) for i in range(160)]
    assert abs(measure_stoat(short)["StoatSlingConfig"]["aiSlingIntervalSeconds"] - 5.0) < 1e-6, \
        "three 16 s flights pressing every 5 s: 5 s (pooled across flights it was -15)"
    sloppy = learn_hull("Stoat", [(f, stoat_samples(f)) for f in [stoat_flight(120 + i, sloppy=True) for i in range(3)]])
    rs = sloppy["person"].get("StoatSlingConfig", {})   # negative control: a pilot slinging at random does not look like the rule
    assert rs.get("aiReleaseConeDegrees", 0) > 40 and sloppy["proposed"].get("StoatSlingConfig", {}).get("aiSlingMinTurnDegrees", 99) < 35, \
        ("negative control", sloppy["proposed"])
    paths = [p for p, _ in variant_texts("Stoat", st)]
    assert any(p.endswith("StoatSlingConfig_Regatta.asset") for p in paths) and any(p.endswith("StoatModeAction_Regatta.asset") for p in paths), paths
    _, text = variant_texts("Stoat", {"StoatSlingConfig": {"aiSlingMinTurnDegrees": 42.0, "notAField": 3}})[0]
    assert "aiSlingMinTurnDegrees: 42.0" in text and "notAField" not in text and "m_Name: StoatSlingConfig_Regatta" in text

    # Every other hull (POLICY_CLASSES): a press verb measured against the nearest CRYSTAL in a mode without rings. The
    # pilot presses when lined up within 10 deg, stick <= 0.3, 1.2 s+ of runway, at most once per 1.5 s.
    def crystal_flight(rule, seconds=120.0):
        rows, events, crystals, last = [], [], [], -9.0
        for k in range(int(seconds * 10)):
            t = k / 10
            ang = abs(30 * math.sin(t * 0.7)) + rng.random() * 2
            stick = abs(0.8 * math.sin(t * 0.9))
            dist = 150 + 250 * abs(math.cos(t * 0.3))
            speed = 100.0
            cx, cy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            press = (ang <= 10 and stick <= 0.3 and dist / speed >= 1.2 and t - last >= 1.5) if rule == "rule" \
                else (rng.random() < 0.05 and t - last >= 0.3)
            if press:
                events += [[t, 6, 1], [t + 0.1, 6, 0]]
                last = t
            # the crystal lies straight down +x; a far one off to the side is never the nearest
            crystals.append([dist, 0.0, 0.0, 5, -900.0, 900.0, 0.0, 2])
            rows.append([t, 0, 0, 0, 1, 0, 0, 0, 1, 0, speed, 1, stick, 0, 0, 0, 1, 0, 0, 0, cx, cy, 0, 0, 0, 0, -1])
        return {"schema": "cosmic-shore.flight/3", "mode": "SelfTestMode", "hull": "Ghost", "ended": "race over",
                "finished": False, "raceSeconds": 0, "raceTarget": 0, "ringList": [], "buttonEvents": events,
                "crystals": crystals,
                "columns": ["t", "x", "y", "z", "fx", "fy", "fz", "ux", "uy", "uz", "speed", "boost", "xSum", "ySum", "xDiff",
                            "yDiff", "throttle", "rings", "lt", "rt", "cx", "cy", "cz", "state", "held", "m0", "lvT"], "samples": rows}
    pellet = dict(POLICY_CLASSES["PelletBoostAIPolicySO"], input=6, policy="SerpentAIBoostPolicy", why=None)
    HULLS["Ghost"] = pellet
    try:
        fl = [crystal_flight("rule", 120 + i) for i in range(3)]
        R = learn_hull("Ghost", [(f, samples_of(f)) for f in fl])
        g = R["learned"]
        assert g and g["alignDegrees"] <= 10.5 and g["stickBand"] <= 0.31 and g["engageRunwaySeconds"] >= 1.15, R
        assert g["minSecondsBetweenPellets"] >= 1.45, g
        assert completed(fl[0]) and not is_race(fl[0]), "a match without rings that ran out is complete"
        assert completed(dict(fl[0], ended=OLD_RECORDER_LEFT)), "the old recorder called every match left"
        assert not completed(dict(fl[0], ended="left before the end")), "a match the person left is not finished"
        # Matches the person WON teach first: three won rule-flights plus a lost random one learn the rule's numbers.
        wins = [dict(crystal_flight("rule", 120 + i), result={"youWon": True}) for i in range(3)]
        lost = dict(crystal_flight("random", 130), result={"youWon": False})
        gw = learn_hull("Ghost", [(f, samples_of(f)) for f in wins + [lost]])["learned"]
        assert gw and gw["alignDegrees"] <= 10.5, ("a lost match must not teach when three won ones exist", gw)
        rnd = learn_hull("Ghost", [(f, samples_of(f)) for f in [crystal_flight("random", 120 + i) for i in range(3)]])["learned"]
        assert rnd.get("alignDegrees", 0) > g["alignDegrees"] + 5, ("negative control: random presses are not lined up", rnd)
        # The Snap Dash: two throttle edges within the window at TIME 5 are one dash; a slow double press, or below
        # level 5, is none; a triple tap is still one.
        S = [{"t": i / 10, "throttle": v, "held": False, "lvT": lv, "angle": 0, "stick": 0, "runway": 2, "steer": 0}
             for i, (v, lv) in enumerate([(0, 5), (1, 5), (0, 5), (1, 5), (0, 5), (1, 5), (0, 5), (0, 5), (0, 5), (0, 5),
                                          (1, 5), (0, 5), (0, 5), (0, 5), (0, 5), (0, 5), (1, 5),
                                          (0, 3), (1, 3), (0, 3), (1, 3)])]
        eps, _ = verb_episodes({}, S, {"signal": ("doubletap",)})
        assert len(eps) == 1, ("one dash: the triple tap at 0.1-0.5 s; the edges 0.6 s apart and those at TIME 3 are none", len(eps))
    finally:
        del HULLS["Ghost"]
    # A drive the policy switches off in a mode writes nothing there; an existing variant keeps its own fields.
    assert policy_off_in_mode("SparrowAIBoostPolicy", "DogFight") and not policy_off_in_mode("SparrowAIBoostPolicy", "Breakwater")
    import tempfile
    global OUT_DIR
    keep = OUT_DIR
    with tempfile.TemporaryDirectory() as tmp:
        OUT_DIR = tmp
        try:
            open(os.path.join(tmp, "RhinoAIBoostPolicy_SelfTest.asset"), "w").write(
                re.sub(r"(?m)^  cornerSpeed: .*$", "  cornerSpeed: 333",
                       open(os.path.join(POLICY_DIR, "RhinoAIBoostPolicy.asset"), encoding="utf-8").read()))
            _, text = copy_with(os.path.join(POLICY_DIR, "RhinoAIBoostPolicy.asset"), "RhinoAIBoostPolicy_SelfTest", {"alignDegrees": 9.0})
            assert "cornerSpeed: 333" in text and "alignDegrees: 9.0" in text, "a hand-set field in an existing variant survives"
            # An intensity's variant starts from its mode's, so the mode's hand-set field reaches it too; without a
            # mode variant it starts from the base (negative control).
            _, text = copy_with(os.path.join(POLICY_DIR, "RhinoAIBoostPolicy.asset"), "RhinoAIBoostPolicy_SelfTest_I4",
                                {"alignDegrees": 7.0}, fallback="RhinoAIBoostPolicy_SelfTest")
            assert "cornerSpeed: 333" in text and "m_Name: RhinoAIBoostPolicy_SelfTest_I4" in text, text
            _, text = copy_with(os.path.join(POLICY_DIR, "RhinoAIBoostPolicy.asset"), "RhinoAIBoostPolicy_NoMode_I4",
                                {"alignDegrees": 7.0}, fallback="RhinoAIBoostPolicy_NoMode")
            assert "cornerSpeed: 333" not in text and "alignDegrees: 7.0" in text, "no mode variant: the base"
        finally:
            OUT_DIR = keep

    floored = apply_floors("Sparrow", "Breakwater", {"releaseRunwaySeconds": 0.3, "alignDegrees": 20.0})
    assert floored == {"releaseRunwaySeconds": 1.25, "alignDegrees": 20.0}, floored
    assert apply_floors("Sparrow", "Regatta", {"releaseRunwaySeconds": 0.3}) == {"releaseRunwaySeconds": 0.3}

    print("learn_drives_from_flights self-test: OK (Rhino and Dolphin starts / stops recovered, a random pilot rejected; "
          "Dolphin charge 0.80; Manta bands 0.50 / 0.80 recovered; under 3 finished races, unfinished races and AI-held "
          "seconds write nothing; variants keep only their base's fields; the Stoat's sling turn / distance / squeeze / release "
          "and its Time-mode switch angle recovered, a random slinger rejected; a press verb against the nearest crystal "
          "recovered and random presses rejected; the Snap Dash double-tap counted once; a switched-off mode and an "
          "existing variant's own fields respected; an intensity's variant named _I<n> and started from its mode's)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", action="append")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--mode", default="Regatta", help="the GameModes name to learn (default Regatta)")
    a = ap.parse_args()
    global MODE
    MODE = a.mode
    if a.self_test:
        return self_test()
    if a.check:
        return check()
    from learn_from_flights import flights_in_dir, flights_on_branches
    sources = [s for d in a.dir for s in flights_in_dir(d)] if a.dir else flights_on_branches()
    return run(sources, a.write)


if __name__ == "__main__":
    sys.exit(main())
