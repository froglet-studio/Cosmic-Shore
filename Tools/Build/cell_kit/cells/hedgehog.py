"""A hedgehog rolled up round the core, nose tucked in, with five thousand spines pointing at everything else.

It is waiting for you to lose interest. It is very good at this.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hedgehog"
SEED = 439
NAME = "Not at Home"
DESCRIPTION = "A hedgehog has rolled itself up round the core with only its nose and its toes showing. Fly in past the nose to the soft side, or outside, down the partings between the spines, among the leaves that are stuck on them."
PARTS = {"nucleus": "Cone", "membrane": "Canopy", "cytoplasm": ("Hibernation", "layers"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "a living hedgehog, that heard something at the edge of the lawn",
    "today": "danger prisms point the same way whatever a creature is doing",
    "needs": "a creature that can close: open, it is soft and grazes, and when something comes near it rolls up and every spine turns outward until the thing has gone",
}
Y = W.unit(np.array([0.05, 0.99, 0.10]))
Z = W.unit(np.array([0.62, 0.0, 0.78]) - Y * (np.array([0.62, 0.0, 0.78]) @ Y))        # the open side
X = np.cross(Y, Z)
SPINE, SKIN, LEAF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def edge(a):
    """How far from the open side the spines begin, at angle `a` round it from the top."""
    return 0.98 + 0.10 * math.cos(a) + 0.03 * math.sin(5 * a)


def coat(w):
    """Spines in whorls that lean back from the opening, with pale tips."""
    n = 0
    for d in W.fibonacci(1500):
        th = math.acos(max(-1, min(1, d @ Z)))
        a = math.atan2(d @ X, d @ Y)
        if th < edge(a) or th > 3.05:
            continue
        g = W.unit(-Z - d * (-Z @ d))                                       # back, away from the opening
        s = np.cross(d, g)
        j = math.sin(n * 2.399)
        lean = 0.62 * math.exp(-((th - edge(a)) / 0.75)) + 0.20 + 0.10 * j
        o = W.unit(d + g * lean + s * 0.16 * math.sin(n * 1.7))
        root = d * 652
        reach = (322 + 40 * j) * (0.72 + 0.28 * min(1, (th - edge(a)) / 0.35))
        P = [root + o * L for L in np.linspace(0, reach, 6)]
        w.part = "spine"
        w.rod(P[:4], 25, 21, reach / 5 * 0.98, SPINE, normal=s, taper=lambda u: 1.1 - 0.25 * u)
        w.part = "tip"
        w.rod(P[3:], 17, 15, reach / 5 * 0.98, W.BLUE, normal=s, taper=lambda u: 1.1 - 0.65 * u)
        n += 1
    w.part = "hide"
    for d in W.fibonacci(1150):
        th = math.acos(max(-1, min(1, d @ Z)))
        if 3.1 > th > edge(math.atan2(d @ X, d @ Y)) - 0.06:
            w.plate(d * 622, d, W.unit(-Z - d * (-Z @ d)), (52, 13, 52), SKIN)


def soft(w):
    """The fringe of coarse fur all round the opening, folded inwards."""
    w.part = "fringe"
    for row in range(4):
        n = 74 - 7 * row
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / n
            th = edge(a) - 0.05 - 0.085 * row
            e = X * math.sin(a) + Y * math.cos(a)
            d = Z * math.cos(th) + e * math.sin(th)
            g = W.unit(Z * math.sin(th) - e * math.cos(th))
            r = 660 - 30 * row
            w.rod([hold(d * r + g * L + d * 0.0016 * L * (120 - L), 486) for L in np.linspace(0, 132 + 20 * math.sin(k * 2.1), 5)], 36, 13, 34, W.BLUE if (k + 2 * row) % 7 == 0 else SKIN, normal=d, taper=lambda u: 1.2 - 0.7 * u)


def face(w):
    """Nose down from the top of the opening, two eyes that are open after all, and four sets of toes from below."""
    c = at(0, 400, 640)
    look = W.unit(at(0, -0.96, 0.20))
    up = W.unit(Z - look * (Z @ look))
    skull = B.Body(B.path([at(0, 610, 560), c, c + look * 130, c + look * 260], 30), [(0, 226), (0.4, 190), (0.68, 104), (1, 44)], [(0, 160), (0.4, 150), (0.68, 92), (1, 42)], back=up)
    tip = skull.path(1.0)
    w.part = "nose"
    for i, r in enumerate((50, 38, 18)):
        w.ring(tip + look * (12 + 17 * i), look, r, 18, 17, (9, 7, 4)[i], LEAF)
    for m in (-1, 1):
        w.part = "eye"
        q, o = skull.at(0.55, m * 0.92, 8), skull.out(0.55, m * 0.92)
        o = W.unit(o + look * 0.3)
        w.plate(q + o * 26, o, look, (42, 16, 42), W.BLUE)
        for i, r in enumerate((41, 62)):
            w.ring(q + o * (15 - 9 * i), o, r, 19, 17, 11 + 5 * i, LEAF, face="axis")
        w.part = "ear"
        q, o = skull.at(0.24, m * 0.98, 4), skull.out(0.24, m * 0.98)
        s = W.unit(np.cross(o, look))
        for i in range(2):
            for j in range(5):
                b = (j - 2) * 0.60
                d = o * math.cos(b) + s * math.sin(b)
                w.plate(q + o * 10 + d * (42 + 44 * i), look, d, (40 + 18 * i, 18, 40), LEAF if i == 0 else SKIN)
        w.part = "whisker"
        for j in range(4):
            q, o = skull.at(0.84, m * (0.9 + 0.3 * j), 4), skull.out(0.84, m * (0.9 + 0.3 * j))
            w.rod([hold(q + o * L + look * 0.15 * L - Y * 0.0009 * L * L, 480) for L in np.linspace(6, 170, 5)], 7, 7, 38, W.BLUE, normal=look)
    w.part = "face"
    B.tufts(w, skull, 19, 36, lambda s, f, i, q: W.BLUE if (3 * i + q) % 12 == 0 else SKIN, along=-1, out=0.12, long=1.6, thick=13, seed=3)
    for k, (x, y, z, s) in enumerate(((-190, -430, 700, 1.25), (190, -430, 700, 1.25), (-480, -240, 640, 1.0), (480, -240, 640, 1.0))):
        q = at(x, y, z)
        inn = W.unit(Y * 0.92 + Z * 0.12 - X * 0.40 * np.sign(x) * (abs(x) > 300))
        root = hold(q - inn * 130 * s, 560, 1000)
        leg = B.Body(B.path([root, (root + q) / 2 + W.unit(q) * 16, q + inn * 20], 12), 50 * s)
        w.part = "leg"
        B.tufts(w, leg, 7, 27, lambda s_, f, i, q_: SKIN, along=1, out=0.08, long=1.3, thick=13, seed=9 + k)
        w.part = "toe"
        o = W.unit(q)
        side = W.unit(np.cross(o, inn))
        for j in range(5):
            b = (j - 2) * 0.34
            d = W.unit(inn * math.cos(b) + side * math.sin(b))
            w.rod([q + inn * 26 * s + d * L * s for L in (10, 38, 66)], 22 * s, 22, 27 * s, LEAF, normal=o)
            w.rod([q + inn * 26 * s + d * L * s - o * 0.002 * L * L for L in (80, 104, 126)], 12 * s, 12, 24 * s, W.BLUE, normal=o, taper=lambda u: 1.2 - 0.7 * u)


def litter(w):
    """Dead leaves, run through on the spines, and a drift of them underneath."""
    rm = D.Room(w)
    n = 0

    def leaf(c, o, g, L, wide):
        s = np.cross(o, g)
        for i in range(7):
            t = (i + 0.5) / 7
            wd = wide * math.sin(math.pi * min(1, t * 0.94 + 0.05)) ** 0.75
            m = c + g * (t - 0.5) * L + o * 26 * (2 * t - 1) ** 2
            for h in (-1, 1):
                w.plate(m + s * h * (wd * 0.27 + 5) + o * wd * 0.10, W.unit(o - s * h * 0.35), W.unit(g + s * h * 0.35), (wd * 0.50, 30, L / 7 * 0.90), LEAF)
            w.plate(m, o, g, (8, 14, L / 7 * 0.94), W.BLUE)
    for i, d in enumerate(W.fibonacci(190)):
        th = math.acos(max(-1, min(1, d @ Z)))
        down = d @ Y < -0.55
        if th < 1.18 or not (down or i % 3 == 0):
            continue
        u, v = W.tangent_pair(d)
        a = i * 2.4
        c = d * (1075 if not down else 1086 - 34 * (i % 2))
        if rm.free(c, 66, 4):
            w.part = "leaf"
            leaf(c, W.unit(d + 0.25 * u * math.sin(i)), W.unit(u * math.cos(a) + v * math.sin(a)), 200, 104)
            if n % 3 == 0:
                w.sow(c - d * 40, -d if down else d, W.CLIMB)
            rm.see()
            n += 1


def build(w):
    face(w)
    soft(w)
    coat(w)
    litter(w)
    B.first(w, "nose", "eye", "ear", "toe", "face", "whisker", "leaf", "leg", "fringe", "spine")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(60, 40, 1150).tolist(), "target": at(0, 50, 0).tolist(), "fov": 108},
    "nose": {"pos": at(420, 330, 1000).tolist(), "target": at(-20, 330, 600).tolist(), "fov": 80},
    "back": {"pos": at(1000, 560, 60).tolist(), "target": at(0, 60, -330).tolist(), "fov": 108},
    "under": {"pos": at(-420, -560, 860).tolist(), "target": at(120, -240, 300).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Earthstar", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Time"), ("Weevil", "Mass"), ("Earwig", "Charge"), ("Moth", "Space"))]
HIVES = []
