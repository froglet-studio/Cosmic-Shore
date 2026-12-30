"""The inside of a dam, underneath a lake, on a Wednesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "downhillanyway"
SEED = 3923
NAME = "It Was Only Going Downhill Anyway"
DESCRIPTION = "There is a lake up there. It wants to come down. It has always wanted to come down, and nobody ever thought to ask it to do anything on the way. So they built a wall, and left one hole in it, and in the hole they put a wheel. That is all it is. The water comes in at the top and goes round and round in a pipe that gets thinner and thinner, so that it is never late, and it pushes the wheel, and it goes out at the bottom, and it is still water. There is nothing wrong with it. You could have it with your dinner. And forty miles away a lady puts the kettle on. The core is what turns. It has gone round four thousand million times, and it would like it to be known that it has never once got anywhere, and that it has never minded."
ORIGIN = {
    "maker": "a lake that wanted to come down, and somebody who left a wheel in the way",
    "today": "if you let the water do what it was going to do then you can have a cup of tea",
    "needs": "a hall inside a dam, with a great pipe that winds once round the core and gets thinner all the way, a wheel of curved blades under it, a thick shaft, water falling out below, the lake overhead with a rowing boat and fishes in it, a wall that bends, a man with a mop, and one kettle",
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


LAKE = 800.0


def casing(w):
    """It gets thinner and thinner, so that it is never late."""
    w.part = "pipe"
    n = 26
    last = None
    for j in range(n):
        t = j / (n - 1)
        a = 1.02 * math.pi + 1.24 * math.pi * t
        big = 150 - 92 * t
        o = X * math.cos(a) + Z * math.sin(a)
        way = -X * math.sin(a) + Z * math.cos(a)
        c = o * (905 - 85 * t) + UP * -250
        if o @ Z > 0.90 and big > 90:
            continue
        w.ring(c, way, big, 2 * math.pi * big / 12 * 0.94, 20, 12, GOLD if j % 4 == 0 else RUBY)
        last = c
    w.part = "penstock"                                              # one hole, and the lake at the other end of it
    a = 1.02 * math.pi
    way = X * math.sin(a) - Z * math.cos(a)
    p = (X * math.cos(a) + Z * math.sin(a)) * 905 + UP * -250
    pts = [p * (1 - t) ** 2 + 2 * (p + way * 260 + UP * 230) * t * (1 - t) + np.array([-840.0, 600.0, -160.0]) * t * t for t in np.linspace(0, 1, 13)]
    for j in range(1, 13):
        if np.linalg.norm(pts[j]) < 1070:
            d = W.unit(pts[j] - pts[j - 1])
            w.ring(pts[j], d, 128, 62, 20, 12, GOLD if j % 4 == 0 else RUBY)


def wheel(w):
    """A wheel in the way."""
    w.part = "blade"
    for k in range(18):
        a = math.tau * k / 18
        pts = []
        for t in np.linspace(0, 1, 9):
            b = a + 0.62 * t
            r = 210 + 400 * t
            pts.append((X * math.cos(b) + Z * math.sin(b)) * r + UP * (-705 + 130 * t * t))
        w.rod(pts, 128, 17, 58, JADE if k % 2 else GOLD, normal=lambda q, a=a: W.unit(np.cross(UP * 0.8 + W.unit(q * np.array([1, 0.01, 1])) * 0.2, q)))
    w.part = "hub"
    for r, y in ((180, -690), (150, -760), (110, -820)):
        w.ring(UP * y, UP, r, 64, 30, 16, RUBY)
    w.part = "guide"                                                 # the little gates that let it in
    for k in range(24):
        a = math.tau * k / 24
        o = X * math.cos(a) + Z * math.sin(a)
        if o @ Z > 0.93:
            continue
        q = o * 700 + UP * -420
        w.plate(q, W.unit(np.cross(UP, o) + o * 0.6), UP, (52, 15, 120), W.BLUE)
    w.part = "fall"
    for k in range(30):
        a = math.tau * k / 30
        pts = [(X * math.cos(a + 0.9 * t) + Z * math.sin(a + 0.9 * t)) * (330 + 130 * t) + UP * (-800 - 250 * t) for t in np.linspace(0, 1, 7)]
        w.rod([q for q in pts if np.linalg.norm(q) < 1090], 34, 13, 46, (JADE, W.BLUE, W.BLUE)[k % 3], normal=lambda q: W.unit(q * np.array([1, 0.01, 1])))


def shaft(w):
    w.part = "shaft"
    for y in (-600, -545):
        w.ring(UP * y, UP, 96, 48, 26, 13, GOLD)
    for y in range(520, 700, 44):
        w.ring(UP * y, UP, 84 if y > 540 else 112, 44, 24, 12, GOLD if (y // 44) % 2 else RUBY)


def lake(w):
    """It wants to come down."""
    w.part = "lake"
    for ix in range(-9, 10):
        for iz in range(-9, 10):
            c = np.array([ix * 84.0, LAKE + 16 * math.sin(ix * 0.9 + iz * 0.6), iz * 84.0])
            if np.linalg.norm(c) < 1108 and math.hypot(c[0], c[2]) > 120:
                w.plate(c, UP, X, (78, 14, 78), JADE if (ix + iz) % 3 else W.BLUE)
    w.part = "boat"
    c = np.array([250.0, LAKE + 46, 360.0])
    d = W.unit(np.array([0.9, 0, 0.3]))
    s = np.cross(UP, d)
    for e in (-1, 1):
        w.rod([c - d * 110 + s * 30 * e, c + s * 48 * e, c + d * 122 + s * 8 * e], 46, 15, 58, GOLD, normal=W.unit(s * e - UP * 0.3))
    person(w, c - UP * 12, UP, d, RUBY, k=1.3)
    w.part = "fish"
    for q in range(7):
        a = 0.7 + 0.8 * q
        c = np.array([math.cos(a) * (430 + 40 * (q % 3)), LAKE - 86 - 22 * (q % 3), math.sin(a) * (430 + 40 * (q % 3))])
        d = np.array([-math.sin(a), 0, math.cos(a)])
        w.rod([c - d * 58, c - d * 20, c + d * 26, c + d * 62], 40, 24, 40, GOLD if q % 2 else RUBY, normal=np.cross(UP, d), taper=lambda t: 0.4 + 0.9 * math.sin(math.pi * min(0.9, 0.12 + t)))
        w.plate(c - d * 82, np.cross(UP, d), UP, (52, 11, 32), GOLD if q % 2 else RUBY)


def hall(w):
    """Somebody has to do the floor."""
    w.part = "gallery"
    for lo, hi, y in ((-0.62, 0.60, 90.0), (math.pi - 0.60, math.pi + 0.62, 90.0)):
        for q in range(13):
            a = lo + (hi - lo) * q / 12
            o = X * math.cos(a) + Z * math.sin(a)
            w.plate(o * 985 + UP * y, UP, o, (150, 18, 92), W.BLUE)
            w.rod([o * 925 + UP * (y + 12), o * 925 + UP * (y + 82)], 12, 12, 34, GOLD, normal=o)
            w.plate(o * 925 + UP * (y + 92), o, np.cross(UP, o), (14, 14, 88), GOLD)
    s = X
    person(w, np.array([-950.0, 100.0, 170.0]), UP, W.unit(np.array([0.6, 0, 0.6])), JADE, k=1.75, arms=((0.8, -0.6), (0.9, -0.2)))
    w.part = "mop"
    w.rod([np.array([-892.0, 112.0, 246.0]), np.array([-868.0, 276.0, 214.0])], 10, 10, 42, GOLD, normal=Z)
    w.plate(np.array([-896.0, 112.0, 252.0]), UP, X, (62, 20, 40), W.BLUE)
    w.part = "kettle"                                                # forty miles away
    c = np.array([905.0, 176.0, 190.0])
    ball(w, c, 66, UP, RUBY, 34, 16, tall=0.85)
    w.ring(c + UP * 62, UP, 30, 18, 20, 9, GOLD)
    limb(w, [c + np.array([-50, -6, 20]), c + np.array([-92, 30, 36]), c + np.array([-104, 58, 42])], 13, RUBY, 24)
    arc_pts = [c + X * 58 * math.cos(b) + UP * (52 + 62 * math.sin(b)) for b in np.linspace(0.2, math.pi - 0.2, 9)]
    w.rod(arc_pts, 18, 14, 30, GOLD, normal=Z)
    for q in range(7):
        w.plate(c + np.array([-118 - 16 * math.sin(1.6 * q), 92 + 40 * q, 48]), Z, UP, (26 + 5 * q, 12, 30), W.BLUE)


def core(w):
    """It has never once got anywhere."""
    w.part = "coil"
    for k in range(20):
        lo = math.tau * k / 20
        pts = [at(la, lo) * 474 for la in np.linspace(-0.62, 0.62, 9)]
        w.rod(pts, 58, 22, 64, (RUBY, GOLD)[k % 2], normal=lambda q: W.unit(q))
    w.part = "band"
    for la in (-0.80, 0.80):
        w.ring(UP * 486 * math.sin(la), UP, 486 * math.cos(la), 66, 26, 32, JADE)


def build(w):
    core(w)
    shaft(w)
    wheel(w)
    casing(w)
    lake(w)
    hall(w)
    w.part = "dam"
    courses(w, lambda d, i, k: JADE if (i % 5 == 0 and d @ Z < 0) else W.BLUE, hi=0.82, tall=96, wide=128, base=1138)
    w.part = "sky"
    for d in W.fibonacci(2400):
        if d[1] > 0.80:
            w.plate(d * 1140, d, X, (74, 13, 74), W.BLUE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coil", "band", "blade", "hub", "pipe", "penstock", "kettle", "boat", "fish", "mop", "gallery", "guide", "fall", "lake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Bicycles", "cytoplasm": ("Quietafternoon", "funnel"), "sky": "Harbour"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Heron", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
