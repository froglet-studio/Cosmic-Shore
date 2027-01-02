"""The inside of a snow globe, on a shelf, a minute after somebody could not resist."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, turned

KEY = "onlyjustsettled"
SEED = 2017
NAME = "It Had Only Just Settled"
DESCRIPTION = "The core is the snowman. It had been a lovely quiet three weeks. The snow had come down, and every flake of it had gone to where it likes to be, and there was a good deep bit by the fir trees. Then the floor went up, and round, and there was a roaring noise, and a very large eye. Now they are all in the air again. The people in the house have come to the window. They say, oh look, it is snowing. They say so every time. They are very nice people and they have never been anywhere. He stands with his arms out, for balance, and he waits. It takes four minutes. Outside, in the room, it is raining, and it is Tuesday, and there is nothing to do. He can hear somebody dragging a chair to the shelf."
ORIGIN = {
    "maker": "a small glass world on a shelf",
    "today": "everything had found its place, and that is nice, and so is the other thing",
    "needs": "a snowman with his arms out in a storm of flakes going round, a house with its lights on, fir trees, and one enormous eye looking in",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


GROUND = -540.0


def snowman(w):
    """He stands with his arms out, for balance."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        for a in range(3):
            for b in range(3):
                d = dirn(0.27 * e + 0.075 * (a - 1), 0.17 + 0.075 * (b - 1))
                if (a - 1) * (b - 1) == 0:
                    w.plate(d * 472, d, UP, (32, 18, 32), RUBY)
        limb(w, [dirn(0.14 * e, 0.40) * 486, dirn(0.30 * e, 0.45) * 492, dirn(0.44 * e, 0.38) * 486], 11, RUBY, 36)
    limb(w, [dirn(0, 0.0) * 440, dirn(0.02, -0.02) * 560, dirn(0.05, -0.06) * 690], 42, GOLD, 34, lambda t: 1.15 - 0.95 * t)
    for i in range(7):
        x = -0.36 + 0.12 * i
        d = dirn(x, -0.36 + 1.0 * x * x)
        w.plate(d * 472, d, UP, (32, 18, 32), RUBY)
    w.part = "hat"
    turned(w, UP * 392, UP, [(0, 372), (14, 300), (16, 236), (180, 252), (196, 20)], lambda t, q: GOLD if 0.30 < t < 0.42 else RUBY, course=48, pane=56, thick=17)
    w.part = "scarf"
    for i in range(44):
        g = math.tau * i / 44
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(3):
            w.plate(o * (368 - 26 * j) - UP * (330 + 36 * j), W.unit(o - UP * 0.5), UP, (50, 24, 34), GOLD if (i // 3) % 2 else RUBY)
    for i in range(6):
        for j in (-1, 0, 1):
            w.plate(s * (170 + 34 * j + 9 * i) + f * (404 + 12 * i) - UP * (318 + 38 * i), W.unit(f + UP * 0.2), UP, (32, 14, 36), GOLD if (i // 2) % 2 else RUBY)
    w.part = "arm"
    for e in (-1, 1):
        a = s * 440 * e + UP * 20 + f * 60
        b = s * 760 * e + UP * 190 + f * 130
        limb(w, [a, (a + b) / 2 - UP * 14, b], 15, GOLD, 42)
        for t in (-0.5, 0.1, 0.7):
            limb(w, [b, b + W.unit(s * e * 0.7 + UP * (0.5 + t) + f * 0.2) * 92], 9, GOLD, 34)


def village(w):
    """They are very nice people and they have never been anywhere."""
    w.part = "ground"
    for i in range(-15, 16):
        for j in range(-15, 16):
            c = np.array([70.0 * i, GROUND + 14 * math.sin(i * 0.7) * math.cos(j * 0.6), 70.0 * j])
            if 1000 > math.hypot(c[0], c[2]):
                w.plate(c, UP, X, (67, 20, 67), W.BLUE)
    w.part = "house"
    c = np.array([-560.0, GROUND + 100, 380.0])
    n = W.unit(np.array([0.35, 0, 1.0]))
    s = np.cross(UP, n)
    for i in range(-3, 4):
        for j in range(4):
            for e in (-1, 1):
                if e > 0 and (abs(i) == 2 and j in (1, 2) or i == 0 and j < 2):
                    continue
                w.plate(c + s * 42 * i + UP * (42 * j - 66) + n * 96 * e, n, UP, (40, 14, 40), JADE)
            if abs(i) < 3:
                for e in (-1, 1):
                    w.plate(c + n * 38 * i + UP * (42 * j - 66) + s * 140 * e, s, UP, (36, 14, 40), JADE)
    for e in (-1, 1):
        for j in range(4):
            for i in range(-3, 4):
                w.plate(c + n * e * (118 - 33 * j) + s * 46 * i + UP * (94 + 30 * j), W.unit(n * e + UP * 1.1), s, (44, 14, 44), RUBY)
        for j in (1, 2):                                        # they have come to the window
            w.plate(c + s * 84 * e + UP * (42 * j - 66) + n * 82, n, UP, (38, 9, 38), GOLD)
        ball(w, c + s * 84 * e - UP * 14 + n * 112, 15, UP, RUBY, 12, 7)
    limb(w, [c - n * 50 + UP * 150 + s * 90, c - n * 50 + UP * 270 + s * 90], 20, RUBY, 30)
    w.part = "tree"
    for x, z, k in ((560, 420, 1.25), (760, 150, 1.5), (420, 660, 0.85), (-300, 760, 0.75), (-800, 60, 1.4), (-500, -620, 1.6), (240, -800, 1.7), (680, -480, 1.4)):
        b = np.array([x, GROUND + 10, z], float)
        limb(w, [b, b + UP * 60 * k], 13 * k, GOLD, 26)
        for j in range(4):
            turned(w, b + UP * (44 + 58 * j) * k, UP, [(0, (92 - 19 * j) * k), (68 * k, (30 - 7 * j) * k)], lambda t, q: JADE, course=30 * k, pane=32 * k, thick=10)
        ball(w, b + UP * 294 * k, 11 * k, UP, GOLD, 10, 6)


def storm(w):
    """Now they are all in the air again."""
    w.part = "flake"
    for i in range(330):
        t = (i + 0.5) / 330
        g = i * 2.39996 + 3.0 * t
        y = -430 + 1330 * t
        r = 560 + 420 * abs(math.sin(i * 1.37))
        c = np.array([r * math.cos(g), y, r * math.sin(g)])
        m = np.linalg.norm(c)
        if not 520 < m < 1040 or (c[2] > 620 and abs(c[0]) < 420):
            continue
        n = W.unit(c / m + 0.9 * np.array([math.sin(i * 1.1), math.cos(i * 1.7), math.sin(i * 2.3)]))
        a = W.tangent_pair(n)[0]
        b = np.cross(n, a)
        k = 13 + 13 * abs(math.sin(i * 0.77))
        for j in range(3):
            o = a * math.cos(math.pi * j / 3) + b * math.sin(math.pi * j / 3)
            w.plate(c + n * 6 * (j - 1), n, o, (k * 0.42, 5, k * 2.2), W.BLUE if i % 3 else JADE)


def glass(w):
    w.part = "glass"
    for a in range(11):
        la = -0.42 + 1.92 * a / 10
        n = max(5, int(math.tau * math.cos(la) * 1130 / 150))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            w.plate(d * 1130, d, W.unit(np.cross(UP, d)), (9 if a % 2 else 192, 12, math.tau * math.cos(la) * 1130 / n * 0.9 if a % 2 else 9), W.BLUE)
    w.part = "stand"
    turned(w, UP * -1010, UP, [(0, 560), (60, 600), (120, 640), (300, 900), (400, 985)], lambda t, q: RUBY if t < 0.9 else GOLD, course=88, pane=96, thick=22)
    w.part = "looking"                                          # a very large eye
    d = at(0.52, 0.66)
    n = -d
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    for r, team, wide in ((34, RUBY, 58), (96, JADE, 54), (152, JADE, 46), (204, W.BLUE, 46), (252, W.BLUE, 40)):
        many = int(math.tau * r / 48)
        for i in range(many):
            g = math.tau * i / many
            o = s * math.cos(g) + u * math.sin(g)
            if abs(o @ u) * r > 176:
                continue
            w.plate(d * 1085 + o * r, n, o, (math.tau * r / many * 0.93, 18, wide), team)
    for e in (-1, 1):
        for i in range(-5, 6):
            x = i / 5.0
            c = d * 1070 + s * 272 * x + u * e * (196 - 150 * x * x)
            w.plate(c, n, W.unit(s - u * e * x * 1.1), (32, 18, 62), GOLD)
            if e > 0 and i % 2 == 0:
                limb(w, [c + u * 14, c + u * 76 + s * 34 * x], 8, RUBY, 32)


def build(w):
    snowman(w)
    village(w)
    glass(w)
    storm(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.88, -0.62)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hat", "scarf", "arm", "house", "tree", "looking", "ground", "flake", "glass", "stand")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "house": eye(Z * 960 - UP * 200 - X * 100, np.array([-560.0, -400.0, 380.0]), UP, 84),
    "looking": eye(X * 300 + Z * 800 - UP * 200, at(0.50, 0.70) * 1080, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Skimountain", "cytoplasm": ("Snowmen", "globes"), "sky": "Coal"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Siskin", "element": "Time", "count": 4},
    {"species": "StagBeetle", "element": "Charge", "count": 4},
    {"species": "Fox", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
