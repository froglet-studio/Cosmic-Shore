"""The face that masons kept carving in the corners of churches, and nobody ever wrote down why.

It is a man made of leaves, or leaves that have thought of being a man. He is hollow, the core is what he is thinking, and
the vine that grows out of his mouth is as near as he gets to a word.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "greenman"
SEED = 1101
NAME = "The Green Man"
DESCRIPTION = "He was carved over a thousand church doors and nobody wrote down who he was. A face made of leaves, as big as the world, with vines growing out of his mouth. Go in by the mouth, round behind the eyes, and out through the back of his head, where he is only branches."
ORIGIN = {
    "maker": "a living wood that has begun to notice",
    "today": "flora does not look back at you",
    "needs": "a flora whose growth follows who is near, so that a forest left with a player long enough makes a face",
}
G = W.unit(np.array([0.55, 0.12, 0.83]))                        # the way he looks
U = W.unit(np.array([-0.05, 0.99, -0.11]) - G * (np.array([-0.05, 0.99, -0.11]) @ G))
S = np.cross(U, G)
EYE = (0.37, 0.20)
MOUTH = -0.49


def bump(lon, lat, a, b, sa, sb):
    return math.exp(-((lon - a) / sa) ** 2 - ((lat - b) / sb) ** 2)


def relief(lon, lat):
    x = abs(lon)
    h = -80 * bump(x, lat, EYE[0], EYE[1], 0.20, 0.13)          # sockets
    h += 75 * bump(x, lat, 0.34, 0.41 + 0.10 * x, 0.30, 0.075)  # brows
    ridge = max(0.0, min(1.0, (0.36 - lat) / 0.46))             # the nose, more of it lower down, then under
    h += (50 + 105 * ridge) * math.exp(-(x / (0.075 + 0.07 * ridge)) ** 2) * (1 if -0.12 < lat < 0.40 else math.exp(-((lat + 0.12) / 0.05) ** 2) if lat <= -0.12 else math.exp(-((lat - 0.40) / 0.08) ** 2))
    h += 62 * bump(x, lat, 0.55, -0.10, 0.24, 0.18)             # cheeks
    h += 48 * bump(x, lat, 0, -0.80, 0.30, 0.14)                # chin
    return h


def pt(lon, lat, lift=0.0):
    d = (G * math.cos(lon) + S * math.sin(lon)) * math.cos(lat) + U * math.sin(lat)
    e = 1 / math.sqrt((math.cos(lon) * math.cos(lat) / 650) ** 2 + (math.sin(lon) * math.cos(lat) / 570) ** 2 + (math.sin(lat) / 760) ** 2)
    return d * (e + (relief(lon, lat) if abs(lon) < 1.6 else 0) + lift)


def foliage(w, lon, lat, a, L, wide, dom, lift, bend=0.0, curl=60.0, cols=4, n=8, lobes=3.5):
    """An acanthus leaf laid on the face: from (lon, lat) at angle a (0 is his left, a quarter turn is up), curling off at its end."""
    q = [np.array([lon, lat], float)]
    for k in range(40):
        h = a + bend * k / 40
        q.append(q[-1] + np.array([math.cos(h) / max(0.35, math.cos(q[-1][1])), math.sin(h)]) * L / 40)
    q = np.array(q)

    def f(u, v):
        i = min(39.0, v * 40)
        c = q[int(i)] + (q[int(i) + 1] - q[int(i)]) * (i - int(i))
        h = a + bend * v + math.pi / 2
        half = wide * math.sin(math.pi * (0.13 + 0.80 * v)) ** 0.7 * (1 + 0.22 * abs(math.sin(math.pi * lobes * v)))
        o = (u - 0.5) * half
        return pt(c[0] + o * math.cos(h) / max(0.35, math.cos(c[1])), c[1] + o * math.sin(h), lift + curl * v ** 2.5 + 16 * abs(2 * u - 1) + 5)
    T.sheet(w, f, np.linspace(0, 1, cols + 1), np.linspace(0, 1, n + 1), dom, thick=8)


def build(w):
    skin, hair, lips = W.TEAMS
    w.part = "skin"
    lons = np.linspace(-1.72, 1.72, 45)
    lats = np.linspace(-1.02, 1.12, 34)

    def hole(i, j):
        lo, la = (lons[i] + lons[i + 1]) / 2, (lats[j] + lats[j + 1]) / 2
        x = abs(lo)
        eye = ((x - EYE[0]) / 0.185) ** 2 + ((la - EYE[1] - 0.10 * (x - EYE[0])) / 0.088) ** 2 < 1
        mouth = (lo / 0.34) ** 2 + ((la - MOUTH) / (0.135 * (1 - 0.35 * (lo / 0.34) ** 2) + 1e-3)) ** 2 < 1
        return eye or mouth

    T.sheet(w, lambda u, v: pt(u, v), lons, lats, skin, skip=hole, thick=9)
    # lids and lips: the edges of the holes, thick
    for z in (-1, 1):
        w.part = "lid"
        ring = [pt(z * (EYE[0] + 0.205 * math.cos(b)), EYE[1] + 0.112 * math.sin(b) + 0.02 * math.cos(b), 24) for b in np.linspace(0, math.tau, 40)]
        w.rod(W.resample(ring, 30), 26, 24, 30, lips, normal=W.unit, closed=True)
        w.part = "eye"                                          # and what is behind them
        c = pt(z * EYE[0], EYE[1], -36)
        g = W.unit(W.unit(c) + G * 0.6)
        T.turned(w, c, g, lambda v: (66 * math.sin(math.pi * (0.05 + 0.80 * v)), -66 * math.cos(math.pi * (0.05 + 0.80 * v))), 12, 8, lambda i, j: lips if j == 7 else hair, thick=7)
    w.part = "lip"
    ring = [pt(0.37 * math.cos(b), MOUTH + 0.165 * math.sin(b) * (1 - 0.30 * math.cos(b) ** 2) + (0.025 * math.cos(2 * b) if math.sin(b) > 0 else 0), 30) for b in np.linspace(0, math.tau, 60)]
    w.rod(W.resample(ring, 31), 40, 32, 31, lips, normal=W.unit, closed=True)
    # leaves laid like features, all of them growing away from the bridge of the nose
    for z in (-1, 1):
        m = lambda a: a if z > 0 else math.pi - a
        w.part = "brow"
        foliage(w, z * 0.07, 0.40, m(0.32), 0.62, 0.20, hair, 26, -0.55 * z, 120)
        foliage(w, z * 0.10, 0.53, m(0.75), 0.60, 0.22, hair, 18, -0.55 * z, 110)
        w.part = "cheek"
        foliage(w, z * 0.62, -0.02, m(-0.05), 0.72, 0.26, hair, 26, 0.45 * z, 120)
        foliage(w, z * 0.60, -0.24, m(-0.45), 0.78, 0.26, hair, 22, 0.30 * z, 120)
        w.part = "moustache"
        foliage(w, z * 0.06, -0.255, m(-0.42), 0.66, 0.15, hair, 40, 0.95 * z, 130, cols=3)
        w.part = "beard"
        for j in range(5):
            foliage(w, z * (0.09 + 0.17 * j), -0.70 + 0.035 * j, m(-1.45 + 0.17 * j), 0.62 - 0.05 * j, 0.21, hair, 24 + 12 * (j % 2), 0.25 * z, 150)
        w.part = "mane"                                         # and round the edge of him, all blown outward
        for j in range(6):
            foliage(w, z * (1.12 + 0.10 * (j % 2)), 0.62 - 0.24 * j, m(0.55 - 0.24 * j), 0.62, 0.26, lips if j % 2 else hair, 26 + 14 * (j % 2), 0.1 * z, 230)
        w.part = "hair"
        for j in range(4):
            foliage(w, z * (0.12 + 0.30 * j), 0.78 - 0.05 * j, m(1.45 - 0.24 * j), 0.72, 0.29, hair, 20 + 16 * (j % 2), -0.35 * z, 150)
    w.part = "hair"
    foliage(w, 0, 0.50, math.pi / 2, 0.52, 0.20, lips, 30, 0, 110)
    # what he says: vines from the mouth, parting to either side and round behind
    for i in range(6):
        z = 1 if i % 2 else -1
        j = i // 2
        a = pt(z * 0.05 * (j + 1), MOUTH - 0.05, -150)
        path = [a + (pt(z * (0.20 + 0.06 * j), MOUTH - 0.06 + 0.03 * j, 70) - a) * t for t in np.linspace(0, 1, 6)]
        for t in np.linspace(0.08, 1, 40):
            path.append(pt(z * (0.20 + 0.06 * j + (1.25 + 0.42 * j) * t), MOUTH - 0.06 + 0.03 * j + (0.34 * j - 0.38) * t + 0.10 * math.sin(7 * t + i), 70 + 95 * math.sin(math.pi * min(1, t * 1.2)) + 20 * j))
        path = W.resample(path, 33)
        w.part = "vine"
        w.rod(path, 19, 19, 33, lips, normal=W.unit, taper=lambda t: 1.3 - 0.7 * t)
        w.part = "vineleaf"
        for k in range(4, len(path) - 1, 2):
            g = W.unit(path[k + 1] - path[k - 1])
            n = W.unit(path[k])
            o = np.cross(g, n) * (1 if k % 4 else -1)
            h = W.unit(o + g * 0.6 + n * 0.5)
            T.leaf(w, path[k] + h * 15, h, W.unit(n - h * (n @ h)), 70, 46, skin if k % 6 else lips, fold=0.3, thick=6)
    # behind the face there is nothing but the wood it grew from
    w.part = "bough"
    for i in range(11):
        lon = 1.86 + (math.tau - 3.72) * i / 10
        w.rod(W.resample([pt(lon + 0.10 * math.sin(5 * v + i), v, 16 * math.sin(4 * v + i)) for v in np.linspace(-0.98, 1.36, 40)], 40), 24, 20, 40, skin, normal=W.unit, taper=lambda t: 1.25 - 0.55 * t)
    for i in range(6):
        v = -0.80 + 0.36 * i
        w.rod(W.resample([pt(l, v + 0.08 * math.sin(3 * l + i), 38) for l in np.linspace(1.80, math.tau - 1.80, 40)], 38), 15, 13, 38, hair, normal=W.unit)
    for i, d in enumerate(T.spread(26, 1101, jitter=0.4)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)
    for i in range(10):
        p = pt(1.9 + 0.27 * i, 0.5 * math.sin(i * 2.0), -40)
        w.sow(p, -W.unit(p), W.WATER)


SHOTS = {
    "whole": {"pos": (G * 1150 + S * 90 - U * 60).tolist(), "target": (U * 15).tolist(), "fov": 98},
    "eye": {"pos": (pt(0.62, 0.30, 330)).tolist(), "target": pt(0.25, 0.14, 0).tolist(), "fov": 86},
    "mouth": {"pos": (pt(-0.16, MOUTH - 0.10, 260)).tolist(), "target": pt(0.03, MOUTH + 0.05, -100).tolist(), "fov": 96},
    "behind": {"pos": (-G * 1010 + S * 360 + U * 160).tolist(), "target": (G * 300).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Storybook", "membrane": "Familytree", "cytoplasm": ("Knuckles", "layers"), "sky": "Spooks"}
FLORA = [
    {"species": "FallFern", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Orchid", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("LeafInsect", "Time"), ("LeafInsect", "Charge"), ("TreeFrog", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("Gecko", "Time"))]
HIVES = []
