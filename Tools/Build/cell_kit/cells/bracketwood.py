"""Eight hollow trunks run from the core to the rim, and a stair of shelves winds up each.

The trunks and their shelves are plants (ShelfStair, Tools/Build/fungi_figures.py), one grown on the head of another, so
a whole flight is two crystals high. The world laid here is what was there before the fungus: the flared roots, the
broken crowns, and the fallen boughs between the trunks with their bark peeling open.
"""
import math

import numpy as np

import world as W
from ground import FLOOR, neighbours

KEY = "bracketwood"
SEED = 6
NAME = "Bracket Wood"
DESCRIPTION = "Eight dead trunks, each with shelves of fungus winding up it like a stair. Spiral up the shelves or drop down the hollow middle past the two lights inside."
ORIGIN = {
    "maker": "living plants: the shelves and the weave they climb grew out from the crystal inside the trunk",
    "today": "Shelf Stair grows each flight at this cell's PlantScale; roots, crowns and boughs are laid by the world",
    "needs": "plants that take root on another plant's old body, so a second flight starts by itself where the first one ended",
}
TRUNKS = [W.unit(np.array([a, b, c], float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
SCALE = 6.3
FLIGHT = 58.0 * SCALE              # one plant's height
FIRST = FLOOR + 14


def roots(w, d, dom, turn):
    """Buttress roots: ten ridges that leave the trunk's foot, fork and creep out over the core."""
    u, v = W.tangent_pair(d)
    w.part = "root"
    for k in range(10):
        a = turn + k * math.tau / 10
        for m in (-1, 1):
            def path(t, m=m):
                b = a + m * 0.17 * t ** 1.6 + 0.10 * math.sin(4 * t + k)
                o = u * math.cos(b) + v * math.sin(b)
                return W.unit(d * FLOOR + o * (60 + 128 * t)) * (FLOOR + 3 + 58 * (1 - t) ** 3) + np.cross(d, o) * m * 7
            w.rod([path(t) for t in np.linspace(0, 1, 12)], 9, 11, 17, dom if m > 0 else W.BLUE, normal=W.unit, taper=lambda t: 1.3 - 0.85 * t)


def crown(w, d, dom, turn):
    """Where the trunk broke: long splinters standing at different heights round an open mouth."""
    u, v = W.tangent_pair(d)
    top = FIRST + 2 * FLIGHT + 6
    w.part = "crown"
    for k in range(18):
        a = turn + k * math.tau / 18
        o = u * math.cos(a) + v * math.sin(a)
        L = 10 + 13 * (1 + math.sin(3 * a + turn)) * (1.0 if k % 2 else 0.6)
        w.plate(d * (top + L / 2) + o * 54, W.unit(o - d * 0.1), W.unit(d + o * 0.1), (12, 4, L), dom if k % 3 else W.BLUE)


def bough(w, a, b, dom, k):
    """A fallen bough lying from one root to the next: strips of bark round a hollow, peeling back along the top."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    w.part = "bough"
    n = 30
    for j in range(n):
        t = 0.24 + 0.52 * j / (n - 1)
        g = span * t
        d = W.unit((a * math.sin(span - g) + b * math.sin(g)) / math.sin(span))
        along = W.unit(np.cross(side, d))
        r = 25 + 5 * math.sin(j * 0.5 + k)
        c = d * (FLOOR + 30 + 16 * math.sin(math.pi * j / (n - 1))) + side * 18 * math.sin(j * 0.21 + k)
        for i in range(9):
            q = i * math.tau / 9 + 0.12 * j
            up = math.cos(q)
            if up > 0.72:                                 # split open along its back
                continue
            o = d * up + side * math.sin(q)
            peel = 6 * max(0.0, up) * (1 + math.sin(j * 0.9 + i))
            w.plate(c + o * (r + peel), o, along, (11, 3, span * 0.52 / n * FLOOR * 0.92), W.BLUE if i == 4 else dom)
        if j % 6 == 3:
            m = 1 if j % 12 == 3 else -1
            w.sow(c + side * m * (r + 5) + d * 4, W.unit(side * m + d * 0.7), W.LEDGE)
        if j % 6 == 0:
            at = W.unit(c + side * (52 if j % 12 else -52))
            w.sow(at * (FLOOR + 2), at, W.BED)


def build(w):
    for i, d in enumerate(TRUNKS):
        roots(w, d, W.TEAMS[i % 3], i * 0.6)
        crown(w, d, W.TEAMS[(i + 1) % 3], i * 1.1)
        w.sow(d * FIRST, d, W.WATER)
        w.sow(d * (FIRST + FLIGHT), d, W.CLIMB)
    for k, (i, j) in enumerate(neighbours(TRUNKS, 3)):
        bough(w, TRUNKS[i], TRUNKS[j], W.TEAMS[k % 3], k)


C0 = TRUNKS[7]
U0, V0 = W.tangent_pair(C0)
SHOTS = {
    "whole": {"azimuth": 26, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "stair": {"pos": (C0 * 640 + U0 * 330 + V0 * 60).tolist(), "target": (C0 * 830).tolist(), "fov": 74},
    "hollow": {"pos": (C0 * 1050 + U0 * 8).tolist(), "target": (C0 * 600 + U0 * 20).tolist(), "fov": 88},
    "floor": {"pos": [560, 330, 40], "target": [350, 330, 400], "fov": 84},
}
FLORA = [
    {"species": "ShelfStair", "element": "Time", "count": 8, "cap": 8, "sites": W.WATER, "scale": SCALE},
    {"species": "ShelfStair", "element": "Space", "count": 8, "cap": 8, "sites": W.CLIMB, "scale": SCALE / 2},
    {"species": "Trumpet", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.9},
    {"species": "Trumpet", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.5},
    {"species": "Morel", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 2.0},
    {"species": "GhostBells", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.1},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Time"), ("Swift", "Space"), ("Rootvole", "Space"), ("Wisp", "Time"), ("Weaver", "Time"))]
HIVES = [("Bee Hive", "Time")]
