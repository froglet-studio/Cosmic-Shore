"""A cellar with five locks on the door, a full moon at the window, and somebody getting on with his knitting."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "onceamonth"
SEED = 1427
NAME = "It Is Only Once a Month"
DESCRIPTION = "A cellar with five locks on the door. All of them are on the inside. The core is a gentleman from the bank. For twenty-nine days he is as nice a man as you could meet. Then there is tonight. He puts it on the calendar, and he brings down a cushion and a bone, and he locks himself in where he can do no harm. He used to howl. Mrs. Pugh next door was very good about it, but she has a baby. So he took up knitting. It is not easy with claws. He has done one sleeve, and it is for the baby. The moon has come round to the window. He has had one quick look, and one small one, very low, into the cushion. Now he has lost count, and has to start the row again."
ORIGIN = {
    "maker": "a bite, long ago, and a calendar",
    "today": "a cell keeps time with the moon, and once in a while it is not itself",
    "needs": "a round cellar with the moon behind bars, claw marks on the wall, and a ball of wool",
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

MOON = at(0.34, 0.86)
DOOR = at(-0.05, 2.42)


def gentleman(w):
    """From the bank."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.22, [(22, RUBY, 36), (58, GOLD, 34), (92, W.BLUE, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.46), (e * 0.30, 0.58), (e * 0.52, 0.52)], 40, 34, JADE, lift=504)
    w.part = "snout"
    ball(w, FACE * 444 - UP * 30, 92, UP, RUBY, 40, 18)
    limb(w, [FACE * 430 - UP * 90, FACE * 560 - UP * 110, FACE * 680 - UP * 130], 112, lambda k, n: RUBY if k < 3 else W.BLUE, 38, lambda t: 1.05 - 0.38 * t)
    ball(w, FACE * 706 - UP * 96, 46, UP, JADE, 24, 14)
    for e in (-1, 1):
        w.rod([FACE * 700 - UP * 150 + side * 10 * e, FACE * 680 - UP * 196 + side * 50 * e, FACE * 620 - UP * 190 + side * 92 * e], 12, 14, 30, JADE, normal=UP, fill=0.94)
        limb(w, [FACE * 640 - UP * 196 + side * 62 * e, FACE * 645 - UP * 250 + side * 62 * e], 15, W.BLUE, 24, lambda t: 1.2 - 0.95 * t)
    w.part = "ear"
    for e in (-1, 1):
        a = W.unit(UP * 0.80 + side * e * 0.62) * 470
        limb(w, [a, a * 1.22 + side * e * 20, a * 1.46 + side * e * 60 + FACE * 20], 92, RUBY, 38, lambda t: 1.05 - 0.95 * t)
    w.part = "fur"
    for e in (-1, 1):
        for k in range(6):
            y = 0.22 - 0.17 * k
            a = W.unit(side * e * math.cos(y) + UP * math.sin(y) + FACE * 0.15) * 478
            limb(w, [a, a * 1.12 - UP * 20, a * 1.24 - UP * 70], 38, RUBY, 36, lambda t: 1.1 - 0.95 * t)
    w.part = "collar"                                           # pyjamas
    for a in range(3):
        many = 28
        for k in range(many):
            g = math.tau * (k + 0.5) / many
            o = X * math.cos(g) + Z * math.sin(g)
            r = 300 + 50 * a
            w.plate(o * r - UP * (420 + 40 * a), W.unit(o * 0.6 - UP * 0.3 + UP * 0.0), W.unit(UP + o * 0.6), (math.tau * r / many * 0.95, 22, 60), JADE if k % 2 else W.BLUE)
    w.part = "arm"
    hands = {}
    for e in (-1, 1):
        s = W.unit(side * e * 0.80 - UP * 0.56 + Z * 0.15) * 490
        h = side * e * 200 - UP * 400 + Z * 700
        hands[e] = h
        limb(w, [s, side * e * 560 - UP * 520 + Z * 330, h], 48, lambda k, n: (JADE if k % 2 else W.BLUE) if k < n - 4 else RUBY, 38, lambda t: 1.15 - 0.3 * t)
        ball(w, h, 52, UP, RUBY, 27, 14)
        for j in range(4):
            limb(w, [h - side * e * 30 + UP * (30 - 20 * j) + Z * 30, h - side * e * 84 + UP * (30 - 22 * j) + Z * 56], 9, W.BLUE, 22, lambda t: 1.2 - 0.9 * t)
    w.part = "needle"
    for e in (-1, 1):
        h = hands[e]
        limb(w, [h + side * e * 90 - UP * 70 + Z * 30, h - side * e * 330 + UP * 230 + Z * 30], 11, GOLD, 34)
        ball(w, h + side * e * 100 - UP * 78 + Z * 30, 22, UP, GOLD, 16, 9)
    w.part = "knitting"                                         # one sleeve
    for i in range(-3, 4):
        for j in range(8):
            q = Z * (730 - 7 * j) - UP * (440 + 34 * j) + side * (34 * i * (1 - 0.03 * j))
            w.plate(q, W.unit(Z + side * 0.05 * i), UP, (31, 14, 31), GOLD if j % 4 < 2 else JADE)


def cellar(w):
    w.part = "moon"
    u = np.cross(UP, MOON)
    v = np.cross(MOON, u)
    for r in (24, 72, 120, 168, 212):
        many = max(6, int(math.tau * r / 50))
        for k in range(many):
            g = math.tau * k / many
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(MOON * 1130 + o * r, MOON, o, (math.tau * r / many * 0.95, 20, 45), GOLD)
    w.part = "bars"
    for i in (-1, 0, 1):
        a = MOON * 1010 + u * 112 * i
        long = math.sqrt(230 ** 2 - (112 * i) ** 2)
        limb(w, [a - v * long, a + v * long], 9, JADE, 36)
    for k in range(26):
        g = math.tau * k / 26
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(MOON * 1030 + o * 262, o, MOON, (60, 28, 90), RUBY if k % 2 else W.BLUE)
    w.part = "door"
    n = -DOOR
    u = np.cross(UP, DOOR)
    for i in range(-3, 4):
        for j in range(-5, 5):
            w.plate(DOOR * 1000 + u * 62 * i + UP * (62 * j + 20), n, UP, (59, 24, 60), JADE)
    for j in range(5):                                          # all of them on the inside
        q = DOOR * 966 - u * 150 + UP * (230 - 110 * j)
        limb(w, [q - u * 60, q + u * 120], 17, GOLD, 32)
        w.plate(q + n * 14, n, UP, (64, 30, 64), RUBY)
        w.plate(q + n * 34, n, UP, (16, 10, 28), W.BLUE)
    w.part = "claw"                                             # he used to do that
    for d, lean in ((at(0.05, 4.10), 0.5), (at(0.28, 5.05), -0.6), (at(-0.22, 5.65), 0.4)):
        s = np.cross(UP, d)
        go = W.unit(-UP + s * lean)
        for i in range(4):
            for j in range(9):
                q = d * 1072 + s * 58 * (i - 1.5) + go * 38 * (j - 4 + 0.3 * abs(i - 1.5) * -1)
                w.plate(q * 1072 / np.linalg.norm(q), d, go, (24 - 1.8 * abs(j - 4), 18, 36), RUBY)
    w.part = "calendar"
    d = at(0.10, 3.25)
    s = np.cross(UP, d)
    for i in range(-3, 4):
        for j in range(-2, 4):
            w.plate(d * 1050 - s * 46 * i + UP * 46 * j, d, UP, (43, 14, 43), RUBY if j == 3 else W.BLUE)
    for k in range(12):                                         # tonight
        g = math.tau * k / 12
        w.plate(d * 1026 - s * (92 + 44 * math.cos(g)) + UP * (-46 + 44 * math.sin(g)), d, s * math.sin(g) + UP * math.cos(g), (15, 12, 25), GOLD)
    for j in range(-2, 3):
        for i in range(-3, 4):
            if (j, i) < (-1, 2) and j > -3 or j > -1:
                continue
            w.plate(d * 1034 - s * 46 * i + UP * 46 * j, d, W.unit(UP + s), (8, 10, 36), JADE)
    o = at(0, 0.52)
    c = o * 850 - UP * 340
    w.part = "wool"
    ball(w, c + UP * 70, 92, W.unit(UP + X * 0.6), GOLD, 26, 18)
    pts = [c + UP * 70 - o * 90, c - UP * 10 - o * 190 - X * 40, -UP * 700 + Z * 600 + X * 190, -UP * 640 + Z * 700 + X * 60]
    limb(w, pts, 9, GOLD, 30)
    ledge(w, c, o, 44, None, 1, (-1, 1))
    o = at(0, 5.35)
    c = o * 860 - UP * 380
    w.part = "bone"
    a = np.cross(UP, o)
    limb(w, [c - a * 130, c + a * 130], 27, W.BLUE, 34)
    for e in (-1, 1):
        for y in (-1, 1):
            ball(w, c + a * 146 * e + UP * 32 * y, 38, UP, W.BLUE, 22, 11)
    w.part = "cushion"
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.plate(c - UP * (66 + 3 * i * i + 5 * j * j) + a * 62 * i + o * 62 * j, W.unit(UP + a * 0.1 * i + o * 0.14 * j), a, (59, 40, 59), RUBY if (i + j) % 2 else JADE)
    ledge(w, c, o, 128, None, 2, (-1, 1))


def build(w):
    gentleman(w)
    cellar(w)
    wall(w, hole=lambda d: d @ MOON > math.cos(0.245), rows=42, wide=116)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.1 else GOLD if d[1] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.60, -0.62)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "snout", "ear", "needle", "knitting", "arm", "collar", "fur", "bars", "moon", "door", "claw", "calendar", "wool", "bone", "cushion", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 40 + UP * 60, -UP * 10, UP, 120),
    "gentleman": eye(FACE * 1020 + UP * 40, -UP * 20, UP, 94),
    "moon": eye(-X * 160 + Z * 960 - UP * 40, at(0.16, 0.80) * 960, UP, 88),
    "door": eye(X * 160 + Z * 960 + UP * 40, DOOR * 980, UP, 88),
    "claws": eye(-X * 520 + Z * 60 + UP * 260, -X * 420 - Z * 960 + UP * 40, UP, 112),
    "back": eye(-Z * 860 - X * 60 + UP * 160, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Keys", "cytoplasm": ("Lockandkey", "clumps"), "sky": "Undercroft"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Wolf", "element": "Mass", "count": 4},
    {"species": "Leopard", "element": "Time", "count": 4},
    {"species": "Manis", "element": "Charge", "count": 2},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
