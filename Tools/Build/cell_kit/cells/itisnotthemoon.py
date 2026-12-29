"""A round cave where somebody left a lamp on, and then the moths came in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned

KEY = "itisnotthemoon"
SEED = 2081
NAME = "It Is Not the Moon"
DESCRIPTION = "If you keep the moon on your left, you will go in a straight line. It is the first thing that anybody is taught. It has always worked. So they came in out of the rain, and there was a light, and they put it on their left. That was some time ago. They have been going very straight. They are making excellent time. One of them has begun to say that there was a rock like that one a while back, and that there was another one before that. The others say that rocks are all much the same. You can see where they have been, because it has worn a line in the dust on the air, and the line is lovely. The core is the lamp. It is only a lamp. It has tried being less bright. It would tell them, but it does not like to, when they are doing so well."
ORIGIN = {
    "maker": "a lamp in a dark place",
    "today": "you can follow a very good rule all the way round and back to where you were",
    "needs": "looping lines of flight in three colours, wound round and round the lamp like the petals of one great flower, with a moth at the end of each",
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


def draw(w, team, big, small, arm, turns, near, far, deep, step, name):
    """One flight, until it comes back to where it began. Angles are from the middle of the far wall."""
    N = 6000
    P = []
    reach = (big - small) + arm
    for i in range(N + 1):
        t = math.tau * turns * i / N
        x = (big - small) * math.cos(t) + arm * math.cos((big - small) / small * t)
        y = (big - small) * math.sin(t) - arm * math.sin((big - small) / small * t)
        r = math.hypot(x, y) / reach
        g = math.atan2(y, x)
        a = near + (far - near) * r
        P.append(W.unit(-Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a)) * (deep - 70 * r))
    Q = W.resample(P, step)
    w.part = name
    seen = {}
    for a, b in zip(Q, Q[1:]):
        c = (a + b) / 2
        if c[2] > 830:
            continue
        g = W.unit(b - a)
        n = W.unit(-c)
        k = tuple(int(v // 60) for v in c)
        lift = 17 * (seen.get(k, 0) % 4)                        # a line goes over the ones that were there before
        seen[k] = seen.get(k, 0) + 1
        w.plate(c + n * lift, W.unit(n - g * float(n @ g)), g, (19, 15, step * 0.97), team)


def lines(w):
    """They are making excellent time."""
    draw(w, GOLD, 105, 63, 58, 3, 0.10, 0.98, 1000, 50, "inner line")
    draw(w, JADE, 105, 40, 34, 8, 0.12, 1.86, 1050, 58, "middle line")
    draw(w, RUBY, 96, 58, 52, 29, 0.98, 2.46, 1110, 64, "outer line")


def cave(w):
    """Rocks are all much the same."""
    w.part = "rock"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * 1158 / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.94:
                continue
            w.plate(d * 1160, d, W.unit(np.cross(UP, d)), (math.pi * 1160 / rows * 0.90, 16, math.tau * math.cos(la) * 1160 / n * 0.91), W.BLUE)


def lamp(w):
    """It has tried being less bright."""
    w.part = "cage"
    for i in range(12):
        g = math.tau * (i + 0.5) / 12
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [W.unit(o * math.cos(a) + UP * math.sin(a)) * 494 for a in (-1.12, -0.75, -0.38, 0.0, 0.38, 0.75, 1.12)], 9, W.BLUE, 48)
    for la in (-0.62, 0.62):
        n = 44
        for i in range(n):
            d = at(la, math.tau * i / n)
            w.plate(d * 512, d, W.unit(np.cross(UP, d)), (18, 14, math.tau * 512 * math.cos(la) / n * 0.95), W.BLUE)
    w.part = "cap"
    turned(w, UP * 418, UP, [(0, 262), (40, 250), (76, 176), (128, 150), (150, 60), (158, 8)], lambda t, q: RUBY, course=44, pane=50, thick=16)
    w.ring(UP * 650, Z, 78, 26, 20, 22, RUBY, fill=0.94)
    turned(w, UP * -418, -UP, [(0, 262), (44, 286), (90, 300), (104, 60)], lambda t, q: RUBY, course=44, pane=50, thick=16)
    w.part = "flame"
    for e in (-1, 1):
        for r, team in ((150, RUBY), (92, W.BLUE)):
            n = int(math.tau * r / 36)
            for i in range(n):
                g = math.tau * i / n
                y = r * math.cos(g) * (1.25 if math.cos(g) > 0 else 0.8)
                x = r * math.sin(g) * (0.62 if math.cos(g) > 0 else 0.80)
                d = W.unit(Z * e * 460 + X * x + UP * y)
                w.plate(d * (474 if r > 100 else 476), d, W.unit(np.cross(d, X * math.sin(g) + UP * math.cos(g))), (24, 14, 33), team)


def moth(w, c, go, up, k, team, mark):
    p, f, u, s = loose(c, up, go)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    w.part = "moth"
    limb(w, [q(58, 0), q(16, 4), q(-34, 0), q(-78, -8)], 19 * k, team, 24, lambda t: 1.1 - 0.5 * t)
    for e in (-1, 1):
        ball(w, q(62, 8, 14 * e), 10 * k, UP, mark, 11, 7)
        limb(w, [q(72, 10, 8 * e), q(108, 22, 32 * e), q(118, 26, 66 * e)], 4 * k, team, 20)
        for i in range(6):
            for j in range(4):
                a = 0.62 - 0.44 * j
                r = 34 + 29 * i
                if i > 5 - abs(j - 0.6):
                    continue
                w.plate(q(8 + math.sin(a) * r, 12 + 0.30 * r, e * (14 + math.cos(a) * r)), W.unit(u - s * e * 0.32), W.unit(f * math.sin(a) + s * e * math.cos(a)), ((0.44 * r * 0.92 + 4) * k, 8, 27 * k), mark if (i, j) in ((3, 0), (3, 1), (2, 3)) else team)


def moths(w):
    """They have been going very straight."""
    for la, lo, r, k, team, mark in ((0.30, 0.52, 830, 1.15, JADE, GOLD), (-0.34, 2.66, 830, 1.15, GOLD, RUBY), (0.62, 2.28, 850, 1.0, RUBY, GOLD), (-0.66, 0.92, 850, 1.0, RUBY, JADE), (0.1, 4.2, 800, 1.2, GOLD, JADE), (-0.2, 5.4, 800, 1.2, JADE, RUBY)):
        d = at(la, lo)
        go = W.unit(np.cross(d, Z)) if abs(d @ Z) < 0.95 else X
        moth(w, d * r, W.unit(go + Z * 0.15), W.unit(Z * 0.8 - d * 0.5), k, team, mark)


def build(w):
    lamp(w)
    moths(w)
    lines(w)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flame", "cap", "cage", "moth", "inner line", "middle line", "outer line", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Planets", "cytoplasm": ("Midnight", "streams"), "sky": "Moonring"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silkmoth", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Lacewing", "element": "Space", "count": 4},
    {"species": "Mayfly", "element": "Mass", "count": 3},
]
HIVES = []
