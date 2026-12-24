"""Trees at the edge of where trees can stand, every one combed the same way by a wind that never stops.

A tree here grows only on its lee side: what the wind reaches dies. So each is a bent trunk with its crown streaming off
it in flat shelves, and together they draw the wind, which circles one tilted axis, is slow at its two still eyes and
fast between them. Follow the trees and you are flying downwind.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "windbent"
SEED = 121
NAME = "Windbent"
DESCRIPTION = "Twenty four old trees, all bowed the same way by one wind. Fly with it from crown to crown, or turn into it and thread the bare side of the trunks."
ORIGIN = {
    "maker": "living plants whose buds die where the wind is, so only the sheltered side ever grew",
    "today": "phyllotactic flora have a tropism, one fixed lean for a species; wind in a cell moves vessels and no plant",
    "needs": "a plant that reads the current where it stands, leans with it, and loses tips on the side it comes from",
}
AXIS = W.unit(np.array([0.32, 0.88, 0.34]))
TREES = np.array([d for d in T.spread(28, 14, jitter=0.45) if abs(np.dot(d, AXIS)) < 0.93])


def wind(p):
    return W.unit(np.cross(AXIS, p))


def tree(w, d, k, dom, rng):
    to = wind(d)
    s = np.cross(d, to)
    H = (420, 330, 480, 270)[k % 4]
    g = min(1.0, math.sqrt(1 - float(np.dot(d, AXIS)) ** 2) * 1.12)
    p = lambda t: d * (T.FLOOR + 4 + H * (t - 0.24 * g * t * t)) + to * H * g * (0.78 * t ** 1.9) + s * 13 * math.sin(4 * t + k)
    path = [p(t) for t in np.linspace(0, 1, 18)]
    r = 14 + H * 0.022
    w.part = "trunk"
    T.stem(w, path, lambda t: r * (1.15 - 0.80 * t + 0.6 * math.exp(-t / 0.08)), 7, 33, lambda q, i: W.BLUE if (i * 3 + q) % 10 == 0 else dom, thick=5.5, twist=2.4, stagger=0.5)
    shelves = 6
    for j in range(shelves):
        t = 0.42 + 0.57 * j / (shelves - 1)
        root = p(t)
        L = H * (0.62 - 0.36 * (t - 0.42)) * (1 + 0.13 * math.sin(3 * j + k))
        up = W.unit(root)
        go = W.unit(wind(root) * 1.0 + up * 0.18)
        side = np.cross(up, go)
        m = 1 if j % 2 else -1
        n = 34
        x, y = np.sqrt(rng.uniform(0.02, 1, n)), rng.uniform(-1, 1, n)
        flat = root + go * (L * (0.18 + 0.82 * x))[:, None] + side * (y * L * 0.36 * np.sin(np.pi * np.clip(x, 0.08, 0.9)) + m * L * 0.20 * x)[:, None] + up * (rng.uniform(-7, 7, n) + 16 * x)[:, None]
        q = T.reach(rng, [root, root + W.unit(go + side * m * 0.6) * 24], flat, 25, kill=0.9, hold=0.5)
        w.part = "bough"
        T.limbs(w, q, lambda v: 3.6 + 2.2 * v ** 0.55, dom)
        w.part = "needle"
        for i, (tip, v) in enumerate(T.ends(q)):
            for z in range(4):
                f = W.unit(wind(tip) * 1.0 + v * 0.3 + side * (z - 1.5) * 0.42 + up * (0.28 if z % 2 else 0.02))
                w.plate(tip + f * 21, up, f, (6.5, 2.3, 34), W.BLUE if (i + z) % 9 == 0 else dom)
        if j % 2 == 0:
            c = root + go * L * 0.55 + side * m * L * 0.12
            w.sow(c + up * 16, W.unit(up + go * 0.6), W.LEDGE)
    w.part = "dead"
    for j in range(5):                                           # bare stubs on the side the wind comes from
        t = 0.30 + 0.14 * j
        c = p(t)
        f = W.unit(-to * 0.9 + d * 0.5 + s * 0.7 * (1 if j % 2 else -1))
        w.rod([c + f * (r * (1.1 - 0.7 * t) + 5 + (52 - 5 * j) * x) + to * 16 * x * x for x in np.linspace(0, 1, 4)], 6.5, 5.5, 18, W.BLUE, taper=lambda x: 1.2 - 0.8 * x)
    w.part = "root"
    for j in range(9):                                           # it holds on to windward
        a = (j - 4) * 0.42
        o = W.unit(-to * math.cos(a) + s * math.sin(a))
        far = 190 - 18 * abs(j - 4)
        w.rod([T.ground(d, W.unit(o + s * 0.16 * math.sin(6 * x + j)), r * 1.3 + far * x, 4 + 26 * (1 - x) ** 2.4) for x in np.linspace(0, 1, 9)], 13, 9, 21, dom, normal=W.unit, taper=lambda x: 1.2 - 0.8 * x)
        if j % 3 == 0:
            b = T.ground(d, W.unit(o + s * 0.3), r + 120, 2)
            w.sow(b, b, W.BED)
    b = T.ground(d, to, 90, 2)
    w.sow(b, b, W.BED)


def gusts(w, rng):
    """Torn needles in the wind: long broken lines that circle the axis between the trees, at every height."""
    w.part = "gust"
    x, y = W.tangent_pair(AXIS)
    for k in range(36):
        z = -0.86 + 1.72 * (k + 0.5) / 36
        R = 500 + 560 * ((k * 0.618) % 1)
        a0 = k * W.GOLDEN
        for j in range(34):
            a = a0 + j * 34 / (R * math.sqrt(1 - z * z))
            zz = z + 0.05 * math.sin(3 * a + k)
            f = math.sqrt(1 - zz * zz)
            d = AXIS * zz + (x * math.cos(a) + y * math.sin(a)) * f
            if j % 6 == 5:
                continue
            t = j / 34
            w.plate(d * R * (1 + 0.03 * math.sin(4 * a + k)), W.unit(d + AXIS * math.sin(j * 0.5)), wind(d) + AXIS * 0.12 * math.cos(3 * a + k), (8 * math.sin(math.pi * (0.1 + 0.85 * t)) + 1.5, 2.2, 25), W.TEAMS[k % 3] if j % 6 < 3 else W.BLUE)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3], w.rng)
    gusts(w, w.rng)


A = TREES[np.argmin(np.abs(TREES @ AXIS))]
G = wind(A)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "eye": {"pos": (AXIS * 1900 + W.tangent_pair(AXIS)[0] * 260).tolist(), "target": [0, 0, 0], "fov": 62},
    "lee": {"pos": (A * 700 + G * 520 + AXIS * 160).tolist(), "target": (A * 700 + G * 60).tolist(), "fov": 82},
    "with": {"pos": (W.unit(A - G * .75 + AXIS * .15) * 760).tolist(), "target": (W.unit(A + G * .3) * 760).tolist(), "fov": 84},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Plumage", "cytoplasm": ("Samara", "streams"), "sky": "River"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 26, "cap": 36, "sites": W.BED, "scale": 1.2},
    {"species": "Llareta", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.6},
    {"species": "ReindeerLichen", "element": "Time", "count": 22, "cap": 32, "sites": W.BED, "scale": 1.8},
    {"species": "MossCampion", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.7},
    {"species": "BeardLichen", "element": "Time", "count": 16, "cap": 24, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Conifer", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.1},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Tern", "Space"), ("Tern", "Charge"), ("Swift", "Time"), ("Glasscud", "Mass"), ("Plowsnout", "Time"))]
HIVES = []
