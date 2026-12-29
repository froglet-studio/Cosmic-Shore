"""The inside of a tin that a school buried, to be opened in a hundred years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "jetpacks"
SEED = 1559
NAME = "By Now You Will All Have Jet Packs"
DESCRIPTION = "The inside of a biscuit tin, under a playing field. A class of eight year olds buried it, with a trowel, and a short speech. It is to be opened in a hundred years. There is a letter, which says that by now you will all have jet packs. There is a robot made of egg boxes, to show what the robots will look like. There is a watch that goes beep. It has gone beep every hour for forty years, and nobody has liked to say anything. The core is a cheese sandwich. Somebody put it in so that the people of the future would know about sandwiches. It has had a lot of time to itself. It has grown a coat, and a bit of a beard, and some opinions. It says that it is going to be asked to say a few words."
ORIGIN = {
    "maker": "egg boxes, sticky tape, and high hopes",
    "today": "a spore can wait in the ground for a hundred years, quite sure of what it will find when it wakes",
    "needs": "a round tin room with a robot made of egg boxes, a tape, a watch, and something furry in the middle",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def sandwich(w):
    """It has some opinions."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.18, [(26, RUBY, 38), (66, W.BLUE, 34), (100, GOLD, 28)])
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.26, -0.24), (-0.10, -0.32), (0.10, -0.32), (0.26, -0.24)], 34, 34, RUBY, lift=506)
    w.part = "crust"                                            # there is still a bit of the bread to see
    for k in range(52):
        g = math.tau * k / 52
        for j, team in enumerate((GOLD, RUBY, GOLD)):
            d = W.unit(side * math.cos(g) - FACE * math.sin(g) + UP * 0.14 * (1 - j))
            if d @ FACE > 0.55:
                continue
            w.plate(d * (512 + (10 if j == 1 else 0)), d, UP, (56, 34, 54), team)
    w.part = "fur"                                              # a coat
    for k, d in enumerate(W.fibonacci(230)):
        x, y = d @ side, d @ UP
        if d @ FACE > 0.40 and y < 0.62 and y > -0.46 or abs(y) < 0.26:
            continue
        a, b = W.tangent_pair(d)
        g = 2.1 * math.sin(k * 1.7)
        t = a * math.cos(g) + b * math.sin(g)
        n = 60 + 50 * ((k * 0.618) % 1)
        limb(w, [d * 470, d * (470 + n * 0.6), d * (470 + n) + t * 26], 15, JADE, 30, lambda q: 1.2 - 0.7 * q)
        if k % 4 == 0:
            ball(w, d * (486 + n) + t * 30, 17, UP, GOLD if k % 8 else RUBY, 14, 9)
    w.part = "brow"
    for e in (-1, 1):
        for j in range(5):
            q, m = spot(FACE, e * (0.14 + 0.09 * j), 0.47 + 0.02 * math.sin(j * 2), 500)
            w.plate(q, m, W.unit(UP + side * e * 0.5 * (j - 1) * 0.4), (28, 30, 70), JADE)


def robot(w):
    """To show what the robots will look like."""
    d = at(0, 2.32)
    c = d * 830 - UP * 60
    look = W.unit(-d + Z * 0.8)
    p, f, u, s = loose(c, UP, look)
    k = 2.0
    w.part = "robot"
    P = lambda a, b, o=0.0: c + (p(a, b, o) - c) * k
    box(w, P(0, 0), f, u, s, (120, 170, 150), GOLD)
    box(w, P(2, 78), f, u, s, (100, 104, 124), GOLD)
    for i in (-1, 0, 1):                                        # egg boxes
        for j in (-1, 0, 1):
            turned(w, P(32, 26 * j, 24 * i), f, [(0, 20), (22, 9)], lambda t, g: JADE, course=20, pane=22, thick=9)
    for e in (-1, 1):
        for r, team in ((0, RUBY), (19, W.BLUE)):
            for g in ([0] if r == 0 else [math.tau * x / 6 for x in range(6)]):
                w.plate(P(30, 86, 15 * e) + (s * math.cos(g) + u * math.sin(g)) * r, f, W.unit(s * math.cos(g) + u * math.sin(g)), (17, 14, 17), team)
        limb(w, [P(0, 26, 44 * e), P(20, 10, 66 * e), P(54, 24 + 24 * e, 62 * e)], 20, W.BLUE, 24)
        ball(w, P(62, 28 + 26 * e, 62 * e), 26, UP, RUBY, 18, 11)
        limb(w, [P(0, -48, 20 * e), P(0, -86, 20 * e)], 24, W.BLUE, 24)
        box(w, P(10, -92, 20 * e), f, u, s, (74, 26, 50), RUBY)
        limb(w, [P(0, 106, 14 * e), P(0, 134, 30 * e)], 7, JADE, 24)
        ball(w, P(0, 138, 32 * e), 15, UP, RUBY, 13, 8)
    for i in range(-1, 2):
        w.plate(P(30, 66, 11 * i), f, s, (16, 12, 20), RUBY)
    ledge(w, c, d, 206, None, 2, (-1, 2))


def tin(w):
    w.part = "watch"                                            # beep
    d = at(0.02, 0.70)
    c = d * 850
    n = W.unit(-d + Z * 0.7)
    s = np.cross(UP, n)
    v = np.cross(n, s)
    digits = ("GGG.GGG", "G.G...G", "G.G.GGG", "G.G.G..", "GGG.GGG")
    for i in range(-5, 6):
        for j in range(-4, 5):
            edge = abs(i) == 5 or abs(j) == 4
            ch = digits[2 - j][i + 3] if abs(j) <= 2 and abs(i) <= 3 else "."
            w.plate(c + s * 32 * i + v * 32 * j, n, v, (30.5, 26 if edge else 16, 30.5), RUBY if edge else GOLD if ch == "G" else W.BLUE)
    for e in (-1, 1):
        for j in range(5):
            for i in range(-2, 3):
                w.plate(c + v * e * (166 + 42 * j) - n * (6 + 7 * j * j) + s * 42 * i, W.unit(n + v * e * 0.30 * j), v, (40, 20, 40), JADE if j % 2 else W.BLUE)
    for j in range(3):
        for k in range(-2, 3):
            g = 0.24 * k
            o = s * math.cos(g) + v * math.sin(g)
            w.plate(c + o * (236 + 44 * j), n, o, ((236 + 44 * j) * 0.22, 13, 16), GOLD)
    w.part = "tape"                                             # songs off the wireless
    d = at(0.02, -0.55)
    c = d * 900
    n = -d
    s = np.cross(UP, n)
    v = np.cross(n, s)
    for i in range(-5, 6):
        for j in range(-3, 4):
            r = min(math.hypot(i - 2.4, j - 0.2), math.hypot(i + 2.4, j - 0.2))
            if r < 0.7:
                continue
            w.plate(c + s * 36 * i + v * 36 * j, n, v, (34.5, 26, 34.5), W.BLUE if r < 1.75 else GOLD if j == 3 or j == -3 else RUBY)
    for e in (-1, 1):
        for k in range(6):
            g = math.tau * k / 6
            o = s * math.cos(g) + v * math.sin(g)
            w.plate(c + s * 86 * e + v * 7 + n * 26 + o * 24, n, o, (15, 14, 18), JADE)
    pts = [c - v * 120 - s * 60, c - v * 220 + s * 20, c - v * 250 + s * 200, c - v * 170 + s * 330, c - v * 260 + s * 470]
    limb(w, pts, 9, JADE, 30)
    w.part = "yoyo"
    d = at(0.05, -1.45)
    q = d * 880
    for e in (-1, 1):
        turned(w, q + np.cross(UP, d) * 14 * e - UP * 120, np.cross(UP, d) * e, [(0, 30), (6, 94), (46, 84), (56, 24)], lambda t, g: JADE if int(g * 4 / math.pi) % 2 else GOLD, course=30, pane=34, thick=13)
    limb(w, [q - UP * 20, q + UP * 420], 6, RUBY, 36)
    w.part = "letter"                                           # you will all have jet packs
    d = at(0.02, 3.55)
    c = d * 900
    n = -d
    s = np.cross(UP, n)
    for i in range(-3, 4):
        for j in range(-4, 5):
            team = W.BLUE
            if j == 3 or (j < -1 and abs(i) < 3 and (i + j * 2) % 5):
                team = RUBY
            elif (i, j) in ((-1, 0), (1, 0), (-1, 1), (1, 1), (0, 1), (0, 2)):
                team = JADE
            elif (i, j) in ((-1, -1), (1, -1)):
                team = GOLD
            if abs(i) == 3 or abs(j) == 4:
                team = GOLD
            w.plate(c + s * 38 * i + UP * 38 * j, n, UP, (36.5, 15, 36.5), team)
    w.part = "rim"
    for k in range(80):                                         # the lid, and it was a tight one
        g = math.tau * k / 80
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(o * 660 + UP * 850, W.unit(o + UP * 1.2), UP, (50, 34, 70), GOLD if k % 4 else RUBY)


def build(w):
    sandwich(w)
    robot(w)
    tin(w)
    wall(w, hole=lambda d: abs(d[1] - 0.735) < 0.022, rows=36, wide=136)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.55 or d[1] > 0.3 else RUBY if d[1] > -0.3 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.60, -0.78)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "brow", "crust", "robot", "watch", "tape", "yoyo", "letter", "fur", "rim", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 10, UP, 122),
    "sandwich": eye(FACE * 1020 + UP * 40, UP * 10, UP, 100),
    "robot": eye(X * 180 + Z * 970 + UP * 40, at(-0.04, 2.32) * 840, UP, 92),
    "watch": eye(-X * 180 + Z * 960 + UP * 20, at(0.02, 0.68) * 850, UP, 92),
    "tape": eye(X * 780 + Z * 200 + UP * 60, X * 600 - Z * 700 - UP * 20, UP, 108),
    "round": eye(-X * 620 - Z * 60 + UP * 60, -X * 200 - Z * 960, UP, 112),
}
PARTS = {"nucleus": "Turbine", "membrane": "Paperdolls", "cytoplasm": ("Wonkywheel", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Sloth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
