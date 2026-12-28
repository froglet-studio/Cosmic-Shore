"""What one family of beavers has done to a wood: a river stopped, a lake where there were trees, and the trees all let down.

They fell a tree by going round it until it is an hourglass. The dam is woven, not piled. The lodge has its doors under water
and one dry room in the middle, with a chimney.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "beaverworks"
SEED = 1021
NAME = "Beaver Works"
DESCRIPTION = "One family has stopped a river that ran right round the world. Fly over the dam and up the lake to the lodge, in by a door below the waterline, and up into the one dry room. Mind the trees that are gnawed to hourglasses. One of them is on its way down."
ORIGIN = {
    "maker": "living engineers, with their teeth",
    "today": "a creature here takes a prism and swallows it",
    "needs": "a fauna that cuts down flora and lays what it cut across a gap, so the cell it leaves is not the cell it found",
}
AX = W.unit(np.array([0.22, 0.93, 0.29]))
X, Y = W.tangent_pair(AX)
WATER = 505.0                                                   # how high the lake stands


def at(lon, lat, r):
    return ((X * math.cos(lon) + Y * math.sin(lon)) * math.cos(lat) + AX * math.sin(lat)) * r


def bend(lon):
    return 0.20 * math.sin(2 * lon)


def log(w, a, b, r, dom, end, step=46):
    """A cut log: bark in staves, and both ends sharpened by teeth."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    T.stem(w, [a + g * L * t for t in np.linspace(0.0, 1.0, 6)], lambda t: r, 5, step, dom, thick=7, stagger=0.5)
    for c, z in ((a, -1), (b, 1)):
        w.plate(c + g * z * r * 0.75, T.round_about(g, 0.4), g, (r * 0.95, r * 0.95, r * 1.2), end)


def hourglass(w, d, H, r, dom, cut, k, fall=0.0):
    """A standing tree gnawed at the waist; `fall` radians from upright above the cut."""
    lean = T.round_about(d, k * 2.0)
    zc = 78
    foot = d * (T.FLOOR + 5)
    w.part = "trunk"
    prof = lambda t: r * (1.25 - 0.25 * min(1, t * 3))
    T.stem(w, [foot + d * zc * t for t in np.linspace(0, 1, 5)], lambda t: r * (1.35 - 0.75 * t ** 2.2), 8, 21, dom, thick=8)
    hinge = foot + d * (zc + 6)
    w.part = "bite"
    w.plate(hinge, lean, d, (r * 0.62, r * 0.62, 24), cut)
    u = W.unit(d * math.cos(fall) + lean * math.sin(fall))
    up = lambda t: hinge + u * (10 + H * t) + lean * 26 * math.sin(2 * t) * (fall == 0)
    w.part = "trunk"
    T.stem(w, [up(t) for t in np.linspace(0, 1, 16)], lambda t: r * (0.52 + 0.48 * min(1, t * 6)) * (1 - 0.55 * t), 7, 34, dom, thick=8, stagger=0.5)
    w.part = "bough"
    for j in range(13):
        t = 0.34 + 0.05 * j
        o = W.unit(T.round_about(u, j * W.GOLDEN + k))
        L = 190 * (1.18 - t)
        p = up(t)
        e = lambda q: p + o * (r * 0.5 + L * q) + u * L * 0.45 * q * q
        if np.linalg.norm(e(1.0)) > 1140 or np.linalg.norm(e(1.0)) < 450:
            continue
        w.rod([e(q) for q in np.linspace(0.05, 1, 5)], 11, 11, L / 4, dom, taper=lambda q: 1.2 - 0.6 * q)
        for z in range(5):
            h = W.unit(o + T.round_about(o, z * 1.3 + j) * 0.8 + u * 0.4)
            T.leaf(w, e(0.45 + 0.13 * z) + h * 6, h, u, 46, 34, cut if z == 0 else dom, fold=0.3, thick=4)


def build(w):
    wood, mud, water = W.TEAMS
    # the lake: a skin of panes round half the world, let down to the dam, and the thin river the other way
    w.part = "lake"
    n = 74
    for i in range(n):
        lon = (i + 0.5) * math.tau / n
        full = 1 / (1 + math.exp(-(lon - 0.42) * 16)) * (1 - 0.75 * max(0, (lon - 4.2) / 2.1) ** 1.5)
        half = 0.09 + 0.31 * full
        r = 446 + (WATER - 446) * full
        rows = 3 + round(6 * full)
        for q in range(rows):
            lat = bend(lon) + half * ((q + 0.5) / rows * 2 - 1)
            p = at(lon, lat, r + 5 * math.sin(3.1 * i + 2.2 * q))
            if abs(lon - 2.5) * math.cos(lat) < 0.30 and abs(lat - bend(2.5)) < 0.30:
                continue                                        # the lodge stands here
            along = at(lon + 0.01, bend(lon + 0.01), 1) - at(lon, bend(lon), 1)
            w.plate(p, W.unit(p), along, (2 * half * r / rows * 0.86, 5, math.tau * r / n * 0.82), water)
    # the dam: logs woven, butt to the flood, bowed upstream
    w.part = "dam"
    for i in range(34):
        q = (i + 0.5) / 34 * 2 - 1
        lat = bend(0.4) + 0.52 * q
        bow = 0.11 * (1 - q * q)
        for z in range(3):
            lift = 24 + 27 * z
            lon = 0.40 + bow - 0.018 * z
            a = at(lon + 0.12, lat + 0.05 * (1 if (i + z) % 2 else -1), T.FLOOR + lift * 0.55)
            b = at(lon - 0.085, lat - 0.05 * (1 if (i + z) % 2 else -1), T.FLOOR + lift * 1.55 + 26)
            g = W.unit(b - a)
            w.rod([a + (b - a) * t for t in np.linspace(0, 1, 4)], 14, 14, 44, wood if (i + z) % 3 else mud, normal=W.unit)
            w.plate(b + g * 13, T.round_about(g, 0.5), g, (11, 11, 20), mud)
    for z in range(4):
        w.rod([at(0.45 + 0.11 * (1 - q * q) - 0.03 * z, bend(0.4) + 0.50 * q, T.FLOOR + 118 - 6 * z + 11 * math.sin(9 * q + z)) for q in np.linspace(-1, 1, 30)], 20, 15, 40, mud if z % 2 else wood, normal=W.unit)
    # the lodge: a dome of sticks with a room in it
    c = at(2.5, bend(2.5), T.FLOOR + 8)
    d = W.unit(c)
    x, y = W.tangent_pair(d)
    R = 215
    w.part = "lodge"
    skip = lambda i, j: (i in (0, 1, 13, 14) and j < 2) or j == 8
    T.turned(w, c, d, lambda v: (R * math.cos(v * 1.30) ** 0.8, 8 + R * 0.86 * math.sin(v * 1.45)), 26, 9, mud, skip=skip, thick=12)
    for i in range(84):                                         # sticks thrown over it every way
        a = i * W.GOLDEN
        v = 0.08 + 0.78 * ((i * 0.7549) % 1)
        o = x * math.cos(a) + y * math.sin(a)
        if v < 0.32 and (abs((a % math.tau) - 0.24) < 0.35 or abs((a % math.tau) - 3.35) < 0.35):
            continue
        p = c + o * (R * math.cos(v * 1.30) ** 0.8 + 20) + d * (22 + R * 0.86 * math.sin(v * 1.45))
        nrm = W.unit(o * math.cos(v * 1.3) + d * math.sin(v * 1.3))
        g = W.unit(np.cross(nrm, o) * math.cos(i * 1.7) + np.cross(nrm, np.cross(nrm, o)) * math.sin(i * 1.7) + nrm * 0.12)
        w.rod([p + g * 64 * t for t in (-1, 0, 1)], 13, 13, 62, wood, normal=nrm)
    w.part = "floor"                                            # the dry shelf, bedded with shavings
    for i in range(30):
        a, r = i * W.GOLDEN, 25 + 100 * math.sqrt((i + 0.5) / 30)
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * r + d * 92, d, T.round_about(d, a * 1.7), (26, 6, 34), water if i % 3 == 0 else wood)
    # the wood round the lake
    k = 0
    for i, d in enumerate(T.spread(62, 1021, jitter=0.4)):
        lat = math.asin(d @ AX)
        lon = math.atan2(d @ Y, d @ X) % math.tau
        if abs(lat - bend(lon)) < 0.50 or (abs(lon - 0.4) < 0.3 and abs(lat) < 0.7):
            continue
        dom = W.TEAMS[k % 3]
        cut = T.after(dom)
        near = abs(lat - bend(lon)) < 0.86
        if near and k % 3 == 0:                                 # a stump, sharpened, and its log beside it
            w.part = "trunk"
            foot = d * (T.FLOOR + 5)
            T.stem(w, [foot + d * 62 * t for t in np.linspace(0, 1, 4)], lambda t: 42 - 18 * t * t, 8, 21, dom, thick=8)
            w.part = "bite"
            w.plate(foot + d * 76, x, d, (25, 25, 26), cut)
            o = T.round_about(d, k * 1.9)
            a_ = T.ground(d, o, 80, 44)
            b_ = T.ground(d, o, 330, 44)
            w.part = "log"
            log(w, a_, b_, 30, dom, cut)
        else:
            hourglass(w, d, (400, 500, 340)[k % 3], 38, dom, cut, k, 0.85 if k % 7 == 4 else 0.0)
        b = T.ground(d, T.round_about(d, k + 0.7), 112, 2)
        w.sow(b, b, W.BED)
        k += 1
    for i in range(16):                                         # lilies on the lake, by the drowned poles
        lon = 0.9 + 0.19 * i
        lat = bend(lon) + 0.22 * math.sin(i * 2.4)
        p = at(lon, lat, WATER + 12)
        if abs(lon - 2.5) > 0.5:
            w.sow(p, p, W.WATER)
            if i % 3 == 1:
                w.part = "snag"
                u = W.unit(p + T.round_about(W.unit(p), i) * 60)
                w.rod([p + u * t for t in np.linspace(16, 300, 9)], 15, 15, 34, W.TEAMS[i % 3], taper=lambda t: 1.2 - 0.7 * t)


C0 = at(2.5, bend(2.5), 1)
SHOTS = {
    "whole": {"pos": (at(1.25, -0.62, 1120)).tolist(), "target": at(1.35, 0.15, 300).tolist(), "fov": 88},
    "dam": {"pos": (at(-0.15, 0.10, 690)).tolist(), "target": (at(0.75, 0.0, 500)).tolist(), "fov": 96},
    "lodge": {"pos": (at(1.85, -0.15, 740)).tolist(), "target": (C0 * 520).tolist(), "fov": 88},
    "room": {"pos": (C0 * 590 + W.tangent_pair(C0)[1] * 95).tolist(), "target": (C0 * 520 - W.tangent_pair(C0)[1] * 200).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Eights", "membrane": "Justthelastbit", "cytoplasm": ("Shaving", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.6},
    {"species": "Cattail", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beaver", "Mass"), ("Beaver", "Time"), ("Heron", "Space"), ("Dragonfly", "Charge"), ("TreeFrog", "Time"), ("Stag", "Mass"))]
HIVES = []
