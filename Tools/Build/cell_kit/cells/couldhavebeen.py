"""It could still have been anything, about a minute ago.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "couldhavebeen"
SEED = 2685
NAME = "It Could Have Been Anything Until About There"
DESCRIPTION = "At the top of the hill sits one cell that could be any part of you. It rolls. The hill has a valley in it, and the valley parts in two, and each of those parts in two again, and at every fork it goes one way and gives up everything that was down the other. At the bottom there are eight of them, and one is nerve and one is bone and one is skin and one is blood, and none can remember choosing. There is a small ladder leaning on the side of the hill. Somebody found out in 2006 that you can carry one back up."
SUBJECT = "A stem cell choosing what to become, rolling down Waddington's landscape of forking valleys."
ORIGIN = {
    "maker": "one cell, with nothing decided",
    "today": "at the fork, leaning a little to the left",
    "needs": "a hill, and for nobody to ask it what it wants to be",
}
SLOPE, FLOOR, CELL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def valley(v):
    """Where the valleys are at this height: one, then two, then four, then eight."""
    def s(a, b):
        t = min(1.0, max(0.0, (v - a) / (b - a)))
        return t * t * (3 - 2 * t)
    c = [0.0]
    for a, b, step in ((0.13, 0.34, 0.50), (0.38, 0.60, 0.25), (0.64, 0.86, 0.125)):
        c = [x + e * step * s(a, b) for x in c for e in (-1, 1)]
    return c


def hill(u, v, lift=0.0):
    """A place on the hill. It comes down behind the core, goes under it, and up a little in front."""
    phi = math.radians(74 - 196 * v)
    lon = math.radians(80) * u * (0.36 + 0.64 * min(1, v * 1.7))
    d = np.array([math.sin(lon), math.cos(lon) * math.sin(phi), math.cos(lon) * math.cos(phi)])
    near = min(abs(u - c) for c in valley(v))
    deep = 0.30 if v < 0.2 else 0.20 if v < 0.5 else 0.115
    ridge = 0.5 - 0.5 * math.cos(math.pi * min(1.0, near / deep))
    return d * (1105 - 190 * ridge - lift), near / deep, d


def slope(w):
    nv, nu = 50, 39
    for a in range(nv):
        v = (a + 0.5) / nv
        for b in range(nu):
            u = ((b + 0.5 + 0.5 * (a % 2)) / nu) * 2 - 1
            if abs(u) > 1:
                continue
            c, near, _ = hill(u, v)
            du = hill(u + 0.02, v)[0] - hill(u - 0.02, v)[0]
            dv = hill(u, min(1, v + 0.008))[0] - hill(u, max(0, v - 0.008))[0]
            wide = np.linalg.norm(du) / 0.04 * 2 / nu
            tall = np.linalg.norm(dv) / 0.016 / nv
            w.part = "floor" if near < 0.42 else "slope"
            w.plate(c, W.unit(np.cross(du, dv)), dv, (min(110, wide * 0.72), 13, min(74, tall * 0.74)), FLOOR if near < 0.42 else W.BLUE if near > 0.93 else SLOPE)


def rolls(w):
    """The cells on their way down. The top one has not started."""
    for v, which, s in ((0.05, 0, 104), (0.22, 0, 74), (0.34, 1, 78), (0.47, 2, 66), (0.57, 0, 62), (0.60, 3, 62), (0.73, 5, 54), (0.77, 1, 54)):
        cs = valley(v)
        mine = cs[which % len(cs)]
        ball(w, hill(mine, v, s + 26)[0], s, CELL, "cell", 22, 17, 6)
        for i in range(1, 6):                                                # and the way it came
            vv = v - 0.021 * i - 0.03
            if vv > 0.01:
                q, _, d = hill(min(valley(vv), key=lambda x: abs(x - mine)), vv, 34)
                w.part = "way"
                w.plate(q, d, hill(0, vv + 0.01)[0] - hill(0, vv)[0], (24, 12, 40), CELL)


def ends(w):
    """The eight at the bottom, none of whom can remember choosing."""
    for k, u in enumerate(valley(0.96)):
        c, _, d = hill(u, 0.955, 112)
        p, q = W.tangent_pair(d)
        kind = k % 4
        w.part = "somebody"
        if kind == 0:                                                        # nerve
            ball(w, c, 26, CELL, "somebody", 10, 14)
            for i in range(7):
                f = math.tau * i / 7
                o = W.unit(p * math.cos(f) + q * math.sin(f) - d * 0.5)
                w.plate(c + o * 60, np.cross(o, d), o, (12, 10, 58), CELL)
        elif kind == 1:                                                      # bone
            for i in range(-2, 3):
                w.plate(c + p * 27 * i, d, p, (24, 24, 24), W.BLUE)
            for s in (-1, 1):
                for e in (-1, 1):
                    w.plate(c + p * 78 * s + q * 21 * e, d, p, (34, 30, 34), W.BLUE)
        elif kind == 2:                                                      # skin
            for i in range(-2, 3):
                for j in range(-1, 2):
                    w.plate(c + p * 34 * (i + 0.5 * (j % 2)) + q * 32 * j, d, p, (28, 13, 30), CELL if (i + j) % 3 else W.BLUE)
        else:                                                                # blood
            for i in range(12):
                f = math.tau * i / 12
                o = p * math.cos(f) + q * math.sin(f)
                w.plate(c + o * 46, d, np.cross(d, o), (30, 24, 22), CELL)


def ladder(w):
    """Somebody found out you can carry one back up."""
    side = []
    for s in (-1, 1):
        pts = [hill(0.80 + 0.045 * s, v, 66)[0] for v in np.linspace(0.40, 0.90, 60)]
        side.append(pts)
        w.part = "ladder"
        w.rod(pts, 15, 15, 46, W.BLUE)
    for i in range(3, 60, 4):
        a, b = side[0][i], side[1][i]
        w.part = "ladder rungs"
        w.plate((a + b) / 2, W.unit(a), b - a, (12, 12, max(20, np.linalg.norm(b - a) - 26)), CELL)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    slope(w)
    rolls(w)
    ends(w)
    ladder(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cell", "somebody", "ladder", "ladder rungs", "way", "floor", "slope")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-700, 470, -640], [170, -210, 230], 108),
    "down": eye([0, 640, -760], [0, -420, 300], 108),
    "foot": eye([-420, 40, -900], [100, -640, -260], 104),
    "front": eye([60, 300, -1100], [0, -60, 100], 100),
}
PARTS = {"nucleus": "Nearlythere", "membrane": "Puzzle", "cytoplasm": ("Pappus", "streams"), "sky": "Blueprint"}
FLORA = [
    {"species": "Liverwort", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Axolotl", "Time", 3), ("Hydra", "Charge", 3), ("Polliwog", "Mass", 5), ("Starfish", "Space", 3))]
HIVES = []
