"""A quiet cave under a hill, one minute after something came through the top of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "aboutyourroof"
SEED = 1951
NAME = "About Your Roof"
DESCRIPTION = "It has come four thousand million years, in the dark, without meeting anybody. It went past two moons. It missed a very large planet by the width of a field, and it has been thinking about that ever since. Then there was some air, and it got warm, and there was a hill. The core is the thing that came down. It is still glowing round the edges. It is terribly sorry about the roof. The people who live here are newts. There are nineteen of them, and nothing has ever happened to them before. They have come to the edges of their ledges to look. Somebody has said good evening. Somebody has gone to put a kettle on, and somebody has asked if it came far. It would like to say. It has had such a long time to think of what to say, and now it has forgotten all of it."
ORIGIN = {
    "maker": "a very long way in the dark, and one hill",
    "today": "whatever falls for long enough ends up being somebody's guest",
    "needs": "a cratered glowing ball under a broken hole in the roof, a long trail of fire going up to the stars, and small newts looking over every ledge",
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


HOLE = W.unit(UP + X * 0.36 + Z * 0.16)


def visitor(w):
    """It is terribly sorry."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.10, ((26, RUBY, 48), (70, W.BLUE, 34), (98, JADE, 24)))
        limb(w, [dirn(0.12 * e, 0.52) * 494, dirn(0.32 * e, 0.44) * 496, dirn(0.52 * e, 0.30) * 488], 17, RUBY, 38)
    arc(w, FACE, UP, [(-0.20, -0.36), (-0.07, -0.31), (0.07, -0.37), (0.20, -0.32)], 32, 24, RUBY)
    w.part = "crater"
    for i, d in enumerate(W.fibonacci(30)):
        r = 38 + 44 * abs(math.sin(i * 2.3))
        if d @ FACE > 0.60 or d @ HOLE > 0.86:
            continue
        w.ring(d * 474, d, r, 34, 22, max(7, int(r / 6.5)), RUBY if i % 3 else JADE, fill=0.93)
    w.part = "fire"                                             # still glowing round the edges
    u, v = W.tangent_pair(HOLE)
    for i in range(20):
        g = math.tau * i / 20
        o = u * math.cos(g) + v * math.sin(g)
        a = W.unit(HOLE * 0.72 + o * 0.70)
        long = 130 + 90 * abs(math.sin(i * 1.7))
        limb(w, [a * 455, a * 510 + HOLE * 30, a * 520 + HOLE * long - o * 40, a * 470 + HOLE * (long + 90) - o * 90], 34, (RUBY, GOLD)[i % 2], 44, lambda t: 1.15 - 0.9 * t)


def trail(w):
    """The way it came."""
    w.part = "trail"
    u, v = W.tangent_pair(HOLE)
    for i in range(13):
        g = math.tau * i / 13
        o = u * math.cos(g) + v * math.sin(g)
        P = [HOLE * h + (o * math.cos(0.004 * (h - 640)) + np.cross(HOLE, o) * math.sin(0.004 * (h - 640))) * (70 + 0.25 * (h - 640)) for h in np.linspace(660 + 26 * (i % 3), 1120, 9)]
        for j, (a, b) in enumerate(zip(P, P[1:])):
            w.plate((a + b) / 2, o, W.unit(b - a), (62 - 3 * j, 16, float(np.linalg.norm(b - a)) * 0.9), (RUBY, GOLD)[i % 2])
    w.part = "bits"                                             # that was the roof
    for i in range(46):
        d = W.unit(HOLE + (u * math.cos(i * 2.39996) + v * math.sin(i * 2.39996)) * (0.46 + 0.30 * ((i * 0.618) % 1)))
        c = d * (1000 - 230 * ((i * 0.37) % 1))
        n = W.unit(d + u * math.sin(i) + v * math.cos(i * 1.7))
        s = 34 + 40 * abs(math.sin(i * 2.9))
        w.plate(c, n, W.tangent_pair(n)[0], (s, s * 0.6, s * 1.2), W.BLUE)


def newt(w, c, look, k, team):
    """Nothing has ever happened to them before."""
    p, f, u, s = loose(c, UP, look)
    other = GOLD if team != GOLD else JADE
    w.part = "newt"
    limb(w, [p(-104, -34, 54 * math.sin(k)), p(-66, -40, 14 * math.sin(k)), p(-20, -30), p(20, -4), p(44, 30)], 27, team, 25, lambda t: 0.35 + 0.95 * min(1, t * 1.9))
    h = p(58, 52)
    ball(w, h, 34, UP, team, 20, 9, tall=0.82)
    for e in (-1, 1):
        q = h + s * 22 * e + UP * 24 + f * 6
        ball(w, q, 14, UP, other, 11, 7)
        w.plate(q + W.unit(f + s * 0.4 * e) * 16, W.unit(f + s * 0.4 * e), UP, (8, 6, 12), RUBY if other != RUBY else JADE)
        limb(w, [p(28, 2, 20 * e), p(52, -22, 38 * e), p(66, -44, 36 * e)], 8, team, 22)
        limb(w, [p(-50, -40, 20 * e), p(-40, -48, 46 * e)], 9, team, 22)
    for j in range(5):                                          # and that is the frill
        w.plate(p(-46 + 21 * j, 2 + 9 * j), s, UP, (15, 8, 25), other)
    w.plate(h + f * 32 - UP * 8, f, s, (7, 8, 26), other)


def ledges(w):
    k = 0
    for la, lo, wide in ((-0.12, 0.46, 0.40), (-0.12, 2.68, 0.40), (0.26, 0.10, 0.36), (0.26, 3.05, 0.36), (-0.46, 1.05, 0.30), (-0.46, 2.10, 0.30), (-0.42, 0.02, 0.34), (-0.42, 3.20, 0.34),
                         (0.02, 3.95, 0.62), (0.02, 5.40, 0.62), (0.36, 4.70, 0.44), (-0.42, 4.30, 0.42), (-0.42, 5.20, 0.42)):
        w.part = "ledge"
        y = math.sin(la) * 980 - 62
        n = max(4, int(wide * 960 / 68))
        for i in range(n):
            g = lo + wide * ((i + 0.5) / n - 0.5)
            o = at(0, g)
            r0 = math.cos(la) * 980
            for j in range(3):
                w.plate(o * (r0 - 50 + 72 * j) + UP * (y + 5 * math.sin(i * 2 + j)), UP, np.cross(UP, o), (69, 32, wide * r0 / n * 0.94), W.BLUE)
        many = 2 if wide > 0.42 else 1
        for i in range(many):
            g = lo + (0.17 * (2 * i - 1) if many == 2 else 0)
            c = at(la, g) * 960
            newt(Big(w, c - UP * 62, 1.5), c, W.unit(-c + UP * (c[1] + 120) + Z * 300), k, (JADE, RUBY, JADE)[k % 3])
            k += 1
    w.part = "kettle"                                           # somebody has gone to put one on
    c = at(-0.34, 1.02) * 900 + UP * 30
    turned(w, c, UP, [(0, 44), (30, 54), (62, 40), (72, 12)], lambda t, q: GOLD, course=22, pane=26, thick=9)
    limb(w, [c + X * 46 + UP * 24, c + X * 78 + UP * 48, c + X * 92 + UP * 72], 9, GOLD, 22)
    limb(w, [c - X * 38 + UP * 52, c - X * 30 + UP * 104, c + X * 30 + UP * 104, c + X * 38 + UP * 52], 6, RUBY, 26)


def build(w):
    visitor(w)
    trail(w)
    ledges(w)
    rock(w, lambda d: d @ HOLE > 0.90, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if abs(d[1]) < 0.40 else RUBY if d[1] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "fire", "newt", "kettle", "trail", "crater", "ledge", "bits", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 60, UP, 118),
    "newts": eye(at(0.10, 1.15) * 900, at(-0.10, 0.50) * 950, UP, 90),
    "hole": eye(X * 960 - UP * 60 + Z * 200, HOLE * 860, UP, 112),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Shattered", "membrane": "Strata", "cytoplasm": ("Commuters", "clumps"), "sky": "Stalagmites"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Salamander", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Olm", "element": "Charge", "count": 3},
    {"species": "Panda", "element": "Space", "count": 4},
    {"species": "Harvestman", "element": "Mass", "count": 3},
]
HIVES = []
