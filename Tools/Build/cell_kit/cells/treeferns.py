"""Tree ferns: a shaggy trunk and one wheel of fronds, every frond a feather made of feathers.

They stand at three heights, so from any place there is a green wheel overhead with the light coming through it, and
another below to skim. In the middle of each wheel next year's fronds stand coiled.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "treeferns"
SEED = 101
NAME = "Fern Wheels"
DESCRIPTION = "Twenty two tree ferns spread wheels of feathered fronds at three heights. Glide over one wheel, drop between its fronds, and circle the coils at the hub."
ORIGIN = {
    "maker": "living plants that make one whorl of leaves a year, all from one bud, and stand on the stumps of the old ones",
    "today": "Fiddlehead grows one coiled frond from a crystal at any PlantScale; phyllotactic flora set leaves about a stem",
    "needs": "a plant whose leaves uncoil together as they grow and wither together, each whorl lifting the next one higher",
}
TREES = T.spread(22, 12, jitter=0.45)
SIZE = [(395, 245), (90, 190), (235, 215)]


def frond(w, at, d, o, L, dom, droop, k):
    """One arching feather: the rib, and pairs of leaflets that are longest a third of the way out."""
    s = np.cross(d, o)
    p = lambda t: at + o * L * (t - 0.10 * t ** 3) + d * L * (0.56 * t - droop * t * t) + s * 8 * math.sin(3 * t + k)
    q = W.resample([p(t) for t in np.linspace(0.03, 1, 30)], L / 9)
    n = len(q) - 1
    up = lambda go: W.unit(np.cross(go, s))
    for j in range(n):
        go = q[j + 1] - q[j]
        w.add((q[j] + q[j + 1]) / 2, W.frame(go, up(W.unit(go))), (6.2 * (1.1 - 0.7 * j / n), 4.2, np.linalg.norm(go) * 0.93), W.BLUE if j < 2 else dom)
    pairs = 10 if L > 200 else 8
    for j in range(pairs):
        t = 0.17 + 0.80 * (j + 0.5) / pairs
        c, go = p(t), W.unit(p(t + 0.02) - p(t - 0.02))
        f = up(go)
        f = f if np.dot(f, d) > 0 else -f
        size = L * 0.33 * math.sin(math.pi * min(1.0, 0.24 + 0.80 * t)) ** 0.9
        wide = min(L * 0.8 / pairs * 0.80, 17)
        for m in (-1, 1):
            g = W.unit(s * m + go * 0.42 - f * 0.20)
            g2 = W.unit(s * m + go * 0.60 - f * 0.55)
            w.plate(c + g * (4 + size * 0.27), f, g, (wide, 2.2, size * 0.50), dom)
            w.plate(c + g * (4 + size * 0.54) + g2 * size * 0.23, W.unit(f + s * m * 0.3), g2, (wide * 0.68, 2.2, size * 0.42), dom if (j + k) % 5 else W.BLUE)


def coil(w, at, d, o, H, dom):
    """A frond still wound up."""
    turns = np.linspace(0, 1, 24)
    pts = [at + d * H * 0.72 * t / 0.45 + o * 6 * t for t in turns if t <= 0.45]
    base, r0 = at + d * H * 0.72 + o * 3, H * 0.17
    for t in turns:
        if t > 0.45:
            x = (t - 0.45) / 0.55
            a = x * 1.55 * math.tau
            r = r0 * (1 - 0.72 * x)
            pts.append(base + o * (r0 - r * math.cos(a)) + d * r * math.sin(a))
    w.rod(pts, 8, 7, 12.5, lambda k, n: W.BLUE if k > n * 0.62 else dom, normal=np.cross(d, o), taper=lambda t: 1.2 - 0.6 * t)


def tree(w, d, k, dom):
    H, L = SIZE[k % 3]
    side = T.round_about(d, k * 1.7)
    p = lambda t: d * (T.FLOOR + 6 + H * t) + side * H * 0.10 * math.sin(2.6 * t)
    top = p(1.0)
    w.part = "trunk"
    r = 15 + L * 0.03
    rows = max(4, int(H / 27))
    x, y = W.tangent_pair(d)
    for j in range(rows):                                       # the stubs of old fronds, lapped like thatch
        t = (j + 0.5) / rows
        n = 7
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * math.tau / n + k
            o = x * math.cos(a) + y * math.sin(a)
            f = 1 + 0.55 * math.exp(-t * H / 45)
            w.plate(p(t) + o * r * f, W.unit(o - d * 0.34), W.unit(d + o * 0.34), (11.5 * f, 5, H / rows * 1.12), W.BLUE if (i + 2 * j) % 11 == 0 else dom)
    w.part = "frond"
    n = (11, 8, 10)[k % 3]
    for i in range(n):
        frond(w, top + d * 6, d, T.round_about(d, i * math.tau / n + k), L * (1.0 if i % 2 else 0.90), dom, 0.62 if i % 2 else 0.42, i + k)
    w.part = "coil"
    for i in range(4):
        o = T.round_about(d, i * math.tau / 4 + k + 0.3)
        coil(w, top + o * 9 + d * 10, d, o, (92, 70, 110, 80)[i] * L / 220, dom)
    w.sow(top + d * 12 + T.round_about(d, k + 1.1) * L * 0.5 + d * L * 0.16, d, W.LEDGE)
    w.sow(top - d * 26 + T.round_about(d, k) * L * 0.42, -d, W.WATER)
    for t in (0.42, 0.72)[: 2 if H > 200 else 0]:
        o = T.round_about(d, k + 5 * t)
        w.sow(p(t) + o * (r + 12), W.unit(o + d * 0.4), W.CLIMB)
    w.part = "root"
    for i in range(9):
        o = T.round_about(d, i * math.tau / 9 + k)
        w.rod([T.ground(d, o, r * 1.6 + 74 * t, 3 + 20 * (1 - t) ** 2) for t in np.linspace(0, 1, 5)], 8, 6, 19, dom, normal=W.unit, taper=lambda t: 1.15 - 0.8 * t)
        if i % 4 == 1:
            b = T.ground(d, T.round_about(d, i * math.tau / 9 + k + 0.35), r + 92, 2)
            w.sow(b, b, W.BED)


def build(w):
    for k in sorted(range(len(TREES)), key=lambda k: k % 3):
        tree(w, TREES[k], k, W.TEAMS[(k // 3 + k) % 3])


A = TREES[3]
UA, VA = W.tangent_pair(A)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "under": {"pos": (A * 620 + UA * 90).tolist(), "target": (A * 900 + UA * 40).tolist(), "fov": 92},
    "over": {"pos": (A * 1100 + UA * 260).tolist(), "target": (A * 850).tolist(), "fov": 72},
    "floor": {"pos": (W.unit(A + UA * .9) * 600).tolist(), "target": (W.unit(A + VA * .5) * 640).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Cone", "membrane": "Canopy", "cytoplasm": ("Spore", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 30, "cap": 42, "sites": W.BED, "scale": 1.5},
    {"species": "StarMoss", "element": "Space", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.8},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.3},
    {"species": "Ivy", "element": "Time", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.4},
    {"species": "BeardLichen", "element": "Space", "count": 14, "cap": 20, "sites": W.WATER, "scale": 0.8},
    {"species": "Rosette", "element": "Mass", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Mass"), ("Silkmoth", "Space"), ("Beetle", "Time"), ("Glasscud", "Time"), ("Weaver", "Space"), ("Wisp", "Charge"))]
HIVES = []
