"""A place where water runs down over a cliff and turns whatever you hang under it into stone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, turned, hull, line

KEY = "hungupateddy"
SEED = 3517
NAME = "They Have Hung Up a Teddy"
DESCRIPTION = "It is an ordinary sort of stream, to look at. It comes over the edge and down the front, and everything it goes over goes hard. It does a leaf in a week. It did somebody's hat in a year, a top hat, and there it still is, and you could not get it off the string with a crowbar. So people have started to bring things. They hang them up on a line across the front, and the water runs down the line, and they all wait. There is a kettle, and there is a lobster. There is one lady's shoe. A teddy takes about five months. A big one takes a year, because it has to go all the way in. The core is the witch who used to live round the back. She says she has never turned anybody into anything. She says that it was like this when she came, and it is only the water, and do not stand there too long."
ORIGIN = {
    "maker": "a hill full of lime, and a very large number of visitors with string",
    "today": "a small thing that goes on for a long time can change a soft thing into a hard one",
    "needs": "a bulging curtain of stone and water with a line across the front of it, and a row of things hanging in the drips, teddies and hats and a kettle and a lobster and a shoe, half of them in colour still and half of them stone",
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


def drape(w):
    """It comes over the edge and down the front."""
    rows = 34
    for i in range(rows):
        la = 1.18 - 1.95 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1080 / 66))
        for k in range(n):
            lo = math.tau * (k + 0.5 * (i % 2)) / n
            d = at(la, lo)
            if d @ Z > 0.80:
                continue
            fold = math.sin(9 * lo + 0.6 * math.sin(4 * la))
            belly = 90 * math.exp(-((la - 0.72) / 0.42) ** 2)
            water = fold > 0.80 and la < 0.95
            w.part = "water" if water else "curtain"
            w.plate(d * (1112 - belly - 30 * fold), W.unit(d + np.cross(UP, d) * 0.34 * math.cos(9 * lo)), UP, (62, 16, 62), JADE if water else GOLD if la > 1.02 and i % 2 else W.BLUE)


def teddy(w, c, k, coat, face):
    """It has to go all the way in."""
    p, f, u, s = loose(c, UP, W.unit(Z - c * 0.0012 * np.array([1, 0, 0])))
    w.part = "teddy"
    ball(w, p(0, 0), 46 * k, u, coat, 27 * k, 11, tall=1.15)
    ball(w, p(6 * k, 82 * k), 37 * k, u, coat, 24 * k, 10)
    ball(w, p(42 * k, 74 * k), 14 * k, f, face, 13 * k, 8)
    for e in (-1, 1):
        ball(w, p(0, 116 * k, 28 * e * k), 15 * k, u, coat, 14 * k, 8)
        limb(w, [p(8 * k, 30 * k, 40 * e * k), p(18 * k, 6 * k, 68 * e * k)], 14 * k, coat, 20 * k)
        limb(w, [p(12 * k, -40 * k, 24 * e * k), p(30 * k, -74 * k, 34 * e * k)], 17 * k, coat, 22 * k)
        w.plate(p(40 * k, 94 * k, 14 * e * k), f, u, (9 * k, 10, 9 * k), face)


def hat(w, c, k, coat, band):
    w.part = "hat"
    turned(w, c - UP * 50 * k, UP, [(0, 42 * k), (96 * k, 46 * k)], lambda t, f: band if t < 0.3 else coat, 32 * k, 28 * k, 11)
    w.ring(c - UP * 54 * k, UP, 66 * k, 44 * k, 11, 15, coat, face="axis")
    w.ring(c + UP * 48 * k, UP, 24 * k, 40 * k, 11, 7, coat, face="axis")


def kettle(w, c, k, coat, knob):
    p, f, u, s = loose(c, UP, X)
    w.part = "kettle"
    ball(w, c, 60 * k, u, coat, 29 * k, 11, tall=0.85)
    limb(w, [p(52 * k, 0), p(90 * k, 24 * k), p(104 * k, 56 * k)], 13 * k, coat, 22 * k)
    limb(w, [p(-44 * k, 44 * k), p(-34 * k, 100 * k), p(34 * k, 100 * k), p(44 * k, 44 * k)], 8 * k, knob, 24 * k)
    ball(w, p(0, 58 * k), 11 * k, u, knob, 11 * k, 7)


def lobster(w, c, k, coat):
    p, f, u, s = loose(c, Z, UP)
    w.part = "lobster"
    for j in range(7):
        w.plate(p((50 - 26 * j) * k, 12 * k), u, s, (24 * k, 24, (62 - 5 * j) * k), coat)
    for a in (-1, 0, 1):
        w.plate(p(-146 * k, 10 * k, 24 * a * k), u, W.unit(-f + s * 0.5 * a), (20 * k, 12, 40 * k), coat)
    for e in (-1, 1):
        limb(w, [p(50 * k, 10 * k, 30 * e * k), p(86 * k, 14 * k, 66 * e * k), p(124 * k, 16 * k, 58 * e * k)], 12 * k, coat, 22 * k)
        for g in (-1, 1):
            w.plate(p(158 * k, 18 * k, (56 * e + 13 * g) * k), u, W.unit(f + s * 0.25 * g), (18 * k, 16, 60 * k), coat)
        for j in range(3):
            w.rod([p((24 - 26 * j) * k, 8 * k, 32 * e * k), p((14 - 30 * j) * k, 4 * k, 78 * e * k)], 8, 8, 30, coat, normal=u)


def shoe(w, c, k, coat, sole):
    p, f, u, s = loose(c, UP, W.unit(X + Z * 0.4))
    w.part = "shoe"
    hull(w, p(20 * k, 0), f, u, [(-70 * k, 24 * k, 20 * k, 26 * k), (-20 * k, 26 * k, 24 * k, 12 * k), (40 * k, 20 * k, 28 * k, -6 * k), (84 * k, 8 * k, 12 * k, -12 * k)], coat, 26 * k, 10)
    w.rod([p(-52 * k, 0), p(-56 * k, -56 * k)], 18 * k, 16 * k, 28 * k, sole, normal=f)


def line_(w):
    """So people have started to bring things."""
    a, b = np.array([-800.0, 400, 460]), np.array([800.0, 400, 460])
    w.part = "string"
    for (p0, p1) in ((a, np.array([-560.0, 400, -560])), (np.array([-560.0, 400, -560]), np.array([560.0, 400, -560])), (np.array([560.0, 400, -560]), b)):
        pts = [p0 + (p1 - p0) * t - UP * 50 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
        w.rod(pts, 11, 11, 76, GOLD, normal=UP)
    things = (
        (-700, 110, 240, lambda c: teddy(w, c, 2.1, GOLD, RUBY)), (700, 130, 240, lambda c: hat(w, c, 2.2, RUBY, GOLD)),
        (-660, 110, -240, lambda c: kettle(w, c, 1.9, RUBY, GOLD)), (670, 90, -240, lambda c: lobster(w, c, 1.8, GOLD)),
        (-330, 110, -700, lambda c: shoe(w, c, 2.2, RUBY, GOLD)), (290, 110, -720, lambda c: teddy(w, c, 1.9, GOLD, RUBY)),
        (-700, -380, 110, lambda c: hat(w, c, 1.9, W.BLUE, W.BLUE)), (730, -370, 60, lambda c: teddy(w, c, 1.8, W.BLUE, W.BLUE)), (-400, -380, -600, lambda c: lobster(w, c, 1.6, W.BLUE)), (430, -380, -620, lambda c: kettle(w, c, 1.8, W.BLUE, W.BLUE)))
    for x, y, z, put in things:
        c = np.array([x, y, z], float)
        put(c)
        w.part = "string"
        w.rod([c + UP * 250, c + UP * (400 if y < 0 else 290)], 9, 9, 34, GOLD, normal=Z)
        w.part = "drip"
        for k in range(2):
            ball(w, c - UP * (205 + 56 * k), 11, UP, JADE, 10, 6, tall=1.6)


def pool(w):
    w.part = "pool"
    for i in range(14):
        r = 60 + 74 * i
        n = max(6, int(math.tau * r / 84))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            c = np.array([r * math.cos(f), -600.0, r * math.sin(f)])
            if W.unit(c) @ Z < 0.82 and np.linalg.norm(c) < 1110:
                w.plate(c, UP, W.unit(np.array([math.cos(f), 0, math.sin(f)])), (78, 12, 68), JADE if i % 4 == 1 else W.BLUE)
    w.part = "person"
    person(w, np.array([-300.0, -590, 560]), UP, W.unit(-X * 0.6 - Z), RUBY, W.BLUE, 1.9, arms=((0.7, 1.8), (0.3, -0.5)))
    person(w, np.array([330.0, -590, 540]), UP, W.unit(X * 0.6 - Z), GOLD, W.BLUE, 1.5, arms=((0.7, 1.9), (0.7, 1.9)))


def build(w):
    line_(w)
    pool(w)
    w.part = "witch"
    for j in range(5):
        r = 250 - 52 * j
        w.ring(UP * (420 + 70 * j) + X * 12 * j, UP, r, 68, 15, max(8, int(r / 11)), RUBY, fill=0.93)
    w.ring(UP * 396, UP, 330, 110, 14, 30, RUBY, face="axis")
    c, o = spot(FACE, 0, -0.06, 480)
    limb(w, [c, c + FACE * 60 - UP * 14, c + FACE * 108 - UP * 58], 26, GOLD, 26, lambda t: 1.2 - 0.7 * t)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.16, ((22, JADE, 42), (58, W.BLUE, 32), (84, GOLD, 22)))
    drape(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < -0.62 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "teddy", "hat", "kettle", "lobster", "shoe", "witch", "eyes", "person")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Waterpark", "cytoplasm": ("Cavern", "streams"), "sky": "Aquarium"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
