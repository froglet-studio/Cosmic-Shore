"""A cellar under a giant's castle, with the goose in it, and the eggs."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "abrownone"
SEED = 1913
NAME = "Just Once, a Brown One"
DESCRIPTION = "It is a gold one again. She knew it was. You can tell, because they come out cold. The core is the goose. She has laid one every morning for eleven years, and every morning a very large thumb and finger comes down through the hatch and takes it away, and nobody has ever once said how are you. They are stacked up to the ceiling now. The giant counts them on Sundays. She has seen what the hen next door does. The hen does a brown one, with a bit of straw on it, and it is warm, and people say ooh. There is a small boy on the shelf, with a sack. He has come up a beanstalk to steal her. He has explained that it is stealing. She has packed a bag. She has one question, which is if they have straw."
ORIGIN = {
    "maker": "a giant, a hatch, and eleven years",
    "today": "the one who makes the treasure is not asked about it",
    "needs": "a goose with her neck round the room of golden eggs in racks to the roof, a giant's finger and thumb at the hatch, a boy with a sack",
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


def goose(w):
    """She has packed a bag."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.20, ((22, RUBY, 42), (62, W.BLUE, 34), (88, GOLD, 20)), lid=0.28, colour=RUBY)
        limb(w, [dirn(0.12 * e, 0.50) * 488, dirn(0.34 * e, 0.56) * 496, dirn(0.56 * e, 0.42) * 488], 16, RUBY, 38)
    for y, many, team in ((0.02, 5, GOLD), (-0.16, 5, GOLD)):    # the bill, which goes down at the corners
        for j in range(5):
            r = 1 - 0.13 * j
            for i in range(many):
                x = (i - (many - 1) / 2) / (many - 1) * 2
                c = f * (484 + 42 * j) + s * x * 108 * r + UP * (470 * math.sin(y) - 14 * j - 26 * x * x - (0 if y > 0 else 10))
                w.plate(c, W.unit(UP * (1 if y > 0 else -1) + f * 0.3 + s * x * 0.5), f, (52 * r, 24, 43), team)
    for e in (-1, 1):
        w.plate(f * 556 + s * 30 * e + UP * 24, UP, f, (12, 14, 28), RUBY)
    w.part = "wing"                                             # folded, for now
    for e in (-1, 1):
        for a in range(5):
            for i in range(7):
                la = 0.24 - 0.20 * a
                lo = math.pi / 2 - e * (1.10 + 0.21 * i + 0.05 * a)
                d = at(la - 0.05 * i, lo)
                t = W.unit(np.cross(UP, d)) * (-e) - UP * 0.35
                w.plate(d * (500 - 5 * a), W.unit(d - t * 0.18), W.unit(t), (78, 18, 102), W.BLUE if (a + i) % 4 else RUBY)
    w.part = "tail"
    for i in range(7):
        g = -0.6 + 0.2 * i
        o = W.unit(-Z + X * math.sin(g) + UP * 0.55)
        limb(w, [o * 470, o * 560 + UP * 30, o * 620 + UP * 90], 28, RUBY if i % 2 else W.BLUE, 42, lambda t: 1.2 - 0.6 * t)
    w.part = "bag"
    c = f * 520 - UP * 420 + s * 260
    box(w, c, s, UP, f, (180, 110, 70), RUBY)
    limb(w, [c + s * 34 + UP * 56, c + s * 30 + UP * 84, c - s * 30 + UP * 84, c - s * 34 + UP * 56], 8, GOLD, 24)
    for e in (-1, 1):
        w.plate(c + s * 60 * e + f * 38, f, UP, (18, 10, 108), GOLD)


def egg(w, c, r, up, team=GOLD):
    turned(w, c - up * r, up, [(0, r * 0.08), (r * 0.22, r * 0.62), (r * 0.8, r * 0.92), (r * 1.3, r * 0.80), (r * 1.9, r * 0.42), (r * 2.25, r * 0.06)], lambda t, q: team, course=r * 0.52, pane=r * 0.58, thick=max(8, r * 0.13))


def racks(w):
    """The giant counts them on Sundays."""
    k = 0
    for la, n, r in ((-0.52, 15, 50), (-0.22, 17, 56), (0.09, 17, 56), (0.40, 15, 52), (0.70, 11, 46)):
        for i in range(n):
            lo = math.pi / 2 + math.tau * (i + 0.5) / n
            off = abs(math.sin((lo - math.pi / 2) / 2))
            if off < 0.20 or (la == -0.22 and abs(math.sin((lo - 0.62) / 2)) < 0.17):
                continue
            d = at(la, lo)
            c = d * 1020
            o = at(0, lo)
            w.part = "egg"
            k += 1
            egg(w, c, r * 1.12, W.unit(UP + 0.10 * o * math.sin(k * 2.1)), RUBY if k % 19 == 7 else GOLD)
            w.part = "rack"
            y = c[1] - r * 1.28
            q = math.cos(la) * 1020
            for j in (0, 1):
                w.plate(o * (q - 40 + 84 * j) + UP * y, UP, np.cross(UP, o), (78, 18, math.tau * q / n * 0.94), W.BLUE)
            if i % 2:
                limb(w, [W.unit(np.cross(UP, o)) * math.pi * q / n + o * (q - 52) + UP * (y + 8), W.unit(np.cross(UP, o)) * math.pi * q / n + o * (q - 52) + UP * (y + r * 2.9)], 10, RUBY if i % 4 == 1 else JADE, 40)


def thumb(w):
    """Nobody has ever once said how are you."""
    w.part = "finger"
    for e, bend in ((-1, 0.0), (1, 0.0)):
        P = [UP * 1120 + X * 250 * e + Z * 330, UP * 960 + X * 235 * e + Z * 350, UP * 800 + X * 150 * e + Z * 380, UP * 700 + X * 72 * e + Z * 392]
        limb(w, P, 74, RUBY, 50, lambda t: 1.15 - 0.30 * t)
        ball(w, P[-1], 56, UP, RUBY, 34, 14)
        for i in range(3):
            w.plate(P[-1] + W.unit(X * e * 0.75 + Z * 0.75) * 62 + UP * (30 * i - 20), W.unit(X * e * 0.75 + Z * 0.75), UP, (62 - 9 * i, 14, 28), W.BLUE)
    egg(w, UP * 640 + Z * 392, 56, UP)
    w.part = "hatch"
    for i in range(34):
        g = math.tau * i / 34
        d = W.unit(UP * 1.0 + Z * 0.33 + (X * math.cos(g) + W.unit(Z - UP * 0.33) * math.sin(g)) * 0.46)
        w.plate(d * 1125, d, np.cross(d, W.unit(X * math.cos(g) + Z * math.sin(g))), (58, 40, 84), RUBY)


def boy(w):
    """He has explained that it is stealing."""
    w.part = "boy"
    c = at(-0.20, 0.62) * 860
    p, f, u, s = loose(c, UP, W.unit(Z * 0.9 - X * 0.5))
    k = 1.55
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    limb(w, [q(0, -46), q(0, 0), q(0, 34)], 28 * k, JADE, 30, lambda t: 1.1 - 0.3 * t)
    h = q(2, 66)
    ball(w, h, 27 * k, UP, GOLD, 21, 10)
    turned(w, h + UP * 18 * k, UP, [(0, 40 * k), (6, 30 * k), (24 * k, 20 * k), (42 * k, 3 * k)], lambda t, a: RUBY, course=22, pane=26, thick=8)
    limb(w, [h + UP * 36 * k - f * 6, h + UP * 66 * k - f * 34 * k], 6, W.BLUE, 24)
    for e in (-1, 1):
        w.plate(h + f * 27 * k + s * 10 * k * e + UP * 5, f, UP, (11, 9, 14), RUBY)
        limb(w, [q(0, -50, 14 * e), q(4, -88, 16 * e), q(16, -94, 16 * e)], 10 * k, RUBY, 24)
    w.plate(h + f * 27 * k - UP * 16, f, s, (10, 9, 24), RUBY)
    limb(w, [q(0, 20, 26), q(34, 8, 34), q(56, 26, 30)], 8 * k, JADE, 24)
    limb(w, [q(0, 20, -26), q(10, -10, -48), q(20, -28, -60)], 8 * k, JADE, 24)
    turned(w, q(24, -96, -84), UP, [(0, 20 * k), (16 * k, 36 * k), (44 * k, 30 * k), (62 * k, 11 * k), (74 * k, 20 * k)], lambda t, a: W.BLUE if t < 0.8 else RUBY, course=25, pane=28, thick=9)
    w.part = "stalk"                                            # he left it leaning
    P = [at(-1.18, 0.55) * 1090, at(-0.80, 0.42) * 960, at(-0.48, 0.52) * 1000, at(-0.30, 0.40) * 1060]
    limb(w, P, 27, JADE, 40, lambda t: 1.25 - 0.5 * t)
    R = W.resample(P, 78)
    for i, a in enumerate(R[1:-1]):
        o = W.unit(-a + X * 400 * math.sin(i * 2.4))
        x = W.unit(np.cross(UP, o)) * (1 if i % 2 else -1)
        for j in range(3):
            w.plate(a + x * (48 + 36 * j) + UP * 10 * j, W.unit(o + UP * 0.6), x, (56 - 14 * abs(j - 1), 10, 34), JADE)


def build(w):
    goose(w)
    thumb(w)
    boy(w)
    racks(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "finger", "boy", "egg", "wing", "tail", "bag", "stalk", "hatch", "rack", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "boy": eye(at(0.0, 1.20) * 900, at(-0.20, 0.62) * 860, UP, 84),
    "finger": eye(Z * 950 + UP * 200, UP * 800 + Z * 200, UP, 96),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Cone", "membrane": "Frogs", "cytoplasm": ("Breakfast", "clumps"), "sky": "Undercroft"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swan", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
