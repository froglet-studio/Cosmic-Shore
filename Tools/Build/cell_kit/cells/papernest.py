"""A hornets' nest seen from inside. The walls are paper, laid down in arcs, a mouthful at a time and each mouthful from another
tree, so every scale is striped. Within hang the combs, one level under another, with a hornet's height between.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "papernest"
SEED = 83
NAME = "Paper Nest"
DESCRIPTION = "The inside of a hornets' nest, paper walls and all. Slip in between the striped scales, then fly the gaps between the hanging combs. The rings on each comb show where the young are, and how old."
ORIGIN = {
    "maker": "built by living hornets: each chews wood to paper and lays one arc of it, in the colour of the tree it came from",
    "today": "the hive fauna builds a comb cell by cell and stops at 57 (Combwild); the envelope has no builder yet, so the world lays the whole nest",
    "needs": "a hive that spends some of its workers on a wall round itself, an arc at a time, coloured by what they last ate",
}
AXIS = W.unit(np.array([0.32, 0.9, 0.28]))
_x, _y = W.tangent_pair(AXIS)
LEVELS = (-760.0, -570.0, -380.0, -190.0, 0.0, 190.0, 380.0, 570.0, 760.0)
CELL = 62.0
DOOR = W.unit(-AXIS + 0.35 * _x)


def reach(h):
    """How wide the comb at height h is."""
    return math.sqrt(max(0.0, 925 ** 2 - h * h))


def scales():
    """[(middle, the way it hangs, angular size, shell radius)]: two coats of paper, the outer lying over the seams of the inner."""
    out = []
    for r, n, size, spin in ((1036.0, 34, 0.40, 0.0), (1128.0, 40, 0.37, 1.1)):
        for d in W.fibonacci(n) @ W.frame(AXIS, _x).T:
            d = W.unit(d * math.cos(spin) + np.cross(AXIS, d) * math.sin(spin) + AXIS * (AXIS @ d) * (1 - math.cos(spin)))
            if math.acos(np.clip(d @ DOOR, -1, 1)) < 0.42:
                continue
            up = AXIS - d * (AXIS @ d)
            up = W.unit(up) if np.linalg.norm(up) > 0.15 else W.tangent_pair(d)[0]
            out.append((d, up, size, r))
    return out


SCALES = scales()


STARTS = ((3, 600, 105),)                                      # three pilots have room here, for 14 cells out of the combs
LOW = STARTS + ((4, 400, 0), (5, 400, 0), (6, 400, 285), (7, 420, 285), (8, 420, 165), (9, 420, 285), (2, 660, 345))   # more start low, so the litter leaves them a way


def build(w):
    gone = Q.lane(STARTS)
    w.part = "comb"
    seats = []
    for lv, h in enumerate(LEVELS):
        R = reach(h)
        cx, cy = 70 * math.sin(lv * 2.1), 70 * math.cos(lv * 2.1)      # the brood sits a little off the middle
        hole = (AXIS * 0 + _x * math.cos(lv * 2.4) + _y * math.sin(lv * 2.4)) * R * 0.52
        many = int(R / CELL) + 2
        for a in range(-many, many + 1):
            for b in range(-many, many + 1):
                X, Y = (a + 0.5 * (b % 2)) * CELL, b * CELL * 0.866
                p = AXIS * h + _x * X + _y * Y
                s = math.hypot(X, Y)
                wave = 26 * math.sin(3 * math.atan2(Y, X) + lv)
                r = np.linalg.norm(p)
                if s > R + wave or r < 452 or r > 985 or np.linalg.norm(p - AXIS * h - hole) < 128 or gone(p):
                    continue
                age = int((math.hypot(X - cx, Y - cy) + 0.35 * wave) / 112)
                edge = s > R + wave - CELL * 0.9
                w.plate(p, AXIS, _y, (CELL * 0.90, 9, CELL * 0.80), W.BLUE if edge or age % 3 == 2 else W.TEAMS[lv % 3])
                if not edge and (a * 7 + b * 13 + lv) % 23 == 0:
                    seats.append((p, 1 if (a + b) % 2 else -1))
        if hole is not None:
            c = AXIS * h + hole
            if 480 < np.linalg.norm(c) < 950:
                w.ring(c, AXIS, 119, 14, 16, 20, W.BLUE)
    w.part = "stalk"                                           # each comb hangs from the one above
    for lv, h in enumerate(LEVELS[:-1]):
        for k in range(7):
            a = k * math.tau / 7 + lv * 0.7
            R = min(reach(h), reach(LEVELS[lv + 1])) * 0.80
            q = _x * math.cos(a) * R + _y * math.sin(a) * R
            lo, hi = AXIS * h + q, AXIS * LEVELS[lv + 1] + q
            if min(np.linalg.norm(lo), np.linalg.norm(hi)) < 500 or max(np.linalg.norm(lo), np.linalg.norm(hi)) > 940:
                continue
            for s, (z, t) in enumerate(((0.13, 34), (0.32, 20), (0.5, 15), (0.68, 20), (0.87, 34))):
                w.add(lo + (hi - lo) * z, W.frame(AXIS, _x), (t, t, 33), W.BLUE)
    w.part = "paper"                                           # arcs laid from the root of a scale to its lip, each of one mouthful
    for m, (d, up, size, r) in enumerate(SCALES):
        side = np.cross(d, up)
        root = W.unit(d * math.cos(size * 0.62) + up * math.sin(size * 0.62))
        back = W.unit(up - root * (root @ up))
        sd = np.cross(root, back)
        for ring in range(1, 9):
            q = size * 1.45 * ring / 8
            lift = r - 40 + 30 * math.sin(math.pi * 0.62 * ring / 8)
            span = 1.02 - 0.05 * ring
            n = max(3, int(round(2 * span * math.sin(q) * lift / 58)))
            colour = W.BLUE if ring == 8 else W.TEAMS[(m * 2 + ring * (1 if m % 2 else 2) + (ring > 4)) % 3]
            for k in range(n):
                a = -span + 2 * span * (k + 0.5) / n
                o = -back * math.cos(a) + sd * math.sin(a)
                e = W.unit(root * math.cos(q) + o * math.sin(q))
                go = W.unit(-back * -math.sin(a) + sd * math.cos(a))
                slope = 0.62 * math.pi / 8 * 30 * math.cos(math.pi * 0.62 * ring / 8) / (size * 1.45 / 8 * lift)
                out = W.unit(-root * math.sin(q) + o * math.cos(q))
                w.plate(e * lift, W.unit(e - out * slope), go, (size * 1.45 / 8 * lift * 0.88, 6 if ring < 8 else 14, 2 * span * math.sin(q) * lift / n * 0.92), colour)
    w.part = "grub"                                            # the young, hanging head down where the comb is ripe
    for k, (p, s) in enumerate(seats):
        if k % 2:
            for z in range(3):
                w.add(p - AXIS * (15 + 14 * z), W.frame(AXIS, _x), (17 - 4 * z, 17 - 4 * z, 12), W.BLUE)
        else:
            w.sow(p + AXIS * 7 * s, AXIS * s, (W.BED, W.LEDGE)[k // 2 % 2] if s > 0 else (W.WATER, W.BASKET)[k // 2 % 2])
    w.part = "floor"                                           # what drops from above: scraps of paper, in drifts that point down
    swept = Q.lane(LOW, 88)
    for i, d in enumerate(W.fibonacci(900)):
        roll = math.sin(d @ _x * 6 + 1) + math.sin(d @ _y * 7 + d @ AXIS * 4)
        if roll > -0.2 and not swept(d * 446):
            down = W.unit(-AXIS + d * (d @ AXIS) + 0.3 * np.cross(d, _x))
            w.plate(d * 446, W.unit(d + 0.25 * down), down, (22, 5, 34), W.BLUE)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 65, "elevation": -2, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "between": eye(AXIS * 95 + _x * 880, AXIS * 100 + _y * 700, 92),
    "combs": eye(_x * 930 - _y * 330 + AXIS * 330, AXIS * 60 - _y * 500, 92),
    "door": eye(DOOR * 1340 + _x * 100, DOOR * 600, 74),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Barb", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "LanternCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.4},
    {"species": "GlowThreads", "element": "Space", "count": 10, "cap": 14, "sites": W.WATER, "scale": 1.2},
    {"species": "GhostBells", "element": "Time", "count": 8, "cap": 10, "sites": W.BASKET, "scale": 1.2},
    {"species": "MapLichen", "element": "Mass", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Bee", "Mass"), ("Bee", "Charge"), ("Bee", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"))]
HIVES = []
