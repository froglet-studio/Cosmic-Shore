#!/usr/bin/env python3
"""
Author the twelve ALPINE CUSHION flora species in Unity: one PhyllotacticFlora prefab each and its
four canonical element configs (_SO_Assets/Lifeforms/<Species> Flora <Element>.asset).

WHERE THEY CAME FROM: the NCA ecology lab's alpine set (Tools/Compute/flora/alpine/, PR 2602): twelve
cushion plants, mosses and lichens trained as 3D Growing NCAs on procedural voxel targets
(alpine_species.py). Those networks are hidden-48 JAX weights and do not load in the game's
NcaVoxelCore (that README says so), so the GAME versions here are ports of the same twelve SHAPES
into the phyllotactic growth rule, which needs no new code: a species of that family is its prefab's
parameters (Docs/ECOSYSTEM.md, /flora §1; the eight Hesperides species are the precedent,
Tools/ecosim/gen_hesperides_assets.py). Each row below says which feature of the voxel target its
parameters carry.

THE FOUR ELEMENTS follow the phyllotactic family's element contract exactly as the shipped Rosette
states it (/flora §5): Time is the anchor at the species' own leaf and half its grow period; Charge
the same leaf, the base tempo and 0.85x the budget (every prism danger by law); Mass the same leaf
x1.3 slower, 1.2x the budget, shielded (the fleet law sizes and armours it at spawn,
FloraElementalForm); Space half the leaf cross-section, x1.8 slower, 0.7x the budget. None of those
ratios is invented here: they are read off the Rosette's four shipped configs, so if the family's
contract is re-tuned the alpine twelve follow it on the next run.

THE DONOR is the shipped RosetteFlora.prefab (the same donor author_mandelbulb_flora_assets.py uses):
its crystal child, events and component fileIDs are copied verbatim, so a species is a parameter
block, and the FloraPrefab reference's fileID (7514956980722975813, the phyllotactic family's) is
right by construction (/flora §9).

HeartWorldScale is RETIRED in the game (author_lifeform_heart_sizes.py stands down; every heart is
ElementalCrystalSetSO.CrystalWorldScale); the configs quote the Rosette's per-element value so the
serialized field is not silent.

Usage:
    python3 Tools/Build/author_alpine_flora_assets.py            # write
    python3 Tools/Build/author_alpine_flora_assets.py --check    # verify the disk, exit 1 on drift
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assert os.path.isdir(os.path.join(REPO, "Assets")), REPO
PREFABS = os.path.join(REPO, "Assets", "_Prefabs", "FloraAndFauna")
LIFEFORMS = os.path.join(REPO, "Assets", "_SO_Assets", "Lifeforms")
DONOR_PREFAB = os.path.join(PREFABS, "RosetteFlora.prefab")
DONOR_SPECIES = "Rosette"
PHYLLOTACTIC_FILEID = "7514956980722975813"
ELEMENTS = ("Charge", "Mass", "Space", "Time")

# The parameter block, in the donor's order. Each value is range-checked against the C# attribute.
RANGES = {
    "segmentTaper": (0.6, 1.2), "depthTaper": (0.8, 1.1), "prismJitter": (0.0, 0.5),
    "whorlAlternateScale": (0.2, 1.0), "tropism": (0.0, 1.0), "wander": (0.0, 1.0),
    "spreadDegrees": (0.0, 180.0), "gravityDroop": (0.0, 1.0), "spiralTwist": (-40.0, 40.0),
    "branchChance": (0.0, 1.0), "branchAngle": (0.0, 90.0), "whorlFlare": (0.0, 3.0),
    "leafPitchDegrees": (-80.0, 80.0), "terminalWhorlScale": (0.0, 4.0),
}
MIN_ONE = ("initialTips", "maxTips", "maxDepth", "maxTotalSpawnedObjects", "growthsPerTick",
           "maxSpawnsPerFrame", "whorlEvery")


def sp(**kw):
    base = dict(maxSpawnsPerFrame=1, growthsPerTick=3, segmentTaper=1.0, depthTaper=0.98,
                prismJitter=0.18, whorlAlternateScale=0.7, gravityDroop=0.0, spiralTwist=0.0,
                branchStartDepth=99, branchChance=0.0, branchAngle=20.0,
                whorlStartDepth=99, whorlEvery=1, whorlLeaves=0, whorlRadius=3.0, whorlFlare=0.0,
                leafPitchDegrees=0.0, terminalWhorlScale=0.0, growPeriod=1.4, plantPeriod=10,
                plantRadiusFraction=0.6)
    base.update(kw)
    return base


# species -> (one line: which feature of the voxel target the parameters carry, parameters)
SPECIES = {
    "MossCampion": ("a tight hemispherical dome dotted with flowers: many short tips fanned wide, a small whorl "
                    "at every node and a flower crown on each tip", sp(
        initialTips=8, maxTips=16, maxDepth=7, maxTotalSpawnedObjects=180, segmentLength=4.0,
        stemScale=(0.35, 0.35, 0.9), leafScale=(0.8, 0.2, 0.9), tropism=0.2, wander=0.1, spreadDegrees=75,
        branchStartDepth=1, branchChance=0.35, branchAngle=30, whorlStartDepth=1, whorlLeaves=4,
        whorlRadius=3.5, whorlFlare=1.2, leafPitchDegrees=50, terminalWhorlScale=1.6,
        leafSize=(3.2, 3.2, 1.0), growPeriod=1.4)),
    "Saxifrage": ("a mound of small rosettes: five short stalks fanned out, each opening a cupped rosette of "
                  "seven leaves at every node", sp(
        initialTips=5, maxTips=5, maxDepth=5, maxTotalSpawnedObjects=150, segmentLength=6.0,
        stemScale=(0.3, 0.3, 0.9), leafScale=(0.9, 0.16, 1.1), tropism=0.5, wander=0.06, spreadDegrees=55,
        whorlStartDepth=2, whorlLeaves=7, whorlRadius=3.0, whorlFlare=1.2, leafPitchDegrees=64,
        whorlAlternateScale=0.5, terminalWhorlScale=1.0, leafSize=(3.8, 3.8, 1.0), growPeriod=1.5)),
    "Llareta": ("a lumpy noise-displaced dome mat: dense low forking with stubby jittered prisms and no "
                "whorls, wandering in every direction", sp(
        initialTips=10, maxTips=22, maxDepth=6, maxTotalSpawnedObjects=220, segmentLength=5.0,
        segmentTaper=0.95, stemScale=(0.5, 0.5, 0.9), leafScale=(1.0, 1.0, 1.0), depthTaper=0.95,
        prismJitter=0.3, tropism=0.15, wander=0.45, spreadDegrees=80, branchStartDepth=1, branchChance=0.5,
        branchAngle=45, whorlStartDepth=2, whorlEvery=2, whorlLeaves=2, whorlRadius=2.5,
        leafSize=(3.0, 3.0, 1.8), growPeriod=1.2)),
    "Haircap": ("a field of thin stalks with capsules: nine hair-fine upright stalks, a sparse pair of "
                "scales every second node and a capsule on top", sp(
        initialTips=9, maxTips=9, maxDepth=14, maxTotalSpawnedObjects=150, segmentLength=6.0,
        stemScale=(0.18, 0.18, 0.97), leafScale=(0.5, 0.2, 0.8), tropism=0.95, wander=0.05, spreadDegrees=30,
        whorlStartDepth=1, whorlEvery=2, whorlLeaves=3, whorlRadius=2.5, whorlFlare=0.3,
        leafPitchDegrees=30, terminalWhorlScale=0.9, leafSize=(2.2, 2.2, 1.4), growPeriod=0.9)),
    "StarMoss": ("stalks topped with six-armed stars: six bare upright stalks, each ending in one flat "
                 "six-leaf star", sp(
        initialTips=6, maxTips=6, maxDepth=10, maxTotalSpawnedObjects=120, segmentLength=7.0,
        stemScale=(0.22, 0.22, 0.95), leafScale=(0.6, 0.18, 1.2), tropism=0.9, wander=0.05, spreadDegrees=26,
        whorlStartDepth=9, whorlLeaves=6, whorlRadius=6.0, whorlFlare=0.0, leafPitchDegrees=0,
        whorlAlternateScale=1.0, terminalWhorlScale=2.2, leafSize=(2.4, 2.4, 1.2), growPeriod=1.0)),
    "PixieCup": ("goblet stalks: four upright stalks, each flaring into a cup of nine leaves pitched "
                 "steeply up", sp(
        initialTips=4, maxTips=4, maxDepth=7, maxTotalSpawnedObjects=110, segmentLength=6.0,
        stemScale=(0.3, 0.3, 0.95), leafScale=(0.7, 0.18, 1.0), tropism=0.95, wander=0.04, spreadDegrees=22,
        whorlStartDepth=6, whorlLeaves=9, whorlRadius=3.3, whorlFlare=1.2, leafPitchDegrees=55,
        whorlAlternateScale=0.9, terminalWhorlScale=1.6, leafSize=(3.0, 3.0, 1.3), growPeriod=1.2)),
    "MapLichen": ("a thin crust spreading over a boulder: tips run out sideways, fork often and lay broad "
                  "flat plates, so the plant is a sheet rather than a mound", sp(
        initialTips=6, maxTips=18, maxDepth=9, maxTotalSpawnedObjects=200, segmentLength=6.0,
        stemScale=(0.4, 0.1, 0.9), leafScale=(1.2, 0.12, 1.2), prismJitter=0.22, tropism=0.0, wander=0.3,
        spreadDegrees=88, branchStartDepth=1, branchChance=0.45, branchAngle=50, whorlStartDepth=1,
        whorlEvery=2, whorlLeaves=3, whorlRadius=4.0, leafPitchDegrees=0, leafSize=(4.0, 4.0, 0.8),
        growPeriod=1.3)),
    "BeardLichen": ("hanging strands from a twig: one short twig that forks into long thin strands, every "
                    "one drooping away from the growth axis", sp(
        initialTips=1, maxTips=9, maxDepth=22, maxTotalSpawnedObjects=170, segmentLength=7.5,
        stemScale=(0.16, 0.16, 0.97), leafScale=(0.5, 0.2, 0.9), tropism=0.3, wander=0.2, spreadDegrees=20,
        gravityDroop=0.8, spiralTwist=6, branchStartDepth=2, branchChance=0.4, branchAngle=40,
        leafSize=(2.0, 2.0, 1.0), growPeriod=0.8)),
    "ReindeerLichen": ("a recursive branching cushion: five stems that fork and fork again at narrow angles, "
                       "tapering every generation", sp(
        initialTips=5, maxTips=24, maxDepth=12, maxTotalSpawnedObjects=240, segmentLength=6.0,
        segmentTaper=0.92, stemScale=(0.3, 0.3, 0.92), leafScale=(0.6, 0.6, 0.9), depthTaper=0.93,
        tropism=0.55, wander=0.15, spreadDegrees=30, branchStartDepth=1, branchChance=0.6, branchAngle=28,
        leafSize=(2.6, 2.6, 1.2), growPeriod=1.0)),
    "RockJasmine": ("a phyllotaxis dome of florets: nine short shoots fanned into a dome, a small whorl at every "
                    "node turned by a near golden twist and a floret crown on every shoot", sp(
        initialTips=9, maxTips=9, maxDepth=4, maxTotalSpawnedObjects=90, segmentLength=4.0,
        stemScale=(0.35, 0.35, 0.9), leafScale=(0.8, 0.2, 1.0), tropism=0.3, wander=0.04, spreadDegrees=65,
        spiralTwist=37, whorlStartDepth=1, whorlLeaves=3, whorlRadius=2.6, whorlFlare=0.6,
        leafPitchDegrees=45, whorlAlternateScale=0.9, terminalWhorlScale=1.6,
        leafSize=(3.0, 3.0, 1.0), growPeriod=1.4)),
    "RockTripe": ("a wavy leathery disc on a stub: a stub of three segments carrying one wide disc of "
                  "seven broad jittered blades held almost flat", sp(
        initialTips=1, maxTips=1, maxDepth=3, maxTotalSpawnedObjects=60, segmentLength=5.0,
        stemScale=(0.5, 0.5, 0.9), leafScale=(1.0, 0.14, 1.3), prismJitter=0.3, tropism=1.0, wander=0.02,
        spreadDegrees=0, whorlStartDepth=2, whorlLeaves=7, whorlRadius=4.7, whorlFlare=0.2,
        leafPitchDegrees=-8, whorlAlternateScale=1.0, terminalWhorlScale=1.0, leafSize=(5.0, 5.0, 1.0),
        growPeriod=1.6)),
    "GlacierMouse": ("a free-rolling moss ball: fourteen tips thrown out on every side of its axis, "
                     "wandering and wearing small whorls, so the plant is a fuzzy puff", sp(
        initialTips=14, maxTips=14, maxDepth=6, maxTotalSpawnedObjects=200, segmentLength=5.0,
        stemScale=(0.4, 0.4, 0.9), leafScale=(0.7, 0.3, 0.8), prismJitter=0.25, tropism=0.0, wander=0.35,
        spreadDegrees=70, whorlStartDepth=1, whorlLeaves=3, whorlRadius=3.0,
        whorlFlare=1.0, leafPitchDegrees=40, leafSize=(2.8, 2.8, 1.4), growPeriod=1.1)),
}

PARAM_ORDER = ("initialTips", "maxTips", "maxDepth", "maxTotalSpawnedObjects", "growthsPerTick",
               "maxSpawnsPerFrame", "segmentLength", "segmentTaper", "stemScale", "leafScale", "depthTaper",
               "prismJitter", "whorlAlternateScale", "tropism", "wander", "spreadDegrees", "gravityDroop",
               "spiralTwist", "branchStartDepth", "branchChance", "branchAngle", "whorlStartDepth",
               "whorlEvery", "whorlLeaves", "whorlRadius", "whorlFlare", "leafPitchDegrees",
               "terminalWhorlScale")
# How the first shoots stand (PhyllotacticFlora.ShootLayout). The donor predates them, so a species that sets one gets
# the lines added; every other prefab keeps the C# defaults (a cone) and its bytes.
OPTIONAL = ("shootLayout", "rootStandoff", "terminalWhorlInPlane", "curlDegrees", "leafArrangement", "whorlBelly",
            "holdsForm", "layoutStretch")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def guid(name):
    return hashlib.md5(f"cosmicshore/alpine-flora/{name}".encode()).hexdigest()


def fmt(v):
    if isinstance(v, tuple):
        return "{x: %g, y: %g, z: %g}" % v
    return "%g" % v


# PrismScaleAnimator clamps every axis to [0.5, 10] (/flora 9); FloraElementalForm.ReachScale grows the segment and
# the whorl radius by up to x1.35 (Space) on top of what is authored. A leaf longer than ceiling / reach is trimmed
# and floats at the end of an invisible stem.
PRISM_CEILING = 10.0
MAX_REACH = 1.35


def max_leaf_length(s):
    longest = 0.0
    for d in range(1, s["maxDepth"] + 1):
        t = min(1.0, d / s["maxDepth"])
        whorl = s["whorlLeaves"] > 0 and d >= s["whorlStartDepth"] and (d - s["whorlStartDepth"]) % s["whorlEvery"] == 0
        size = 1.0 if whorl else (s["terminalWhorlScale"] if d == s["maxDepth"] and s["whorlLeaves"] > 0 else 0.0)
        longest = max(longest, s["whorlRadius"] * (1 + s["whorlFlare"] * t) * size * s["leafScale"][2])
    return longest


def validate(species=None, guid_fn=None):
    """Range, ceiling and ownership checks. author_lab_flora_assets.py runs them on its own table and guid."""
    species, guid_fn = species or SPECIES, guid_fn or guid
    problems = []
    for name, (_, s) in species.items():
        for k in PARAM_ORDER:
            if k not in s:
                problems.append(f"{name}: no {k}")
        for k, (lo, hi) in RANGES.items():
            if not lo <= s[k] <= hi:
                problems.append(f"{name}: {k} {s[k]} outside the C# Range({lo}, {hi})")
        for k in MIN_ONE:
            if s[k] < 1:
                problems.append(f"{name}: {k} {s[k]} under Min(1)")
        longest = max_leaf_length(s)
        if longest > PRISM_CEILING / MAX_REACH:
            problems.append(f"{name}: a leaf reaches {longest:.1f} u; with the Mass/Space reach (x{MAX_REACH}) it passes "
                            f"the prism animator's {PRISM_CEILING:g} u ceiling and floats off its node")
        stem = s["segmentLength"] * s["stemScale"][2]
        if stem > PRISM_CEILING / MAX_REACH:
            problems.append(f"{name}: a stem prism is {stem:.1f} u, over the ceiling with the reach")
        if os.path.exists(os.path.join(PREFABS, f"{name}Flora.prefab")) and \
                guid_fn(f"{name}Flora.prefab") not in read(os.path.join(PREFABS, f"{name}Flora.prefab.meta")):
            problems.append(f"{name}Flora.prefab exists and is not this tool's")
    return problems


# ── The donor's element contract, READ ──────────────────────────────────────

def donor_config(element):
    return read(os.path.join(LIFEFORMS, f"{DONOR_SPECIES} Flora {element}.asset"))


def num(text, key):
    m = re.search(rf"^ +{key}: ([-\d.eE+]+)$", text, re.M)
    if not m:
        raise SystemExit(f"donor config: no {key}")
    return float(m.group(1))


def leaf(text):
    m = re.search(r"^    LeafSize: \{x: ([-\d.]+), y: ([-\d.]+), z: ([-\d.]+)\}", text, re.M)
    return tuple(float(g) for g in m.groups())


def element_contract():
    """element -> ratios against the donor's own Time anchor and prefab base, read off its four configs."""
    prefab = read(DONOR_PREFAB)
    base_leaf = leaf("    LeafSize: " + re.search(r"^  leafSize: (\{.*\})$", prefab, re.M).group(1))
    base_grow = num(prefab, "growPeriod")
    base_budget = num(prefab, "maxTotalSpawnedObjects")
    out = {}
    for e in ELEMENTS:
        t = donor_config(e)
        lf = leaf(t)
        budget = num(t, "MaxTotalSpawnedObjects")
        out[e] = dict(
            leaf=(lf[0] / base_leaf[0], lf[1] / base_leaf[1]),
            grow=num(t, "GrowPeriod") / base_grow,
            budget=budget / base_budget,
            quota=num(t, "GrowthPerOffspring") / budget,
            shield=num(t, "ShieldPeriod"),
            heart=num(t, "HeartWorldScale"),
            element=int(num(t, "Element")),
        )
    return out


# ── Emission ─────────────────────────────────────────────────────────────────

def prefab_text(name, s):
    text = read(DONOR_PREFAB)
    text = text.replace("m_Name: RosetteFlora", f"m_Name: {name}Flora", 1)
    # Two lines the donor still carries that name nothing in the game (check_generated_assets.py): Flora has no
    # `gameData` field any more, and Crystal no `inactiveCrystalMaterial`. A copy does not inherit them.
    text, n1 = re.subn(r"^  gameData: .*\n", "", text, count=1, flags=re.M)
    text, n2 = re.subn(r"^    - target: \{fileID: \d+, guid: [0-9a-f]{32},\n +type: 3\}\n +propertyPath: inactiveCrystalMaterial\n"
                       r" +value:.*\n +objectReference: .*\n", "", text, count=1, flags=re.M)
    if (n1, n2) != (1, 1):
        raise SystemExit("donor prefab: the dead gameData / inactiveCrystalMaterial lines moved - read the donor again")
    fields = dict(s)
    fields["leafSize"] = s["leafSize"]
    fields["growPeriod"] = s["growPeriod"]
    fields["PlantPeriod"] = s["plantPeriod"]
    fields["plantRadiusCellFraction"] = s["plantRadiusFraction"]
    for k in ("leafSize", "growPeriod", "PlantPeriod", "plantRadiusCellFraction") + PARAM_ORDER:
        pat = re.compile(rf"^(  {k}: ).*$", re.M)
        if len(pat.findall(text)) != 1:
            raise SystemExit(f"donor prefab: '{k}' is not on exactly one line - the donor moved")
        text = pat.sub(lambda m, v=fields[k]: m.group(1) + fmt(v), text)
    extra = "".join(f"\n  {k}: {fmt(s[k])}" for k in OPTIONAL if k in s)
    return re.sub(r"^  terminalWhorlScale: .*$", lambda m: m.group(0) + extra, text, count=1, flags=re.M)


def config_text(name, element, s, c, guid_fn=None):
    """The donor's own config for this element with the species' prefab, leaf, tempo and budget."""
    guid_fn = guid_fn or guid
    text = donor_config(element)
    ce = c[element]
    lf = (round(s["leafSize"][0] * ce["leaf"][0], 3), round(s["leafSize"][1] * ce["leaf"][1], 3), s["leafSize"][2])
    budget = int(s["maxTotalSpawnedObjects"] * ce["budget"])
    subs = {
        r"^  m_Name: .*$": f"  m_Name: {name} Flora {element}",
        r"^  FloraPrefab: .*$": f"  FloraPrefab: {{fileID: {PHYLLOTACTIC_FILEID}, guid: {guid_fn(name + 'Flora.prefab')}, type: 3}}",
        r"^  GrowthPerOffspring: .*$": f"  GrowthPerOffspring: {max(1, round(budget * ce['quota']))}",
        r"^    LeafSize: .*$": "    LeafSize: " + fmt(lf),
        r"^    GrowPeriod: .*$": f"    GrowPeriod: {round(s['growPeriod'] * ce['grow'], 3):g}",
        r"^    MaxTotalSpawnedObjects: .*$": f"    MaxTotalSpawnedObjects: {budget}",
        r"^    PlantRadiusCellFraction: .*$": f"    PlantRadiusCellFraction: {s['plantRadiusFraction']:g}",
    }
    for pat, rep in subs.items():
        text, n = re.subn(pat, rep, text, count=1, flags=re.M)
        if n != 1:
            raise SystemExit(f"donor config {element}: no line for {pat}")
    return text


PREFAB_META = """fileFormatVersion: 2
guid: %s
PrefabImporter:
  externalObjects: {}
  userData:
  assetBundleName:
  assetBundleVariant:
"""

ASSET_META = """fileFormatVersion: 2
guid: %s
NativeFormatImporter:
  externalObjects: {}
  mainObjectFileID: 11400000
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def emit(species=None, guid_fn=None):
    """path -> text, every file this tool owns (or, given a table and guid, every file that table's tool owns)."""
    species, guid_fn = species or SPECIES, guid_fn or guid
    c = element_contract()
    out = {}
    for name, (_, s) in species.items():
        p = os.path.join(PREFABS, f"{name}Flora.prefab")
        out[p] = prefab_text(name, s)
        out[p + ".meta"] = PREFAB_META % guid_fn(f"{name}Flora.prefab")
        for e in ELEMENTS:
            a = os.path.join(LIFEFORMS, f"{name} Flora {e}.asset")
            out[a] = config_text(name, e, s, c, guid_fn)
            out[a + ".meta"] = ASSET_META % guid_fn(f"{name} Flora {e}.asset")
    return out


def config_guid(name, element):
    """For the cell generators that quote these configs."""
    return guid(f"{name} Flora {element}.asset")


def report():
    c = element_contract()
    print("alpine flora: 12 PhyllotacticFlora species, donor RosetteFlora.prefab")
    print("  element contract read off the Rosette's configs:")
    for e in ELEMENTS:
        ce = c[e]
        print(f"    {e:<7} leaf x{ce['leaf'][0]:.2f}  grow x{ce['grow']:.2f}  budget x{ce['budget']:.2f}  "
              f"shield {ce['shield']:g}")
    print("  species          tips  depth  budget(T/C/M/S)      leaf")
    for name, (_, s) in SPECIES.items():
        b = [int(s["maxTotalSpawnedObjects"] * c[e]["budget"]) for e in ("Time", "Charge", "Mass", "Space")]
        print(f"    {name:<15} {s['initialTips']:>3}-{s['maxTips']:<3} {s['maxDepth']:>4}  "
              f"{'/'.join(map(str, b)):<18}  {fmt(s['leafSize'])}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    problems = validate()
    if problems:
        print("FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    report()
    files = emit()
    if args.check:
        drift = [p for p, t in files.items() if not os.path.exists(p) or read(p) != t]
        if drift:
            print("\nFAIL - differs from what this tool authors:")
            for p in drift:
                print("  - " + os.path.relpath(p, REPO))
            return 1
        print(f"\nOK - {len(files)} files match")
        return 0
    for p, t in files.items():
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(t)
    print(f"\nwrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
