"""A cube with a square hall cut through the middle of every side, and through the middle of every block that was left,
and a square window in every wall of those. The same cut three times over, each a third the size of the last.
"""
import itertools

import numpy as np

import world as W

KEY = "menger"
SEED = 197
NAME = "Square Halls"
DESCRIPTION = "One great cube, cut through and through by square halls, and every block that is left cut through again. Violet is the outside, teal the great halls, gold the narrow ones. From anywhere you can see right through to the sky."
ORIGIN = {
    "maker": "eaten by a crystal eater that always takes the middle of whatever is left",
    "today": "the world lays the cube; eaters in the game bite where they land, not where the middle is",
    "needs": "an eater that measures a block before it bites",
}
UNIT = 148.0                                                   # a small block: nine of them to a side
TURN = W.frame([0.34, 0.42, 0.84], [-0.25, 0.9, -0.36])


def full(c):
    """Whether small block c (three numbers, 0 to 8) is still there after two cuts."""
    if min(c) < 0 or max(c) > 8:
        return False
    big = sum(x // 3 == 1 for x in c) >= 2
    small = sum(x % 3 == 1 for x in c) >= 2
    return not big and not small


def build(w):
    E = np.eye(3)
    third = UNIT / 3
    for c in itertools.product(range(9), repeat=3):
        if not full(c):
            continue
        mid = (np.array(c, float) - 4) * UNIT
        for i, s in itertools.product(range(3), (-1, 1)):
            n = list(c)
            n[i] += s
            if full(n):
                continue
            out = min(n) < 0 or max(n) > 8
            hall = not out and sum(x // 3 == 1 for x in n) >= 2
            w.part = "outside" if out else "hall" if hall else "passage"
            colour = W.RUBY if out else W.JADE if hall else W.GOLD
            a, b, u = E[i] * s, E[(i + 1) % 3], E[(i + 2) % 3]
            face = mid + a * (UNIT / 2 - 5)
            for x, y in itertools.product((-1, 0, 1), repeat=2):
                if x == 0 and y == 0:
                    continue                                   # the third cut: a window in every wall
                p = TURN @ (face + (b * x + u * y) * third * 0.985)
                w.plate(p, TURN @ a, TURN @ b, (third * 0.90, 9, third * 0.90), colour)
            p = TURN @ (face + a * 8)
            if (c[0] * 5 + c[1] * 3 + c[2] + i) % 4 == 0 and not out:
                w.sow(p + TURN @ (b * third + u * third), TURN @ a, (W.CLIMB, W.LEDGE, W.BED)[(c[0] + c[1] + i) % 3])
            elif out and (c[0] + 2 * c[1] + 3 * c[2]) % 7 == 0:
                w.sow(p + TURN @ (b * third - u * third), TURN @ a, W.BASKET)
    w.part = "frame"                                           # pale frames where the great halls come out
    for i, s in itertools.product(range(3), (-1, 1)):
        a, b, u = E[i] * s, E[(i + 1) % 3], E[(i + 2) % 3]
        for depth in (4.5, 1.5):
            h = 1.5 * UNIT - 9
            for side, along in ((b, u), (-b, u), (u, b), (-u, b)):
                for q in range(9):
                    p = a * (depth * UNIT + (9 if depth > 4 else -9)) + side * h + along * (q - 4) * third * 0.96
                    w.plate(TURN @ p, TURN @ a, TURN @ along, (15, 13, third * 0.84), W.BLUE)
        w.part = "lantern"                                     # and a lantern in each hall: a cube of cubes, cut the same way
        for c in itertools.product((-1, 0, 1), repeat=3):
            if sum(x == 0 for x in c) >= 2:
                continue
            p = a * 3.1 * UNIT + (E @ np.array(c, float)) * 24
            w.plate(TURN @ p, TURN @ a, TURN @ b, (21, 21, 21), W.BLUE if 0 in c else (W.GOLD, W.RUBY, W.GOLD)[i])
        w.part = "frame"


def eye(at, to, fov=84):
    return {"pos": (TURN @ np.asarray(at, float)).tolist(), "target": (TURN @ np.asarray(to, float)).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "hall": eye([980, 90, 60], [300, -40, -30], 92),
    "passage": eye([440, 445, 620], [445, 440, -300], 92),
    "corner": eye([130, 470, 120], [-560, 380, 540], 96),
}
CUT = ("frame", "hall")                                        # a cube seen through a ball: the corners fall outside
PARTS = {"nucleus": "Radiolarian", "cytoplasm": ("Splinter", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Harvestman", "Space"), ("WhipSpider", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"))]
HIVES = []
