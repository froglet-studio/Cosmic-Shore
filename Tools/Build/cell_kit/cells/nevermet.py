"""The timber of an old ship, from the inside, with the ones who live in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "nevermet"
SEED = 1721
NAME = "They Have Never Met"
DESCRIPTION = "This is the bottom of the Admiral's ship. It went eleven times round the world, and it saw off two fleets and a whale, and then something about as long as your finger moved in. There are eight of them now. Each one has its own tunnel, and digs it with its head, and paints the walls white behind it. They go on side by side for years, bending when the next one bends, and they never break through. Nobody knows how they can tell. It may be that they listen. They have lived a finger apart for all their lives and they have never once met. The one in the red tunnel taps, some evenings. The one in the yellow tunnel waits a bit, and taps back. The core is a cannonball. It has nothing to say about it."
ORIGIN = {
    "maker": "old oak, salt water, and good manners",
    "today": "neighbouring cells feel each other through the wall and grow side by side without ever touching",
    "needs": "eight long tunnels that bend together through dark wood, each with its own colour and its own digger",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

SPAN = 4.3


def way(k, t):
    """All of them bend when the next one bends."""
    lo = 0.9 + k * 2.1 + SPAN * t * (1 if k % 2 else -1)
    la = -0.92 + 0.263 * k + 0.13 * math.sin(3 * lo + 0.4)
    r = 780 + 40 * math.sin(2 * lo + 1.0) + (24 if k % 2 else -24)
    return at(la, lo) * r


TEAM = (JADE, RUBY, GOLD, JADE, RUBY, GOLD, JADE, RUBY)


def tunnel(w, k):
    """And paints the walls white behind it."""
    team = TEAM[k]
    long = SPAN * max(0.42, math.cos(-0.92 + 0.263 * k))
    ts = np.linspace(0, 1, 90)
    P = W.resample([way(k, t) for t in ts], 56)
    n = len(P) - 1
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q = (a + b) / 2
        go = W.unit(b - a)
        u, v = W.tangent_pair(go)
        r = 84 + 3 * math.sin(i * 0.9)
        w.part = "lining"
        for j in range(10):
            g = math.tau * (j + 0.5 * (i % 2)) / 10
            o = u * math.cos(g) + v * math.sin(g)
            if (i + 3 * j) % 7 == 0 and 0 < i < n - 1:
                continue                                        # so that you can hear next door
            w.plate(q + o * r, o, go, (math.tau * r / 10 * 0.88, 15, 52), team)
    w.part = "digger"                                           # with its head
    a, b = P[-1], P[-2]
    go = W.unit(a - b)
    body = [P[-1 - i] + W.tangent_pair(go)[0] * 12 * math.sin(i) for i in range(5)]
    limb(w, body[::-1], 40, team, 30, lambda t: 0.45 + 0.55 * t)
    s, v = W.tangent_pair(go)
    for e in (-1, 1):
        for j in range(4):
            g = 0.35 + 0.34 * j
            o = s * e * math.cos(g) + go * math.sin(g)
            w.plate(a + go * 26 + o * 54, o, v, (36, 18, 84 - 9 * j), W.BLUE if j % 2 else team)


def timber(w):
    """This is the bottom of the Admiral's ship."""
    w.part = "timber"
    for a in range(24):
        la = -math.pi / 2 + math.pi * (a + 0.5) / 24
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 230)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.37 * (a % 3)) / n)
            if d @ W.unit(X * -0.4 + UP * 0.80 + Z * 0.42) > 0.955:
                continue
            t = np.cross(UP, d)
            w.plate(d * (WALL + 14), d, t, (math.pi * WALL / 24 * 0.92, 24, math.tau * math.cos(la) * WALL / n * 0.96), W.BLUE)
    w.part = "nail"                                             # copper, one to a hand
    for k in range(40):
        d = W.fibonacci(40)[k]
        ball(w, d * 1092, 24, d, (GOLD, W.BLUE)[k % 2], 20, 11)
    w.part = "plank"                                            # the grain, which has nothing to do with them
    for k in range(9):
        la0 = -0.80 + 0.2 * k
        pts = [at(la0 + 0.05 * math.sin(4 * g + k), g) * 1098 for g in np.linspace(k * 0.7, k * 0.7 + 2.0, 18)]
        w.rod(pts, 15, 14, 84, (JADE, GOLD, RUBY)[k % 3], normal=lambda q: W.unit(q), fill=0.72)


def ball_(w):
    """It has nothing to say about it."""
    w.part = "band"
    for la in (-0.30, 0.0, 0.30):
        n = 40
        for k in range(n):
            o = at(la, math.tau * k / n)
            w.plate(o * 472, o, np.cross(UP, o), (46, 20, math.tau * 472 * math.cos(la) / n * 0.92), RUBY if la == 0 else JADE)
    w.part = "splinter"
    for k in range(26):
        d = W.fibonacci(26)[k]
        if abs(d[1]) < 0.36:
            continue
        u, v = W.tangent_pair(d)
        limb(w, [d * 474, d * 560 + u * 26 * math.sin(k), d * (620 + 40 * math.sin(k * 3)) + v * 30], 21, (RUBY, JADE)[k % 2], 32, lambda t: 1.3 - 1.05 * t)


def build(w):
    ball_(w)
    for k in range(8):
        tunnel(w, k)
    timber(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.98, -1.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "digger", "band", "splinter", "lining", "nail", "plank", "timber")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 160, UP * -20, UP, 124),
    "inside": eye(way(3, 0.30), way(3, 0.40), UP, 104),
    "digger": eye(way(4, 1.09) * 1.20 + UP * 60, way(4, 1.0), UP, 92),
    "side": eye(X * 1000 + Z * 160 + UP * 40, -X * 60 - Z * 700, UP, 116),
    "above": eye(UP * 1000 + Z * 260, -UP * 60, Z, 112),
}
PARTS = {"nucleus": "Cone", "membrane": "Roots", "cytoplasm": ("Sawmill", "streams"), "sky": "Skylights"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Ant", "element": "Mass", "count": 3},
]
HIVES = []
