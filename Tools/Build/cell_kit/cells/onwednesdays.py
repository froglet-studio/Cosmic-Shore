"""A cave in a big wood, with outlaws in it, who rob the rich, of whom there is one left."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "onwednesdays"
SEED = 2141
NAME = "He Comes on Wednesdays"
DESCRIPTION = "They have been very good at it. They robbed the rich, and they gave it to the poor, and they did this for eleven years, and now everybody in the county has a cow. That is the trouble. The core is the baron. He is the only rich man that they have got. They used to jump out of a tree on him, but his knees are not what they were, so he comes to them. He brings the money in a bag. He brings a pie. They say stand and deliver, and he says oh no, and then they all sit down. There is a target, and he has a go, and somebody puts his arrow a bit nearer the middle when he is not looking. Last week he came and he had nothing on him at all. There was a silence. Then one of them went round with a hat. They robbed him on the way out, and he was terribly pleased."
ORIGIN = {
    "maker": "a wood, a road through it, and a good idea",
    "today": "if you are fair for long enough you run out of things to be fair about",
    "needs": "a baron with a feather and three chins, outlaws in green on the ledges with their bows, a target full of arrows, and a pie",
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


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def baron(w):
    """He says oh no."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.14, ((22, JADE, 42), (60, W.BLUE, 32), (84, RUBY, 18)))
        limb(w, [dirn(0.12 * e, 0.46) * 490, dirn(0.30 * e, 0.54) * 498, dirn(0.48 * e, 0.44) * 488], 15, RUBY, 38)
        limb(w, [dirn(0.03 * e, -0.14) * 506, dirn(0.18 * e, -0.20) * 518, dirn(0.34 * e, -0.12) * 512, dirn(0.40 * e, 0.00) * 504], 20, RUBY, 32, lambda t: 1.2 - 0.8 * t)
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            d = dirn(0.52 * e + 0.08 * a, -0.10 + 0.08 * b)
            w.plate(d * 474, d, UP, (35, 16, 35), RUBY)
    turned(w, dirn(0, 0.0) * 440, dirn(0, 0.0), [(0, 52), (44, 48), (80, 34), (90, 9)], lambda t, q: GOLD, course=28, pane=30, thick=11)
    m = dirn(0, -0.32)
    w.ring(m * 474, m, 34, 20, 24, 13, RUBY, fill=0.94)
    for k in range(3):                                          # three chins
        arc(w, FACE, UP, [(-0.34 + 0.05 * k, -0.42 - 0.13 * k), (0, -0.54 - 0.14 * k), (0.34 - 0.05 * k, -0.42 - 0.13 * k)], 12, 22, JADE)
    w.part = "ruff"
    for i in range(40):
        g = math.tau * i / 40
        o = X * math.cos(g) + Z * math.sin(g)
        for r in (380, 440, 500):
            w.plate(o * r - UP * (345 + 26 * math.sin(4 * g * 5 / 2)), W.unit(UP + np.cross(UP, o) * 0.7 * math.cos(10 * g)), o, (r * math.tau / 40 * 0.86, 12, 57), W.BLUE if r < 480 else JADE)
    w.part = "hat"
    turned(w, UP * 372, W.unit(UP - s * 0.12), [(0, 420), (16, 330), (20, 250), (80, 290), (140, 240), (160, 40)], lambda t, q: RUBY if t > 0.30 else GOLD, course=52, pane=60, thick=17)
    P = [s * 210 + UP * 440 + f * 210, s * 330 + UP * 590 + f * 160, s * 330 + UP * 700, s * 190 + UP * 760 - f * 160]
    Q_ = W.resample(P, 34)
    for i, (a, b) in enumerate(zip(Q_, Q_[1:])):
        g = W.unit(b - a)
        x = W.unit(np.cross(g, s))
        for e in (-1, 1):
            w.plate((a + b) / 2 + x * e * 34, s, W.unit(x * e + g * 0.7), (24, 9, 82 - 30 * abs(i / len(Q_) - 0.4)), JADE)
        w.plate((a + b) / 2, s, g, (11, 13, 36), GOLD)


def outlaw(w, c, look, team, k, pose):
    q, f, u, s, h = person(w, c, look, team, GOLD if team != GOLD else W.BLUE, k)
    P = [h + u * 26 * k - f * 34 * k, h + u * 40 * k + f * 6 * k, h + u * 30 * k + f * 62 * k]
    limb(w, P, 26 * k, team, 24, lambda t: 1.2 - 1.0 * t)
    limb(w, [h + u * 40 * k + s * 24 * k, h + u * 84 * k + s * 30 * k - f * 34 * k, h + u * 98 * k + s * 30 * k - f * 78 * k], 8 * k, RUBY if team != RUBY else GOLD, 24, lambda t: 1.2 - 0.8 * t)
    for e in (-1, 1):
        limb(w, [q(0, -96, 18 * e), q(4, -150, 20 * e), q(30, -154, 20 * e)], 12 * k, W.BLUE, 26)
    if pose == "bow":
        limb(w, [q(4, 14, 30), q(40, 18, 44), q(92, 20, 40)], 10 * k, team, 24)
        limb(w, [q(4, 14, -30), q(-26, 26, -52), q(18, 22, -8)], 10 * k, team, 24)
        limb(w, [q(56, 128, 40), q(88, 86, 40), q(100, 20, 40), q(88, -46, 40), q(56, -88, 40)], 8 * k, GOLD, 30)
        for a, b in ((q(56, 128, 40), q(16, 20, 40)), (q(16, 20, 40), q(56, -88, 40)), (q(16, 20, 40), q(134, 20, 40))):
            limb(w, [a, b], 4 * k, RUBY, 30)
    else:
        limb(w, [q(4, 14, 30), q(36, -6, 44), q(64, 12, 20)], 10 * k, team, 24)
        limb(w, [q(4, 14, -30), q(36, -6, -44), q(64, 12, -20)], 10 * k, team, 24)
    return q, f, u, s, h


def band(w):
    """Now everybody in the county has a cow."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c * np.array([1, 0, 1]) + Z * 460)
    w.part = "outlaw"
    c, _l = spot(-0.06, 0.40, 830)
    outlaw(w, c, W.unit(-X * 0.25 + Z), JADE, 1.4, "bow")
    c, look = spot(-0.52, 0.84, 850)
    q, f, u, s, h = outlaw(w, c, look, RUBY, 1.2, "pie")
    w.part = "pie"                                              # he brings a pie
    turned(w, q(74, 0), UP, [(0, 46), (30, 66), (36, 74), (46, 60), (62, 8)], lambda t, a: GOLD if t > 0.35 else JADE, course=20, pane=26, thick=8)
    for i in range(4):
        limb(w, [q(74, 60 + 26 * i, 10 * math.sin(i * 1.7)), q(74, 78 + 26 * i, 10 * math.sin(i * 1.7 + 1))], 6, W.BLUE, 20)
    w.part = "outlaw"
    c, look = spot(-0.52, 2.30, 850)
    q, f, u, s, h = outlaw(w, c, look, JADE, 1.2, "bag")
    w.part = "bag"
    turned(w, q(76, -30), UP, [(0, 34), (22, 56), (56, 50), (78, 22), (96, 32)], lambda t, a: RUBY, course=22, pane=26, thick=8)
    for i in range(9):
        g = i * 2.39996
        w.ring(q(76, 0) + UP * (70 - 13 * i) + (X * math.cos(g) + Z * math.sin(g)) * (70 + 5 * i), W.unit(X * math.cos(g) + UP * 0.6), 9, 9, 15, 6, GOLD, fill=0.93)
    w.part = "outlaw"
    for lo, team in ((3.72, JADE), (4.71, RUBY), (5.70, JADE)):
        c, look = spot(-0.04, lo, 860)
        outlaw(w, c, look, team, 1.3, "bow" if lo == 4.71 else "sit")
    w.part = "target"                                           # a bit nearer the middle
    c = at(0.14, 2.62) * 860
    n = W.unit(-c * np.array([1, 0, 1]) + Z * 560)
    a = W.unit(np.cross(UP, n))
    b = np.cross(n, a)
    for r, team in ((18, GOLD), (54, RUBY), (92, W.BLUE), (130, JADE), (168, GOLD)):
        many = max(6, int(math.tau * r / 40))
        for i in range(many):
            g = math.tau * i / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(c + o * r, n, o, (math.tau * r / many * 0.94, 20, 36), team)
    for e in (-1, 1):
        limb(w, [c + b * 120 - n * 20, c - b * 200 + a * 120 * e - n * 60], 11, GOLD, 40)
    for x, y in ((10, 16), (-26, 30), (60, -40), (-96, 70), (30, -120), (210, 60)):
        t = c + a * x + b * y
        limb(w, [t + n * 10, t + n * 120], 5, W.BLUE, 30)
        for g in (0, 1, 2):
            o = a * math.cos(g * 2.09) + b * math.sin(g * 2.09)
            w.plate(t + n * 128 + o * 13, np.cross(n, o), n, (22, 6, 34), RUBY if y != 60 else JADE)
    w.part = "root"                                             # a big wood, from underneath
    for i in range(13):
        g = math.tau * i / 13
        d0 = at(1.25, g)
        P = [at(1.25 - 0.26 * t, g + 0.30 * math.sin(t * 1.9 + i)) * (1000 + 60 * math.sin(t * 1.3 + i * 2)) for t in range(5)]
        limb(w, P, 34, JADE if i % 3 == 0 else W.BLUE, 50, lambda t: 1.3 - 0.95 * t)


def build(w):
    baron(w)
    band(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.20, -1.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "ruff", "hat", "outlaw", "pie", "bag", "target", "root", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "target": eye(Z * 860 - X * 160, at(0.10, 2.60) * 860, UP, 84),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "pie": eye(Z * 960 - UP * 240, at(-0.44, 0.80) * 850, UP, 84),
}
PARTS = {"nucleus": "Cone", "membrane": "Canopy", "cytoplasm": ("Barb", "clumps"), "sky": "Tissue"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Stag", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Squirrel", "element": "Space", "count": 4},
    {"species": "Badger", "element": "Mass", "count": 3},
]
HIVES = []
