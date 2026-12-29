"""Twenty mushrooms stand round the core so close that their caps make a second sky, and the hall is the space under it.

The mushrooms are plants (GreatCap, Tools/Build/fungi_figures.py): twelve tall ones hold the roof, four of them airy
Space ones, and eight shorter armoured ones stand between; each is lit by the crystal under its cap. The world laid here is what they fruit from: the split husk at each foot, the white cords that
join the feet, and the spores falling from the gills, which drift from cap to cap and are the line to fly.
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


def build(w):
    for i, d in enumerate(FEET):
        husk(w, d, W.TEAMS[0], i * 1.7, 1.0 if i in TALL else 0.6)
        w.sow(d * FLOOR, d, W.CLIMB if i in SHORT else W.BASKET if TALL.index(i) % 3 == 0 else W.WATER)
    for k, (i, j) in enumerate(neighbours(FEET, 2)):
        cord(w, FEET[i], FEET[j], W.TEAMS[2], k)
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
            spore(w, at, j * 0.7, 1.5 + 0.6 * ((j * 7) % 5) / 4, W.TEAMS[1])                      # one colour, and big enough to follow from cap to cap


def eye(i, j, t, r):
    """A camera between two feet, `r` from the middle of the cell."""
    return (arc(FEET[i], FEET[j], t) * r).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 18, "radius": 1080, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "hall": {"pos": eye(7, 12, 0.5, 640), "target": eye(12, 15, 0.7, 730), "fov": 84},
    "gills": {"pos": eye(10, 7, 0.36, 600), "target": eye(10, 7, 0.02, 810), "fov": 88},
    "floor": {"pos": eye(5, 13, 0.5, 520), "target": eye(5, 0, 0.9, 520), "fov": 84},
}
PARTS = {"nucleus": "Toadstool", "membrane": "Allthewayup", "cytoplasm": ("Understorey", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "GreatCap", "element": "Time", "count": 8, "cap": 8, "sites": W.WATER, "scale": 6.4},
    {"species": "GreatCap", "element": "Space", "count": 4, "cap": 4, "sites": W.BASKET, "scale": 3.2},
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
