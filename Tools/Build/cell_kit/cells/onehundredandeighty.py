"""The wall at the back of a pub, on a Thursday, with a board on it, and three in the same bed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, seen

KEY = "onehundredandeighty"
SEED = 2399
NAME = "One Hundred and Eighty"
DESCRIPTION = "It is quite safe if you stand still. That is what the spider was told. She has a web on it, between the five and the twenty, and once every few seconds there is a thump, and the whole house shakes, and somebody says a number. She has worked out that they are trying to hit something, and that whatever it is they are not very good at it. They go for the thin red bit at the top. Nobody ever goes for the core. The core is the bull. It is right in the middle, and it is round, and it is red, and you would think that that was the entire idea. It asked about it once. It is worth fifty. The thin red bit is worth sixty, and it is not even in the middle of anything. So the bull sits there and looks at them, week after week, with its chest out. Last Christmas somebody hit it by mistake. They said sorry to the wall."
ORIGIN = {
    "maker": "a board, and three darts, and a Thursday",
    "today": "the middle is not always the point",
    "needs": "a dartboard as big as the cave with the core for its bull, and three huge darts standing out of the treble twenty",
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


WAYS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
BAR = {"a": (0, 1, 1), "b": (0.5, 0.5, 0), "c": (0.5, -0.5, 0), "d": (0, -1, 1), "e": (-0.5, -0.5, 0), "f": (-0.5, 0.5, 0), "g": (0, 0, 1)}
SCORES = (20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)


def board(w):
    """Twenty slices, and two thin rings that everybody wants."""
    courses = [(0.555, 0.070, 0), (0.628, 0.070, 0), (0.698, 0.062, 1), (0.768, 0.070, 0), (0.841, 0.070, 0), (0.914, 0.070, 0), (0.984, 0.062, 1), (1.044, 0.05, 2), (1.35, 0.05, 2), (1.46, 0.16, 2), (1.63, 0.17, 2), (1.82, 0.18, 2)]
    for r, wide, kind in courses:
        cut = max(1, round(math.tau * r / 20 / 0.085))
        for i in range(20 * cut):
            g = math.pi / 2 - math.tau * ((i + 0.5) / cut - 0.5) / 20
            n = i // cut
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g))
            if p @ Z > 0.80 * 1040:
                continue
            o = -right * math.sin(g) + up * math.cos(g)
            team = W.BLUE if kind == 2 else (RUBY, JADE)[n % 2] if kind else (W.BLUE, GOLD)[n % 2]
            w.part = ("slice", "ring", "rim")[kind]
            w.plate(p, look, W.unit(o), (wide * 0.94 / math.sqrt(1 + r * r) * one, 0.03 * one, math.tau * r / 20 / cut * 0.93 * one), team)
    w.part = "number"
    for n, score in enumerate(SCORES):
        g = math.pi / 2 - math.tau * n / 20
        t = str(score)
        for k, ch in enumerate(t):
            mid = np.array([math.cos(g), math.sin(g)]) * 1.195 + np.array([(k - (len(t) - 1) / 2) * 0.112, 0])
            for b in WAYS[ch]:
                x, y, flat = BAR[b]
                p, one, right, up, look = seen(mid[0] + x * 0.066, mid[1] + y * 0.075, 1025)
                if p @ Z < 0.82 * 1025:
                    w.plate(p, look, W.unit(right if flat else up), (0.022 * one, 0.03 * one, (0.050 if flat else 0.060) * one), GOLD)


def dart(w, x, y, lean, team, flight):
    """Three in the same bed."""
    p, one, right, up, look = seen(x, y, 1030)
    go = W.unit(look + W.unit(right) * lean[0] + W.unit(up) * lean[1])
    w.part = "dart"
    limb(w, [p + go * 8, p + go * 80], 5, W.BLUE, 30)
    limb(w, [p + go * 84, p + go * 120, p + go * 250, p + go * 270], 17, team, 26, lambda t: 0.55 + 0.9 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)))
    limb(w, [p + go * 276, p + go * 372], 7, W.BLUE, 32)
    a = W.unit(np.cross(go, UP))
    for k in range(4):
        s = W.unit(a * math.cos(math.pi / 2 * k + 0.6) + np.cross(go, a) * math.sin(math.pi / 2 * k + 0.6))
        for m, (h, far) in enumerate(((52, 318), (74, 352), (74, 386))):
            w.plate(p + go * far + s * (12 + h / 2), np.cross(go, s), s, (31, 7, h), flight if (m + k) % 2 else team)


def bull(w):
    """It sits there and looks at them, with its chest out."""
    w.part = "bull"
    for r, team in ((0.30, RUBY), (0.42, GOLD), (0.55, RUBY), (0.68, GOLD), (0.98, JADE), (1.12, JADE), (1.26, JADE)):
        many = int(math.tau * 474 * math.sin(r) / 52)
        for i in range(many):
            g = math.tau * i / many
            d = Z * math.cos(r) + (-X * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(Z, d)), (50, 15, math.tau * 474 * math.sin(r) / many * 0.94), team)
    d = Z
    w.ring(d * 476, d, 44, 8, 50, 16, RUBY, fill=0.95)


def web(w):
    """Between the five and the twenty."""
    w.part = "web"
    c = np.array([-0.34, 1.14])
    for k in range(4):
        g = 2.2 + 0.62 * k
        for m in range(3):
            q = c + np.array([math.cos(g), math.sin(g)]) * (0.06 + 0.075 * m)
            p, one, right, up, look = seen(q[0], q[1], 985)
            w.plate(p, look, W.unit(right * math.cos(g) + up * math.sin(g)), (0.010 * one, 0.012 * one, 0.066 * one), JADE)
    p, one, right, up, look = seen(c[0], c[1], 960)
    right, up = W.unit(right), W.unit(up)
    ball(w, p, 26, up, JADE, 16, 9)
    for e in (-1, 1):
        for k in range(4):
            o = right * e * math.cos(0.5 * k - 0.7) + up * math.sin(0.5 * k - 0.7)
            limb(w, [p + o * 22, p + o * 58 + look * 22, p + o * 88], 4, JADE, 22)


def build(w):
    bull(w)
    dart(w, 0.02, 0.705, (0.10, -0.32), RUBY, GOLD)
    dart(w, -0.075, 0.69, (-0.30, -0.22), GOLD, JADE)
    dart(w, 0.095, 0.685, (0.42, -0.20), JADE, RUBY)
    web(w)
    board(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.2 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bull", "dart", "web", "number", "ring", "slice", "rim")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Makeawish", "cytoplasm": ("Twouponeacross", "streams"), "sky": "Pigsmight"}
FLORA = [
    {"species": "Cholla", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
