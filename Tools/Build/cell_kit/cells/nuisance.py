"""A pearl being made round the core: coat over coat of six sided tiles, cut back in steps, with the next coat going up as towers.

Mother of pearl is chalk, laid like bricks with a little silk for mortar. The colours are not in it; they are the light, counting the tiles.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nuisance"
SEED = 1493
NAME = "It Started as a Nuisance"
DESCRIPTION = "Something got in. It was only a bit of grit, but it was in there for good, and it rubbed. So it was given a coat. Then another, and another, each one thinner than a soap bubble, until it was the smoothest thing for miles, and everybody wanted it. That was never the idea. It is only chalk, laid like bricks with silk for mortar. Go in over the steps where the coats have been cut back, count them down to the core, and come out between the towers that are going to be the next one."
ORIGIN = {
    "maker": "an oyster, and a piece of grit it could not get rid of",
    "today": "the last coat is going up, one tower at a time, and none of them has met its neighbour",
    "needs": "a wall that thickens itself wherever something keeps touching it",
}
DEEP, TILE, NEXT = W.TEAMS
UP = W.unit([0.10, 1.0, 0.16])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
OPEN = W.unit(Z + X * 0.35 + UP * 0.30)                                      # the side the coats are cut back on
COATS = ((480, 0.28, DEEP), (565, 0.40, TILE), (655, 0.52, DEEP), (750, 0.64, TILE), (850, 0.76, DEEP))


def reach(d):
    """How far round from the opening this is, with a wander in it, so that the steps run like the lines on a map."""
    a = math.acos(max(-1.0, min(1.0, float(d @ OPEN))))
    s = W.unit(d - OPEN * float(d @ OPEN) + 1e-6)
    u, v = W.tangent_pair(OPEN)
    f = math.atan2(float(s @ v), float(s @ u))
    return a + 0.10 * math.sin(3 * f + 0.6) + 0.06 * math.sin(5 * f)


def coats(w):
    for k, (r, cut, dom) in enumerate(COATS):
        rows = int(math.pi * r / 74)
        for i in range(rows):
            b = math.pi * (i + 0.5) / rows
            n = max(4, int(math.tau * r * math.sin(b) / 74))
            u, v = W.tangent_pair(OPEN)
            for j in range(n):
                f = math.tau * (j + 0.5 * ((i + k) % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                d = OPEN * math.cos(b) + o * math.sin(b)
                q = reach(d) - cut * 1.9
                if q < 0 or (k < 4 and q > 0.62):                            # only what can be seen of each coat is laid
                    continue
                east = np.cross(OPEN, o)
                w.part = "coat"
                edge = q < 0.085
                w.plate(d * (r + (9 if edge else 0)), d, east, (math.tau * r * math.sin(b) / n * 0.92, 14, 67), W.BLUE if edge else dom)


def towers(w):
    """Stacks of tiles, wide at the foot and one tile at the top, each a coat that has not met the next one yet."""
    rng = np.random.default_rng(SEED)
    kept = []
    for d in W.fibonacci(900):
        if reach(d) < 1.58 or any(math.acos(min(1.0, float(d @ e))) < 0.185 + 0.05 * math.sin(7 * k) for k, e in enumerate(kept)):
            continue
        kept.append(d)
    for k, d in enumerate(kept):
        u, v = W.tangent_pair(d)
        turn = rng.uniform(0, 1)
        high = int(rng.integers(5, 9))
        for q in range(high):
            R = 128 * (1 - q / high) ** 0.75 + 16
            a = turn + (math.pi / 4) * (q % 2)
            w.part = "tower"
            w.plate(d * (888 + 26 * q), d, u * math.cos(a) + v * math.sin(a), (R, 15, R), W.BLUE if q == high - 1 else NEXT)


def lip(w):
    """The edge of the shell it is all going on inside, frilled, across the bottom of the door."""
    u, v = W.tangent_pair(OPEN)
    for row in range(4):
        n = 66
        for j in range(n):
            f = math.tau * j / n
            o = u * math.cos(f) + v * math.sin(f)
            if o @ UP > -0.15:
                continue
            b = 0.62 + 0.085 * row + 0.05 * math.sin(9 * f + row * 0.4)
            d = OPEN * math.cos(b) + o * math.sin(b)
            w.part = "lip"
            w.plate(d * (1010 + 34 * row), W.unit(d + o * 0.4 * math.sin(9 * f)), np.cross(d, o), (84, 14, 82), W.BLUE if row == 0 else (DEEP, TILE)[row % 2])


def build(w):
    coats(w)
    towers(w)
    lip(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, OPEN, 300)
    for k, p in enumerate(e.places(40, 40, 110, low=480)):                   # tiles that have not been told where to go
        d = W.unit(rng.normal(size=3))
        w.part = "loose"
        w.plate(p, d, W.tangent_pair(d)[0], (52, 11, 46), (TILE, NEXT, W.BLUE)[k % 3])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tower", "coat", "lip")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SIDE = W.unit(np.cross(OPEN, UP))
SHOTS = {
    "whole": eye(OPEN * 840 + SIDE * 770 + UP * 60, UP * 0 + OPEN * 60, 114),
    "door": eye(OPEN * 1140 + UP * 120, UP * 0, 100),
    "towers": eye(SIDE * 1120 - OPEN * 60 + UP * 160, -OPEN * 900 + UP * 260 + SIDE * 420, 100),
    "back": eye(-OPEN * 1130 + UP * 240 - SIDE * 160, SIDE * 760 + UP * 60, 108),
}
PARTS = {"nucleus": "Pearldive", "membrane": "Scales", "cytoplasm": ("Wardrobe", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starfish", "Mass", 3), ("Crab", "Charge", 3), ("Cuttlefish", "Time", 2), ("Seahorse", "Space", 4))]
HIVES = []
