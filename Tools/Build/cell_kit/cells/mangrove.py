"""One creek winds round the whole core like the seam of a tennis ball, and mangroves stand along both banks on stilts.

A mangrove is held up by arches: roots leave the trunk well above the mud, leap out and come down, and fork before they
land. The banks bristle with breathing roots. The trees lean over the water, so the creek is roofed where they meet.
"""
import math

import numpy as np

import detail as D
import world as W
import wood as T

KEY = "mangrove"
SEED = 61
NAME = "Mangrove Creek"
DESCRIPTION = "One creek winds round the whole core between trees that stand on arches. Follow the water low, or cut the bends by diving through the stilts."
ORIGIN = {
    "maker": "living plants that drop new roots from their own limbs, along a channel kept open by whatever swims through it",
    "today": "flora root once, at one site; passing vessels and grazers eat a lane through what grows in their way",
    "needs": "a plant that may root again wherever a limb meets ground, each root feeding the whole, so one bitten foot does not fell it",
}
A0, BEND = 0.86, 0.46


def creek(t):
    """The seam: a closed curve that visits every side of the sphere."""
    a = t * math.tau
    x = A0 * math.cos(a) + (1 - A0) * math.cos(3 * a)
    y = A0 * math.sin(a) - (1 - A0) * math.sin(3 * a)
    return W.unit([x, y, 2 * math.sqrt(A0 * (1 - A0)) * math.sin(2 * a)])


C = np.array([creek(t) for t in np.linspace(0, 1, 721)])
SEG = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]


def along(s):
    """(direction, travel, bank) at a share s of the creek's length."""
    q = (s % 1.0) * SEG[-1]
    p = W.unit([np.interp(q, SEG, C[:, i]) for i in range(3)])
    n = W.unit([np.interp((q + 0.02) % SEG[-1], SEG, C[:, i]) for i in range(3)])
    go = W.unit(n - p * np.dot(n, p))
    return p, go, np.cross(p, go)


def tree(w, s, m, k, dom, rng):
    p, go, bank = along(s)
    d = W.unit(p + bank * m * 0.46)
    over = W.unit(-bank * m - d * np.dot(-bank * m, d))
    hip = T.FLOOR + (190, 235, 165)[k % 3]
    top = hip + 150
    path = [d * (hip - 14 + (top - hip) * t) + over * 58 * t * t for t in np.linspace(0, 1, 9)]
    w.part = "trunk"
    r = 17.0
    T.stem(w, path, lambda t: r * (1.15 - 0.4 * t + 0.5 * math.exp(-t / 0.15)), 7, 32, lambda q, i: W.BLUE if i == q % 7 else dom, thick=5, twist=1.1)
    w.part = "stilt"
    for ring, (n, out, z0, thick) in enumerate(((8, 158, 14, 10), (4, 78, -10, 9))):
        for j in range(n):
            a = (j + 0.5 * ring) * math.tau / n + k * 0.7 + rng.uniform(-0.18, 0.18)
            R = out * rng.uniform(0.82, 1.15)
            z = z0 + 26 * (j % 3)

            def arch(x, a=a, R=R, z=z, fork=0.0):
                b = a + fork * max(0.0, x - 0.45) ** 1.3
                h = (hip + z) * (1 - x) + (T.FLOOR + 6) * x + 74 * R / 158 * math.sin(math.pi * x ** 0.7)
                return W.unit(d * T.FLOOR + T.round_about(d, b) * (r * 1.1 + R * x ** 0.62) * T.FLOOR / (T.FLOOR + 90 * (1 - x))) * h
            w.rod([arch(x) for x in np.linspace(0, 1, 16)], thick, thick * 0.8, 27, dom, normal=W.unit, taper=lambda x: 1.15 - 0.5 * x)
            for f in ((1.5 if j % 2 else -1.5,) if ring == 0 else ()):
                w.rod([arch(x, fork=f) for x in np.linspace(0.56, 1, 9)], thick * 0.62, thick * 0.55, 22, dom, normal=W.unit, taper=lambda x: 1.05 - 0.4 * x)
            if ring == 0 and j % 2 == 0:
                q = arch(0.40)
                w.sow(q + W.unit(q) * 9, W.unit(q), W.CLIMB)
    crown = path[-1]
    g0 = W.unit(d + over * 0.4)
    s0, t0 = W.tangent_pair(g0)
    n = 74
    rr, aa = 235 * np.sqrt(rng.uniform(0.02, 1, n)), rng.uniform(0, math.tau, n)
    goals = crown + over * 46 + (s0 * np.cos(aa)[:, None] + t0 * np.sin(aa)[:, None]) * rr[:, None] + g0 * (125 - 55 * (rr / 235) ** 2)[:, None]
    g = T.reach(rng, [path[-2], crown], goals, 32, kill=0.9, hold=0.25)
    w.part = "bough"
    T.limbs(w, g, lambda q: 3.8 + 2.3 * q ** 0.52, dom)
    w.part = "leaf"
    for j, (q, v) in enumerate(T.ends(g)):
        for x in range(4):
            o = T.round_about(d, x * math.tau / 4 + j)
            T.leaf(w, q + v * 5 + o * 15 + d * 4 * (x % 2), W.unit(o + d * 0.55), d, 40, 25, dom, fold=0.35, thick=8)
        if j % 6 == 2:
            w.sow(q + d * 9, d, W.LEDGE)
        if j % 6 == 5:                                         # a seed that sprouted on the tree, about to drop like a dart
            w.part = "dart"
            w.plate(q - d * 26, o, d, (5, 5, 40), W.BLUE)
            w.part = "leaf"


def banks(w, rng):
    """Breathing roots: rows of spikes that stand out of the mud on both sides of the water."""
    w.part = "breath"
    n = 250
    for k in range(n):
        p, go, bank = along((k + 0.5) / n)
        for m in (-1, 1):
            for row in range(2):
                x = m * (74 + 30 * row + rng.uniform(-9, 9))
                d = W.unit(p * T.FLOOR + bank * x + go * rng.uniform(-6, 6))
                h = rng.uniform(22, 58) * (1 - 0.25 * row)
                w.plate(d * (T.FLOOR + 6 + h / 2), bank, d, (10, 8, h), W.TEAMS[(k * 6 // n + row) % 3] if k % 5 else W.BLUE)
        if k % 4 == 0:
            q = W.unit(p * T.FLOOR + bank * (138 if k % 8 else -138))
            w.sow(q * (T.FLOOR + 2), q, W.BED)
        if k % 9 == 4:
            q = W.unit(p * T.FLOOR + bank * 26 * math.sin(k))
            w.sow(q * (T.FLOOR + 2), q, W.WATER)


def water(w):
    """The current, drawn as the lines a slow stream carries: five threads that cross the bed from side to side."""
    w.part = "water"
    for j in range(5):
        line = []
        for t in np.linspace(0, 1, 400):
            p, _go, bank = along(t)
            line.append(W.unit(p * T.FLOOR + bank * ((j - 2) * 21 + 9 * math.sin(math.tau * 14 * t + j * 1.3))) * (T.FLOOR + 7))
        p = W.resample(line, 30)
        for k in range(len(p) - 1):
            if (k + 3 * j) % 7 < 5:
                w.plate((p[k] + p[k + 1]) / 2, p[k], p[k + 1] - p[k], (5.5, 2.5, 26), W.BLUE)


COUNT, TIMBER = 9, W.GOLD


def build(w):
    for k in range(COUNT * 2):
        m = 1 if k % 2 else -1
        tree(w, (k / 2 + 0.25 * (m > 0) * 2) / COUNT, m, k, (W.JADE, W.RUBY)[k // 2 % 2], w.rng)
    water(w)
    banks(w, w.rng)
    D.paint(w, trunk=TIMBER, stilt=TIMBER, breath=W.RUBY)       # by part: in three teams of trees the arches were lost in each other


P0, G0, B0 = along(0.06)
P1, _g, _b = along(0.12)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "creek": {"pos": (P0 * 520).tolist(), "target": (P1 * 500).tolist(), "fov": 90},
    "stilts": {"pos": (W.unit(P0 + B0 * .75 - G0 * .3) * 570).tolist(), "target": (W.unit(P0 + B0 * .4 + G0 * .35) * 580).tolist(), "fov": 84},
    "above": {"pos": (W.unit(P0 - G0 * .3) * 1120).tolist(), "target": (P1 * 500).tolist(), "fov": 78},
}
PARTS = {"nucleus": "Crabs", "membrane": "Crocodiles", "cytoplasm": ("Glowflies", "pillars"), "sky": "Saplings"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 26, "cap": 40, "sites": W.BED, "scale": 0.45},
    {"species": "Lotus", "element": "Time", "count": 16, "cap": 22, "sites": W.WATER, "scale": 1.0},
    {"species": "Lotus", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.9},
    {"species": "Fiddlehead", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.4},
    {"species": "VeilLantern", "element": "Time", "count": 20, "cap": 28, "sites": W.CLIMB, "scale": 2.4},
    {"species": "Anemone", "element": "Charge", "count": 10, "cap": 16, "sites": W.CLIMB, "scale": 1.3},
    {"species": "Trumpet", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Rosette", "element": "Space", "count": 22, "cap": 30, "sites": W.LEDGE, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("Heron", "Time"), ("Heron", "Mass"), ("Dragonfly", "Space"), ("Tadpole", "Time"), ("Copepod", "Space"), ("Ray", "Charge"))]
HIVES = [("Bee Hive", "Space")]
