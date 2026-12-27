"""A cool dry crack at the top of a mountain, with every bit of the wall covered in moths."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, angle, line

KEY = "summeroff"
SEED = 3613
NAME = "They Have Come for the Rest"
DESCRIPTION = "It gets very hot on the plain in the summer. So they go. They are only small and brown, and nobody has shown them the way, and they fly for six hundred miles in the dark, by the stars, and they come to one particular crack in one particular rock at the top of one particular mountain. And then they put their feet up. That is all they do. They do it for four months. They sit in rows, each one with its head tucked in under the next one's wing, like the tiles on a roof, so that everybody is in the shade of somebody. The core is one who has just got here. It is looking for a gap. There is a small possum by the door who thinks that it is the best restaurant in the mountains, and it is quite right."
ORIGIN = {
    "maker": "a hot plain, a cold rock, and a very good memory for stars",
    "today": "if you all tuck in there is room",
    "needs": "a wall tiled with thousands of folded moths, each under the one above, with bands of them in cyan and violet where the wings are open, big moths coming in, and a possum with its cheeks full",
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


def folded(w, c, d, up, k, team, tip):
    """Like the tiles on a roof."""
    s = np.cross(up, d)
    for e in (-1, 1):
        w.plate(c + s * 19 * k * e, W.unit(d + s * 0.16 * e), W.unit(up - s * 0.24 * e), (33 * k, 11, 78 * k), team)
    w.plate(c + up * 47 * k - d * 6, d, s, (13 * k, 12, 22 * k), tip)


def open_moth(w, c, up, fwd, k, team, spot_):
    """It is looking for a gap."""
    p, f, u, s = loose(c, up, fwd)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)
    limb(w, [q(-44, 0), q(0, 2), q(30, 4)], 13 * k, W.BLUE, 16 * k, lambda t: 0.6 + 0.6 * t)
    ball(w, q(46, 6), 13 * k, u, spot_, 12 * k, 7)
    for e in (-1, 1):
        lift = W.unit(s * e + u * 0.42)
        n = W.unit(np.cross(f, lift)) * e
        for j in range(5):                                       # the front wing, in strips
            a = q(30 - 4 * j, 6) + lift * (24 + 25 * j) * k + f * 5 * j * k
            w.plate(a, n, f, (22 * k, 9, (52 + 9 * j) * k), team if j != 3 else spot_)
        for j in range(3):
            a = q(-34 - 5 * j, 2) + lift * (24 + 25 * j) * k
            w.plate(a, n, f, (22 * k, 9, (46 - 5 * j) * k), team if j != 1 else spot_)
        w.rod([q(56, 12, 5 * e), q(82, 26, 22 * e), q(98, 28, 42 * e)], 7 * k, 6 * k, 17 * k, spot_, normal=u)


def wall_of_them(w):
    """Everybody is in the shade of somebody."""
    rows = 38
    for i in range(rows):
        la = -1.30 + 2.60 * (i + 0.5) / rows
        n = int(math.tau * math.cos(la) * 1090 / 82)
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.76 or angle(d, DOOR) < 0.20:
                continue
            u = W.unit(UP - d * (d @ UP))
            v = math.sin(4.5 * la + 2.4 * math.sin(math.atan2(d[0], -d[2]) * 1.0))
            team = JADE if v > 0.86 else RUBY if v < -0.86 else W.BLUE
            w.part = "tile" if team == W.BLUE else "band"
            folded(w, d * (1096 - 13 * (i % 2)), W.unit(-d - u * 0.20), u, 0.94, team, GOLD if team != W.BLUE else W.BLUE)


DOOR = W.unit(np.array([0.62, -0.42, 0.36]))


def possum(w):
    """It thinks that it is the best restaurant in the mountains."""
    c = np.array([-330.0, -560, 600])
    p, f, u, s = loose(c, UP, W.unit(Z + X * 0.3))
    w.part = "possum"
    ball(w, p(0, 74), 66, u, GOLD, 34, 12, tall=1.2)
    ball(w, p(16, 190), 52, u, GOLD, 28, 12)
    for e in (-1, 1):
        ball(w, p(40, 170, 36 * e), 27, u, GOLD, 20, 9)
        w.ring(p(4, 246, 42 * e), f, 23, 14, 14, 10, RUBY, face="axis")
        w.plate(p(66, 212, 22 * e), W.unit(f + s * 0.4 * e), u, (17, 10, 21), JADE)
        limb(w, [p(30, 110, 50 * e), p(82, 128, 34 * e), p(92, 152, 14 * e)], 11, GOLD, 24)
    w.plate(p(76, 184), f, s, (12, 12, 15), RUBY)
    w.rod([p(-50, 20), p(-116, 26, 40), p(-130, 90, 90), p(-96, 150, 110)], 15, 13, 36, GOLD, normal=u)
    folded(w, p(112, 158), f, W.unit(s), 0.7, JADE, RUBY)


def build(w):
    possum(w)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.36 * e, 0.08, ((20, W.BLUE, 28), (56, JADE, 28), (92, RUBY, 26)))
    w.part = "feeler"
    for e in (-1, 1):
        way = [spot(FACE, x * e, y, r)[0] for x, y, r in ((0.12, 0.46, 480), (0.24, 0.74, 540), (0.44, 0.92, 640), (0.66, 0.96, 740))]
        w.rod(way, 24, 16, 38, GOLD, normal=Z)
        p = W.resample(way, 36)
        for j in range(2, len(p) - 1):
            t = W.unit(p[j + 1] - p[j - 1])
            for m in (-1, 1):
                o = W.unit(np.cross(t, Z) * m + t * 0.5)
                w.rod([p[j] + o * 18, p[j] + o * 62], 10, 9, 40, GOLD, normal=Z)
    w.part = "fur"
    for k in range(40):
        f = math.tau * k / 40
        o = np.cross(UP, FACE) * math.cos(f) + W.unit(UP - FACE * (FACE @ UP)) * math.sin(f)
        d = W.unit(o + FACE * 0.05)
        w.plate(d * 486, W.unit(d + FACE * 0.8), W.unit(d - FACE * 0.8), (52, 13, 86), RUBY if k % 2 else GOLD)
    w.part = "moth"
    for x, y, z, k, team in ((-560, 330, 520, 2.1, JADE), (600, 210, 460, 1.9, RUBY), (430, 520, 330, 1.7, JADE), (-300, 640, 200, 1.5, RUBY), (560, -260, 560, 1.7, JADE), (-640, -120, 440, 1.6, RUBY), (0, -700, 420, 1.6, JADE)):
        c = np.array([x, y, z], float)
        open_moth(w, c, W.unit(UP + Z * 0.9), W.unit(-c + UP * 200 + X * 200), k, team, GOLD)
    wall_of_them(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1136, tall=110, wide=118)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "possum", "eye", "feeler", "fur", "moth", "band")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Geckos", "cytoplasm": ("Billygoat", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silkmoth", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "WeaverBird", "element": "Space", "count": 4},
]
HIVES = []
