"""The middle of a jelly, just after somebody has put the plate down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, turned

KEY = "stilldoingit"
SEED = 2617
NAME = "It Will Stop in a Minute"
DESCRIPTION = "It is a birthday. The lights went off, and there was singing, and somebody came in carrying it with both hands, and then they put it down. That was a while ago now. It is still doing it. The core is a cherry. It went in last night when everything was runny, and it was told that it would set. It had a very nice night. There are four strawberries, and some slices of orange, and a good many grapes, and they all stopped wherever they happened to be, like a photograph. And now it goes left. And it goes right. And all of the walls go after it, but not at the same time. The grapes are laughing. One of the strawberries has asked if anyone else would like to get off. There is a spoon. It has come in at the top, and it is waiting as well, because it is only polite to let it finish."
ORIGIN = {
    "maker": "a kettle, a packet, and a night in the fridge",
    "today": "nothing is ever quite as set as they tell you",
    "needs": "a tall shaking room of clear flutes, fruit hanging in the middle of the air with looks on its faces, a dizzy cherry on a stalk for the core, and a spoon",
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



def sway(y):
    """All of the walls go after it, but not at the same time."""
    return X * 74 * math.sin(y / 210.0) + Z * 40 * math.sin(y / 260.0 + 1.0)


def mould(w):
    """It is still doing it."""
    flutes = 18
    for a in range(27):
        y = -760 + 62 * a
        R = (1020 if y < 420 else 1020 - 0.62 * (y - 420)) * (1.0 if y > -700 else 0.95)
        R = min(R, math.sqrt(max(1, 1125 ** 2 - y * y)) - 60)
        if R < 60:
            continue
        n = flutes * (4 if R > 600 else 2 if R > 260 else 1)
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            fold = abs(math.sin(flutes * g / 2))                # rounded out, with a sharp crease between
            r = R - 30 + 30 * fold
            o = X * math.cos(g) + Z * math.sin(g)
            if o[2] > 0.72 and -430 < y < 430:
                continue
            face = W.unit(o - UP * (0.62 if y >= 420 else 0.0) * -1)
            c = o * r + UP * y + sway(y)
            if np.linalg.norm(c) > 1165:
                continue
            tier = a in (18, 19)
            w.part = "crease" if fold < 0.30 else "flute"
            w.plate(c, face, W.unit(UP - face * face[1]), (math.tau * R / n * 0.94, 12, 59), GOLD if tier else RUBY if fold < 0.45 else W.BLUE)


def mood(w, c, look, k, dark, white, kind):
    """Like a photograph."""
    p, f, u, s = loose(c, UP, look)
    for e in (-1, 1):
        w.plate(p(0, 12 * k, 20 * k * e), f, u, (20 * k, 10, 24 * k), white)
        w.plate(p(8, (12 + 4 * e * (kind == 1)) * k, 20 * k * e), f, u, (9 * k, 10, 11 * k), dark)
    if kind == 0:
        for x, y in ((-14, -14), (0, -20), (14, -14)):
            w.plate(p(3, y * k, x * k), f, W.unit(s + u * x * 0.03), (8 * k, 10, 15 * k), dark)
    elif kind == 1:
        w.ring(p(4, -20 * k), f, 8 * k, 8 * k, 9, 8, dark, fill=0.95)
    else:
        for x, y in ((-16, -20), (-5, -14), (6, -20), (17, -14)):
            w.plate(p(3, y * k, x * k), f, W.unit(s + u * (0.5 if y > -17 else -0.5)), (7 * k, 10, 13 * k), dark)


def strawberry(w, c, k, look, kind):
    p, f, u, s = loose(c, W.unit(UP + X * 0.25 * (1 if c[0] > 0 else -1)), look)
    turned(w, c, u, [(-92 * k, 8 * k), (-60 * k, 42 * k), (0, 74 * k), (44 * k, 76 * k), (70 * k, 48 * k), (78 * k, 12 * k)], lambda t, a: RUBY, 25 * k, 27 * k, 10, skip=lambda q: False)
    for i in range(15):
        g, h = 2.4 * i, -52 + 7.2 * i
        o = f * math.cos(g) + s * math.sin(g)
        r = float(np.interp(h, (-92, -60, 0, 44, 70), (8, 42, 74, 76, 48)))
        if o @ f < 0.55:
            w.plate(p(0, h * k) + o * (r + 10) * k, o, u, (7 * k, 7, 13 * k), GOLD)
    for i in range(7):
        g = math.tau * i / 7
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(p(0, 86 * k) + o * 36 * k, W.unit(u + o * 0.4), W.unit(o - u * 0.35), (20 * k, 8, 62 * k), JADE)
    limb(w, [p(0, 90 * k), p(10 * k, 120 * k)], 6 * k, JADE, 14)
    mood(w, p(84 * k, 6 * k), f, 1.0 * k, GOLD, W.BLUE, kind)


def fruit(w):
    """They all stopped wherever they happened to be."""
    door = Z * 900
    w.part = "strawberry"
    for (x, y, z), k, kind in (((-650, 210, -120), 1.25, 1), ((690, -150, -60), 1.3, 2), ((-420, -560, -380), 1.15, 0), ((330, 640, -260), 1.1, 0)):
        c = np.array([x, y, z], float) + sway(y)
        strawberry(w, c, k, door - c, kind)
    w.part = "orange"
    for (x, y, z), n in (((640, 270, -160), (-0.5, 0.2, 1)), ((-700, -210, 60), (0.6, 0.3, 1)), ((60, -650, -200), (0, 1, 0.8)), ((-230, 660, -330), (0.2, -0.5, 1)), ((300, 100, -760), (0, 0, 1))):
        c, n = np.array([x, y, z], float) + sway(y), W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        w.ring(c, n, 112, 24, 13, 26, GOLD, fill=0.95)
        for i in range(8):
            for r, wide in ((36, 20), (62, 38), (86, 54)):
                g = math.tau * (i + 0.5) / 8
                o = a * math.cos(g) + b * math.sin(g)
                w.plate(c + o * r, n, o, (wide, 10, 23), GOLD)
    w.part = "grape"
    for i, (x, y, z) in enumerate(((-520, 470, -130), (500, 470, 60), (880, 60, 60), (-880, 40, -160), (-560, -430, 160), (520, -430, 120), (840, 330, -200), (-820, 380, 60), (250, -600, 160), (0, 580, 60), (-300, -80, -820), (620, -420, -480))):
        c = np.array([x, y, z], float) + sway(y)
        ball(w, c, 50, UP, JADE, 21, 9, tall=1.15)
        look = W.unit(door - c)
        mood(w, c + look * 58, look, 0.72, RUBY, W.BLUE, 0 if i % 3 else 1)


def cherry(w):
    """And now it goes left."""
    w.part = "face"
    for e in (-1, 1):
        n = W.unit(Z * math.cos(0.33) - X * math.sin(0.33 * e) + UP * 0.12)
        a, b = W.tangent_pair(n)
        for i in range(26):
            t = i / 25
            g = 4.2 * math.pi * t * e
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(n * 482 + o * (8 + 78 * t), n, np.cross(n, o), (16, 16, 10 + 21 * t), JADE)
        arc(w, Z, UP, [(0.16 * e, 0.44), (0.34 * e, 0.44 + 0.08 * e), (0.52 * e, 0.36)], 22, 18, GOLD)
    arc(w, Z, UP, [(-0.26, -0.30), (-0.13, -0.38), (0.0, -0.32), (0.13, -0.38), (0.26, -0.30)], 26, 18, GOLD)
    w.part = "stalk"
    limb(w, [UP * 430, UP * 500 - X * 10, UP * 610 - X * 90, UP * 690 - X * 210], 15, JADE, 30)
    for i in range(6):
        for e in (-1, 1):
            q = UP * (560 + 8 * i) + X * (50 + 42 * i)
            w.plate(q + Z * e * 20 * math.sin(math.pi * (i + 0.6) / 6), W.unit(UP - X * 0.2 + Z * 0.5), X, (36 * math.sin(math.pi * (i + 0.6) / 6.4) + 6, 9, 39), JADE)


def spoon(w):
    """It is only polite to let it finish."""
    w.part = "spoon"
    p, f, u, s = loose(np.array([-470.0, 690.0, 230.0]), W.unit(np.array([-0.30, 1.0, 0.10])), Z)
    for a in range(-4, 5):
        for b in range(-3, 4):
            r = math.hypot(a / 4.3, b / 3.2)
            if r < 1:
                w.plate(p(-52 * (1 - r * r), 34 * a, 34 * b), W.unit(f + (u * a * 0.09 + s * b * 0.13)), u, (32, 10, 32), W.BLUE if r < 0.72 else JADE)
    limb(w, [p(0, 150), p(16, 210), p(10, 270)], 13, JADE, 30)


def build(w):
    cherry(w)
    spoon(w)
    fruit(w)
    mould(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > 0.45 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "stalk", "spoon", "strawberry", "orange", "grape", "crease")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Insidethefridge", "cytoplasm": ("Petal", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Snowdrop", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
