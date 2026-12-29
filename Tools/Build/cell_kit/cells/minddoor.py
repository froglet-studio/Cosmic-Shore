"""A picture made of coloured sand, a grain at a time, on a floor that has been stood on its side."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, picture, seen, turned

KEY = "minddoor"
SEED = 2441
NAME = "Would You Mind Shutting the Door"
DESCRIPTION = "It has taken nine of them eleven days. They have a sort of little brass funnel, and they rub it with a stick, and the sand comes out a few grains at a time and goes where it is told. They started with a dot. You cannot start anywhere else. You cannot lean on it either, or laugh, and on the fourth day one of them had hay fever and had to go and live in the garden until it was over. Today they are putting in the last of the red. When it is finished they will all stand and look at it for as long as it takes to drink a cup of tea. Then they are going to fetch a brush, and sweep it up, and put it in the river. People get very upset about that. They do not. They say that it was never the sand. The core is the dot, and it does not mind about the brush. It is a bit worried about you, because you have come in rather fast, and that is a draught."
ORIGIN = {
    "maker": "nine people, eleven days and some coloured sand",
    "today": "it can be worth doing if you know that you are going to sweep it up",
    "needs": "ring after ring of fine patterns round the core, petals and gates and waves, with a piece at the edge that is not finished",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)



def sand(w):
    """A few grains at a time, and it goes where it is told."""
    r = 0.53
    while r < 1.46:
        wide = 0.033 + 0.011 * r
        far = 0.54 + (r - 0.53) * 1.9                           # as far out as the pattern thinks it is
        many = 8 * int(round(math.tau * r / wide / 8))
        for i in range(many):
            g = math.tau * (i + 0.5) / many
            if far > 1.62 and -0.92 < g - math.tau * (g > math.pi) < 0.02 - 0.5 * (far - 1.62):      # not finished
                continue
            u = (i + 0.5) % (many / 8) / (many / 8)
            v = abs(2 * u - 1)
            got = grain(far, u, v, i)
            if got is None:
                continue
            part, team, way = got
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g))
            if p @ Z > 0.80 * 1040:
                continue
            o = right * math.cos(g + way) + up * math.sin(g + way)
            w.part = part
            w.plate(p, look, W.unit(o), (wide * 0.90 * one, 0.03 * one, wide * 0.92 * one * max(0.6, np.linalg.norm(o))), team)
        r += wide


def grain(r, u, v, i):
    """What there is this far out, and this far round one of the eight parts."""
    if r < 0.66:
        return "ring", (RUBY, GOLD)[i % 2], 0
    if r < 1.02:                                                # petals, eight of them, one inside the other
        h = (r - 0.66) / 0.36
        edge = 1 - h ** 2.2
        if v > edge:
            return ("ground", W.BLUE, 0)
        return "petal", RUBY if v > edge - 0.22 else GOLD if v > edge - 0.52 else JADE, 0
    if r < 1.10:
        return "ring", (GOLD, RUBY, GOLD, W.BLUE)[i % 4], 0
    if r < 1.52:                                                # a gate on each side, with steps up to it
        h = (r - 1.10) / 0.42
        step = 0.80 - 0.24 * int(h * 3.3)
        if v < 0.13:
            return "gate", RUBY, 0
        if v < step:
            return "gate", GOLD if int(h * 6.6) % 2 else JADE, 0
        return "ground", W.BLUE if (i + int(h * 9)) % 3 else RUBY, 0.6
    if r < 1.62:
        return "ring", (JADE, GOLD)[int(i / 2) % 2], 0
    if r < 1.98:                                                # and then the sea, all the way round
        h = (r - 1.62) / 0.36
        k = (3 * u + 0.35 * math.sin(math.pi * h)) % 1
        return "wave", (JADE, W.BLUE, JADE, GOLD)[int(((h * 1.6 + abs(2 * k - 1) * 0.9) % 1) * 4)], 0.5
    k = (5 * u) % 1                                             # and flames, to keep everybody out
    h = (r - 1.98) / 0.32
    if abs(2 * k - 1) > 1 - h:
        return "ground", W.BLUE, 0
    return "flame", RUBY if abs(2 * k - 1) > 0.55 * (1 - h) else GOLD, 0


def the_dot(w):
    """You cannot start anywhere else."""
    s = -X
    w.part = "dot"
    for k, (r, wide) in enumerate(((0.16, 52), (0.31, 52), (0.46, 52), (0.61, 52), (0.76, 52), (0.91, 52), (1.06, 52), (1.21, 52))):
        many = 8 * max(1, int(round(math.tau * 474 * math.sin(r) / 54 / 8)))
        for i in range(many):
            g = math.tau * (i + 0.5) / many
            d = Z * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            v = abs(2 * ((g * 4 / math.pi) % 1) - 1)
            team = GOLD if v < 1 - r / 1.1 else RUBY if v < 1.35 - r / 1.1 else JADE
            w.plate(d * 474, d, W.unit(np.cross(Z, d)), (wide * 0.95, 14, math.tau * 474 * math.sin(r) / many * 0.93), team)


def tools(w):
    """A little brass funnel, and the last of the red."""
    w.part = "funnel"
    for x, y, team in ((0.98, -0.56, RUBY), (1.16, -0.24, JADE)):
        p, one, right, up, look = seen(x, y, 1010)
        go = W.unit(look * 1.0 + W.unit(right) * 0.55 - W.unit(up) * 0.25)
        turned(w, p + go * 26, go, [(0, 9), (150, 36), (170, 40)], lambda t, f: GOLD if int(t * 8) % 3 else team, 24, 22, 8)
        for k in range(5):
            w.plate(p + go * (20 - 4 * k) - W.unit(up) * 14 * k, look, go, (9, 6, 9), team)
    w.part = "bowl"
    for k in range(6):
        d = at(-0.62, 0.30 - 0.30 * k + math.pi / 2)
        c = d * 900
        turned(w, c, UP, [(0, 26), (24, 46), (40, 54)], lambda t, f: GOLD, 18, 28, 8)
        ball(w, c + UP * 28, 40, UP, (RUBY, JADE, W.BLUE)[k % 3], 24, 9, skip=lambda o: o[1] < 0, tall=0.8)


def build(w):
    the_dot(w)
    tools(w)
    sand(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dot", "funnel", "bowl", "ring", "petal", "gate", "wave", "flame", "ground")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Runningout", "cytoplasm": ("Saltroad", "even"), "sky": "Sentries"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Edelweiss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "Gentian", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RockJasmine", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
