"""A cyclops's cave, early in the morning, with the sheep going out and something odd about them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "nobodydidit"
SEED = 1103
NAME = "Nobody Did It"
DESCRIPTION = "A cyclops's cave, first thing in the morning. The core is the cyclops. He had company last night, twelve of them, very polite, and they brought wine. They asked what his name was. Nobody had asked him that before. He has a headache now, and he is sitting in the doorway letting the sheep out, and he puts his hand on the back of each one as it goes by and says its name to it. They are all here. They are walking a little low. He has always liked the big ram best, who is generally first and this morning is last, and he is asking him, quite gently, what the matter is."
ORIGIN = {
    "maker": "a god with a short temper, and a great many winters on his own",
    "today": "a cell lets anybody in; the trouble here is getting out",
    "needs": "a flock with passengers, a door the size of a hill, and one very large eye",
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

FACE = W.unit(Z + UP * 0.12)
TURF = -620.0
DOOR = at(-0.02, 0.25)


def giant(w):
    """He would have given them breakfast."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    c = W.unit(FACE + UP * 0.20) * 452
    n = W.unit(FACE + UP * 0.10 - side * 0.12)
    for j, (r, team) in enumerate(((24, RUBY), (62, RUBY), (100, JADE), (140, W.BLUE))):
        many = max(5, int(round(math.tau * r / 40)))
        for k in range(many):
            g = math.tau * (k + 0.5 * (j % 2)) / many
            o = side * math.cos(g) + W.unit(np.cross(n, side) * (1 if np.cross(n, side)[1] > 0 else -1)) * math.sin(g)
            w.plate(c + n * (92 - 0.0034 * r * r) + o * r, W.unit(n + o * r * 0.0056), o, (math.tau * r / many * 0.92, 24, 36), team)
    w.part = "brow"                                             # just the one
    for k in range(-6, 7):
        for j in range(2):
            q, m = spot(FACE, 0.078 * k, 0.60 - 0.0058 * k * k + 0.075 * j, 512)
            w.plate(q, W.unit(m + UP * 0.3), W.unit(np.cross(UP, m) - UP * 0.10 * k * -1), (38, 34, 44), RUBY)
    w.part = "nose"
    a, _ = spot(FACE, 0, -0.12, 474)
    b, _ = spot(FACE, 0, -0.29, 556)
    limb(w, [a, b], 42, GOLD, 30, lambda t: 0.8 + 0.4 * t)
    for e in (-1, 1):
        ball(w, spot(FACE, e * 0.10, -0.30, 500)[0], 34, UP, GOLD, 22, 12)
    w.part = "mouth"
    for k in range(-4, 5):
        q, m = spot(FACE, 0.078 * k, -0.52 - 0.0062 * k * k, 476)
        w.plate(q, m, UP, (37, 22, 28), RUBY)
    w.part = "beard"
    for a in range(4):
        for k in range(-8 + a, 9 - a):
            q, m = spot(FACE, 0.105 * k, -0.68 - 0.10 * a + 0.004 * k * k, 488 + 10 * a)
            w.plate(q, m, W.unit(UP + np.cross(UP, m) * 0.05 * k), (44, 26, 56), JADE)
    w.part = "ear"
    for e in (-1, 1):
        d = W.unit(side * e + UP * 0.06)
        w.ring(d * 505, d, 62, 60, 24, 11, GOLD, fill=0.94)
    w.part = "arm"
    a = W.unit(X * 0.95 + Z * 0.25 - UP * 0.35) * 500           # the hand that is feeling the wool
    b = X * 740 + Z * 60 - UP * 160
    h = X * 640 + Z * 420 - UP * 330
    limb(w, [a, b, h], 58, GOLD, 46, lambda t: 1.12 - 0.3 * t)
    ball(w, h, 66, UP, GOLD, 31, 15, tall=0.7)
    for k in range(4):
        o = W.unit(Z * 0.9 - X * 0.45 + X * 0.30 * (k - 1.5))
        limb(w, [h + o * 60, h + o * 122 - UP * 14, h + o * 160 - UP * 52], 17, GOLD, 28)
    a = W.unit(-X * 0.95 + Z * 0.25 - UP * 0.35) * 500          # and one for his head
    b = -X * 730 + Z * 190 - UP * 130
    h = -X * 410 + Z * 400 + UP * 330
    limb(w, [a, b, h], 58, GOLD, 46, lambda t: 1.12 - 0.3 * t)
    ball(w, h, 62, UP, GOLD, 30, 15)


def sheep(w, c, look, rider, size=1.7, wool=None, horns=False):
    """And how are you, Margaret."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "sheep"
    ball(b, p(-6, 0), 47, u, W.BLUE if wool is None else wool, 20, 14, tall=0.92)
    ball(b, p(30, 6), 36, u, W.BLUE if wool is None else wool, 19, 13)
    limb(b, [p(58, 22), p(84, 14)], 17, RUBY, 13, lambda t: 1.1 - 0.35 * t)
    for e in (-1, 1):
        b.plate(p(56, 36, e * 24), W.unit(u + s * e * 0.3), W.unit(s * e - u * 0.3), (11, 8, 24), RUBY)
        for a in (-34, 26):
            b.rod([p(a, -40, e * 22), p(a, -86, e * 23)], 13, 13, 22, RUBY, normal=s, fill=0.94)
        if horns:
            pts = [p(50 - 26 * math.sin(g) * (1 - 0.08 * g), 34 + 24 * math.cos(g) * (1 - 0.08 * g), e * (22 + 6 * g)) for g in np.linspace(0, 5.0, 12)]
            limb(b, pts, 9, GOLD, 14, lambda t: 1.3 - 0.9 * t)
    if rider:
        w.part = "rider"                                        # hold on. Do not sneeze
        ball(b, p(44, -44), 13, f, GOLD if rider != GOLD else JADE, 10, 8)
        limb(b, [p(28, -50), p(-34, -50)], 14, rider, 14)
        for e in (-1, 1):
            limb(b, [p(20, -48, e * 14), p(20, -16, e * 50), p(10, 14, e * 50)], 7, rider, 14)
            limb(b, [p(-34, -50, e * 9), p(-44, -20, e * 42), p(-40, 8, e * 46)], 7, rider, 14)


def flock(w):
    way = [(0.98, 640), (0.62, 760), (1.45, 800), (1.95, 700), (2.45, 800), (2.95, 690), (3.6, 780), (4.4, 740), (5.3, 760)]
    for k, (lo, r) in enumerate(way):
        c = (X * math.cos(lo) + Z * math.sin(lo)) * r + UP * (TURF + 150)
        look = np.cross(UP, W.unit(c * np.array([1, 0, 1])))
        sheep(w, c, W.unit(look * 1.0 - W.unit(c * np.array([1, 0, 1])) * 0.15 * (-1) ** k), (JADE, RUBY, GOLD)[k % 3] if k < 7 else None, 1.55 if k != 2 else 2.0, None, k == 2)


def cave(w):
    w.part = "turf"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = i * 88.0, j * 88.0
            if 200 < math.hypot(x, z) < 860:
                lift = 14 * math.sin(i * 0.9) * math.cos(j * 0.8)
                w.plate(X * x + Z * z + UP * (TURF + lift), W.unit(UP + X * 0.10 * math.sin(i * 1.7) + Z * 0.10 * math.cos(j * 1.3)), Z, (82, 15, 82), JADE if (i * 3 + j * 5) % 11 == 0 else W.BLUE)
    w.part = "rock"                                             # rolled back just far enough
    u, v = W.tangent_pair(DOOR)
    t = W.unit(np.cross(UP, DOOR))
    c = W.unit(DOOR + t * 0.62) * 930
    ball(w, c, 215, W.unit(c), W.BLUE, 70, 30, tall=0.60)
    w.part = "lintel"
    for k in range(18):
        g = math.pi * (k - 0.5) / 16
        o = t * math.cos(g) + UP * math.sin(g)
        q = DOOR * 1050 + o * 335
        w.plate(q, o, DOOR, (72, 64, 92), GOLD if k % 2 else RUBY)
    w.part = "stake"                                            # they had been whittling. He thought it was a hobby
    a, b = -X * 760 - Z * 260 + UP * (TURF + 60), -X * 300 - Z * 760 + UP * (TURF + 110)
    limb(w, [a, b], 44, lambda k, n: RUBY if k > n - 5 else GOLD, 46, lambda q: 1.0 if q < 0.72 else 1.0 - (q - 0.72) * 3.1)
    w.part = "jar"                                              # it was very good wine
    for k, (x, z, lean) in enumerate(((-560, 480, 0.0), (-690, 330, 1.2), (-420, 640, 0.0))):
        up = W.unit(UP + (X * 0.9 + Z * 0.5) * lean)
        c = X * x + Z * z + UP * (TURF + (120 if lean == 0 else 76))
        turned(w, c, up, [(-108, 26), (-70, 62), (-10, 88), (50, 76), (88, 36), (116, 34), (128, 50)], lambda q, g: JADE if 0.40 < q < 0.58 else GOLD, course=27, pane=29, thick=13)
    w.part = "cheese"
    for k in range(3):
        d = at(0.20, 3.35 + 0.34 * k)
        c = d * 960
        for j in range(2):
            w.ring(c + UP * (30 + 62 * j), UP, 74, 54, 24, 13, GOLD if j else JADE, fill=0.95)
            w.ring(c + UP * (30 + 62 * j), UP, 34, 52, 24, 6, GOLD if j else JADE, fill=0.95)
        for x in (-1, 0, 1):
            w.plate(c - UP * 14 + np.cross(UP, d) * 78 * x, UP, d, (72, 20, 190), RUBY)
    w.part = "tally"                                            # one for every winter
    for k in range(24):
        q, n, v = on_wall(at(0.34, 1.62), 1090, UP)((k % 12 - 5.5) * 38 + (12 if k % 12 > 5 else -12), 60 - 130 * (k // 12))
        w.plate(q, n, W.unit(v + np.cross(n, v) * 0.12 * math.sin(k * 2)), (15, 16, 94), GOLD)


def skin(d):
    side = np.cross(UP, FACE)
    if d @ FACE > 0.10 and d[1] < 0.80:
        for e in (-1, 1):
            if d @ spot(FACE, e * 0.62, -0.30, 1)[1] > 0.978:
                return RUBY
        return GOLD
    return JADE if d[1] > -0.35 else RUBY


def build(w):
    giant(w)
    flock(w)
    cave(w)
    wall(w, hole=lambda d: (d @ DOOR > 0.955 and d[1] > -0.45) or d[1] < -0.70, team=lambda d: W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, skin)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.72, 0.42)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ DOOR < 0.85:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "nose", "mouth", "beard", "ear", "arm", "rider", "sheep", "stake", "jar", "cheese", "tally", "lintel", "rock", "turf")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 240 + UP * 220, UP * -40, UP, 110),
    "giant": eye(FACE * 1010 + UP * 60, UP * 20, UP, 88),
    "sheep": eye(Z * 860 - UP * 440 + X * 420, Z * 740 + X * 60 - UP * 490, UP, 92),
    "under": eye(at(-0.60, 1.68) * 930, at(-0.62, 1.95) * 830, UP, 100),
    "door": eye(-X * 100 + Z * 740 + UP * 60, DOOR * 1050, UP, 104),
    "wine": eye(-X * 420 + Z * 860 - UP * 130, -X * 580 + Z * 460 - UP * 520, UP, 92),
    "back": eye(-Z * 780 + X * 120 + UP * 200, -X * 380 - UP * 330 - Z * 260, UP, 108),
}
PARTS = {"nucleus": "Rootball", "membrane": "Plumage", "cytoplasm": ("Immunity", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Kestrel", "element": "Time", "count": 4},
    {"species": "Starling", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
    {"species": "Wolf", "element": "Mass", "count": 3},
]
HIVES = []
