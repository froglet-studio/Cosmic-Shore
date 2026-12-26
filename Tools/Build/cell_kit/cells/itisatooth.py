"""A cave under the sea ice with the whole family of narwhals in it, comparing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, hull, limb, loose, stare

KEY = "itisatooth"
SEED = 1783
NAME = "It Is Actually a Tooth"
DESCRIPTION = "The core would like to clear something up. It is not a horn. It is a tooth. It is the only one that he has got, and it came out through the front of his face when he was two, and it has been going straight ahead ever since, and it is twisted all the way along like a stick of rock. For about a thousand years people have been finding them on beaches and telling each other about a horse. There was a queen who paid the price of a castle for one. Nobody ever asked a narwhal. The family is here, under the ice, round the breathing hole, being very careful how they turn round. They are comparing. It is all very polite. The small one has not got his yet. He has got an icicle, and nobody has said anything."
ORIGIN = {
    "maker": "cold water, one tooth, and a rumour about a horse",
    "today": "one part that keeps growing can turn into something that nobody has a name for",
    "needs": "long speckled bodies with one twisted lance each, hung round a hole in the ice with light coming down",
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


def lance(w, a, go, long, r, team, twist=5.0):
    """Twisted all the way along, like a stick of rock."""
    go = W.unit(go)
    u, v = W.tangent_pair(go)
    limb(w, [a, a + go * long], r, team, max(18, r * 0.9), lambda t: 1.05 - 0.80 * t)
    n = int(twist * 9)
    ridge = []
    for i in range(n + 1):
        t = 0.03 + 0.90 * i / n
        g = math.tau * twist * t
        ridge.append(a + go * long * t + (u * math.cos(g) + v * math.sin(g)) * (r * (1.05 - 0.80 * t) + max(9, r * 0.42)))
    for x, y in zip(ridge, ridge[1:]):
        m = (x + y) / 2
        w.plate(m, W.unit(m - a - go * float((m - a) @ go)), W.unit(y - x), (max(7, r * 0.26), max(6, r * 0.24), float(np.linalg.norm(y - x)) * 0.93), W.BLUE)


def narwhal(w, c, look, up, team, tusk, size, k, long=250):
    p, f, u, s = loose(c, up, look)
    b = Big(w, c, size)
    hull(b, p(0, 0), f, u, [(-190, 9, 12, 26), (-150, 22, 26, 16), (-70, 46, 50, 2), (20, 58, 60, 0), (90, 52, 54, 2), (130, 34, 38, 0), (150, 14, 16, -4)], team, pane=30, thick=12)
    for e in (-1, 1):
        for j in range(3):                                      # the tail goes the other way from a fish's
            b.plate(p(-206 - 14 * j, 30, (22 + 30 * j) * e), u, W.unit(s * e - f * (0.35 + 0.25 * j)), (40 - 8 * j, 10, 34), team)
        b.plate(p(66, -34, 62 * e), W.unit(u + s * 0.5 * e), W.unit(s * e - f * 0.6 - u * 0.3), (34, 10, 62), team)
        b.plate(p(122, 14, 38 * e), W.unit(s * e + f * 0.4), u, (12, 10, 12), tusk)
        for j in range(4):
            b.plate(p(98 + 9 * j, -20 + 2.4 * j * j * 0.6, (52 - 5 * j) * e), W.unit(s * e + f * 0.3), f, (6, 9, 11), tusk)      # they always look pleased
    for j in range(16):                                         # speckled
        x, g = -130 + 230 * ((j * 0.618 + 0.13 * k) % 1), 0.6 + 1.9 * ((j * 0.37 + 0.2 * k) % 1)
        h = float(np.interp(x, [-150, -70, 20, 90], [24, 48, 60, 54]))
        o = u * math.sin(g) + s * math.cos(g)
        b.plate(p(x, float(np.interp(x, [-150, -70, 20], [16, 2, 0]))) + o * (h + 7), o, f, (17, 7, 17), tusk)
    if long:
        lance(b, p(144, 0, 9), f + u * 0.06, long * 1.12, 18, tusk)


POD = [  # where, up, which way, size, team, tusk
    (0.56, -0.12, 0.2, 1.57, JADE, GOLD, 250), (2.60, -0.16, 0.1, 1.57, GOLD, JADE, 250), (0.60, 0.42, -0.1, 1.33, RUBY, GOLD, 230), (2.56, 0.40, 0.2, 1.33, JADE, RUBY, 230),
    (3.45, 0.02, 0.3, 1.57, RUBY, GOLD, 250), (4.10, 0.22, -0.2, 1.57, GOLD, RUBY, 250), (4.75, -0.02, 0.2, 1.62, JADE, GOLD, 260), (5.40, 0.24, 0.0, 1.57, RUBY, JADE, 250), (6.05, 0.0, 0.2, 1.51, GOLD, JADE, 240),
    (0.95, -0.72, 0.2, 1.45, GOLD, JADE, 240), (2.20, -0.74, 0.0, 1.45, RUBY, JADE, 240), (3.60, -0.62, 0.2, 1.45, JADE, RUBY, 240), (4.90, -0.66, 0.1, 1.45, GOLD, RUBY, 240)]


def him(w):
    """The only one that he has got."""
    w.part = "tusk"
    a = dirn(0.10, 0.30)
    lance(w, a * 470, W.unit(a * 0.55 + UP * 0.50 - np.cross(UP, FACE) * 1.05), 600, 54, GOLD, 4.0)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.52 * e, 0.12, ((18, RUBY, 34), (48, W.BLUE, 26), (74, RUBY, 22)))
    arc(w, FACE, UP, [(-0.46, -0.16), (-0.24, -0.30), (0, -0.34), (0.24, -0.30), (0.46, -0.16)], 30, 22, RUBY)
    w.part = "speckle"
    for k, d in enumerate(W.fibonacci(150)):
        if d[1] > 0.30 and d @ FACE < 0.80 or d @ FACE < 0.15 and d[1] > -0.3:
            r = 20 + 14 * abs(math.sin(k * 2.3))
            t = W.tangent_pair(d)[0]
            w.plate(d * 470, d, W.unit(t + np.cross(d, t) * math.sin(k)), (r * 1.6, 16, r * 1.6), RUBY)
    w.part = "fluke"
    for e in (-1, 1):
        for j in range(4):
            for i in range(3):
                d = W.unit(X * e * (0.92 + 0.0 * j) - UP * (0.20 + 0.06 * i) + Z * (0.30 - 0.20 * i))
                w.plate(d * (490 + 52 * j) - UP * 26 * j - Z * 10 * j, UP, W.unit(X * e - UP * 0.5), (58 - 7 * j, 18, 50), JADE)


def ice(w):
    """The breathing hole, and what the daylight does to it."""
    w.part = "ice"
    for j in range(4):
        r = 210 + 62 * j
        n = int(math.tau * r / 82)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            q = o * r + UP * (1020 - 34 * j + 16 * math.sin(3 * g + j))
            w.plate(q, W.unit(UP + o * 0.15 * math.sin(i * 1.9)), o, (math.tau * r / n * 0.88, 44, 56), JADE if j == 0 else W.BLUE)
    w.part = "beam"                                             # light, coming down in sticks
    for i in range(9):
        g = math.pi + math.pi * i / 8
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(5):
            w.plate(o * (190 + 30 * j) + UP * (930 - 76 * j), o, UP, (12, 10, 66), JADE)
    w.part = "icicle"
    for k, d in enumerate(W.fibonacci(330)):
        if 0.62 < d[1] < 0.93 and d[2] < 0.55:
            long = 70 + 130 * abs(math.sin(k * 2.9))
            limb(w, [d * 1130, d * 1130 - UP * long], 26, W.BLUE if k % 3 else JADE, 40, lambda t: 1.15 - 0.95 * t)


def build(w):
    him(w)
    w.part = "narwhal"
    for k, (lo, la, turn, size, team, tusk, long) in enumerate(POD):
        d = at(la, lo)
        o = W.unit(d - UP * d[1])
        s = np.cross(UP, o) * (-1) ** k
        narwhal(w, d * 900, W.unit(s * 1.0 - o * 0.35 + UP * 0.25 * math.sin(k * 1.9)), UP, team, tusk, size, k, long)
    w.part = "small"                                            # he has not got his yet
    c = at(-0.42, 1.30) * 860
    narwhal(w, c, -Z * 0.6 + X * 1.0 + UP * 0.1, UP, RUBY, GOLD, 0.72, 3, 0)
    limb(w, [c + W.unit(X - Z * 0.6 + UP * 0.1) * 108, c + W.unit(X - Z * 0.6 - UP * 0.15) * 200], 13, W.BLUE, 24, lambda t: 1.2 - 0.9 * t)
    ice(w)
    rock(w, lambda d: d[1] > 0.955, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > -0.25 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.20, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tusk", "face", "narwhal", "small", "beam", "fluke", "speckle", "ice", "icicle", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 40, UP, 118),
    "pod": eye(at(0.12, 1.15) * 700, at(0.10, 0.35) * 960, UP, 98),
    "back": eye(X * 600 - Z * 200 + UP * 60, -Z * 900 + UP * 60, UP, 112),
    "up": eye(Z * 720 - UP * 200, UP * 900 + X * 60, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Ripples", "cytoplasm": ("Snowflake", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Narwhal", "element": "Mass", "count": 4},
    {"species": "Seal", "element": "Time", "count": 4},
    {"species": "Orca", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
    {"species": "Minnow", "element": "Mass", "count": 3},
]
HIVES = []
