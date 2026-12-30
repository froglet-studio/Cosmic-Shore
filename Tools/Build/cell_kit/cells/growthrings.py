"""One trunk, sawn across, with the core for its pith: every year it lived is a wall, and the gaps between are the lanes.

Good years are wide and dry years are narrow, all the way round, because every side of a tree lives through the same
weather. Once a fire burned one side: the ring of that year is broken there, and each ring after it bulges in from both
lips to close the wound. The wood has dried since and split along its rays.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "growthrings"
SEED = 409
NAME = "Growth Rings"
DESCRIPTION = "A sawn trunk with the core for its heart. Every year is a wall you can fly between, wide in good years, tight in dry ones, broken where a fire once burned it."
ORIGIN = {
    "maker": "a living tree that built one wall a year and lived in the last of them",
    "today": "nothing keeps its own history; a plant's old parts are gone or the same as its new ones",
    "needs": "a plant that lays a ring each time the cell changes phase, so a cell's past can be read in its wood",
}
AXIS = W.unit(np.array([0.30, 0.86, -0.40]))
UA, VA = W.tangent_pair(AXIS)
YEARS = (474, 570, 652, 712, 806, 912, 976, 1040)               # where each wall stands: the gaps are the weather
TALL = (600, 500, 590, 410, 400, 430, 270, 190)
SCAR, BURNT = 2.1, 3                                            # the angle the fire came from, the year it came
CRACKS = ((0.35, 0, 0.10), (3.65, 2, 0.14), (5.15, 1, 0.09), (1.30, 4, 0.08), (4.42, 5, 0.07))   # angle, first ring, width at the bark


def apart(a, b):
    return abs((a - b + math.pi) % math.tau - math.pi)


def radius(j, a):
    """A wall is not a circle: a slow wobble every ring shares, and past the fire the lips roll in."""
    r = YEARS[j] * (1 + 0.022 * math.sin(2 * a + 0.6) + 0.014 * math.sin(3 * a + 2) + 0.006 * math.sin(9 * a + j))
    if j > BURNT:
        s = apart(a, SCAR) / (0.34 - 0.055 * (j - BURNT))
        r -= 60 * math.exp(-(s - 1.0) ** 2 * 5) * (1.05 - 0.2 * (j - BURNT))
    return r


def gone(j, a):
    if j == BURNT and apart(a, SCAR) < 0.36:
        return True
    if j > BURNT and apart(a, SCAR) < 0.30 - 0.07 * (j - BURNT):
        return True
    return any(j >= j0 and apart(a, c) < wide * (0.45 + 0.55 * j / 7) for c, j0, wide in CRACKS)


def at(j, a, z):
    return (UA * math.cos(a) + VA * math.sin(a)) * radius(j, a) + AXIS * z


def wall(w, j, dom):
    n = int(YEARS[j] * math.tau / 38)
    tall = TALL[j]
    rows = max(3, round(2 * tall / 102))
    for i in range(n):
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        a = (a0 + a1) / 2
        if gone(j, a):
            continue
        out = UA * math.cos(a) + VA * math.sin(a)
        top = tall * (1 + 0.05 * math.sin(5 * a + j) + 0.06 * math.sin(i * 2.4))
        step = (i * 0.382) % 1                                  # no two staves break at one height, as grain never does
        for r in range(rows + 1):
            z0, z1 = max(0, r - step) / rows * 2 - 1, min(rows, r + 1 - step) / rows * 2 - 1
            if z1 - z0 < 0.25 / rows:
                continue
            z = (z0 + z1) / 2
            # the pits water crossed by: a stave missing here and there, in rows that climb
            if j % 2 and (i * 3 + r * 5 + j) % 17 == 0 or (not j % 2 and (i * 2 + r * 7 + j) % 23 == 0):
                continue
            w.part = "wall"
            c = (at(j, a0, z * top) + at(j, a1, z * top)) / 2
            across = at(j, a1, 0) - at(j, a0, 0)
            edge = r in (0, rows)
            w.add(c, W.frame(AXIS, np.cross(across, AXIS)), (np.linalg.norm(across) * 0.88, 9 if edge else 7, (z1 - z0) * top * 0.94), dom)
        for q in (-1, 1):                                       # late wood: the dark hard line that closes each year
            w.part = "rim"
            c = (at(j, a0, q * (top + 9)) + at(j, a1, q * (top + 9))) / 2
            w.add(c, W.frame(at(j, a1, 0) - at(j, a0, 0), AXIS), (16, 9, np.linalg.norm(at(j, a1, 0) - at(j, a0, 0)) * 0.92), W.BLUE if i % 9 == 0 else dom)
        if i % 9 == 4:
            q = 1 if (i // 9) % 2 else -1
            w.sow(at(j, a, q * (top + 16)), AXIS * q, W.BED)
        if i % 13 == 6 and j not in (2,):
            q = 1 if i % 2 else -1
            w.sow(at(j, a, 0.3 * top * q) + out * 7, out, W.CLIMB)


def rays(w):
    """Thin fins from wall to wall, the way the tree fed itself sideways: a rung here, a rung there, never a dam."""
    w.part = "ray"
    for j in range(len(YEARS) - 1):
        n = 9 + 2 * j
        low = min(TALL[j], TALL[j + 1])
        for i in range(n):
            a = (i + 0.37 * j) * math.tau / n
            if gone(j, a) or gone(j + 1, a):
                continue
            z = low * 0.82 * math.sin(i * 2.399 + j)
            p, q = at(j, a, z), at(j + 1, a, z)
            m = max(1, round(np.linalg.norm(q - p) / 48))
            for s in range(m):
                b0, b1 = p + (q - p) * (s + 0.12) / m, p + (q - p) * (s + 0.94) / m
                w.add((b0 + b1) / 2, W.frame(q - p, np.cross(q - p, AXIS)), (62, 5, np.linalg.norm(b1 - b0)), T.after(DOMS[j], 2) if (i + j) % 5 else W.BLUE)


def bark(w):
    """Outside the last wall, plates of bark standing off, and loose ones already falling."""
    w.part = "bark"
    n = 62
    for i in range(n):
        a = i * math.tau / n
        if gone(7, a) or (i * 5) % 13 in (0, 1):
            continue
        o = UA * math.cos(a) + VA * math.sin(a)
        s = np.cross(AXIS, o)
        for q in (-1, 1):
            z = q * 92 + 24 * math.sin(i * 1.9)
            p = o * (radius(7, a) + 27 + 5 * math.sin(i * 2.7)) + AXIS * z
            w.add(p, W.frame(AXIS + s * 0.12 * math.sin(i * 1.3), o + s * 0.35 * math.sin(i * 2.1)), (74, 15, 142), DOMS[(i // 5) % 3])


DOMS = [W.TEAMS[j % 3] for j in range(len(YEARS))]              # in turn: the three sums of wall come out within a tenth


def build(w):
    for j in range(len(YEARS)):
        wall(w, j, DOMS[j])
    rays(w)
    bark(w)


def P(a, r, z):
    return ((UA * math.cos(a) + VA * math.sin(a)) * r + AXIS * z).tolist()


SHOTS = {
    "whole": {"pos": P(0.9, 700, 2300), "target": [0, 0, 0], "fov": 48},
    "lane": {"pos": P(0.75, 824, 60), "target": P(1.35, 830, 0), "fov": 92},
    "scar": {"pos": P(SCAR, 1130, 230), "target": P(SCAR, 500, 0), "fov": 88},
    "over": {"pos": P(4.0, 900, 640), "target": P(4.7, 600, 200), "fov": 88},
}
PARTS = {"nucleus": "Agate", "membrane": "Snails", "cytoplasm": ("Splinter", "layers"), "sky": "Eggtimers"}
FLORA = [
    {"species": "ShelfStair", "element": "Mass", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 16, "cap": 24, "sites": W.CLIMB, "scale": 0.8},
    {"species": "LanternCap", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StagBeetle", "Mass"), ("StagBeetle", "Time"), ("Ant", "Time"), ("Ant", "Charge"), ("Gecko", "Space"), ("Hornet", "Charge"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
