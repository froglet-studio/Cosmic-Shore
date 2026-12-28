"""The fur of a leaf, at the size of a mite: every hair a tree, and no two kinds of tree alike.

A leaf keeps its weather close with hairs, and each kind is one cell or a few: stars on a stalk, tiers of stars like a
candlestick, hooks, crossbars that all point the same way, and stalks with a bead of scent on top. Between them the
leaf's mouths stand open, two lips each, wide enough to dip into.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "leafhairs"
SEED = 431
NAME = "Leaf Hairs"
DESCRIPTION = "A leaf's fur, seen by a mite, with stars on stalks, hooks, crossbars and beads of scent, all tall as trees. Swing through the stars and dip into the leaf's open mouths."
ORIGIN = {
    "maker": "the skin of a living leaf, where single cells grow into whole trees",
    "today": "plants stand on ground; no ground in the game is itself alive",
    "needs": "a floor that is one great plant, raising hairs where it is grazed and shutting its mouths when it is dry",
}
RNG = np.random.default_rng(SEED)
FEET = T.spread(62, 83, jitter=0.35)
KINDS = ["star", "tiers", "bead", "bar", "hook", "star", "bead", "tiers"]
KIND = [KINDS[k % 8] for k in range(62)]
WEIGHT = {"star": 3.0, "tiers": 4.4, "bead": 3.2, "bar": 1.6, "hook": 1.2}
DOMS = T.share([WEIGHT[x] * (1 + 0.01 * k) for k, x in enumerate(KIND)])
NORTH = W.unit(np.array([0.3, 0.9, 0.2]))


def stalk(w, d, h, r, dom, bend=None):
    """One cell on another: a jointed hollow stalk, waisted at each joint."""
    bend = bend if bend is not None else np.zeros(3)
    at = lambda t: d * (T.FLOOR + 3 + h * t) + bend * t * t
    n = max(2, round(h / 110))
    w.part = "stalk"
    T.stem(w, [at(t) for t in np.linspace(0, 1, 12)], lambda t: r * (1.15 - 0.45 * t) * (0.80 + 0.20 * abs(math.sin(math.pi * n * t))) + 15 * math.exp(-t * 14), 5, 36, dom, thick=5, long=0.93)
    return at


def star(w, c, up, L, n, dom, k, lift=0.16, wide=24):
    """Rays from one point, each a long blade that thins to nothing."""
    w.part = "ray"
    for i in range(n):
        o = W.unit(T.round_about(up, i * math.tau / n + k) + up * (lift + (0.34 if i % 2 else 0)))
        l = L * (1 if i % 2 == 0 else 0.80)
        f = W.unit(up - o * np.dot(up, o))
        m = max(2, round(l / 52))
        for j in range(m):
            t = (j + 0.5) / m
            b = c + o * (12 + l * t) - up * 16 * t * t
            w.plate(b, f, o - up * 0.18 * t, (wide * (1.1 - 0.85 * t), 6.5 * (1.1 - 0.7 * t), l / m * 0.93), W.BLUE if j == m - 1 and i % 4 == 0 else dom)


def ball(w, c, r, dom, k, rib):
    """A bead of scent: gores round it like an orange, open between."""
    w.part = "bead"
    d = W.unit(c)
    n = 9
    for i in range(n):
        for j in range(4):
            a, b = (j + 0.10) / 4 * math.pi * 0.92 + 0.12, (j + 0.96) / 4 * math.pi * 0.92 + 0.12
            o = T.round_about(d, i * math.tau / n + k)
            p, q = c + (d * math.cos(a) + o * math.sin(a)) * r, c + (d * math.cos(b) + o * math.sin(b)) * r
            m = (a + b) / 2
            w.add((p + q) / 2, W.frame(q - p, (p + q) / 2 - c), (max(7, r * math.sin(m) * math.tau / n * 0.70), 6, np.linalg.norm(q - p)), rib if j == 1 and i % 3 == 0 else dom)


def hair(w, d, k, kind, dom):
    tilt = T.round_about(d, k * 2.2)
    if kind == "star":
        h = 250 + 200 * ((k * 0.618) % 1)
        at = stalk(w, d, h, 11, T.after(dom), tilt * 34)
        star(w, at(1.0), W.unit(d + tilt * 0.25), 186, 10, dom, k)
        w.sow(at(0.5) + tilt * 14, tilt, W.CLIMB)
    elif kind == "tiers":
        h = 560
        at = stalk(w, d, h, 12, T.after(dom), tilt * 40)
        for i, t in enumerate((0.36, 0.60, 0.81, 1.0)):
            star(w, at(t), d, 176 - 30 * i, 8 if i < 3 else 6, dom, k + i * 0.4, lift=0.22, wide=20)
        w.sow(at(0.2) + tilt * 14, tilt, W.CLIMB)
    elif kind == "bead":
        h = 170 + 260 * ((k * 0.381) % 1)
        at = stalk(w, d, h, 12, T.after(dom), tilt * 26)
        ball(w, at(1.0) + d * 50, 56, dom, k, W.BLUE)
        w.sow(at(1.0) + d * 108, d, W.LEDGE)
    elif kind == "bar":                                         # one cell, its foot in the middle, pointing north with all the rest
        go = W.unit(NORTH - d * np.dot(NORTH, d))
        at = stalk(w, d, 118, 16, T.after(dom))
        w.part = "bar"
        for q in (-1, 1):
            pts = [at(1.0) + d * 12 + go * q * 182 * t + d * (-34 * t * t) for t in np.linspace(0.02, 1, 8)]
            w.rod(pts, 27, 17, 38, dom, normal=d, fill=0.93, taper=lambda t: 1.1 - 0.9 * t)
    else:                                                       # a hook, curling over at the top
        w.part = "hook"
        h, r = 300, 62
        pts = [d * (T.FLOOR + 3 + h * t) for t in np.linspace(0, 1, 7)] + \
              [d * (T.FLOOR + 3 + h + r * math.sin(a)) + tilt * r * (1 - math.cos(a)) for a in np.linspace(0.3, 4.1, 12)]
        w.rod(pts, 27, 22, 34, dom, normal=np.cross(d, tilt), fill=0.93, taper=lambda t: 1.15 - 0.9 * t)


def mouths(w):
    """Two lips round a slit, their guard cells ridged across, in the open places between the hairs."""
    dirs = [d for d in T.spread(120, 5, jitter=0.4) if (FEET @ d).max() < math.cos(0.165)][:26]
    teams = T.share([1.0] * len(dirs))
    for k, d in enumerate(dirs):
        u = W.unit(NORTH - d * np.dot(NORTH, d)) if k % 3 else T.round_about(d, k)
        v = np.cross(d, u)
        w.part = "mouth"
        for q in (-1, 1):
            for i in range(9):
                a = (i - 4) / 4.6 * math.pi / 2
                c = T.ground(d, W.unit(u * math.sin(a) * 62 + v * q * (17 + 27 * math.cos(a))), math.hypot(62 * math.sin(a), 17 + 27 * math.cos(a)), 9 + 6 * math.cos(a))
                go = u * math.cos(a) - v * q * math.sin(a) * 0.6
                w.plate(c, W.unit(d + v * q * -0.55), go, (28 + 8 * math.cos(a), 12, 15), W.BLUE if i == 4 else teams[k])
        b = T.ground(d, v, 78, 2)
        w.sow(b, b, W.BED)


def skin(w):
    """The leaf's own skin: cells like pieces of a puzzle, only their wavy seams raised."""
    w.part = "seam"
    P = T.spread(150, 9, jitter=0.6)
    for i in range(len(P)):
        near = np.argsort(-(P @ P[i]))[1:7]
        for j in near:
            if j < i:
                continue
            m, e = W.unit(P[i] + P[j]), W.unit(np.cross(P[i], P[j]))
            if (P @ m).max() > P[i] @ m + 1e-3:
                continue
            for s in (-1, 0, 1):
                f = np.cross(m, e)
                c = W.unit(m * 420 + e * s * 21 + f * 6 * (1 if s % 2 else -1)) * 430
                w.plate(c, W.unit(c), e + f * 0.35 * s, (5.5, 4, 20), W.TEAMS[(i + j) % 3])


def build(w):
    for k, d in enumerate(FEET):
        hair(w, d, k, KIND[k], DOMS[k])
    mouths(w)
    skin(w)


D0, D1 = FEET[1], FEET[8]
O0 = T.round_about(D0, 0.5)
O1 = T.round_about(D1, 0.8)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tiers": {"pos": (D0 * 780 + O0 * 330).tolist(), "target": (D0 * 780).tolist(), "fov": 90},
    "star": {"pos": (D1 * 1010 + O1 * 260).tolist(), "target": (D1 * 700).tolist(), "fov": 88},
    "skin": {"pos": (W.unit(D0 + O0 * 0.35) * 540).tolist(), "target": (W.unit(D0 - O0 * 0.5) * 470).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Worldturtle", "membrane": "Shehasletitgrow", "cytoplasm": ("Lawn", "even"), "sky": "Treehouses"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 0.8},
    {"species": "Earthstar", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("PeacockSpider", "Time"), ("PeacockSpider", "Charge"), ("LeafInsect", "Space"), ("Ant", "Time"), ("Ant", "Mass"), ("Mantid", "Charge"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
