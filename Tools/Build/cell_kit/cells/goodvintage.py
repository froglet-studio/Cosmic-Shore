"""The inside of a very old coat, and somebody who knows about coats."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare

KEY = "goodvintage"
SEED = 2179
NAME = "With Just a Hint of Pocket"
DESCRIPTION = "You do not gulp it. The core is a moth. He has a napkin, and he has shut one eye. He holds a bit up to the light. He says that this is a Scottish one, from the north side of a hill, and that there was rain. He says nineteen fifty-one. He gets a note of pipe, and a note of dog, and then, a good while after, right at the back, with just a hint of pocket, peppermint. The children do not do it like that. There are three of them, and they are grubs, and they have started at one end and they are going to stop when there is not any more. He has asked them what they think of the sleeve. They said, more. Somebody once hung a small white ball in here to keep him out. He thought about it for a day or two. He says that it goes very well with the lining."
ORIGIN = {
    "maker": "a coat that nobody has worn for a long time",
    "today": "there is always somebody who takes it more seriously than you do",
    "needs": "checked cloth all over the inside of the coat, with holes in it that have been eaten, brass buttons, and a moth with a napkin",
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


COLS, START = 64, -1.80
HOLES = [(9, 16, 4.1), (28.5, 18, 3.5), (47, 12, 3.7), (57, 22, 3.1), (20, 8, 2.4), (39, 24, 2.7)]


def eaten(x, y):
    """Bitten round the edge, one mouthful at a time."""
    for hx, hy, r in HOLES:
        dx = (x - hx + COLS / 2) % COLS - COLS / 2
        dy = y - hy
        if math.hypot(dx, dy) < r * (1 + 0.13 * abs(math.sin(3.5 * math.atan2(dy, dx)))):
            return True
    return False


def cloth(w):
    """A thread over two and under two, four dark and then four light, and it makes teeth all by itself."""
    for y in range(32):
        for x in range(COLS):
            if eaten(x + 0.5, y + 0.5):
                continue
            d, a, up = roll(x + 0.5, y + 0.5, COLS, START)
            if d @ Z > 0.78:
                continue
            over = (x + y) % 4 < 2
            dark = x % 8 < 4 if over else y % 8 < 4
            one = 1050 * math.sin(a) * math.tau / COLS
            w.part = "dark" if dark else "light"
            w.plate(d * (1040 if dark else 1085), d, up, (0.95 * one, 0.26 * one, 0.95 * one) if dark else (0.80 * one, 0.2 * one, 0.80 * one), RUBY if dark else W.BLUE)


def moth(w):
    """There was rain."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    stare(w, FACE, UP, 0.31, 0.14, ((24, JADE, 44), (64, W.BLUE, 32), (92, RUBY, 18)), lid=0.12, colour=GOLD)
    limb(w, [dirn(-0.50, 0.10) * 484, dirn(-0.32, 0.02) * 494, dirn(-0.14, 0.10) * 484], 17, RUBY, 34)
    limb(w, [dirn(-0.12, 0.40) * 490, dirn(-0.32, 0.36) * 498, dirn(-0.50, 0.42) * 488], 16, RUBY, 36)
    limb(w, [dirn(0.14, 0.52) * 490, dirn(0.32, 0.64) * 498, dirn(0.52, 0.56) * 488], 16, RUBY, 36)
    P = [dirn(0, -0.12) * 480, dirn(0, -0.20) * 550, dirn(0.04, -0.32) * 590, dirn(0.12, -0.40) * 570, dirn(0.16, -0.32) * 545, dirn(0.10, -0.27) * 540]
    limb(w, P, 17, JADE, 26, lambda t: 1.2 - 0.6 * t)
    w.part = "feeler"
    for e in (-1, 1):
        P = [dirn(0.14 * e, 0.80) * 470, UP * 600 + s * 170 * e + f * 170, UP * 730 + s * 330 * e + f * 170, UP * 760 + s * 520 * e + f * 120]
        limb(w, P, 14, JADE, 34)
        Q_ = W.resample(P, 34)
        for i, (a, b) in enumerate(zip(Q_[3:], Q_[4:])):
            g = W.unit(b - a)
            x = W.unit(np.cross(g, f))
            for k in (-1, 1):
                w.plate((a + b) / 2 + W.unit(x * k + g * 0.5) * 46, f, W.unit(x * k + g * 0.5), (11, 9, 84 * (1 - 0.6 * i / len(Q_))), JADE)
    w.part = "wing"
    for e in (-1, 1):
        for i in range(8):
            for j in range(9):
                g = -0.72 + 0.17 * i
                r = 500 + 46 * j
                if r > 500 + 46 * 8.4 * math.cos((g + 0.10) * 1.05):
                    continue
                o = s * e * math.cos(g) + UP * math.sin(g)
                spot = math.hypot((i - 4.2) * 1.5, j - 4.6) < 1.8
                w.plate(o * r - f * (150 + 0.12 * r), W.unit(f + s * 0.35 * e), o, (r * 0.17 * 0.92, 14, 43), RUBY if spot else GOLD if j < 7 else JADE)
    w.part = "napkin"
    for i in range(-4, 5):
        for j in range(7):
            if abs(i) > 4.4 - 0.62 * j:
                continue
            x = s * 46 * i
            w.plate(f * (452 - 5 * i * i) + x - UP * (270 + 42 * j), W.unit(f - UP * 0.25), UP, (43, 14, 40), W.BLUE if (i + j) % 2 else JADE)
    w.part = "arm"
    c = -s * 560 - UP * 210 + f * 330
    limb(w, [-s * 420 - UP * 220, -s * 560 - UP * 330 + f * 130, c - UP * 90], 20, GOLD, 36)
    limb(w, [c - UP * 100, c + UP * 20], 9, W.BLUE, 24)         # he holds a bit up to the light
    for i in range(4):
        for j in range(4):
            dark = i % 4 < 2 if (i + j) % 4 < 2 else j % 4 < 2
            w.plate(c + s * 34 * (i - 1.5) + UP * (34 * j + 36), f, UP, (31, 16, 31), RUBY if dark else W.BLUE)


def children(w):
    """They said, more."""
    w.part = "grub"
    for (hx, hy, r), turn in zip(HOLES[:3], (0.4, 2.3, 1.2)):
        P = []
        for k in range(7):
            g = turn + 0.30 * k
            d, a, up = roll(hx + 0.86 * r * math.cos(g), hy + 0.86 * r * math.sin(g), COLS, START)
            P.append(d * (985 - 26 * math.sin(k * 1.4)))
        for k, p in enumerate(P):
            ball(w, p, 47 - 3 * k, UP, JADE if k else GOLD, 24, 11)
        n = W.unit(-P[0])
        b = W.unit(np.cross(UP, n))
        for e in (-1, 1):
            ball(w, P[0] + W.unit(n + b * 0.55 * e + UP * 0.3) * 48, 11, UP, RUBY, 10, 6)
    w.part = "button"
    for x, y in ((16, 20), (36.5, 14.5), (53, 17)):
        d, a, up = roll(x, y, COLS, START)
        s = np.cross(up, d)
        c = d * 1000
        for r, many in ((30, 9), (66, 16)):
            for i in range(many):
                g = math.tau * i / many
                o = up * math.cos(g) + s * math.sin(g)
                w.plate(c + o * r - d * (12 if r > 40 else 0), d, o, (math.tau * r / many * 0.93, 20, 33), GOLD)
        for e in (-1, 1):
            limb(w, [c - d * 16 + (up + s * e) * 20, c - d * 16 - (up + s * e) * 20], 6, JADE, 18)
    w.part = "mothball"                                         # it goes very well with the lining
    c = at(0.72, 1.02) * 800
    ball(w, c, 58, UP, W.BLUE, 28, 14)
    limb(w, [c + UP * 60, c + UP * 330], 5, GOLD, 34)


def build(w):
    moth(w)
    children(w)
    cloth(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "feeler", "wing", "napkin", "arm", "grub", "button", "mothball", "dark", "light")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Comesundone", "cytoplasm": ("Burr", "even"), "sky": "Mostofithere"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Waxwing", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
