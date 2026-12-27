"""A secret town inside a hill, for when it happens."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "wrongnumber"
SEED = 4159
NAME = "It Has Only Ever Been a Wrong Number"
DESCRIPTION = "It is behind a green door in the side of a hill, and it is for when it happens. Four thousand important people are going to live here, and none of them has been told, because it is a secret. There are bunk beds. There is a bakery, and a studio for reading out the news, and a room with a sea painted on it. There are sixteen bicycles, and if somebody important pedals then there is air. A man called Raymond has looked after it on his own since 1961. He turns the mattresses. He bakes one loaf. He does an hour on each of the bicycles, so that they wear evenly. The core is the telephone. It is the one that they will ring. It has rung once. It was a lady who wanted a plumber, and Raymond said that he would see what he could do, and he went, and it took him all of Saturday, and it was lovely."
ORIGIN = {
    "maker": "some very worried people and a hill",
    "today": "if you keep everything ready then it will not happen",
    "needs": "the inside of a hollowed out hill lined with iron rings, storeys of bunk beds going all the way round with ladders, a row of bicycles joined by belts to a huge fan, a telephone exchange with hundreds of plugs and looping wires, a painted window with a painted sea, stacks of tins, a map table, one man with a mop, blast doors standing open, and in the middle an enormous telephone with a dial",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


G = -480.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def phone(w):
    """It is the one that they will ring."""
    s = np.cross(UP, FACE)
    w.part = "dial"
    for k in range(10):                                              # ten holes and a stop
        g = 0.62 + 0.51 * k
        p, n = spot(FACE, 0.43 * math.cos(g), 0.43 * math.sin(g) - 0.02, 508)
        w.ring(p, n, 41, 21, 19, 12, GOLD)
        w.plate(p + n * 2, n, UP, (26, 12, 26), RUBY)
    for R, m, tm, lift in ((0.70, 40, RUBY, 502), (0.17, 11, GOLD, 508)):
        for k in range(m):
            g = math.tau * k / m
            p, n = spot(FACE, R * math.cos(g), R * math.sin(g) - 0.02, lift)
            w.plate(p, n, -s * math.sin(g) + UP * math.cos(g), (34, 22, 474 * R * math.tau / m * 0.9), tm)
    p, n = spot(FACE, 0.44, -0.40, 520)
    w.rod([p, p + n * 26 - s * 60 + UP * 40], 26, 18, 40, JADE, normal=n)
    w.part = "handset"                                               # hung up on the top
    pts = [s * x + UP * (640 + 62 * (1 - (x / 380) ** 2)) for x in np.linspace(-380, 380, 11)]
    w.rod(pts, 78, 62, 76, RUBY, normal=UP)
    for e in (-1, 1):
        for q, R in enumerate((70, 92, 96)):
            w.ring(s * 390 * e + UP * (618 - 38 * q), UP, R, 36, 28, 14, RUBY if q != 1 else GOLD)
    w.part = "cradle"
    for e in (-1, 1):
        for z in (-1, 1):
            w.rod([W.unit(s * e * 0.36 + UP + FACE * 0.14 * z) * 482, s * 210 * e + FACE * 70 * z + UP * 560, s * 220 * e + FACE * 74 * z + UP * 660], 38, 32, 54, GOLD, normal=FACE)
    w.part = "flex"
    pts = []
    for q in range(74):
        t = q / 73
        c = s * (390 + 210 * math.sin(2.2 * t)) + UP * (520 - 760 * t) - FACE * 260 * t
        c = c * max(1.0, 590 / np.linalg.norm(c))
        g = 1.15 * q
        pts.append(c + s * 30 * math.cos(g) + FACE * 30 * math.sin(g))
    w.rod(pts, 14, 14, 36, JADE, normal=UP)


def bunks(w):
    """There are bunk beds."""
    m = 15
    for j, y in enumerate((-350.0, -110.0, 130.0, 370.0)):
        R = math.sqrt(1070 ** 2 - (y + 60) ** 2) - 24
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            o = on_(a, 0, 1)
            c = o * R + UP * y
            if W.unit(c) @ Z > 0.76 or 4.1 < a % math.tau < 5.35 or (j < 2 and 2.75 < a < 3.7):
                continue
            s = np.cross(UP, o)
            for h in (0, 104):
                b = c + UP * h - o * 40
                w.part = "blanket"
                for q in range(3):
                    w.plate(b + s * (q - 1) * 84, UP, s, (78, 24, 78), (JADE, RUBY)[(j + k + h // 104) % 2])
                w.part = "pillow"
                w.plate(b + s * 100 + UP * 24, UP, s, (56, 20, 40), W.BLUE)
            w.part = "bedpost"
            for e in (-1, 1):
                w.rod([c + s * 140 * e - o * 70 - UP * 46, c + s * 140 * e - o * 70 + UP * 176], 15, 15, 56, GOLD, normal=o)
        w.part = "deck"
        n = int(math.tau * R / 100)
        for k in range(n):
            a = math.tau * k / n
            q = on_(a, y - 60, R - 40)
            if W.unit(q) @ Z < 0.76 and not 4.1 < a < 5.35:
                w.plate(q, UP, np.cross(UP, on_(a, 0, 1)), (150, 13, 94), W.BLUE)


def cycles(w):
    """If somebody important pedals then there is air."""
    w.part = "bicycle"
    for i in range(8):
        a = (0.62, 0.88, 2.26, 2.52, 0.34, 2.80, 0.10, 3.04)[i]
        c = on_(a, G + 62, 830 + 40 * (i % 2))
        f = np.cross(UP, on_(a, 0, 1)) * (1 if a < 1.57 else -1)
        s = np.cross(UP, f)
        t = (GOLD, JADE, RUBY)[i % 3]
        for e in (-1, 1):
            w.ring(c + f * 72 * e, s, 45, 18, 11, 13, t)
        w.rod([c - f * 72, c - f * 14 + UP * 8, c + f * 44 + UP * 70, c + f * 72], 13, 13, 40, GOLD if t != GOLD else JADE, normal=s)
        w.rod([c - f * 14 + UP * 8, c - f * 32 + UP * 92], 13, 13, 40, GOLD if t != GOLD else JADE, normal=s)
        w.plate(c - f * 34 + UP * 100, UP, f, (22, 12, 52), RUBY if t != RUBY else JADE)
        w.rod([c + f * 44 + UP * 70, c + f * 48 + UP * 108 - s * 30, c + f * 48 + UP * 108 + s * 30], 11, 11, 32, W.BLUE, normal=f)
        if i == 2:
            person(w, c - f * 30 + UP * 44, UP, f, JADE, k=1.75, arms=((0.9, 0.2), (0.9, 0.2)))      # Raymond
            w.part = "bicycle"
    c = np.array([0.0, 40.0, -860.0])                                # and a huge fan
    w.part = "fan"
    for R, tm in ((300, GOLD), (70, JADE)):
        w.ring(c, Z, R, 38, 34, int(math.tau * R / 66), tm)
    for k in range(7):
        g = math.tau * k / 7
        d = X * math.cos(g) + UP * math.sin(g)
        t = np.cross(Z, d)
        w.rod([c + d * 92, c + d * 180 + t * 26, c + d * 268 + t * 72], 98, 14, 62, RUBY, normal=W.unit(Z + t * 0.55), taper=lambda t: 0.6 + 0.55 * t)
    w.part = "exchange"                                              # hundreds of plugs
    for y in range(9):
        for x in range(-10, 11):
            a = 4.72 + 0.048 * x
            q = on_(a, -330 + 40 * y, 1010 if abs(x) > 6 else 0)
            if abs(x) > 6:
                w.plate(q, on_(a, 0, 1), UP, (22, 16, 22), (GOLD, JADE, W.BLUE)[(x * 2 + y) % 3])


def rest(w):
    d = at(0.02, 3.22)                                               # a room with a sea painted on it
    c, n = d * 985, -d
    s = W.unit(np.cross(UP, d))
    w.part = "window"
    for e in (-1, 1):
        w.rod([c + s * 178 * e - UP * 142, c + s * 178 * e + UP * 142], 24, 26, 56, GOLD, normal=n)
        w.rod([c + UP * 142 * e - s * 178, c + UP * 142 * e + s * 178], 24, 26, 58, GOLD, normal=n)
    for q in range(5):
        for x in range(-3, 4):
            w.plate(c - n * 8 + s * 48 * x + UP * (-104 + 40 * q + 9 * math.sin(1.6 * x + q)), n, s, (34, 10, 46), JADE if q < 3 else W.BLUE)
    w.ring(c + n * 4 + s * 76 + UP * 92, n, 15, 28, 14, 8, GOLD)
    w.part = "tin"
    for a0 in (1.12, 2.02):
        for x in range(5):
            for y in range(5 - x // 2 - (x % 2)):
                q = on_(a0 + 0.066 * (x - 2), G + 32 + 58 * y, 930)
                w.ring(q, UP, 24, 50, 12, 8, (RUBY, GOLD, JADE)[(x + y) % 3])
    w.part = "map"
    for x in range(-2, 3):
        for z in range(-1, 2):
            w.plate(np.array([64.0 * x, G + 116, 735 + 64.0 * z]), UP, X, (60, 12, 60), JADE if (x * 2 + z) % 3 else GOLD)
    for x in (-1, 1):
        for z in (-1, 1):
            w.rod([np.array([140.0 * x, G + 104, 735 + 76.0 * z]), np.array([140.0 * x, G, 735 + 76.0 * z])], 18, 18, 50, GOLD, normal=Z)
    w.part = "rib"                                                   # lined with iron rings
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        pts = [at(la, a) * 1095 for la in np.linspace(0.50, 1.36, 11)]
        if pts[0] @ Z < 0.80 * 1095:
            w.rod(pts, 46, 40, 80, GOLD if k % 2 else RUBY, normal=lambda q: W.unit(q))
    w.part = "lamp"
    for k in range(12):
        a = math.tau * k / 12
        q = at(0.95, a) * 1015
        w.rod([q + UP * 70, q + UP * 20], 8, 8, 50, W.BLUE, normal=X)
        w.ring(q, UP, 32, 30, 22, 8, GOLD if k % 2 else JADE)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0, G - 16, iz * 88.0])
            if np.linalg.norm(q) < 1108:
                w.plate(q, UP, X, (82, 18, 82), W.BLUE if (ix + iz) % 2 else JADE if (ix * 3 + iz) % 5 == 0 else W.BLUE)


def build(w):
    phone(w)
    cycles(w)
    rest(w)
    bunks(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=92, wide=130)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dial", "handset", "cradle", "flex", "bicycle", "fan", "exchange", "window", "tin", "map", "blanket", "pillow", "bedpost", "lamp", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Highstreet", "cytoplasm": ("Envelope", "layers"), "sky": "Callboxes"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
