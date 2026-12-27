"""One oak that came down so long ago that it has met itself on the far side.

It is hollow right round. The heart went first, then the owls moved in. There are windows where the boughs were.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "longhollow"
SEED = 1221
NAME = "The Long Hollow"
DESCRIPTION = "One fallen oak, so long that it goes right round the world and very nearly meets itself. All of it is hollow. Fly in where the roots are, past shelves of fungus and rings of light from the holes where the branches were, once round, and out at the broken end you will find you started from."
ORIGIN = {
    "maker": "fallen flora, and a hundred years of beetles",
    "today": "a dead stem is as solid as a live one",
    "needs": "a flora that rots from the inside out, so what it leaves standing is a road",
}
AX = W.unit(np.array([0.30, 0.90, 0.32]))
X, Y = W.tangent_pair(AX)
R0 = 775.0
SPAN = math.tau * 0.915


def spine(t):
    """The middle of the log, 0 at the roots to 1 at the break: once round, with a sag and a wander."""
    b = SPAN * t
    lat = 0.17 * math.sin(2 * b + 0.6) + 0.07 * math.sin(5 * b)
    return ((X * math.cos(b) + Y * math.sin(b)) * math.cos(lat) + AX * math.sin(lat)) * (R0 + 34 * math.sin(3 * b + 1))


def girth(t):
    return 186 - 46 * t + 58 * math.exp(-(t / 0.035) ** 2)


N, M = 26, 132
PATH, TAN, _x, _y = T.frames([spine(t) for t in np.linspace(0, 1, M + 1)])
OUT = W.unit(PATH - TAN * (PATH * TAN).sum(1)[:, None])
SIDE = np.cross(TAN, OUT)
HOLES = [(8, 0.3, 1.5), (20, 2.6, 1.3), (30, -0.9, 1.6), (43, 1.4, 1.4), (55, 3.4, 1.5), (67, 0.0, 1.7), (79, 2.1, 1.3), (90, -1.4, 1.5), (102, 0.9, 1.4), (112, 3.0, 1.5), (123, -0.4, 1.3)]


def skin(j, a, r):
    return PATH[j] + (OUT[j] * math.cos(a) + SIDE[j] * math.sin(a)) * r


def build(w):
    bark, fungus, moss = W.TEAMS
    ridge = lambda a, j: 1 + 0.050 * math.cos(7 * a + 0.05 * j) + 0.03 * math.sin(3 * a + 0.13 * j)
    ang = [math.tau * i / N for i in range(N + 1)]

    def hole(i, j):
        a = (ang[i] + ang[i + 1]) / 2
        if j > M - 6 and (math.sin(i * 2.7) * 3 + 3) > M - 1 - j:   # the broken end, in splinters
            return True
        for hj, ha, s in HOLES:
            da = (a - ha + math.pi) % math.tau - math.pi
            if (da / (0.33 * s)) ** 2 + ((j + 0.5 - hj) / (2.2 * s)) ** 2 < 1:
                return True
        return False
    w.part = "bark"                                             # moss along the top of it, and rot along the bottom
    f = lambda u, v: skin(int(round(v)), u, girth(v / M) * ridge(u, v))
    grain = lambda i, j: moss if math.cos((ang[i] + ang[i + 1]) / 2 - 0.5 * math.sin(j * 0.11)) > 0.78 and (i * 7 + j * 5) % 9 else fungus if math.cos((ang[i] + ang[i + 1]) / 2 - 0.6 * math.sin(j * 0.09)) < -0.72 and (i * 5 + j * 3) % 8 else bark
    T.sheet(w, f, ang, list(range(M + 1)), grain, thick=7, skip=hole)
    w.part = "stub"                                             # a collar round each hole, and what is left of the bough
    for k, (hj, ha, s) in enumerate(HOLES):
        c = skin(hj, ha, girth(hj / M) * 1.02)
        n = W.unit(c - PATH[hj])
        b = np.cross(TAN[hj], n)
        rr = 60 * s
        tall = 70 + 130 * (k % 3 == 1)
        for q in range(12):
            a = q * math.tau / 12
            o = TAN[hj] * math.cos(a) + b * math.sin(a)
            h = tall * (0.7 + 0.3 * math.sin(q * 2.2))
            p = c + o * (rr + 10) + n * (h / 2 - 8)
            if np.linalg.norm(p + n * h / 2) > 1150 or np.linalg.norm(p + n * h / 2) < 440:
                continue
            w.plate(p, o, n, (math.tau * rr / 12 * 0.95, 12, h), bark)
    w.part = "bracket"                                          # shelves of fungus, inside and out
    for k in range(70):
        j = 4 + int((k * 0.618 % 1) * (M - 12))
        a = k * W.GOLDEN
        if any(abs(j - hj) < 6 and abs((a - ha + math.pi) % math.tau - math.pi) < 0.9 for hj, ha, _s in HOLES):
            continue
        inner = k % 3 != 0
        g = girth(j / M)
        o = OUT[j] * math.cos(a) + SIDE[j] * math.sin(a)
        n = -o if inner else o
        p = PATH[j] + o * g * (0.90 if inner else 1.10)
        L = (50 if inner else 74) + 14 * math.sin(k * 1.9)
        c = np.cross(TAN[j], n)
        shelf = lambda u, v: p + n * L * (0.10 + 0.90 * v) * math.sin(math.pi * (0.10 + 0.80 * u)) ** 0.6 + c * (u - 0.5) * 2 * L + TAN[j] * (L * 0.30 * v * v)
        T.sheet(w, shelf, np.linspace(0, 1, 6), np.linspace(0, 1, 4), fungus, thick=14)
        if np.linalg.norm(p) > 440 and k % 4 == 0:
            w.sow(p - n * 2, n, W.WATER)
    w.part = "root"                                             # the plate it tore up when it went
    for k in range(17):
        a = k * math.tau / 17 + 0.1 * math.sin(k * 3.0)
        o = OUT[0] * math.cos(a) + SIDE[0] * math.sin(a)
        L = 210 + 60 * math.sin(k * 2.3)
        path = [PATH[0] + o * (girth(0) * 0.98 + L * t) - TAN[0] * (26 + 120 * t * t) + np.cross(TAN[0], o) * 46 * math.sin(4 * t + k) for t in np.linspace(0, 1, 9)]
        path = [p for p in path if 440 < np.linalg.norm(p) < 1150]
        if len(path) > 2:
            w.rod(W.resample(path, 38), 36, 28, 38, bark, normal=lambda p: TAN[0], taper=lambda t: 1.25 - 0.80 * t)
    w.part = "sprout"                                           # and along its back, its own seedlings
    for k in range(31):
        j = 5 + k * 4
        a = 0.85 * math.sin(k * 2.1)
        if any(abs(j - hj) < 4 and abs(a - ha) < 0.9 for hj, ha, _s in HOLES):
            continue
        p = skin(j, a, girth(j / M) * 1.10)
        d = W.unit(p)
        h = min(205 + 60 * math.sin(k * 1.3), 1120 - np.linalg.norm(p) - 40)
        if h < 60:
            continue
        w.rod([p + d * h * t for t in np.linspace(0.04, 1, 6)], 10, 10, h / 6, bark)
        for q in range(13):
            o = T.round_about(d, q * W.GOLDEN + k)
            g = W.unit(o + d * 0.4)
            T.leaf(w, p + d * h * (0.36 + 0.050 * q) + g * 8, g, d, 74, 46, moss, fold=0.3, thick=5)
    for j in range(3, M - 3, 5):                                # inside, along the floor of it
        p = skin(j, math.pi + 0.5 * math.sin(j), girth(j / M) * 0.90)
        if np.linalg.norm(p) > 450:
            w.sow(p, W.unit(PATH[j] - p), W.BED)
    for d in T.spread(14, 1221, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": (AX * 960 + X * 560).tolist(), "target": (-AX * 60).tolist(), "fov": 104},
    "roots": {"pos": (PATH[0] - TAN[0] * 430 + OUT[0] * 60).tolist(), "target": PATH[9].tolist(), "fov": 92},
    "inside": {"pos": PATH[36].tolist(), "target": PATH[48].tolist(), "fov": 104},
    "back": {"pos": (PATH[60] + OUT[60] * 340 + SIDE[60] * 150).tolist(), "target": PATH[76].tolist(), "fov": 92},
}
PARTS = {"nucleus": "Snailhouse", "membrane": "Treetown", "cytoplasm": ("Oakfall", "layers"), "sky": "Redwoods"}
FLORA = [
    {"species": "LanternCap", "element": "Charge", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.5},
    {"species": "GlowThreads", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("Ant", "Space"), ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Gecko", "Charge"))]
HIVES = []
