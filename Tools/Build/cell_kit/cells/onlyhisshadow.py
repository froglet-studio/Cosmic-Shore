"""A groundhog who has gone back to bed for six weeks, and the thing that frightened him."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "onlyhisshadow"
SEED = 1487
NAME = "It Was Only His Shadow"
DESCRIPTION = "Once a year they get a groundhog up in the dark and stand him in the snow in front of a brass band. If he sees his shadow he goes back in for six weeks, and that is the weather done. The core is the groundhog. He has just seen it. He has the blanket up to his chin. It was enormous, he says. It did everything that he did. What he has not noticed is that it has come in with him. It is on the wall behind him with its arms up. It had a dreadful fright out there as well. It went out to look at the snow, and there was a groundhog. A man in a tall hat is calling down the hole to ask if that is a yes."
ORIGIN = {
    "maker": "straw, a warm blanket, and lamplight",
    "today": "some cells sleep through the bad months, and it only takes one small sign from outside to start them",
    "needs": "a round earth burrow with an enormous shadow on the wall, and a small round light at the door",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)

DOOR = at(0.42, 0.42)
DARK = at(0.10, 3.02)


def groundhog(w):
    """It was enormous."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.36 * e, 0.24, [(18, RUBY, 34), (54, W.BLUE, 36), (90, RUBY, 32)])
        arc(w, FACE, UP, [(e * 0.12, 0.66), (e * 0.32, 0.64), (e * 0.52, 0.50)], 30, 32, RUBY, lift=506)
        ball(w, W.unit(UP * 0.80 + side * 0.62 * e) * 500, 92, UP, GOLD, 34, 18)
    w.part = "snout"
    ball(w, FACE * 480 - UP * 96, 126, UP, JADE, 40, 22)
    ball(w, FACE * 606 - UP * 60, 44, UP, RUBY, 24, 12)
    w.part = "tooth"
    for e in (-1, 1):
        w.plate(FACE * 588 - UP * 226 + side * 25 * e, FACE, UP, (46, 24, 72), GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for k in range(3):
            a = FACE * 560 - UP * (90 + 26 * k) + side * 110 * e
            limb(w, [a, a + side * 170 * e + UP * (30 - 34 * k)], 6, RUBY, 34)
    w.part = "blanket"                                          # up to his chin
    for r in range(6):
        y = -0.52 - 0.13 * r
        for k in range(-7, 8):
            q, m = spot(FACE, 0.155 * k, y + 0.03 * math.cos(k * 2.0), 512 + 8 * math.cos(k * 2.0))
            w.plate(q, m, UP, (74, 26, 58), RUBY if (r + k) % 2 else W.BLUE)
    w.part = "paw"
    for e in (-1, 1):
        c = W.unit(FACE - UP * 0.50 + side * 0.60 * e) * 550
        ball(w, c, 62, UP, GOLD, 26, 14)
        for j in (-1, 0, 1):
            limb(w, [c + FACE * 40 + side * 30 * j, c + FACE * 70 + side * 34 * j - UP * 50], 15, GOLD, 24)


def shadow(w):
    """It had a dreadful fright as well."""
    a = W.unit(np.cross(UP, DARK))
    b = np.cross(DARK, a)
    if b[1] < 0:
        b = -b
    def inside(x, y):
        if x * x + (y - 0.10) ** 2 < 0.27 ** 2:
            return True
        for e in (-1, 1):
            if (x - 0.21 * e) ** 2 + (y - 0.35) ** 2 < 0.095 ** 2:
                return True
            for t in range(9):                                  # with its arms up
                q = t / 8
                if (x - e * (0.30 + 0.24 * q)) ** 2 + (y - (-0.18 + 0.52 * q)) ** 2 < 0.072 ** 2:
                    return True
            for j in (-1, 0, 1):
                for t in range(4):
                    if (x - e * (0.55 + 0.05 * j * (1 + t / 3)) ) ** 2 + (y - (0.38 + 0.035 * t)) ** 2 < 0.022 ** 2:
                        return True
        return abs(x) < 0.33 - 0.10 * max(0, y + 0.3) and -0.72 < y < 0.0
    w.part = "gaze"
    for e in (-1, 1):
        for r, many, team in ((0.0, 1, RUBY), (0.034, 7, GOLD), (0.062, 12, GOLD)):
            for k in range(many):
                g = math.tau * k / many
                d = W.unit(DARK + a * (0.11 * e + r * math.cos(g)) + b * (0.15 + r * math.sin(g)))
                w.plate(d * 1040, d, W.unit(a * math.cos(g) + b * math.sin(g)), (30, 14, 30), team)
    for k in range(9):
        g = math.tau * k / 9
        d = W.unit(DARK + a * 0.05 * math.cos(g) + b * (-0.03 + 0.06 * math.sin(g)))
        w.plate(d * 1040, d, W.unit(a * math.cos(g) + b * math.sin(g)), (34, 14, 24), GOLD)
    w.part = "shadow"
    s = 0.040
    for i in range(-18, 19):
        for j in range(-20, 14):
            x, y = s * (i + 0.5 * (j % 2)), s * j
            if inside(x, y):
                d = W.unit(DARK + a * x + b * y)
                w.plate(d * 1062, d, W.unit(b - d * (b @ d)), (s * 1000 * 0.98, 14, s * 1000 * 0.98), RUBY)


def burrow(w):
    w.part = "door"
    t, v = W.tangent_pair(DOOR)
    for r, team in ((250, JADE), (300, GOLD)):
        many = int(math.tau * r / 58)
        for k in range(many):
            g = math.tau * k / many
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(DOOR * 1040 + o * r, W.unit(DOOR - o * 0.4), o, (math.tau * r / many * 0.94, 30, 46), team)
    w.part = "hatter"                                           # is that a yes?
    c = DOOR * 1000 - UP * 20
    somebody(w, c, W.unit(-DOOR + Z * 0.3), JADE, 1.35, (0.4, 0.9))
    turned(w, c + UP * 122, UP, [(0, 30), (3, 58), (10, 56), (13, 34), (74, 38), (78, 8)], lambda q, g: RUBY, course=17, pane=20, thick=9)
    w.part = "week"                                             # six of them, on the wall
    d0 = at(0.16, -0.45)
    a = W.unit(np.cross(UP, d0))
    b = np.cross(d0, a)
    if b[1] < 0:
        b = -b
    for i in range(7):
        for j in range(6):
            q = d0 * 1000 + a * 62 * (i - 3) + b * 58 * (2.5 - j)
            w.plate(q, d0, b, (56, 18, 52), JADE if j == 0 and i < 1 else GOLD if (i + j) % 2 else W.BLUE)
    for i in range(-4, 5):
        w.plate(d0 * 1000 + a * 55 * i + b * 196, d0, b, (53, 26, 30), JADE)
    w.part = "store"                                            # something for later
    d1 = at(-0.18, -1.35)
    t1 = np.cross(UP, d1)
    c1 = d1 * 880
    for k in range(-1, 2):
        turned(w, c1 + t1 * 128 * k, UP, [(0, 40), (12, 50), (84, 50), (100, 34), (104, 40), (122, 40), (126, 8)], lambda q, g, k=k: (RUBY, JADE, GOLD)[k + 1] if q < 0.62 else W.BLUE, course=24, pane=28, thick=11)
    ledge(w, c1, d1, 26, None, 2, (-1, 1))
    w.part = "lamp"
    q = at(0.35, 1.98) * 900
    limb(w, [q + UP * 60, q + UP * 440], 7, GOLD, 34)
    turned(w, q - UP * 60, UP, [(0, 26), (6, 52), (70, 60), (104, 30), (112, 8)], lambda t, g: GOLD if 0.25 < t < 0.8 else RUBY, course=22, pane=26, thick=10)


def build(w):
    groundhog(w)
    shadow(w)
    burrow(w)
    rock(w, lambda d: d @ DOOR > math.cos(0.24), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 or d[1] > 0.55 else RUBY if d @ DARK > 0.5 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.72)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "tooth", "snout", "whisker", "paw", "blanket", "gaze", "shadow", "hatter", "door", "week", "store", "lamp", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1020 + X * 160 + UP * 60, -X * 90 + UP * 10, UP, 122),
    "groundhog": eye(FACE * 1020 + UP * 40, UP * 20, UP, 100),
    "shadow": eye(X * 60 + Z * 940 + UP * 40, DARK * 1000, UP, 104),
    "door": eye(-X * 160 + Z * 960 - UP * 20, DOOR * 980, UP, 88),
    "weeks": eye(X * 620 + Z * 120 + UP * 100, X * 500 - Z * 900 + UP * 60, UP, 112),
    "back": eye(-Z * 860 + X * 200 + UP * 60, -X * 500 + UP * 80, UP, 118),
}
PARTS = {"nucleus": "Rootball", "membrane": "Autumn", "cytoplasm": ("Balloon", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Starling", "element": "Charge", "count": 4},
    {"species": "Grasshopper", "element": "Space", "count": 4},
    {"species": "Badger", "element": "Mass", "count": 3},
]
HIVES = []
