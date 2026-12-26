"""A round cave with water for walls, in the moment after it began to rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, turned

KEY = "onedropand"
SEED = 2003
NAME = "One Drop, and Then Another"
DESCRIPTION = "The first one landed, and it said plip, and a ring went out from it. That was all right. There was plenty of room. It went on getting wider, and it was thinking of going all the way round. Then there was a second one, over there. Now there are thirty. Every one of them has a ring, and every ring has another behind it, and they are all going out as fast as they can, and they have begun to meet. They do not bump. They do not even slow down. Where two of them get to the same place there is a bit of a hill, and they each say after you, and they go straight through. The core is the next one. It is hanging there. It is a very round drop. It can see where everybody else went, and it is trying to pick somewhere quiet."
ORIGIN = {
    "maker": "a round pool, and rain on every side of it",
    "today": "rings can pass through one another and go on being rings",
    "needs": "rings inside rings standing up out of the walls from thirty places, rising and falling, with hills where they meet",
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


DROPS = []
for _i, _d in enumerate(W.fibonacci(400)):
    _d = W.unit(_d + 0.10 * np.array([math.sin(_i * 3.1), math.sin(_i * 5.7), math.cos(_i * 2.3)]))
    if _d @ Z > 0.90 or any(math.acos(float(np.clip(_d @ q, -1, 1))) < 0.50 + 0.22 * abs(math.sin(k * 1.9)) for k, (q, _r) in enumerate(DROPS)) or len(DROPS) > 25:
        continue
    DROPS.append((_d, 0.30 + 0.24 * abs(math.sin(len(DROPS) * 2.7 + 1))))


def rings(w):
    """They are all going out as fast as they can."""
    for k, (d, far) in enumerate(DROPS):
        u, v = W.tangent_pair(d)
        team = (JADE, RUBY, GOLD)[k % 3]
        m = int(far / 0.066)
        for j in range(m):
            a = far - 0.066 * j                                 # the first ring is the widest one
            if a < 0.05:
                continue
            crest = 1 - 0.09 * j
            many = max(6, int(math.tau * 1090 * math.sin(a) / 62))
            for i in range(many):
                g = math.tau * (i + 0.5 * (j % 2)) / many
                o = u * math.cos(g) + v * math.sin(g)
                q = d * math.cos(a) + o * math.sin(a)
                if q @ Z > 0.91:
                    continue
                meet = [math.acos(float(np.clip(q @ e, -1, 1))) - r for n, (e, r) in enumerate(DROPS) if n != k]
                near = min(meet)
                if near < -0.02:                                # another one has been here already
                    continue
                w.part = "ring" if j % 3 else "crest"
                hill = 46 * math.exp(-(near / 0.05) ** 2)
                up = 30 * crest * (1 + 0.6 * (j % 3 == 0)) + hill
                away = W.unit(o * math.cos(a) - d * math.sin(a))
                w.plate(q * (1108 - up), W.unit(q + away * (0.5 if j % 2 else -0.5)), np.cross(q, away), (54, 20 + 0.5 * hill, math.tau * 1090 * math.sin(a) / many * 0.93), team if j % 3 == 0 else W.BLUE if j % 3 == 1 else team)
        w.part = "jet"                                          # plip
        turned(w, d * 1100, -d, [(0, 62), (30, 30), (90, 17), (140, 12)], lambda t, q, team=team: team, course=28, pane=24, thick=9)
        ball(w, d * 912, 25, d, team, 17, 9)


def falling(w):
    """And there are more on the way."""
    w.part = "falling"
    for i, d in enumerate(W.fibonacci(46)):
        if d @ Z > 0.78 or min(math.acos(float(np.clip(d @ q, -1, 1))) for q, _r in DROPS) < 0.12:
            continue
        c = d * (680 + 170 * abs(math.sin(i * 1.7)))
        turned(w, c, -d, [(-26, 6), (-20, 22), (0, 30), (28, 20), (66, 4)], lambda t, q, i=i: (RUBY, GOLD, JADE)[i % 3], course=19, pane=22, thick=8)


def water(w):
    w.part = "water"
    rows = 24
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 146)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            w.plate(d * (WALL + 14), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.93, 20, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)


def drop(w):
    """It is trying to pick somewhere quiet."""
    w.part = "drop"
    turned(w, UP * 420, UP, [(0, 262), (90, 176), (190, 96), (280, 40), (340, 8)], lambda t, q: JADE, course=48, pane=56, thick=18)
    for a, team in ((0.0, W.BLUE), (-0.34, W.BLUE), (-0.68, W.BLUE)):                          # what it can see, bent round it
        n = int(math.tau * 474 * math.cos(a) / 58)
        for i in range(n):
            g = math.tau * i / n
            d = at(a + 0.07 * math.sin(4 * g + a * 6), g)
            w.plate(d * 473, d, W.unit(np.cross(UP, d) + UP * 0.28 * math.cos(4 * g + a * 6)), (30, 18, math.tau * 474 * math.cos(a) / n * 0.97), team)


def build(w):
    drop(w)
    rings(w)
    falling(w)
    water(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.30, -0.30)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drop", "jet", "crest", "ring", "falling", "water")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(at(0.10, 1.15) * 700, at(0.05, 0.45) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Frogs", "cytoplasm": ("Rain", "even"), "sky": "Raindrop"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "WaterStrider", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "CaveFish", "element": "Charge", "count": 4},
    {"species": "Midge", "element": "Space", "count": 2},
    {"species": "Salp", "element": "Mass", "count": 3},
]
HIVES = []
