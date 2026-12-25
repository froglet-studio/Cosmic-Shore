"""Twenty mushrooms stand round the core so close that their caps make a second sky, and the hall is the space under it.

Six of them are laid by the world and stand from the first moment: a hollow stem, a cap of overlapping scales, and gills hung under it
like the leaves of a book, with room to fly between. The other fourteen are plants (GreatCap, Tools/Build/fungi_figures.py) that grow in
between them. The rest of the world is what they fruit from: the split husk at each foot, the cords that join the feet, and the spores
falling from the gills, which drift from cap to cap and are the line to fly.
"""
import math

import numpy as np

import world as W
from ground import FLOOR, arc, cord, husk, neighbours, tour

KEY = "gillhall"
SEED = 11
NAME = "Gill Hall"
DESCRIPTION = "Giant mushrooms roof the core. Fly the hall under their caps, between the gills, and follow the falling spores from one light to the next."
ORIGIN = {
    "maker": "living plants: each mushroom grew outward from the crystal under its cap, and the cords are the one body that fruited them all",
    "today": "the GreatCap species grows the mushrooms at this cell's PlantScale (FigureFlora); husks, cords and spores are laid by the world",
    "needs": "a plant that spreads underground: a cord that creeps from a grown fruit and raises the next one where it ends",
}
FEET = W.fibonacci(20)
TALL = [i for i in range(20) if i % 5 not in (1, 3)]
SHORT = [i for i in range(20) if i % 5 in (1, 3)]
GREAT = [i for n, i in enumerate(TALL) if n % 2 == 0]                         # the six that are always here
UNDER = 800.0                     # just below the gills


def spore(w, at, turn, size, dom):
    """One spore: a grain with three short wings."""
    d = W.unit(at)
    u, v = W.tangent_pair(d)
    w.add(at, W.frame(d, u), (5 * size, 5 * size, 11 * size), W.BLUE)
    for k in range(3):
        a = turn + k * math.tau / 3
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(at + o * 8.5 * size - d * 3 * size, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (5 * size, 1.8, 10 * size), dom)


def great(w, d, wide, high, k):
    """A mushroom as big as a square: stem, ring, gills and cap."""
    x, y = W.tangent_pair(d)
    o = lambda a: x * math.cos(a) + y * math.sin(a)
    foot, neck = FLOOR + 12, high - wide * 0.34
    rows = int((neck - foot) / 42)
    for i in range(rows):                                         # the stem, swollen at the foot, in twisted courses
        t = i / (rows - 1)
        r = 78 - 34 * math.sin(math.pi * min(1, 0.55 * t + 0.12)) + 22 * t ** 4
        n = 11
        for j in range(n):
            a = math.tau * (j + 0.35 * i) / n + k
            if i in (2, 3) and j < 4:                             # a door
                continue
            w.part = "stem"
            w.plate(d * (foot + 42 * (i + 0.5)) + o(a) * r, o(a), d, (math.tau * r / n * 0.90, 9, 39), W.BLUE if i % 5 == 4 else W.TEAMS[0])
    w.part = "skirt"
    w.ring(d * (neck - 58), d, 92, 40, 9, 16, W.TEAMS[0], face="axis")
    dome = lambda q: (wide * math.sin(q), neck + wide * 0.62 * math.cos(q) - wide * 0.17)    # q 0 at the crown, a quarter turn and more at the rim
    n = 30
    for j in range(n):                                            # the gills: every other one stops short of the stem
        a = math.tau * j / n + 0.1 * k
        inner = 0.36 if j % 2 == 0 else 0.62
        L = [d * (dome(q)[1] - 26 - 0.13 * wide * math.sin(math.pi * min(1, (s - 0.2) / 0.8))) + o(a) * wide * s for s in np.linspace(inner, 0.94, 7) for q in (math.asin(min(1, s)),)]
        w.part = "gill"
        for p, q in zip(L[:-1], L[1:]):
            s = np.linalg.norm((p + q) / 2 - d * ((p + q) / 2 @ d)) / wide
            deep = wide * 0.30 * math.sin(math.pi * min(0.96, max(0.10, (s - 0.12) / 0.92))) ** 0.7
            w.plate((p + q) / 2 - d * deep * 0.42, np.cross(o(a), d), q - p, (deep, 6, np.linalg.norm(q - p) * 0.94), W.BLUE if j % 6 == 0 else W.TEAMS[1])
    for i, q in enumerate(np.linspace(0.14, 1.72, 11)):           # the cap, in scales that shed the rain outward
        r, z = dome(q)
        m = max(5, int(math.tau * r / 62))
        slope = W.unit(np.array([math.cos(q), -0.62 * math.sin(q)]))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            along = o(a) * slope[0] + d * slope[1]
            out = W.unit(-o(a) * slope[1] + d * slope[0])
            w.part = "wart" if (i * 5 + j * 3) % 13 == 0 else "cap"
            w.plate(d * z + o(a) * r + out * (12 if w.part == "wart" else 0), W.unit(out + along * 0.10), along, (math.tau * r / m * 0.92, 16 if w.part == "wart" else 10, wide * 0.153), W.BLUE if w.part == "wart" or i == 10 else W.TEAMS[2])


def build(w):
    for k, i in enumerate(GREAT):
        great(w, FEET[i], (300, 250, 275)[k % 3], (985, 900, 940)[k % 3], k)
    for i, d in enumerate(FEET):
        if i in GREAT:
            continue
        husk(w, d, W.TEAMS[0], i * 1.7, 1.0 if i in TALL else 0.6)
        w.sow(d * FLOOR, d, W.CLIMB if i in SHORT else W.WATER)
    for k, (i, j) in enumerate(neighbours(FEET, 2)):
        cord(w, FEET[i], FEET[j], W.TEAMS[0], k)
    for i, d in enumerate(W.fibonacci(26)):
        w.sow(d * FLOOR, d, W.BED if i % 2 else W.LEDGE)
    w.part = "spore"
    order = [TALL[i] for i in tour(FEET[TALL])]
    for k in range(12):
        a, b = FEET[order[k]], FEET[order[(k + 1) % 12]]
        side = W.unit(np.cross(a, b))
        span = math.acos(float(np.dot(a, b)))
        n = int(span * UNDER / 24)
        for j in range(n):                                # two rows, an open lane between them, sinking between caps
            t = (j + 0.5) / n
            at = arc(a, b, t) * (UNDER - 90 * math.sin(math.pi * t)) + side * (62 + 12 * math.sin(j * 1.9)) * (1 if j % 2 else -1)
            spore(w, at, j * 0.7, 1.5 + 0.6 * ((j * 7) % 5) / 4, W.TEAMS[1])


def eye(i, j, t, r):
    """A camera between two feet, `r` from the middle of the cell."""
    return (arc(FEET[i], FEET[j], t) * r).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 18, "radius": 1080, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "hall": {"pos": eye(7, 12, 0.5, 640), "target": eye(12, 15, 0.7, 730), "fov": 84},
    "gills": {"pos": eye(10, 7, 0.36, 600), "target": eye(10, 7, 0.02, 810), "fov": 88},
    "floor": {"pos": eye(5, 13, 0.5, 520), "target": eye(5, 0, 0.9, 520), "fov": 84},
}
PARTS = {"nucleus": "Druse", "membrane": "Roots", "cytoplasm": ("Spore", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "GreatCap", "element": "Time", "count": 6, "cap": 6, "sites": W.WATER, "scale": 4.2},
    {"species": "GreatCap", "element": "Mass", "count": 8, "cap": 8, "sites": W.CLIMB, "scale": 1.95},
    {"species": "LanternCap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 2.0},
    {"species": "GhostBells", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 2.2},
    {"species": "Morel", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.8},
    {"species": "Earthstar", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Rootvole", "Time"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Weaver", "Space"), ("Spore", "Mass"))]
HIVES = []
