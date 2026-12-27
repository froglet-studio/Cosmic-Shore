"""The inside of a snail's shell, with the snail at home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "paidfor"
SEED = 1873
NAME = "Small, but It Is All Paid For"
DESCRIPTION = "People feel sorry for him. They say, all that way, with the whole house on your back. He would like them to see it from in here. There is a hall, and it goes round, and then there is a sitting room, and it goes round too. The stairs are only stairs as far as the landing, and after that they are more of an idea. He has a clock, and a good chair, and a lamp, and a picture of his mother. He has never been locked out. He has never missed a train, because he has never seen one. When it rains he shuts the door, and he puts the kettle on, and it comes on to rain on the outside of him. The core is the snail. He only started with one room, and it was very small, and he was born in it. It is still up there, at the top. He keeps the jam in it."
ORIGIN = {
    "maker": "a garden, a good deal of chalk, and patience",
    "today": "a home can be grown round the one who lives in it, one turn at a time",
    "needs": "one great winding stair going up and in to a point, with a clock, a chair, a lamp and pictures on the way",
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


TURNS = 3.4


def way(t):
    """Once round and in, and each time it is smaller. t runs from the door to the jam."""
    g = -1.9 + math.tau * TURNS * t
    a = 1.02 + 1.98 * t ** 0.86
    return (Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a)) * (1000 - 40 * t)


def stair(w):
    """After that they are more of an idea."""
    w.part = "stair"
    P = W.resample([way(t) for t in np.linspace(0, 1, 700)], 66)
    n = len(P) - 1
    R = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        t = i / n
        q = (a + b) / 2
        d = W.unit(q)
        go = W.unit(b - a)
        s = np.cross(go, d)
        wide = 250 * (1 - 0.66 * t)
        k = 2 if wide < 150 else 3
        for j in range(k):
            w.plate(q + s * wide * ((j + 0.5) / k - 0.5), W.unit(-d + go * 0.34), go, (wide / k * 0.94, 26, 60), GOLD if i % 2 else RUBY)
        for e in (-1, 1):
            c = q + s * wide * 0.56 * e
            R.append((c, c - d * 74 * (1 - 0.45 * t), e, i))
    w.part = "rail"
    for c, top, e, i in R:
        if e > 0:
            if i % 2 == 0:
                limb(w, [c, top], 8, W.BLUE, 34)
    H = [r[1] for r in R if r[2] > 0]
    for a, b in zip(H, H[1:]):
        w.plate((a + b) / 2, W.unit(-(a + b)), W.unit(b - a), (24, 20, float(np.linalg.norm(b - a)) * 0.95), JADE)


def shell(w):
    """The outside of it, from the inside."""
    w.part = "shell"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 128)))
        for b in range(n):
            g = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(la, g)
            if d @ DOOR > 0.90:
                continue
            w.plate(d * (WALL + 8), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.90, 24, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE)
    w.part = "door"                                             # when it rains he shuts it
    u, v = W.tangent_pair(DOOR)
    for r, team in ((455, GOLD), (415, W.BLUE)):
        many = int(math.tau * r / 62)
        for i in range(many):
            g = math.tau * i / many
            o = u * math.cos(g) + v * math.sin(g)
            q = W.unit(DOOR * 1050 + o * r) * 1105
            w.plate(q, W.unit(q), np.cross(W.unit(q), o), (46, 34, math.tau * r / many * 0.92), team)


DOOR = W.unit(Z + UP * 0.02)


def snail(w):
    """He was born in it."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # on stalks, which is the best place for them
        a = dirn(0.30 * e, 0.62)
        top = UP * 640 + s * 250 * e + f * 210
        limb(w, [a * 455, a * 560 + s * 20 * e, top], 34, JADE, 38, lambda t: 1.15 - 0.35 * t)
        c = top + UP * 60
        ball(w, c, 82, UP, W.BLUE, 34, 13)
        for r, team, wide in ((20, RUBY, 38), (50, GOLD, 24)):
            w.ring(c + f * (76 if r < 30 else 64), f, r, wide, 16, max(6, r // 4), team, fill=0.93)
        b = dirn(0.40 * e, -0.10)
        limb(w, [b * 460, b * 560 + s * 30 * e, b * 600 + s * 60 * e - UP * 40], 22, JADE, 32, lambda t: 1.1 - 0.4 * t)
    w.part = "smile"
    arc(w, FACE, UP, [(-0.44, 0.04), (-0.26, -0.16), (0, -0.25), (0.26, -0.16), (0.44, 0.04)], 40, 24, RUBY)
    for e in (-1, 1):
        d = dirn(0.58 * e, 0.12)
        w.ring(d * 474, d, 34, 44, 16, 8, RUBY, fill=0.93)
    w.part = "tie"                                              # he likes to be ready for company
    d = dirn(0, -0.62)
    w.plate(d * 500, d, UP, (44, 32, 44), RUBY)
    for e in (-1, 1):
        for j in range(3):
            w.plate(d * 500 + s * e * (44 + 38 * j), d, UP, (35, 24, 46 + 30 * j), RUBY)
    w.part = "foot"
    for a in range(3):
        n = 26
        for i in range(n):
            g = math.tau * (i + 0.5 * (a % 2)) / n
            d = W.unit(at(0, g) - UP * (1.3 + 0.55 * a))
            w.plate(d * (486 + 18 * math.sin(6 * g + a)), W.unit(d + UP * 0.2 * math.cos(6 * g + a)), W.unit(np.cross(UP, d)), (66, 24, math.tau * 486 * math.sqrt(1 - d[1] ** 2) / n * 0.92), JADE if a % 2 else W.BLUE)


def furniture(w):
    """A clock, and a good chair, and a lamp."""
    def spot(lo, y, r):
        c = at(0, lo) * r + UP * y
        o = W.unit(W.unit(-c + UP * c[1]) + Z * 0.7)
        s = np.cross(UP, o)
        return c, o, s, lambda x, h, z=0.0: c + o * x + UP * h + s * z
    w.part = "chair"
    c, o, s, p = spot(0.40, -250, 800)
    box(w, p(0, -40), s, UP, o, (190, 60, 150), RUBY)
    box(w, p(-74, 70), s, UP, o, (190, 200, 42), RUBY)
    for e in (-1, 1):
        box(w, p(10, 14, 100 * e), s, UP, o, (38, 60, 150), RUBY)
        ball(w, p(-74, 172, 72 * e), 28, UP, RUBY, 20, 10)
        for x in (-60, 60):
            limb(w, [p(x, -72, 78 * e), p(x, -118, 80 * e)], 11, GOLD, 24)
    box(w, p(16, 4), s, UP, o, (120, 24, 100), JADE)
    w.part = "lamp"
    limb(w, [p(-30, -110, -190), p(-30, 190, -190)], 9, GOLD, 38)
    turned(w, p(-30, 180, -190), UP, [(0, 84), (84, 44)], lambda t, q: GOLD, course=29, pane=32, thick=10)
    w.part = "clock"
    c, o, s, p = spot(2.72, -170, 830)
    box(w, p(0, -40), s, UP, o, (110, 300, 84), GOLD)
    box(w, p(0, 160), s, UP, o, (150, 130, 96), GOLD)
    w.ring(p(54, 160), o, 40, 22, 14, 11, W.BLUE, fill=0.93)
    w.plate(p(58, 172), o, UP, (9, 8, 34), RUBY)
    w.plate(p(58, 160, 12), o, s, (9, 8, 28), RUBY)
    limb(w, [p(50, 60), p(50, -80, 16)], 6, RUBY, 28)
    w.ring(p(50, -100, 18), o, 15, 18, 12, 7, RUBY, fill=0.93)
    for e in (-1, 1):
        w.plate(p(0, 246, 40 * e), W.unit(UP + s * 0.7 * e), o, (92, 14, 100), GOLD)
    w.part = "picture"                                          # his mother is in the first one
    for k, (lo, la, team) in enumerate(((3.55, 0.20, GOLD), (4.12, 0.02, RUBY), (5.30, 0.02, JADE), (5.88, 0.22, GOLD), (0.20, 0.52, RUBY), (2.95, 0.52, JADE))):
        d = at(la, lo)
        c = d * 1030
        o = W.unit(-d + Z * (0.5 if d[2] > -0.3 else 0))
        s = W.unit(np.cross(UP, o))
        u = np.cross(o, s)
        for e in (-1, 1):
            for i in range(-2, 3):
                w.plate(c + s * 104 * e + u * 50 * i, o, u, (26, 26, 47), team)
                w.plate(c + u * 124 * e + s * 42 * i, o, s, (26, 26, 40), team)
        q = c - u * 24
        limb(w, [q - s * 62 - u * 32, q + s * 10 - u * 34, q + s * 54 - u * 16, q + s * 62 + u * 34], 15, JADE if team != JADE else GOLD, 24)
        for r, many in ((14, 5), (38, 11)):
            for i in range(many):
                g = math.tau * i / many
                w.plate(q - s * 12 + u * 28 + (s * math.cos(g) + u * math.sin(g)) * r, o, s * math.cos(g) + u * math.sin(g), (math.tau * r / many * 0.9, 13, 22), RUBY if team != RUBY else GOLD)
    w.part = "jam"
    for k in range(5):
        g = math.tau * k / 5
        c = UP * 1030 + (X * math.cos(g) + Z * math.sin(g)) * 118
        turned(w, c, UP, [(0, 30), (44, 32), (52, 24)], lambda t, q: RUBY if t < 0.8 else GOLD, course=18, pane=22, thick=8)


def build(w):
    snail(w)
    furniture(w)
    stair(w)
    shell(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "smile", "tie", "chair", "lamp", "clock", "picture", "jam", "rail", "stair", "foot", "door", "shell")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "chair": eye(at(0.0, 1.15) * 800, at(-0.20, 0.42) * 820, UP, 92),
    "clock": eye(at(0.05, 2.0) * 800, at(-0.10, 2.72) * 840, UP, 92),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Cone", "membrane": "Flowerbed", "cytoplasm": ("Afterrain", "layers"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Clawfish", "element": "Mass", "count": 4},
    {"species": "Crab", "element": "Time", "count": 4},
    {"species": "Skunk", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Seahorse", "element": "Mass", "count": 2},
]
HIVES = []
