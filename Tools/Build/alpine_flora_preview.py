#!/usr/bin/env python3
"""
A contact sheet of the twelve alpine flora species (author_alpine_flora_assets.py), grown by a Python
transcription of PhyllotacticFlora's walk (SeedTips, DecideStep, DecideWhorl, Execute's fork) in its
preview frame: axis up, local claims instead of the spatial index, a decided node a tip at once - the
same three substitutions PhyllotacticFlora.TryPreviewGrowth makes. Prism lengths are clamped to the
prism animator's [0.5, 10] like the game, so a leaf that would float shows floating.

It is a LOOK, not a gate: the game's own preview is the C# one, and only the editor shows the plant.

    python3 Tools/Build/alpine_flora_preview.py OUT.png [--element Time|Charge|Mass|Space]
"""
from __future__ import annotations

import argparse
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_alpine_flora_assets as A  # noqa: E402

GOLDEN = 2.39996323
CLAIM_FRACTION = 0.4
# FloraElementalForm.ReachScale for the phyllotactic family: Space reaches volume^(-1/3) = x1.35 and Mass is
# the Time plant grown whole by x1.2786 (Docs/ECOSYSTEM.md 65, /flora 5).
REACH = {"Time": 1.0, "Charge": 1.0, "Mass": 1.2786, "Space": 1.35}
LEAF_LAW = {"Time": 1.0, "Charge": 1.0, "Mass": 1.2786, "Space": 1.0}


def norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def rot(v, axis, deg):
    """Rodrigues rotation of v about a unit axis, degrees (Quaternion.AngleAxis(deg, axis) * v)."""
    k = norm(np.asarray(axis, float))
    t = math.radians(deg)
    return v * math.cos(t) + np.cross(k, v) * math.sin(t) + k * np.dot(k, v) * (1 - math.cos(t))


def on_sphere(rng):
    while True:
        p = np.array([rng.uniform(-1, 1) for _ in range(3)])
        if 0.01 < np.dot(p, p) <= 1:
            return p / np.linalg.norm(p) * rng.random() ** (1 / 3)


CONE, FAN, BALL, DOME = 0, 1, 2, 3          # PhyllotacticFlora.ShootLayout


SPIRAL, ACROSS, IN_PLANE = 0, 1, 2  # PhyllotacticFlora.LeafArrangement


def grow(s, leaf, seed=7, reach=1.0, ups=None, scale=1.0):
    """The plant's prisms as (centre, long axis, size, role). `ups`, when a list, receives each prism's local y.
    `scale` is FloraVariantTuning.PlantScale: the plant is grown at that size, because the 1.5 u floor on a claimed site
    does not scale with it, so a big plant keeps more leaves than a small one enlarged."""
    ups = [] if ups is None else ups
    rng = random.Random(seed)
    axis = np.array([0.0, 1.0, 0.0])
    seg = s["segmentLength"] * reach * scale
    wr = s["whorlRadius"] * reach * scale
    prisms, claims, tips = [], [], []

    def jit():
        return 1 + rng.uniform(-1, 1) * s["prismJitter"] if s["prismJitter"] > 0 else 1.0

    def clamp(v):
        return [min(10.0 if scale == 1.0 else math.inf, max(0.5, c)) for c in v]

    def stem_scale(depth, length):
        t, j = s["depthTaper"] ** depth * scale, jit()
        return clamp([leaf[0] * s["stemScale"][0] * t * j, leaf[1] * s["stemScale"][1] * t * j,
                      length * s["stemScale"][2] * j])

    def leaf_scale(depth, r):
        t, j = s["depthTaper"] ** depth * scale, jit()
        return clamp([leaf[0] * s["leafScale"][0] * t * j, leaf[1] * s["leafScale"][1] * t * j, r * s["leafScale"][2] * j])

    def claim(p, spacing):
        r = max(1.5, CLAIM_FRACTION * spacing)
        for q, rq in claims:
            if np.linalg.norm(p - q) < max(r, rq):
                return False
        claims.append((p, r))
        return True

    basis = norm(np.cross(axis, np.array([1.0, 0, 0])))
    layout, stand = int(s.get("shootLayout", CONE)), s.get("rootStandoff", 0.0) * reach * scale
    n = s["initialTips"]
    for i in range(n):                      # PhyllotacticFlora.SeatShoot
        roll = i * GOLDEN
        tilt = rot(basis, axis, math.degrees(roll))
        if layout == CONE:
            heading, lies = rot(axis, tilt, s["spreadDegrees"]), axis
            root = axis * 3.0 + (tilt * seg * 0.28 if n > 1 else 0)
        elif layout == FAN:
            heading = lies = norm(rot(axis, basis, ((i / (n - 1) * 2 - 1) if n > 1 else 0) * s["spreadDegrees"]))
            root = heading * max(stand, 3.0)
        else:
            rim = math.cos(math.radians(s["spreadDegrees"])) if layout == DOME else -1.0
            up = 1 - (1 - rim) * (i + 0.5) / n
            heading = lies = norm(axis * up + tilt * math.sqrt(max(0.0, 1 - up * up)))
            root = heading * max(stand, 3.0)
            root = root + axis * np.dot(root, axis) * (s.get("layoutStretch", 1.0) - 1)
        prisms.append((root, lies, stem_scale(0, seg * 0.55), "stem"))
        ups.append(basis)
        face = basis if layout == FAN else tilt if layout == CONE else norm(np.cross(axis, tilt))    # ShootFace
        tips.append(dict(pos=root, heading=norm(heading), depth=0, roll=roll, face=face))

    curl, belly, pairs = s.get("curlDegrees", 0.0), s.get("whorlBelly", 0.0), int(s.get("leafArrangement", SPIRAL))
    budget = s["maxTotalSpawnedObjects"]
    guard = 0
    while tips and len(prisms) < budget and guard < 20000:
        guard += 1
        tip = tips.pop(0)
        if tip["depth"] >= s["maxDepth"]:
            continue
        length = seg * s["segmentTaper"] ** tip["depth"]
        h = norm(tip["heading"] * (1 - s["tropism"] * 0.3) + axis * s["tropism"] * 0.3)
        if curl:
            h = rot(h, tip["face"], curl * ((tip["depth"] + 1) / s["maxDepth"]) ** 2)
        if s["wander"] > 0:
            h = h + on_sphere(rng) * s["wander"]
        if s["gravityDroop"] > 0:
            h = h - axis * s["gravityDroop"]
        h = norm(h) if np.dot(h, h) > 1e-4 else axis
        pos = tip["pos"] + h * length
        if not claim(pos, length):
            if s.get("holdsForm"):              # a figure's shoot waits, and nothing here would free the site
                continue
            tip["heading"] = norm(h + on_sphere(rng) * 0.6)
            tip["refused"] = tip.get("refused", 0) + 1          # PhyllotacticFlora.PreviewRefusals
            if tip["refused"] < 200 and len(tips) < s["maxTips"]:
                tips.append(tip)
            continue
        depth = tip["depth"] + 1
        prisms.append((pos, h, stem_scale(depth, length), "stem"))
        ups.append(axis)
        at_tip = depth >= s["maxDepth"]
        whorl = s["whorlLeaves"] > 0 and depth >= s["whorlStartDepth"] and (depth - s["whorlStartDepth"]) % s["whorlEvery"] == 0
        size = 1.0 if whorl else (s["terminalWhorlScale"] if (s["whorlLeaves"] > 0 and at_tip and s["terminalWhorlScale"] > 0) else 0)
        if size > 0:
            t = min(1.0, depth / s["maxDepth"])
            vane = math.sin(math.pi * 0.95 * t ** 0.7)
            radius = wr * (1 + s["whorlFlare"] * t) * (1 + (vane - 1) * belly) * size
            stalk = h
            if not whorl and layout == FAN and s.get("terminalWhorlInPlane"):
                h = basis                   # PhyllotacticFlora.BloomFacing: the bloom faces the way the fan does
            b = norm(np.cross(h, np.array([1.0, 0, 0]) if abs(np.dot(h, axis)) > 0.95 else axis))
            for i in range(s["whorlLeaves"]):
                if pairs == SPIRAL:
                    out = rot(b, h, math.degrees(tip["roll"] + i * GOLDEN))
                else:
                    out = (tip["face"] if pairs == ACROSS else np.cross(tip["face"], h)) * (1 if i % 2 == 0 else -1)
                hinge = np.cross(out, h)
                if np.dot(hinge, hinge) > 1e-4:
                    out = rot(out, hinge, -s["leafPitchDegrees"])
                out = norm(out)
                alt = s["whorlAlternateScale"]
                r = radius * ((1 if i % 2 == 0 else alt) if pairs == SPIRAL else alt ** (i // 2))
                start = 0 if pairs == SPIRAL else sum(radius * alt ** j for j in range(i // 2))
                sc = leaf_scale(depth, r)
                lp = pos + out * (start + r * s["leafScale"][2] * 0.5)      # the order's offset is the UNclamped half-length
                if claim(lp, sc[0]):
                    prisms.append((lp, out, sc, "leaf"))
                    ups.append(h)
            h = stalk
        nxt = dict(pos=pos, heading=h, depth=depth, roll=tip["roll"] + GOLDEN + math.radians(s["spiralTwist"]), face=tip["face"])
        if len(tips) < s["maxTips"]:
            tips.append(nxt)
        if depth >= s["branchStartDepth"] and len(tips) < s["maxTips"] and rng.random() < s["branchChance"]:
            ax = np.cross(h, axis)
            if np.dot(ax, ax) < 1e-4:
                ax = np.cross(h, np.array([1.0, 0, 0]))
            f = rot(rot(h, h, rng.uniform(0, 360)), ax, s["branchAngle"])
            tips.append(dict(pos=pos, heading=norm(f), depth=depth, roll=tip["roll"] + GOLDEN * 0.5, face=tip["face"]))
    return prisms[:budget]


def floating(prisms, s, leaf):
    """Leaves whose clamped prism no longer reaches back to their node (the 10 u ceiling)."""
    return sum(1 for _, _, sc, kind in prisms if kind == "leaf" and sc[2] >= 10.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--element", default="Time")
    args = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = A.element_contract()[args.element]
    names = list(A.SPECIES)
    fig, axes = plt.subplots(len(names) // 4, 8, figsize=(24, 9), facecolor="#0b0d14")
    for idx, name in enumerate(names):
        s = A.SPECIES[name][1]
        leaf = (s["leafSize"][0] * c["leaf"][0] * LEAF_LAW[args.element], s["leafSize"][1] * c["leaf"][1] * LEAF_LAW[args.element])
        s2 = dict(s, maxTotalSpawnedObjects=int(s["maxTotalSpawnedObjects"] * c["budget"]))
        prisms = grow(s2, leaf, reach=REACH[args.element])
        for v, (u, w) in enumerate(((0, 1), (0, 2))):
            ax = axes[idx // 4][(idx % 4) * 2 + v]
            ax.set_facecolor("#0b0d14")
            for p, d, sc, kind in prisms:
                a, b = p - d * sc[2] / 2, p + d * sc[2] / 2
                ax.plot([a[u], b[u]], [a[w], b[w]], color="#7fd6ff" if kind == "stem" else "#9cf59a",
                        lw=max(0.6, sc[0] * 0.7), alpha=0.85, solid_capstyle="butt")
            ax.set_aspect("equal")
            ax.axis("off")
            if v == 0:
                ax.set_title(f"{name} {args.element}  {len(prisms)} prisms", color="w", fontsize=9, loc="left")
    plt.tight_layout()
    plt.savefig(args.out, dpi=80, facecolor="#0b0d14")
    print(args.out)


if __name__ == "__main__":
    main()
