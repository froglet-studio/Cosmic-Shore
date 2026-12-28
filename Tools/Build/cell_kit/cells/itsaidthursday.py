"""The last dry cave on the last hill, with two unicorns in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, seen, stare, turned

KEY = "itsaidthursday"
SEED = 2711
NAME = "He Did Say Thursday"
DESCRIPTION = "They had plenty of time. Everybody was going two by two, and it was all very orderly, and there was a list. The core is the unicorn. She has got the picnic. He said Thursday. She heard him quite distinctly, an old man with a beard, standing on a plank. He said that it would come on to rain on Thursday. So they did not hurry, and they stopped to look at some flowers, and the other one wanted to see if there was a rainbow. That is it, there, in the distance, with a giraffe on it. It has got both of the elephants, and it has got the wasps. It has got the two snails, who set off in March. There is a dove, who has come to say that they are ever so sorry. The other unicorn has asked if that was today. He has said, never mind, look at it, we have the whole place to ourselves. She has not said anything yet. She is putting up her umbrella."
ORIGIN = {
    "maker": "a very good list, and two who were looking at some flowers",
    "today": "somebody was always going to be the reason why there are none",
    "needs": "the mouth of a cave with rain in long straight lines, a round fat boat going away with a giraffe's neck out of its roof, a dove, and two unicorns with an umbrella and a picnic",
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


def cave(w):
    """The last dry cave on the last hill."""
    w.part = "rock"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            x, y = mouth(d)
            if d @ Z > 0.76 or d[2] < 0 and x * x + y * y < 1:
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + np.cross(UP, d) * 0.18 * j), W.unit(np.cross(UP, d) + UP * 0.10 * j), (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)
    w.part = "lip"
    for k in range(58):
        g = math.tau * k / 58
        p, one, right, up, look = seen(1.72 * math.cos(g), 1.02 * math.sin(g), 1050)
        j = math.sin(k * 2.7)
        o = W.unit(-right * math.sin(g) * 1.72 + up * math.cos(g) * 1.02)
        w.plate(p, W.unit(look + o * 0.2 * j), o, (96 + 26 * j, 40, 118), RUBY if k % 4 else GOLD)


def mouth(d):
    """Where a way out from the middle is in the picture, counted in mouths."""
    q = d * WALL
    t = 1060 - q[2]
    return -q[0] / t / 1.72, q[1] / t / 1.02


def weather(w):
    """He said that it would come on to rain."""
    w.part = "rain"
    for i in range(420):
        x, y = -1.62 + 3.24 * ((i * 0.6180) % 1), -0.60 + 1.52 * ((i * 0.7548) % 1)
        if (x / 1.60) ** 2 + (y / 0.92) ** 2 > 1 or math.hypot(x, y) < 0.50:
            continue
        p, one, right, up, look = seen(x, y, 1110)
        w.plate(p, look, W.unit(up + right * 0.16), (8, 8, 62 + 30 * (i % 3)), W.BLUE if i % 5 else JADE)
    w.part = "sea"
    for j in range(6):
        for i in range(-19, 20):
            x = 0.092 * i + 0.03 * j
            y = -0.50 - 0.075 * j + 0.022 * math.sin(i * 1.3 + j * 2)
            if (x / 1.66) ** 2 + (y / 0.98) ** 2 > 1 or math.hypot(x, y) < 0.50:
                continue
            p, one, right, up, look = seen(x, y, 1080 - 8 * j)
            w.plate(p, look, W.unit(right + up * 0.24 * math.cos(i * 1.3 + j * 2)), (0.050 * one, 14, 0.088 * one * np.linalg.norm(right)), JADE if (i + j) % 3 else W.BLUE)


def boat(w):
    """It has got both of the elephants."""
    def put(x, y, wide, long, team, way=0.0, r=1040):
        p, one, right, up, look = seen(-0.98 + x * 0.78, -0.12 + y * 0.78, r)
        o = right * math.cos(way) + up * math.sin(way)
        w.plate(p, look, W.unit(o), (wide * 0.78 * one, 18, long * 0.78 * one * np.linalg.norm(o)), team)
    w.part = "ark"
    for j in range(5):
        half = (0.23, 0.30, 0.35, 0.38, 0.42)[j]
        m = int(round(2 * half / 0.075))
        for i in range(m):
            put(-half + 2 * half * (i + 0.5) / m, -0.16 + 0.052 * j, 0.049, 2 * half / m * 0.94, GOLD if j < 4 else RUBY)
    for j in range(3):
        for i in range(-3, 4):
            put(0.068 * i, 0.10 + 0.052 * j, 0.048, 0.063, W.BLUE if j == 1 and i % 2 else JADE)
    for j in range(4):
        half = 0.29 - 0.07 * j
        m = int(round(2 * half / 0.07))
        for i in range(m):
            put(-half + 2 * half * (i + 0.5) / m, 0.257 + 0.050 * j, 0.047, 2 * half / m * 0.94, RUBY)
    w.part = "giraffe"
    for i in range(6):
        put(0.17 + 0.006 * i, 0.30 + 0.050 * i, 0.047, 0.052, GOLD if i % 2 else RUBY, r=1015)
    for i in range(3):
        put(0.21 + 0.046 * i, 0.60 - 0.010 * i, 0.055 - 0.008 * i, 0.044, GOLD, r=1015)
    for e in (0, 1):
        put(0.195 + 0.03 * e, 0.655, 0.013, 0.045, RUBY, 1.57, r=1015)


def dove(w):
    """To say that they are ever so sorry."""
    p, f, u, s = loose(np.array([520.0, 430.0, 260.0]), UP, X * -0.8 + Z * 0.6)
    w.part = "dove"
    ball(w, p(0, 0), 46, u, W.BLUE, 24, 10, tall=0.8)
    ball(w, p(52, 34), 28, u, W.BLUE, 18, 9)
    for i in range(2):
        w.plate(p(86 + 15 * i, 32), u, f, (14 - 5 * i, 12, 14), GOLD)
    for e in (-1, 1):
        w.plate(p(72, 42, 14 * e), W.unit(f + s * e), u, (8, 8, 11), RUBY)
        for i in range(5):
            w.plate(p(-10 - 9 * i, 34 + 22 * i, (40 + 25 * i) * e), W.unit(u - s * e * 0.8), f, (28, 9, 66 - 7 * i), W.BLUE if i < 4 else JADE)
    for i in range(-1, 2):
        w.plate(p(-66, 2, 17 * i), u, W.unit(f - s * 0.2 * i), (16, 9, 52), JADE)
    limb(w, [p(100, 28), p(120, 6), p(112, -22)], 4, JADE, 14)


def horn(w, a, way, long, r):
    turned(w, a, way, [(0, r), (long, 3)], lambda t, g: GOLD if int(t * 9 + g / math.tau * 2) % 2 else RUBY, 20, 18, 9)


def other(w):
    """We have the whole place to ourselves."""
    p, f, u, s = loose(np.array([-690.0, -230.0, 90.0]), UP, W.unit(np.array([0.55, 0, 0.75])))
    w.part = "other"
    ball(w, p(-70, -40), 88, u, W.BLUE, 34, 11, tall=0.86)
    limb(w, [p(-20, 0), p(20, 90), p(30, 150)], 42, W.BLUE, 32, lambda t: 1.1 - 0.3 * t)
    ball(w, p(44, 188), 56, u, W.BLUE, 27, 10)
    limb(w, [p(80, 176), p(140, 156)], 36, W.BLUE, 27, lambda t: 1.0 - 0.2 * t)
    for e in (-1, 1):
        w.plate(p(88, 206, 26 * e), W.unit(f + s * e * 0.6), u, (17, 10, 22), RUBY)
        limb(w, [p(28, 232, 28 * e), p(22, 272, 36 * e)], 12, W.BLUE, 20, lambda t: 1.2 - 0.8 * t)
        for x in (-10, -130):
            limb(w, [p(x, -100, 36 * e), p(x + 6, -190, 38 * e)], 15, W.BLUE, 27)
            ball(w, p(x + 7, -206, 38 * e), 17, u, GOLD, 13, 8)
    for i in range(7):                                          # with flowers in
        ball(w, p(-6 - 8 * i, 226 - 34 * i), 21, u, RUBY if i % 2 else JADE, 15, 8)
    horn(w, p(66, 236), W.unit(u + f * 0.5), 130, 15)


def her(w):
    """She has not said anything yet."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.36 * e, 0.16, ((20, RUBY, 36), (54, W.BLUE, 32), (76, RUBY, 16)), lid=0.24, colour=JADE)
        for k in range(4):                                      # she has beautiful lashes
            p, d = spot(Z, (0.26 + 0.085 * k) * e, 0.33 - 0.022 * (k - 1.5) ** 2, 498)
            w.plate(p, Z, W.unit(UP - X * 0.32 * (k - 0.6) * e), (9, 10, 40), RUBY)
        ear = W.unit(UP * 0.80 - X * 0.52 * e + Z * 0.12)
        limb(w, [ear * 430, ear * 520, ear * 590 - X * 8 * e], 44, JADE, 32, lambda t: 1.1 - 0.95 * t)
        p, d = spot(Z, 0.09 * e, -0.36, 566)
        w.plate(p, d, UP, (18, 16, 26), RUBY)
    w.part = "nose"
    ball(w, Z * 420 - UP * 175, 150, UP, W.BLUE, 40, 12, tall=0.78, skip=lambda o: np.linalg.norm(Z * 420 - UP * 175 + o * 150) < 452)
    arc(w, Z, UP, [(-0.13, -0.50), (0.0, -0.47), (0.13, -0.50)], 20, 16, RUBY, lift=572)
    w.part = "horn"
    horn(w, W.unit(UP * 0.78 + Z * 0.62) * 440, W.unit(UP + Z * 0.42), 300, 42)
    w.part = "mane"
    for k in range(11):
        a = 1.30 - 0.19 * k
        d = W.unit(UP * math.sin(a) - Z * 0.35 * 0 + Z * math.cos(a) * (0.45 if a > 0.4 else 0.2) + X * (0.34 + 0.055 * k))
        ball(w, d * 480, 60 - 2 * k, d, (RUBY, GOLD, JADE)[k % 3], 27, 10)


def picnic(w):
    """She is putting up her umbrella."""
    w.part = "umbrella"
    c = np.array([-560.0, 330.0, 150.0])
    d = W.unit(np.array([-0.12, 1.0, 0.0]))
    limb(w, [c - d * 330, c + d * 20], 9, JADE, 34)
    turned(w, c - d * 60, d, [(0, 235), (60, 200), (110, 120), (135, 24)], lambda t, a: (RUBY, GOLD)[int(a / math.tau * 8) % 2], 34, 38, 9)
    w.part = "basket"
    c = np.array([-330.0, -590.0, 480.0])
    turned(w, c, UP, [(0, 90), (90, 108)], lambda t, a: GOLD if int(a / math.tau * 16 + t * 3) % 2 else RUBY, 28, 38, 10)
    limb(w, [c + X * 104 + UP * 90, c + X * 70 + UP * 170, c + UP * 196, c - X * 70 + UP * 170, c - X * 104 + UP * 90], 9, GOLD, 28)


def build(w):
    her(w)
    picnic(w)
    other(w)
    dove(w)
    boat(w)
    weather(w)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.4 else RUBY if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "nose", "horn", "mane", "umbrella", "basket", "other", "dove", "ark", "giraffe", "sea", "rain", "lip")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Bison", "cytoplasm": ("Spark", "streams"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Cattail", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Iris", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Reed", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Giraffe", "element": "Mass", "count": 3},
    {"species": "Elephant", "element": "Time", "count": 4},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Tiger", "element": "Space", "count": 4},
    {"species": "Zebra", "element": "Mass", "count": 3},
    {"species": "Ostrich", "element": "Time", "count": 3},
]
HIVES = []
