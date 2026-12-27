"""A very deep cave with one rope across it, and somebody on the rope."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "havetogoback"
SEED = 2011
NAME = "One of Us Will Have to Go Back"
DESCRIPTION = "The core is an elephant. She has a parasol, and four slippers, and she has practised on a line on the floor. Everybody told her not to look down. She has not looked down. She looked across, and that was worse. There is a mouse coming the other way. He has been to the shops. He has a cake with him, in one hand, for somebody's birthday, and he has done this every Friday of his life, and he has never met anybody. He has raised his hat. He says that it is entirely up to her. She says no, no, after you. He says that he would not dream of it. Down at the bottom they have brought the net. It is a very good net. It was the biggest one that they had. They have all had a look at the elephant, and then at the net, and they are holding it out, with their eyes shut."
ORIGIN = {
    "maker": "a deep cave, one rope, and good manners",
    "today": "two polite people can hold each other up for a very long time",
    "needs": "an elephant with a parasol in the middle of a rope from wall to wall, a mouse in a hat coming the other way with a cake, and a very small net",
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


def rope(x):
    return np.array([x, -565 + 0.00019 * x * x, 40.0])


def elephant(w):
    """She has practised on a line on the floor."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.22, ((22, RUBY, 42), (56, W.BLUE, 30), (78, GOLD, 18)))
        limb(w, [dirn(0.13 * e, 0.60) * 490, dirn(0.31 * e, 0.64) * 496, dirn(0.48 * e, 0.48) * 488], 14, RUBY, 38)
        limb(w, [dirn(0.27 * e, -0.26) * 480, dirn(0.32 * e, -0.40) * 560, dirn(0.27 * e, -0.40) * 640], 19, W.BLUE, 34, lambda t: 1.2 - 0.6 * t)
    w.part = "trunk"                                            # it has the parasol in it
    hold = s * 330 + UP * 330 + f * 560
    limb(w, [dirn(0, 0.0) * 470, dirn(0.02, -0.12) * 590, f * 700 - UP * 150 + s * 70, f * 730 - UP * 60 + s * 210, f * 660 + UP * 130 + s * 310, hold], 46, JADE, 44, lambda t: 1.35 - 0.8 * t)
    w.part = "ear"
    for e in (-1, 1):
        for i in range(6):
            for j in range(-4, 5):
                r = 1 - ((i - 1.6) / 4.6) ** 2 - (j / 4.9) ** 2
                if r < 0:
                    continue
                c = s * e * (505 + 58 * i) + UP * (70 + 58 * j - 7 * i) - f * (30 + 5 * i * i - 60)
                w.plate(c, W.unit(f - s * e * 0.12 * i), UP, (56, 18, 56), GOLD if r > 0.42 else JADE)
    w.part = "parasol"
    top = hold + UP * 400
    limb(w, [hold - UP * 60, hold + UP * 150, top], 9, W.BLUE, 44)
    turned(w, top - UP * 92, UP, [(0, 236), (44, 196), (78, 124), (96, 30)], lambda t, q: GOLD if int(q * 10) % 2 else RUBY, course=46, pane=46, thick=12)
    ball(w, top + UP * 22, 17, UP, GOLD, 14, 8)
    w.part = "slipper"
    for x in (-190, -65, 65, 190):
        r = rope(x)
        t = X * x * 1.1 + UP * -math.sqrt(max(0, 452 ** 2 - (1.1 * x) ** 2))
        if abs(x) == 190:                                       # out in the air, for balance
            r = r + UP * 74 + Z * 50 + X * 60 * np.sign(x)
        turned(w, r + UP * 14, UP, [(0, 40), (30, 40), (max(40, float(t[1] - r[1])), 46)], lambda q, a: JADE, course=36, pane=36, thick=12)
        limb(w, [r + UP * 10 - f * 20, r + UP * 10 + f * 52], 25, GOLD, 26)


def crossing(w):
    w.part = "rope"
    P = W.resample([rope(x) for x in np.linspace(-1010, 1010, 60)], 52)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        g = W.unit(b - a)
        for e in (-1, 1):
            w.plate((a + b) / 2 - UP * 10 + (UP * math.cos(i * 0.9) + Z * math.sin(i * 0.9)) * 9 * e, W.unit(UP * math.cos(i * 0.9) + Z * math.sin(i * 0.9)), W.unit(g + Z * 0.1 * e), (17, 14, 56), GOLD)
    for e in (-1, 1):                                           # a ledge at each end, with a flag
        w.part = "ledge"
        r = rope(960 * e)
        for i in range(-2, 3):
            for j in range(-1, 3):
                c = r + X * e * (62 * j) + Z * 62 * i - UP * 34
                if np.linalg.norm(c) < 1120:
                    w.plate(c, UP, X, (59, 26, 59), JADE if (i + j) % 2 else W.BLUE)
        limb(w, [r - UP * 20 + X * e * 20, r + UP * 150 + X * e * 20, r + UP * 340 + X * e * 20], 11, GOLD, 40)
        for i in range(4):
            for j in range(2):
                w.plate(r + X * e * 20 - X * e * (34 + 44 * i) + UP * (316 - 42 * j + 10 * math.sin(i * 1.4)), Z, UP, (42, 9, 40), RUBY)


def mouse(w, c, look, k, team, shut=False):
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -62), UP, [(0, 34 * k), (34 * k, 40 * k), (74 * k, 24 * k), (86 * k, 10 * k)], lambda t, a: team, course=26, pane=28, thick=9)
    h = q(8, 44)
    ball(w, h, 28 * k, UP, team, 22, 9)
    limb(w, [h + f * 20 * k - u * 5 * k, h + f * 50 * k - u * 10 * k], 13 * k, team, 18, lambda t: 1.15 - 0.6 * t)
    ball(w, h + f * 54 * k - u * 10 * k, 6 * k, UP, RUBY if team != RUBY else GOLD, 9, 6)
    for e in (-1, 1):
        n = W.unit(f + s * 0.2 * e)
        w.ring(h + u * 34 * k + s * 27 * k * e, n, 17 * k, 14, 9, 14 * k, team, fill=0.94)
        w.plate(h + u * 34 * k + s * 27 * k * e, n, u, (18 * k, 7, 18 * k), RUBY if team != RUBY else GOLD)
        m = W.unit(f + s * 0.55 * e + u * 0.3)
        w.plate(h + m * 28 * k, m, W.unit(s) if shut else u, (6 if shut else 11, 8, 17), RUBY if team == GOLD else GOLD if team == RUBY else RUBY)
        limb(w, [q(4, -62, 15 * e), q(22, -70, 16 * e)], 9 * k, team, 18)
    limb(w, [q(-30, -52), q(-76, -40), q(-104, 6), q(-90, 40)], 5 * k, team, 24)
    return q, f, u, s, h


def manners(w):
    """He has raised his hat."""
    w.part = "mouse"
    x = -660
    k = 2.3
    c = rope(x) + UP * 72 * k
    q, f, u, s, h = mouse(w, c, W.unit(X * 0.8 + Z * 0.65), k, RUBY)
    limb(w, [q(4, 14, 24), q(16, 50, 52), q(18, 98, 50)], 7 * k, RUBY, 22)
    turned(w, q(18, 102, 50), W.unit(UP + s * 0.3), [(0, 40 * k), (4 * k, 23 * k), (36 * k, 25 * k), (39 * k, 5 * k)], lambda t, a: GOLD, course=24, pane=28, thick=8)
    limb(w, [q(4, 12, -24), q(26, 4, -50), q(34, 18, -66)], 7 * k, RUBY, 22)
    turned(w, q(34, 28, -72), UP, [(0, 12), (6, 46 * k), (8, 34 * k), (34 * k, 34 * k), (37 * k, 6)], lambda t, a: W.BLUE if t < 0.3 else JADE, course=22, pane=28, thick=9)
    for i in range(3):
        g = math.tau * i / 3
        a = q(34, 28, -72) + UP * 40 * k + (X * math.cos(g) + Z * math.sin(g)) * 32
        w.plate(a + UP * 18, X, UP, (8, 8, 34), RUBY)
        ball(w, a + UP * 44, 8, UP, GOLD, 9, 6)
    w.part = "net"                                              # it was the biggest one that they had
    c = at(-0.86, 1.57) * 860
    w.ring(c, UP, 128, 24, 13, 15, GOLD, fill=0.95)
    for i in range(-4, 5):
        half = math.sqrt(max(0, 118 ** 2 - (26 * i) ** 2))
        if half < 24:
            continue
        for a, b in ((X, Z), (Z, X)):
            m = max(1, int(2 * half / 44))
            for j in range(m):
                y = (j + 0.5) / m * 2 * half - half
                w.plate(c + a * 26 * i + b * y - UP * (26 * (1 - (26 * i / 128) ** 2) * (1 - (y / 128) ** 2) + (4 if a is X else 10)), UP, b, (5, 5, 2 * half / m * 0.9), W.BLUE)
    for i, team in enumerate((RUBY, JADE, RUBY, JADE)):
        g = math.tau * (i + 0.5) / 4
        o = X * math.cos(g) + Z * math.sin(g)
        w.part = "holder"
        q, f, u, s, h = mouse(w, c + o * 196 + UP * 4, -o, 1.0, team, shut=True)
        for e in (-1, 1):
            limb(w, [q(6, 12, 20 * e), q(30, 8, 26 * e), q(58, -2, 20 * e)], 6, team, 18)


def bunting(w):
    """It was going to be a nice afternoon."""
    w.part = "bunting"
    for k in range(6):
        a, b = at(0.52, math.tau * (k + 0.25) / 6) * 1040, at(0.52, math.tau * (k + 1.25) / 6) * 1040
        P = W.resample([a + (b - a) * t + W.unit(a + b) * 90 * math.sin(math.pi * t) - UP * 130 * math.sin(math.pi * t) for t in np.linspace(0, 1, 24)], 56)
        for i, (p0, p1) in enumerate(zip(P, P[1:])):
            c = (p0 + p1) / 2
            g = W.unit(p1 - p0)
            n = W.unit(np.cross(g, UP))
            w.plate(c, n, g, (9, 9, 52), W.BLUE)
            if i % 2 == 0:
                for j in range(3):
                    w.plate(c - UP * (18 + 23 * j), n, UP, (52 - 17 * j, 9, 21), (RUBY, GOLD, JADE)[(i // 2) % 3])


def build(w):
    elephant(w)
    crossing(w)
    manners(w)
    bunting(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.72 else RUBY if d @ Z < -0.25 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -1.12)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "trunk", "slipper", "parasol", "rope", "mouse", "net", "holder", "ear", "ledge", "bunting", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "mouse": eye(-X * 380 + Z * 700 - UP * 300, -X * 660 - UP * 360, UP, 88),
    "net": eye(Z * 900 - UP * 380, at(-0.86, 1.57) * 860, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Canopy", "cytoplasm": ("Feather", "even"), "sky": "Wishingwells"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
