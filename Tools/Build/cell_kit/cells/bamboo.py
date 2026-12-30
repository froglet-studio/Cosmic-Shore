"""A bamboo grove with one path through it, wound from pole to pole, the stems bowing together overhead.

Bamboo comes up as thick as it will ever be and only gets longer, joint by joint, so a grove is all one line repeated:
the joints are what the eye counts and what makes the speed. The path is the only place without stems.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "bamboo"
SEED = 111
NAME = "Bamboo Path"
DESCRIPTION = "One path spirals from pole to pole under bowing bamboo. Hold the path flat out and let the joints flicker past, or cut across the grove to the next turn."
ORIGIN = {
    "maker": "a living plant that spreads underground and comes up everywhere but where it is trodden",
    "today": "Reed grows single jointed stalks from one crystal; whatever flies through a stand eats a lane open",
    "needs": "a stand that shares one root and sends up new stems at its edge, and leaves alone a lane that is flown often",
}
TURNS = 3.0
CAP = 0.30


def path(t):
    """The spiral on the core: t from 0 (one pole) to 1 (the other). Returns (direction, travel, side)."""
    def at(t):
        z = math.cos(CAP + (math.pi - 2 * CAP) * t)
        a = TURNS * math.tau * t
        r = math.sqrt(max(0, 1 - z * z))
        return np.array([r * math.cos(a), r * math.sin(a), z]) @ TILT
    p = at(t)
    go = W.unit(at(t + 0.002) - at(t - 0.002))
    go = W.unit(go - p * np.dot(go, p))
    return p, go, np.cross(p, go)


TILT = W.frame([0.35, 0.86, 0.36], [0.9, -0.3, 0.1]).T
_t = np.linspace(0, 1, 1200)
_d = np.array([path(t)[0] for t in _t])
_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_d, axis=0), axis=1))] * 560
LONG = float(_s[-1])


def culm(w, foot, d, lean, H, bow, r, dom, k):
    """A stem of long hollow joints, each closed by a ring, bowing further the higher it goes, with sprays at the top joints."""
    p = lambda t: foot + d * H * (t - 0.16 * bow * t ** 3) + lean * H * 0.62 * bow * t ** 2.6
    n = max(6, int(H / 50))
    ts = np.linspace(0, 1, n + 1) ** 0.94
    P = [p(t) for t in ts]
    for j in range(n):
        go = P[j + 1] - P[j]
        f = 1.1 - 0.62 * j / n
        L = np.linalg.norm(go)
        w.part = "culm"
        w.add((P[j] + P[j + 1]) / 2, W.frame(go, lean), (r * f, r * f, L * 0.84), dom)
        w.part = "joint"
        w.add(P[j + 1], W.frame(go, lean), (r * f * 1.55, r * f * 1.55, 3.6), W.BLUE)
        if j >= n * 0.45:
            w.part = "spray"
            for i in range(1 if j < n - 2 else 2):
                o = T.round_about(W.unit(go), (j * 2.4 + i * 3.1 + k))
                g = W.unit(o + W.unit(go) * 0.7)
                tip = P[j + 1] + g * 26
                w.add(P[j + 1] + g * 15, W.frame(g, d), (2.6, 2.6, 17), dom)
                for m in (-1, 0, 1):
                    h = W.unit(g * 0.9 + np.cross(g, d) * m * 0.75 - d * 0.55)
                    w.plate(tip + h * 21, np.cross(h, np.cross(d, h) + 0.01), h, (10, 2.2, 38), dom if (i + j + m) % 5 else W.BLUE)
    return p


def build(w):
    n = int(LONG / 74)
    for k in range(n):
        t = float(np.interp((k + 0.5) / n * LONG, _s, _t))
        p, go, side = path(t)
        dom = W.TEAMS[int(t * 15) % 3]
        for m in (-1, 1):
            for row in range(2):
                if row and (k + (m > 0)) % 2:
                    continue
                x = m * (88 + 62 * row + 10 * math.sin(k * 2.1 + m))
                d = W.unit(p * T.FLOOR + side * x + go * (37 * row + 9 * math.sin(k * 3.7)))
                H = 430 + 70 * math.sin(k * 1.3 + m) + 130 * row
                culm(w, d * (T.FLOOR + 2), d, W.unit(-side * m + go * 0.25 * math.sin(k * 0.9)), H, 1.0 - 0.45 * row, 13 + 3 * row, dom, k + 2 * m + row)
        if k % 2 == 0:                                          # new shoots at the edge of the path, wrapped in sheaths
            m = 1 if k % 4 else -1
            d = W.unit(p * T.FLOOR + side * m * 58)
            h = 26 + 40 * (0.5 + 0.5 * math.sin(k * 1.9))
            w.part = "shoot"
            for j in range(3):
                for i in range(3):
                    o = T.round_about(d, i * math.tau / 3 + j * 1.05)
                    w.plate(d * (T.FLOOR + 6 + h * (0.2 + 0.30 * j)) + o * (9 - 2.6 * j), W.unit(o + d * 0.24), W.unit(d - o * 0.24), (12 - 3 * j, 2.6, h * 0.42), dom if j else W.BLUE)
        w.part = "root"
        a = d_at = W.unit(p * T.FLOOR + side * 118) * (T.FLOOR + 3)
        b = W.unit(p * T.FLOOR - side * 118) * (T.FLOOR + 3)
        if k % 3 == 0:                                          # the running root shows where it crosses under the path
            w.rod([W.unit(a + (b - a) * s + go * 14 * math.sin(6 * s + k)) * (T.FLOOR + 3) for s in np.linspace(0, 1, 12)], 7, 5, 24, W.BLUE, normal=W.unit, taper=lambda s: 0.8 + 0.5 * abs(2 * s - 1))
        if k % 2:
            w.sow(d_at, W.unit(d_at), W.BED)
        if k % 6 == 1:
            w.sow(p * (T.FLOOR + 2), p, W.WATER)
        if k % 4 == 2:
            q = W.unit(p * T.FLOOR - side * 88)
            w.sow(q * (T.FLOOR + 250) + side * 14, W.unit(side + q * 0.3), W.CLIMB)
    leaf, sprout, cane = W.TEAMS

    def age(p, i):
        """Groves: old canes gold, young ones violet, and the green ones between them the colour of the leaf."""
        u = math.sin(p[0] / 330 + 1) * math.cos(p[1] / 330)
        return cane if u > 0.20 else sprout if u < -0.14 else leaf
    detail.paint(w, culm=age, spray=leaf, shoot=sprout)


T0 = 0.42
P0, G0, S0 = path(T0)
P1 = path(T0 + 0.025)[0]
SHOTS = {
    "whole": {"azimuth": 40, "elevation": 20, "radius": 1050, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "path": {"pos": (P0 * 545).tolist(), "target": (P1 * 560).tolist(), "fov": 92},
    "side": {"pos": (P0 * 690 + S0 * 330).tolist(), "target": (P0 * 640).tolist(), "fov": 78},
    "above": {"pos": (P0 * 1130 - G0 * 200).tolist(), "target": (P1 * 600 + G0 * 100).tolist(), "fov": 78},
}
PARTS = {"nucleus": "Twolefttofind", "membrane": "Bamboo", "cytoplasm": ("Overthebar", "pillars"), "sky": "Bothways"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 18, "cap": 28, "sites": W.BED, "scale": 1.3},
    {"species": "Lotus", "element": "Time", "count": 8, "cap": 10, "sites": W.WATER, "scale": 0.9},
    {"species": "Haircap", "element": "Space", "count": 14, "cap": 22, "sites": W.BED, "scale": 1.0},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.1},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.3},
    {"species": "Rosette", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.1},
    {"species": "LeafSpray", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Swift", "Time"), ("Swift", "Mass"), ("Glasscud", "Space"), ("Silkmoth", "Charge"), ("Heron", "Time"))]
HIVES = [("Bee Hive", "Time")]
