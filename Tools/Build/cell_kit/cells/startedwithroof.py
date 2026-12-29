"""A church that was cut downwards out of the ground, all in one piece."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, limb, turned

KEY = "startedwithroof"
SEED = 2917
NAME = "They Started with the Roof"
DESCRIPTION = "The king had a dream, and in the dream it was finished. So they knew what it would look like. They went up on the hill, where there was not anything, and somebody drew a cross on the ground with his heel. Then they began to dig round it. They did the roof first. When the roof was done they did the tops of the windows. There were eleven of these to do and it took them twenty-three years, and they say that when they went home at night the angels did a shift. There is no join in it. There is not one stone on top of another stone, because there is only the one stone. A mason said to his son, what do you do if you drop a bit off? His son thought about that. The mason said, you do not drop a bit off."
ORIGIN = {
    "maker": "a king who had a dream, and a hill that was all one stone",
    "today": "a thing can be made only by taking away",
    "needs": "a cross as tall as a street standing in a square pit, with windows down every side, crosses on its roof, holes in the pit wall where hermits live, a stair, and people in white with umbrellas",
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

ARM, HALF, TOP, DEEP = 668.0, 158.0, 474.0, -650.0                # the ground is up at the door, and the church goes down from there
PIT = 800.0


def cut(w):
    """They did the roof first."""
    ways = [(X, UP), (UP, -X), (-X, -UP), (-UP, X)]
    for out, side in ways:
        w.part = "roof"
        for i in range(6):                                      # the arm's own flat roof, with three crosses one inside another
            for j in range(-2, 3):
                a, b = 190 + 90 * i, 63 * j
                w.plate(out * a + side * b + Z * TOP, Z, out, (59, 22, 85), GOLD if abs(j) == 2 or i == 5 else W.BLUE if abs(j) == 1 or i == 4 else GOLD)
        for r, team in ((44, RUBY),):
            for i in range(5):
                w.plate(out * (190 + 84 * i) + Z * (TOP + 30), Z, out, (30, 26, 78), team)
        for deep in range(17):
            z = TOP - 44 - 64 * deep
            course = deep % 5 == 4
            w.part = "wall of it"
            for e in (-1, 1):                                   # the two long sides of the arm
                for i in range(5):
                    a = 366 + 62 * i
                    hole = deep in (2, 3, 7, 8, 12, 13) and i == 3
                    if not hole:
                        w.plate(out * a + side * e * HALF + Z * z, side * e, Z, (57, 22 + 12 * course, 59), RUBY if course else GOLD)
            for j in range(-2, 3):                              # and the end of it
                hole = (deep in (1, 2, 3) and j == 0) or (deep == 2 and abs(j) == 1) or (deep in (7, 8) and abs(j) == 1) or (deep > 13 and j == 0)
                if not hole:
                    w.plate(out * ARM + side * j * 63 + Z * z, out, Z, (59, 22 + 12 * course, 59), RUBY if course else GOLD)
        w.part = "roof cross"
        w.plate(out * 100 + Z * (TOP + 30), Z, out, (30, 26, 110), RUBY)


def pit(w):
    """There is only the one stone."""
    lives = {(2, 5), (6, 9), (9, 4), (4, 11), (10, 9), (7, 2), (3, 2), (11, 6)}
    for f, (out, side) in enumerate([(X, UP), (UP, -X), (-X, -UP), (-UP, X)]):
        for i in range(-10, 11):
            for j in range(20):
                b, z = 76 * i, 700 - 72 * j
                p = out * PIT + side * b + Z * z
                if np.linalg.norm(p) > 1150 or abs(b) > PIT - 20:
                    continue
                here = ((i + 10 + 5 * f) % 14, j)
                if here in lives:                               # a hermit has got this one
                    w.part = "hermit"
                    for u in (-1, 1):
                        w.plate(p + side * u * 34 - out * 6, out, Z, (12, 34, 70), JADE)
                    w.plate(p + Z * 34 - out * 6, out, side, (12, 34, 56), JADE)
                    w.plate(p - Z * 34 - out * 26, Z, side, (62, 12, 72), JADE)
                    if (i + j + f) % 2:
                        w.part = "hermit himself"
                        limb(w, [p - Z * 24 + out * 6, p + Z * 2 + out * 6], 13, GOLD, 26)
                    continue
                w.part = "pit"
                w.plate(p + out * (10 * ((i * 7 + j * 3 + f) % 3)), out, Z, (72, 16, 68), W.BLUE)
    w.part = "stair"                                            # up one wall and along the next
    for f, (out, side) in enumerate([(X, UP), (UP, -X), (-X, -UP), (-UP, X)]):
        for k in range(19):
            b = -640 + 68 * k
            z = 560 - 250 * f - 13 * k
            p = out * (PIT - 34) + side * b + Z * z
            if np.linalg.norm(p) < 1140:
                w.plate(p, Z, side, (48, 14, 60), JADE)


def people(w):
    """In white, with umbrellas."""
    w.part = "people"
    for f, (out, side) in enumerate([(X, UP), (UP, -X), (-X, -UP), (-UP, X)]):
        for k in range(1, 18, 2):
            b = -640 + 68 * k
            z = 560 - 250 * f - 13 * k
            p = out * (PIT - 40) + side * b + Z * (z + 12)
            if np.linalg.norm(p) > 1080:
                continue
            limb(w, [p, p + Z * 44], 15, W.BLUE, 22, lambda t: 1.2 - 0.5 * t)
            turned(w, p + Z * 62, Z, [(0, 44), (14, 26), (20, 5)], lambda t, q: (RUBY, GOLD, JADE)[(k // 2) % 3], 22, 24, 7)
    w.part = "ground"                                           # where there was not anything
    for r in (1010, 1085):
        n = int(math.tau * r / 84)
        for k in range(n):
            f = math.tau * k / n
            p = (X * math.cos(f) + UP * math.sin(f)) * r * 0.86 + Z * math.sqrt(max(0, 1140 ** 2 - (0.86 * r) ** 2)) * 0.98
            if max(abs(p[0]), abs(p[1])) > PIT + 40 or True:
                q = W.unit(p)
                w.plate(p, Z, W.unit(X * -math.sin(f) + UP * math.cos(f)), (60, 14, 78), JADE)


def build(w):
    cut(w)
    pit(w)
    people(w)
    w.part = "floor"
    floor(w, Z, FLOOR, lambda d: RUBY if int(d[2] * 9 + 90) % 3 == 0 else JADE)
    for n, d in enumerate(W.fibonacci(90)):
        if abs(d[2]) < 0.7 and min(abs(d[0]), abs(d[1])) > 0.42:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for f, (out, side) in enumerate([(X, UP), (UP, -X), (-X, -UP), (-UP, X)]):
        for k in range(8):
            p = out * (PIT - 30) + side * (-560 + 150 * k) + Z * (300 - 210 * (k % 4))
            w.sow(p, -out, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "roof cross", "hermit", "hermit himself", "stair", "people")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 480 + UP * 480 + Z * 560, X * -200 + UP * 260 - Z * 500, UP, 100),
    "back": eye(X * 500 + UP * 500 - Z * 200, X * 100 + UP * 420 + Z * 300, UP, 100),
    "up": eye(X * 640 - UP * 420 + Z * 640, X * 200 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Owls", "cytoplasm": ("Feather", "even"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "WeaverBird", "element": "Mass", "count": 4},
    {"species": "Ram", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
