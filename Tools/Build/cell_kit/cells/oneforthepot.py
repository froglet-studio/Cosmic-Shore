"""The inside of a teapot, four minutes after the water went in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "oneforthepot"
SEED = 1871
NAME = "And One for the Pot"
DESCRIPTION = "There is one for each person, and there is one for the pot. Nobody has ever asked the pot. It is very hot, and it is very dark, and everything is unrolling. The leaves came a long way in a chest. They were squashed flat, on a slow boat, with a tiger painted on the outside, and they had each gone up as small as they could go. Now there is all this water, and they have found that they still have their edges. One of them has got its stalk back. The core is the one for the pot. He was the last in, off the end of the spoon. He is a very big leaf, and he is rather a strong one, and he would like to be in the first cup, please, before the milk. Up there somebody has lifted the lid, and has said that it wants another minute."
ORIGIN = {
    "maker": "a long boat trip, and some very hot water",
    "today": "something shut up small keeps its shape, and opens when the water comes",
    "needs": "leaves of every size half unrolled in the dark, a strainer of round holes at the spout, and a lid of light",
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


def leaf(w, c, go, face, long, team, curl, k):
    """It has found that it still has its edges."""
    go = W.unit(go)
    n = W.unit(face - go * float(np.asarray(face) @ go))
    s = np.cross(go, n)
    rows = max(5, int(long / 34))
    pos, d = np.asarray(c, float) - go * long * 0.5, go
    turn = curl / rows
    for i in range(rows):
        t = (i + 0.5) / rows
        half = long * 0.27 * math.sin(math.pi * min(1, t * 0.94 + 0.05)) ** 0.8
        a = turn * (0.3 + 1.7 * t)
        d = W.unit(d * math.cos(a) + n * math.sin(a))
        n = W.unit(np.cross(s, d))
        pos = pos + d * long / rows
        q = pos - d * long / rows / 2
        w.plate(q, n, d, (max(9, long * 0.045), max(10, long * 0.05), long / rows * 0.95), team)               # the rib
        many = max(1, int(round(half / 46)))
        for e in (-1, 1):
            for j in range(many):
                x = half * (j + 0.62) / many
                m = W.unit(n - s * e * 0.55 * x / max(half, 1))
                w.plate(q + s * e * x + n * 0.30 * x * x / max(half, 1), m, W.unit(d + s * e * 0.22), (half / many * 0.86, 9, long / rows * 0.86), team if (i + j) % 4 or j < many - 1 else W.BLUE)
    a = np.asarray(c, float) - go * long * 0.5
    limb(w, [a, a - go * long * 0.16 - s * long * 0.04], max(7, long * 0.028), team, 24)


LEAVES = [(0.40, 0.10, 588, RUBY, 1.2), (2.74, 0.06, 601, GOLD, 1.0), (0.62, -0.58, 512, RUBY, 1.7), (2.50, -0.60, 512, GOLD, 1.9), (0.62, 0.70, 486, RUBY, 1.5), (2.58, 0.68, 486, GOLD, 1.3),
          (3.35, -0.12, 588, JADE, 1.1), (3.92, 0.32, 563, RUBY, 1.8), (4.50, -0.16, 614, GOLD, 1.2), (5.08, 0.34, 563, RUBY, 1.6), (5.66, -0.12, 588, GOLD, 1.4), (6.20, 0.44, 499, JADE, 2.2),
          (3.30, 0.66, 486, RUBY, 2.0), (4.50, 0.80, 486, GOLD, 1.5), (3.70, -0.72, 512, RUBY, 1.8), (4.70, -0.80, 512, GOLD, 1.3), (5.60, -0.72, 512, JADE, 2.0), (1.57, -0.98, 486, RUBY, 1.4)]


def leaves(w):
    w.part = "leaf"
    for k, (lo, la, long, team, curl) in enumerate(LEAVES):
        d = at(la, lo)
        u, v = W.tangent_pair(d)
        g = k * 2.4
        go = W.unit(u * math.cos(g) + v * math.sin(g) + UP * 0.35)
        leaf(w, d * 890, go, -d + Z * 0.5, long, team, curl, k)
    w.part = "rolled"                                           # some of them are still thinking about it
    for k, d in enumerate(W.fibonacci(84)):
        if d @ Z > 0.80 or min(math.acos(float(np.clip(d @ at(la, lo), -1, 1))) for lo, la, *_ in LEAVES) < 0.24:
            continue
        u, v = W.tangent_pair(d)
        go = u * math.cos(k * 1.9) + v * math.sin(k * 1.9)
        c = d * (900 + 120 * math.sin(k * 2.7))
        long = 60 + 40 * abs(math.sin(k * 1.3))
        limb(w, [c - go * long + d * 14, c, c + go * long + d * 14], 26, (RUBY, GOLD, RUBY, GOLD, JADE)[k % 5], 34, lambda t: 0.55 + 0.8 * math.sin(math.pi * t))


def for_the_pot(w):
    """He is rather a strong one."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.14, ((24, RUBY, 44), (64, W.BLUE, 32), (90, GOLD, 22)))
        limb(w, [dirn(0.16 * e, 0.40) * 500, dirn(0.34 * e, 0.52) * 508, dirn(0.54 * e, 0.48) * 500], 18, GOLD, 38)
    arc(w, FACE, UP, [(-0.34, -0.18), (-0.18, -0.32), (0, -0.37), (0.18, -0.32), (0.34, -0.18)], 34, 22, RUBY)
    w.part = "vein"                                             # it goes over the top, and down the back
    P = [W.unit(UP * math.cos(g) - Z * math.sin(g)) * 482 for g in np.linspace(-0.75, 2.9, 40)]
    limb(w, P, 20, GOLD, 44)
    for k in range(4, 38, 5):
        for e in (-1, 1):
            q = P[k]
            go = W.unit(P[k + 1] - P[k - 1])
            limb(w, [W.unit(q + (X * e * 0.95 + go * 0.55) * 470 * t) * 480 for t in np.linspace(0.05, 0.95, 8)], 12, GOLD, 42, lambda t: 1.2 - 0.7 * t)
    w.part = "stalk"
    limb(w, [UP * 470, UP * 560 - X * 20, UP * 650 - X * 90, UP * 700 - X * 190], 34, JADE, 36, lambda t: 1.2 - 0.45 * t)
    w.part = "edge"                                             # he has got his edges
    for e in (-1, 1):
        for i in range(17):
            g = -0.55 + 2.7 * i / 16
            d = W.unit(X * e * 0.96 + (UP * math.cos(g + 0.6) - Z * math.sin(g + 0.6)) * 0.42)
            out = 60 + 90 * math.sin(math.pi * i / 16)
            w.plate(d * (470 + out / 2), W.unit(np.cross(d, UP * math.sin(g) + Z * math.cos(g) + X * 0.01)), W.unit(d + UP * 0.25), (64, 16, out + 30), JADE)


def pot(w):
    """Nobody has ever asked it."""
    w.part = "pot"
    rows = 22
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 158)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d[1] > 0.93 or math.acos(float(np.clip(d @ SPOUT, -1, 1))) < 0.36:
                continue
            w.plate(d * (WALL + 8), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 22, math.tau * math.cos(la) * WALL / n * 0.93), W.BLUE)
    w.part = "strainer"                                         # where you get out
    u, v = W.tangent_pair(SPOUT)
    for r, many in ((0, 1), (118, 6), (236, 12), (354, 18)):
        for i in range(many):
            g = math.tau * i / many
            q = W.unit(SPOUT * 1100 + (u * math.cos(g) + v * math.sin(g)) * r)
            w.ring(q * 1090, q, 42, 28, 24, 9, GOLD if r != 236 else RUBY, fill=0.93)
    w.part = "lid"                                              # it wants another minute
    for r, team, many in ((400, GOLD, 34), (346, W.BLUE, 28)):
        y = math.sqrt(1080 ** 2 - r ** 2)
        for i in range(many):
            g = math.tau * i / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * y, W.unit(o * 0.6 + UP), np.cross(UP, o), (56, 30, math.tau * r / many * 0.92), team)
    c, tilt = UP * 1090, W.unit(UP - X * 0.0 + Z * 0.0)
    for r, many in ((60, 6), (130, 13), (200, 20)):
        for i in range(many):
            g = math.tau * i / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(c + o * r - UP * r * 0.18, tilt, o, (math.tau * r / many * 0.90, 18, 62), JADE if r == 130 else W.BLUE)


SPOUT = at(0.30, 0.02)


def build(w):
    for_the_pot(w)
    leaves(w)
    pot(w)
    w.part = "bubble"
    for k in range(44):
        d = at(-0.9 + 1.9 * ((k * 0.754) % 1), k * 2.39996)
        if d @ Z > 0.86:
            continue
        ball(w, d * (640 + 180 * abs(math.sin(k * 1.7))), 11 + 9 * abs(math.sin(k * 2.9)), UP, W.BLUE, 13, 8)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.44)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "vein", "stalk", "edge", "leaf", "strainer", "lid", "rolled", "bubble", "pot")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "leaf": eye(at(0.10, 1.15) * 700, at(0.05, 0.45) * 930, UP, 96),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 200, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Honeycomb", "cytoplasm": ("Tenpastten", "clumps"), "sky": "Seaside"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "VelvetWorm", "element": "Time", "count": 4},
    {"species": "LeafInsect", "element": "Charge", "count": 4},
    {"species": "DesertLocust", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
