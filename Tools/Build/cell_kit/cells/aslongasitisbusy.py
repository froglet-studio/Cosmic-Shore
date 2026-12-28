"""A spinning top, on a nursery floor, at the very best part."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, stare, turned

KEY = "aslongasitisbusy"
SEED = 2689
NAME = "It Is All Right as Long as It Is Busy"
DESCRIPTION = "There. Now it is standing perfectly still. You would think that it had gone to sleep. That is what people say, they say that it is sleeping, and they put a finger to their lips. The core is the top. It has never worked so hard in its life. Everything is going past so fast that it has gone into stripes, and the bricks are a stripe, and the bear is a stripe, and there was a cat. It hums. It is only a very little hum, and it is on one note, and it is quite happy. The trouble is that if it stops to think then it will notice that it is standing on one leg. It has a feeling, now and then, of a sort of lean. It has decided to have a look at that later. The string is over by the door. As long as nobody asks how it does it, it is going to be perfectly all right."
ORIGIN = {
    "maker": "a piece of string and a good flick of the wrist",
    "today": "there are some things that you can only do if you do not stop to look",
    "needs": "bands of every colour rushing right round the walls in long bright dashes, a fat striped top on one thin leg, and a few toys that have been smeared by the speed",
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

AXIS = W.unit(np.array([0.10, 1.0, 0.06]))


def rush(w):
    """Everything is going past so fast that it has gone into stripes."""
    x, y = W.tangent_pair(AXIS)
    rows = 46
    for a in range(rows):
        la = -1.28 + 2.56 * (a + 0.5) / rows
        g = (a * 2.399) % math.tau
        k = 0
        end = g + math.tau
        while g < end - 0.03:
            f = (math.sin(a * 12.9 + k * 78.2) * 43758.5) % 1.0
            long = (0.16 + 0.44 * f * f) / max(0.35, math.cos(la))
            d = AXIS * math.sin(la) + (x * math.cos(g + long / 2) + y * math.sin(g + long / 2)) * math.cos(la)
            team = (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, GOLD, W.BLUE, W.BLUE)[int(f * 97 + a // 3) % 8]
            m = max(1, round(long * math.cos(la) * 1100 / 110))
            for i in range(m):
                q = g + long * (i + 0.5) / m
                d = AXIS * math.sin(la) + (x * math.cos(q) + y * math.sin(q)) * math.cos(la)
                r = 1105 - (26 if team != W.BLUE else 0)
                if d @ Z > 0.80:
                    continue
                thin = 1.0 if team == W.BLUE else 0.80 * min(1.0, 0.35 + 1.3 * (i + 0.5) / m)
                w.part = "dash" if team != W.BLUE else "dark"
                w.plate(d * r, d, W.unit(np.cross(AXIS, d)), (2.56 * r / rows * 0.86 * thin, 14, long * math.cos(la) * r / m * 0.97), team)
            g += long + 0.02
            k += 1


def top(w):
    """It has never worked so hard in its life."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.10, ((22, RUBY, 38), (60, W.BLUE, 34), (84, GOLD, 16)))
        arc(w, Z, UP, [(0.14 * e, 0.46), (0.33 * e, 0.53), (0.52 * e, 0.44)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.20, -0.36), (-0.07, -0.33), (0.07, -0.33), (0.20, -0.36)], 26, 18, RUBY)
    w.part = "leg"
    turned(w, AXIS * -430, -AXIS, [(0, 250), (90, 150), (180, 70), (260, 34), (430, 16), (520, 6)], lambda t, a: (RUBY, GOLD, JADE, GOLD)[min(3, int(t * 5))], 34, 34, 12)
    w.part = "stalk"
    turned(w, AXIS * 425, AXIS, [(0, 230), (40, 120), (90, 46), (260, 38), (280, 62), (330, 62), (345, 20)], lambda t, a: (GOLD, RUBY, JADE, JADE, RUBY)[min(4, int(t * 5))], 32, 34, 12)
    w.part = "belt"                                             # with a wavy line on it, which has gone straight
    x, y = W.tangent_pair(AXIS)
    for la, team in ((0.95, RUBY), (-0.72, GOLD), (-0.90, RUBY)):
        n = 58
        for i in range(n):
            g = math.tau * i / n
            d = AXIS * math.sin(la) + (x * math.cos(g) + y * math.sin(g)) * math.cos(la)
            w.plate(d * 474, d, W.unit(np.cross(AXIS, d)), (36, 16, math.tau * math.cos(la) * 474 / n * 0.94), team)


def hum(w):
    """It is on one note."""
    w.part = "hum"
    x, y = W.tangent_pair(AXIS)
    for k, (h, r, team) in enumerate(((150, 640, JADE), (-60, 690, GOLD), (-300, 640, RUBY))):
        n = 60
        for i in range(n):
            if (i + 7 * k) % 20 > 12:
                continue
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            c = AXIS * h + o * r
            if c @ Z > 470:
                continue
            w.plate(c, o, W.unit(np.cross(AXIS, o)), (13 + 1.3 * ((i + 7 * k) % 20), 10, math.tau * r / n * 0.95), team)


def ground(w):
    """If it stops to think then it will notice."""
    w.part = "wood"
    for i in range(-9, 10):
        for j in range(-6, 7):
            x, z = 84 * i, 128 * (j + 0.5 * (i % 2))
            if math.hypot(x, z) < 560:
                w.plate(np.array([x - 95, -952.0, z - 55]), UP, Z, (80, 16, 122), GOLD if (i * 3 + j) % 7 == 0 else W.BLUE)
    w.part = "string"
    pts = [np.array([-420 + 95 * k, -925 + 0 * k, 330 + 120 * math.sin(k * 1.1)], float) for k in range(9)]
    limb(w, pts, 9, RUBY, 34)


def build(w):
    top(w)
    hum(w)
    ground(w)
    rush(w)
    w.part = "floor"
    floor(w, AXIS, FLOOR, lambda d: JADE if d @ AXIS > -0.4 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "leg", "stalk", "belt", "hum", "string", "dash", "wood")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Mobiles", "cytoplasm": ("Pirouette", "streams"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hummingbird", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Mayfly", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
