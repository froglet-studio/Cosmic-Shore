"""An umbilical cord: one wide vessel with two narrow ones wound round it, once and a half round the core, and the tree it grows from.

The tree has no leaves. Its twigs stand in somebody else's blood and take what they need through their skins, and the two bloods never touch.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "ninemonths"
SEED = 1423
NAME = "Nine Months, Meals Included"
DESCRIPTION = "Everybody had one of these, and nobody remembers it. It is a rope of three pipes. The wide one brings breakfast. The two thin ones go round and round it and take the washing up away. At the far end is a tree with its twigs in somebody else's blood, and it takes what it wants through the bark, and gives back what it does not, and neither of them is ever introduced. The rent is nothing. The notice is about a day. Ride the groove between the pipes all the way round the core, and come out among the twigs."
ORIGIN = {
    "maker": "two people, one of them very small",
    "today": "the three pipes stand empty, and the tree takes nothing from the pool round it",
    "needs": "a plant that draws from one stream and feeds another through a rope of three vessels",
}
WIDE, THIN, LAKE = W.TEAMS
UP = W.unit([0.0, 1.0, 0.12])
Z = np.array([-0.2, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def way(t):
    """The line of the rope: once and a half round the core, from low in front to high at the back left, where the tree is."""
    f = 1.95 - math.tau * 1.42 * t
    y = -430 + 800 * t + 60 * math.sin(math.tau * 1.5 * t)
    r = math.sqrt(max(1.0, (735 + 40 * math.sin(math.tau * 2 * t)) ** 2 - y * y))
    return X * r * math.cos(f) + Z * r * math.sin(f) + UP * y


def rope(w):
    L = W.resample(np.array([way(t) for t in np.linspace(0, 1, 260)]), 40)
    a, b = [], []
    for i, p in enumerate(L):
        g = W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)])
        x = W.unit(p - g * float(p @ g))
        y = np.cross(g, x)
        f = i * 0.185
        for side, out in ((0, a), (math.pi, b)):
            out.append(p + (x * math.cos(f + side) + y * math.sin(f + side)) * 118)
    limb(w, L, (66, 66), 10, 42, 12, "wide", WIDE, band=6)
    for P in (a, b):
        limb(w, P, (36, 36), 7, 38, 11, "thin", THIN, band=5)
    return L


def tree(w, root, d):
    """Where the rope comes from: it splits, and splits, and every twig ends in a bunch of round tips."""
    rng = np.random.default_rng(SEED)
    x, y = W.tangent_pair(d)

    def grow(p, g, long, wide, deep, dom):
        P, h = [p], g
        for _ in range(3):
            h = W.unit(h + rng.normal(size=3) * 0.16 - W.unit(P[-1]) * 0.10)
            P.append(P[-1] + h * long / 3)
        if any(np.linalg.norm(q) > 1135 or np.linalg.norm(q) < 500 or float(q @ Z) > 620 for q in P):
            return
        limb(w, bend(P, 5), (wide, wide * 0.78), 6 if wide > 24 else 5, 38, 11 if wide > 20 else 9, "bough", dom, band=5)
        if deep == 0:
            for j in range(6):
                q = P[-1] + W.unit(h + rng.normal(size=3) * 1.3) * 52
                w.part = "tip"
                n = W.unit(q - P[-1])
                w.plate(q, n, W.tangent_pair(n)[0], (30, 24, 30), dom if j % 3 else W.BLUE)
            return
        u, v = W.tangent_pair(h)
        a = rng.uniform(0, math.tau)
        for j in range(3):
            o = u * math.cos(a + math.tau * j / 3) + v * math.sin(a + math.tau * j / 3)
            grow(P[-1], W.unit(h * 0.75 + o * 0.80), long * 0.80, wide * 0.68, deep - 1, dom)

    for j in range(8):
        a = math.tau * j / 8
        o = x * math.cos(a) + y * math.sin(a)
        grow(root + o * 95, W.unit(d * 0.15 + o), 330, 42, 2, WIDE if j % 2 else THIN)


def pool(w, root):
    """The other one's blood: a wide shallow dish of it behind the tree, coming in at spouts."""
    n = W.unit(root)
    for k, d in enumerate(W.fibonacci(900)):
        c = float(d @ n)
        if c < math.cos(1.02) or float(d @ Z) > 0.50:
            continue
        lump = 1140 + 16 * math.sin(9 * d[0]) * math.sin(8 * d[1])
        w.part = "lake"
        w.plate(d * lump, d, W.tangent_pair(d)[0], (92, 14, 92), W.BLUE if k % 6 == 0 else LAKE)
    x, y = W.tangent_pair(n)
    for j in range(6):
        a = math.tau * j / 6 + 0.4
        d = W.unit(n + (x * math.cos(a) + y * math.sin(a)) * 0.86)
        if float(d @ Z) > 0.45:
            continue
        for s in range(3):
            w.part = "spout"
            w.ring(d * (1100 - 44 * s), d, 58 + 9 * s, 40, 12, 10, LAKE)
        for s in range(5):                                                   # a jet of it
            w.part = "jet"
            q = d * (990 - 54 * s) + x * 16 * math.sin(s * 2 + j)
            if np.linalg.norm(q) > 700:
                w.plate(q, x, d, (26 - 3 * s, 20 - 2 * s, 40), LAKE)


def navel(w, L):
    """The near end: it goes in at a pucker, and there is somebody on the other side of it."""
    p, g = L[0], W.unit(L[0] - L[3])
    x, y = W.tangent_pair(g)
    for k in range(5):
        R = 150 + 48 * k
        m = 15 + 4 * k
        for j in range(m):
            a = math.tau * (j + 0.5 * (k % 2)) / m
            o = x * math.cos(a) + y * math.sin(a)
            q = p + o * R + g * (30 + 52 * math.sin(k * 0.62) - 7 * k * k)
            if 430 < np.linalg.norm(q) < 1150:
                w.part = "skin"
                w.plate(q, W.unit(g + o * (0.7 - 0.35 * k)), o, (math.tau * R / m * 0.86, 13, 46), W.BLUE if k != 0 else LAKE)


def build(w):
    L = rope(w)
    d = W.unit(L[-1] - L[-4])
    tree(w, L[-1] + d * 20, W.unit(d * 0.5 + W.unit(L[-1])))
    pool(w, L[-1])
    navel(w, L)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, Z, 250)
    for k, p in enumerate(e.places(44, 40, 110, low=440)):                   # what is on the menu
        w.part = "meal"
        n = W.unit(rng.normal(size=3))
        w.plate(p, n, W.tangent_pair(n)[0], (28, 20, 28), (WIDE, THIN)[k % 2])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wide", "thin", "bough", "tip", "skin", "spout", "lake")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1150 + UP * 60, UP * 20, 110),
    "rope": eye(way(0.10) * 1.42 + UP * 120, way(0.26), 100),
    "tree": eye(way(1.0) * 0.62 + Z * 560 - UP * 120, way(1.0) * 1.25, 104),
    "back": eye(-Z * 1000 - UP * 260, UP * 120, 106),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Bodyworks", "cytoplasm": ("Bloodstream", "even"), "sky": "River"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Pumpkin", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Whale", "Mass", 2), ("Kangaroo", "Charge", 3), ("Seahorse", "Space", 4), ("Kitten", "Time", 4))]
HIVES = []
