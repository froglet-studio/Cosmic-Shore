"""The inside of an agate, which was a bubble in some rock, and then was filled, very slowly, by nobody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor

KEY = "abumponce"
SEED = 2053
NAME = "There Was a Bump Once"
DESCRIPTION = "To begin with it was only a hole. Some water got in, with a little of something in it, and left it on the wall in a thin line, and went away. A thousand years later there was some more. It was a different colour by then. It laid a line along the inside of the first one, and because there was a bump in the first one, it went round the bump. So did the next. That was two hundred million years ago, and there have been a great many lines, and every single one of them has gone exactly where the last one went. Nobody knows now what the bump was. It might have been a bit of grit. The core is the last of the hole. It is where the next line will go. It has seen what the others did, and it does not see a reason to be different."
ORIGIN = {
    "maker": "a hole in a rock, and water now and then",
    "today": "each one goes round the bump because the one before it did",
    "needs": "bands of colour stepping down and down towards the back, every one of them wandering in and out at the same places, with a nest of crystals at the end",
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


EYES = [(at(0.62, 0.42), 0.52), (at(-0.50, 2.75), 0.46), (at(-0.62, 0.05), 0.40), (at(0.55, 3.55), 0.40), (at(1.05, 2.0), 0.34)]     # small ones that began by themselves
BAND = 0.088
SHADE = "bgbjbrrbgbjjbrbgbbjbrb"


def wander(g):
    """The bump, and a few more like it."""
    return 1.0 + 0.105 * math.sin(3 * g + 0.6) + 0.060 * math.sin(5 * g + 2.0) + 0.040 * math.sin(8 * g + 1.0)


def field(d):
    """How far in from the rind a place is, in bands, and which way the bands run there."""
    a = math.acos(float(np.clip(-d[2], -1, 1)))
    return a / wander(math.atan2(d[1], d[0]))


def bands(w):
    """Every single one of them has gone exactly where the last one went."""
    team = {"b": W.BLUE, "g": GOLD, "j": JADE, "r": RUBY}
    for j in range(5, 29):
        t = j * BAND
        n = max(12, int(math.tau * 1000 * math.sin(min(t, math.pi / 2)) / 66))
        P = []
        for i in range(n + 1):
            g = math.tau * i / n
            a = min(t * wander(g), 2.45)
            P.append(W.unit(-Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a)))
        shade = SHADE[j % len(SHADE)]
        deep = 985 + 62 * (j % 3) if j < 26 else 1040            # they step, three to a stair
        w.part = "band" if shade != "b" else "pale"
        for a, b in zip(P, P[1:]):
            c = W.unit(a + b)
            if c @ Z > 0.79 or any(math.acos(float(np.clip(c @ e, -1, 1))) < r + 0.02 for e, r in EYES):
                continue
            g = W.unit(b - a)
            w.plate(c * deep, W.unit(-c + np.cross(g, c) * 0.42), g, (1000 * BAND * 0.93, 26 if shade == "b" else 44, np.linalg.norm(b - a) * deep * 0.97), team[shade])


def eyes(w):
    for k, (e, r) in enumerate(EYES):
        u, v = W.tangent_pair(e)
        for j in range(int(r / 0.072)):
            a = r - 0.072 * j
            n = max(5, int(math.tau * 1000 * math.sin(a) / 60))
            tm = (GOLD, W.BLUE, (RUBY, JADE)[k % 2], W.BLUE)[j % 4]
            w.part = "eye" if j % 2 == 0 else "pale"
            for i in range(n):
                g = math.tau * (i + 0.5 * (j % 2)) / n
                o = u * math.cos(g) + v * math.sin(g)
                q = e * math.cos(a) + o * math.sin(a)
                if q @ Z > 0.80:
                    continue
                w.plate(q * (930 + 34 * j), W.unit(-q - o * 0.45), np.cross(q, o), (66, 34, math.tau * 960 * math.sin(a) / n * 0.95), tm)


def crystals(w):
    """The last bit of room was used for these."""
    w.part = "crystal"
    for i, d in enumerate(W.fibonacci(900)):
        a = field(d)
        if a > 0.36:
            continue
        lean = W.unit(-d + 0.42 * np.array([math.sin(i * 2.1), math.cos(i * 1.3), 0.2]))
        tall = 150 + 130 * abs(math.sin(i * 1.7)) - 160 * a
        x = W.tangent_pair(lean)[0]
        y = np.cross(lean, x)
        for m in range(3):
            o = x * math.cos(math.pi * m / 3) + y * math.sin(math.pi * m / 3)
            w.plate(d * 1100 + lean * tall / 2, o, lean, (44, 26, tall), RUBY if i % 3 else GOLD)
        w.plate(d * 1100 + lean * (tall + 22), x, W.unit(lean + x * 0.2), (24, 18, 44), W.BLUE)
    w.part = "rind"
    for i, d in enumerate(W.fibonacci(420)):
        if d @ Z < 0.97:
            w.plate(d * 1158, d, W.tangent_pair(d)[0], (150, 20, 150), W.BLUE)


def rest_of_the_hole(w):
    """It is where the next line will go."""
    w.part = "line"
    for j, (a0, team, wide) in enumerate(((0.36, GOLD, 32), (0.60, W.BLUE, 24), (0.80, RUBY, 36), (1.08, W.BLUE, 24), (1.28, GOLD, 32), (1.62, RUBY, 34), (1.88, W.BLUE, 24), (2.20, GOLD, 34), (2.52, RUBY, 28))):
        n = max(10, int(math.tau * 474 * math.sin(a0) / 40))
        P = [W.unit(Z * math.cos(a0 * wander(math.pi - g)) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a0 * wander(math.pi - g))) for g in (math.tau * i / n for i in range(n + 1))]
        for a, b in zip(P, P[1:]):
            c = W.unit(a + b)
            w.plate(c * 473, c, W.unit(b - a), (wide, 17, np.linalg.norm(b - a) * 473 * 0.95), team)


def build(w):
    rest_of_the_hole(w)
    eyes(w)
    bands(w)
    crystals(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.20, -0.20)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "line", "eye", "band", "crystal", "pale", "rind")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Strata", "cytoplasm": ("Splinter", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "StarMole", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Skunk", "element": "Mass", "count": 3},
]
HIVES = []
