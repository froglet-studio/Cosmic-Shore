"""The inside of a thermometer, which has been left for a minute next to a lamp."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, stare, turned

KEY = "muchtooilltogo"
SEED = 2713
NAME = "He Is Much Too Ill to Go"
DESCRIPTION = "It is ten to nine, on a Monday. The core is the red. It lives at the bottom, where it is round, and it is an honest sort of thing, and it has only ever had the one job. It goes up as far as it is warm, and it stops. It was in his mouth. He was thirty-seven, which is what everybody is. He is a perfectly well boy. Then she went to see to the toast, and it was taken out, and it was held up against the bulb. It has never been so frightened. It went past thirty-nine. It went past the place where the little arrow is. It has gone right up to the end of the numbers, where it says things in red. She will be back in a moment. She will look at it, and she will look at him, and he is going to do the cough. According to this he has been dead since about eight o'clock. There is a spelling test. It is mostly the word necessary."
ORIGIN = {
    "maker": "a boy, a bulb, and a spelling test",
    "today": "you should not ask an honest thing to tell a lie, because it will overdo it",
    "needs": "a long glass tube going up out of a round red bulb, with marks and numbers in a ladder on both sides, a hot lamp with rays, and drops that have run up the walls",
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

ZOOM = 0.72
DIGIT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111"}


def scale(x, y):
    """Thirty-seven, which is what everybody is."""
    if abs(x) > 1.92 or abs(y) > 1.38:
        return None
    if abs(x) > 1.84 or abs(y) > 1.30:
        return "glass", JADE
    for e in (-1, 1):
        u = x * e - 0.80
        t = (y + 1.26) / 0.066
        k = round(t)
        if 0 <= k <= 38 and abs(t - k) < 0.27 and 0 < u < (0.34 if k % 5 == 0 else 0.17):
            return "mark", (GOLD if y < 0.28 else RUBY) if k % 5 == 0 else JADE
        if k is not None:
            n = round(t / 5)
            word = str(35 + n)
            a, b = (u - 0.44) if e > 0 else (0.44 + 0.36 - (u - 0.0)), t / 5 - n
            if 0 <= n <= 7:
                c, r = a / 0.052, 2.5 - (y + 1.26 - n * 0.33) / 0.052
                if 0 <= c < 7 and 0 <= r < 5 and int(c) != 3 and DIGIT[word[int(c) // 4]][int(r) * 3 + int(c) % 4] == "1":
                    return "number", GOLD if n < 5 else RUBY
    return "back", W.BLUE, 0.0, (0.7, 0.7)


def column(w):
    """It has gone right up to the end of the numbers."""
    w.part = "red"
    for k in range(17):                                         # up over the top, and it has got as far as it can
        y = 455 + 38 * k
        c = UP * y + Z * (150 - 9.5 * k)
        if np.linalg.norm(c) < 1120:
            w.ring(c, W.unit(UP - Z * 0.25), 74, 36, 22, 16, RUBY, fill=0.95)
    w.part = "tube"
    for k in range(14):
        y = 470 + 46 * k
        c = UP * y + Z * (150 - 11.5 * k)
        if np.linalg.norm(c) < 1110:
            w.ring(c, W.unit(UP - Z * 0.25), 128, 13, 12, 22, JADE, fill=0.6)
    w.part = "drop"
    for k in range(26):
        g = 2.4 * k
        d = at(-0.55 + 1.35 * k / 26, g)
        if d @ Z < 0.6:
            limb(w, [d * 1010, d * 1010 + UP * 44, d * 1004 + UP * 92], 25, RUBY if k % 3 else GOLD, 24, lambda t: 1.15 - 0.9 * t)


def lamp(w):
    """It was held up against the bulb."""
    p, f, u, s = loose(np.array([-560.0, 300.0, 330.0]), UP, X * 0.7 - UP * 0.3 + Z * 0.1)
    w.part = "bulb"
    d = W.unit(np.array([0.72, -0.42, 0.10]))
    c = np.array([-640.0, 330.0, 300.0])
    turned(w, c - d * 60, d, [(-70, 20), (-50, 44), (20, 74), (96, 128)], lambda t, a: JADE, 28, 32, 10)
    ball(w, c + d * 34, 54, d, GOLD, 25, 10)
    a, b = W.tangent_pair(d)
    w.part = "heat"
    for k in range(9):
        o = a * math.cos(math.tau * k / 9) + b * math.sin(math.tau * k / 9)
        q = W.unit(d + o * 0.55)
        for i in range(2):
            m = c + d * 60 + q * (76 + 58 * i)
            if np.linalg.norm(m) > 500:
                w.plate(m, np.cross(q, o), q, (13 - 3 * i, 9, 46), GOLD)
    w.part = "arm"
    limb(w, [c - d * 128, c - d * 170 - UP * 90, c - UP * 330 - X * 60, c - UP * 560 + X * 20], 11, JADE, 34)
    w.part = "hand"                                             # a perfectly well boy
    h = np.array([600.0, -330.0, 380.0])
    limb(w, [h + np.array([170.0, -240.0, 20.0]), h + np.array([90.0, -110.0, 10.0]), h], 52, lambda k, n: (W.BLUE, RUBY)[k % 2] if k < n - 1 else GOLD, 36)
    ball(w, h - X * 10 + UP * 24, 62, UP, GOLD, 28, 10)
    for k in range(4):
        limb(w, [h + UP * (54 - 30 * k) - X * 40, h + UP * (62 - 32 * k) - X * 104 + Z * 6, h + UP * (52 - 32 * k) - X * 128 + Z * 46], 15, GOLD, 24)


def red(w):
    """It has never been so frightened."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.12, ((15, JADE, 26), (56, W.BLUE, 46), (88, GOLD, 16)))
        arc(w, Z, UP, [(0.12 * e, 0.52), (0.32 * e, 0.53), (0.52 * e, 0.42)], 22, 18, GOLD)
    arc(w, Z, UP, [(-0.24, -0.34), (-0.16, -0.40), (-0.08, -0.34), (0.0, -0.40), (0.08, -0.34), (0.16, -0.40), (0.24, -0.34)], 22, 18, GOLD, step=26)
    w.part = "sweat"
    for x, y in ((0.70, 0.40), (-0.74, 0.30), (0.80, 0.02), (-0.66, -0.10)):
        p, d = spot(Z, x, y, 480)
        for i in range(3):
            w.plate(p - UP * 24 * i, d, UP, ((14, 26, 36)[i], 14, 23), JADE)


def build(w):
    red(w)
    column(w)
    lamp(w)
    picture(w, scale, 0.050, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.3 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "sweat", "red", "tube", "bulb", "heat", "arm", "hand", "drop", "number", "mark", "glass")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Puzzle", "cytoplasm": ("Bubbles", "even"), "sky": "Window"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Spore", "element": "Time", "count": 4},
    {"species": "Paramecium", "element": "Charge", "count": 4},
    {"species": "Phage", "element": "Space", "count": 4},
    {"species": "Vorticella", "element": "Mass", "count": 3},
]
HIVES = []
