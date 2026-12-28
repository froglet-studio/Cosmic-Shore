"""A cave with a lake in it, so still that there are two of everything."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "itwavedfirst"
SEED = 1747
NAME = "It Waved First"
DESCRIPTION = "There is a lake in this cave, and nothing has ever touched it. There is no wind, and no drip, and no fish. It is so still that you cannot see it. You see the roof, and all that hangs from the roof, and then the same again the other way up, going down for ever. The core is exactly half under. He came in a small boat, with a lantern on a stick, and he has stopped rowing, so as not to spoil it. The other one is below him, upside down, with a boat of his own and a lantern of his own. It is very clear. He has been looking at it for some time. He was going to wave, for a joke. He had not quite got his arm up. If you fly right round and count the lanterns you may want to go home."
ORIGIN = {
    "maker": "still water, one light, and one too many",
    "today": "a cell can be copied so well that only what it does next will tell you which is which",
    "needs": "a roof of hanging stone and the same again below it, a thin bright line of water, and two small boats",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


class Under:
    """The same again, the other way up."""

    def __init__(self, w):
        self.__dict__["w"] = w

    def __setattr__(self, name, v):
        setattr(self.w, name, v)

    def __getattr__(self, name):
        return getattr(self.w, name)

    def plate(self, c, n, a, size, *more, **kw):
        f = np.array([1.0, -1.0, 1.0])
        return self.w.plate(np.asarray(c, float) * f, np.asarray(n, float) * f, np.asarray(a, float) * f, size, *more, **kw)

    def ring(self, c, axis, radius, long, thick, count, *more, **kw):
        f = np.array([1.0, -1.0, 1.0])
        return self.w.ring(np.asarray(c, float) * f, np.asarray(axis, float) * f, radius, long, thick, count, *more, **kw)


def hangings(w):
    """All that hangs from the roof."""
    k = 0
    for n, d in enumerate(W.fibonacci(230)):
        if d[1] < 0.30 or d[1] > 0.97:
            continue
        big = (math.sin(n * 12.9898) * 43758.5453) % 1
        long = (90 + 330 * big ** 2.2) * min(1.0, 0.45 + d[1])
        if d[2] > 0.80 and long > 160:
            long = 150
        foot = d * 1098
        r = 20 + 0.15 * long
        end = foot - UP * long
        if float(np.linalg.norm(end)) < 600 or end[1] < 60:
            continue
        team = (JADE, W.BLUE, GOLD, W.BLUE, RUBY, W.BLUE)[k % 6] if big > 0.35 else W.BLUE
        w.part = "stone"
        turned(w, end, UP, [(0, 5), (long * 0.4, r * 0.42), (long * 0.85, r * 0.9), (long, r * 1.3)], lambda t, f, team=team: team, course=40, pane=34, thick=12)
        k += 1
    w.part = "post"                                             # and a few that have got all the way
    for lo, r, team in ((-0.05, 940, RUBY), (2.85, 940, JADE), (3.65, 880, GOLD), (4.45, 900, JADE), (5.25, 880, RUBY), (5.95, 940, GOLD)):
        foot = at(0, lo) * r
        h = math.sqrt(1090 ** 2 - r ** 2)
        turned(w, foot + UP * 16, UP, [(0, 74), (h * 0.35, 44), (h * 0.7, 62), (h - 20, 110)], lambda t, f, team=team: team if int(t * 9) % 2 else W.BLUE, course=44, pane=44, thick=15)
    w.part = "wall"
    for a in range(15):
        la = math.pi / 2 * (a + 0.5) / 15
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 140)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ W.unit(UP * 0.86 - Z * 0.40 + X * 0.30) > 0.962:
                continue                                        # where the moon looks in
            t = np.cross(UP, d)
            j = math.sin(a * 3.1 + b * 1.7)
            w.plate(d * (WALL + 12 + 9 * j), W.unit(d + t * 0.13 * j), t, (math.pi * WALL / 30 * 0.89, 22, math.tau * math.cos(la) * WALL / n * 0.91), W.BLUE)


def boat(w, up):
    """He has stopped rowing."""
    c = at(0, 0.66) * 760 + UP * 20
    p, f, u, s = loose(c, UP, W.unit(X * -0.75 + Z * 0.65))
    w = Big(w, c - UP * 20, 1.9)
    w.part = "boat"
    for x in range(-3, 4):
        half = 70 * math.sqrt(max(0.05, 1 - (x / 4.0) ** 2))
        lift = 5 * x * x
        for e in (-1, 1):
            w.plate(p(46 * x, 36 + lift * 0.8, half * e), W.unit(s * e + f * 0.22 * x - u * 0.25), f, (54, 16, 44), RUBY)
        w.plate(p(46 * x, 12 + lift * 0.7), u, f, (max(24, half * 1.5), 14, 44), RUBY)
    w.part = "man"
    somebody(w, p(-20, 106), W.unit(f + Z * 0.4), JADE, 1.15, up, GOLD)
    w.part = "lantern"
    limb(w, [p(116, 40), p(126, 150), p(150, 236)], 8, W.BLUE, 30)
    ball(w, p(156, 190), 34, UP, GOLD, 20, 11)


def extra(w):
    """You may want to go home."""
    w.part = "lantern"
    c = at(0, 4.30) * 780 - UP * 210
    ball(w, c, 40, UP, GOLD, 22, 12)
    limb(w, [c + UP * 60, c + UP * 130], 8, W.BLUE, 30)
    for k in range(10):
        d = W.fibonacci(10)[k]
        w.plate(c + d * 78, d, W.tangent_pair(d)[0], (15, 12, 34), GOLD)


def water(w):
    """So still that you cannot see it."""
    w.part = "water"
    for r in (500, 610, 1060):
        n = int(math.tau * r / 86)
        for k in range(n):
            g = math.tau * (k + 0.5 * (r == 610)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            if r == 610 and k % 3 == 0:
                continue
            w.plate(o * r, UP, o, (math.tau * r / n * 0.92, 10, 22 if r != 1060 else 40), JADE)


def moon(w):
    """Exactly half under."""
    w.part = "crown"                                            # an old carved post, that somebody left in here
    for j, (la, team, n) in enumerate(((0.26, RUBY, 24), (0.62, GOLD, 19), (0.98, RUBY, 12), (1.32, GOLD, 5))):
        for k in range(n):
            g = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(la, g)
            v = W.unit(UP - d * d[1])
            t = np.cross(UP, W.unit(d - UP * d[1]))
            for e in (-1, 1):
                w.plate(d * 474 + t * 23 * e, W.unit(d + t * 0.24 * e), W.unit(v - t * 0.5 * e), (31, 20, 84 - 8 * j), team)


def build(w):
    u = Under(w)
    for q in (w, u):
        moon(q)
        hangings(q)
    boat(w, (0.0, 0.0))
    boat(u, (1.0, 0.0))                                         # he had not quite got his arm up
    extra(w)
    water(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if abs(d[1]) < 0.10 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.62)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "boat", "lantern", "crown", "water", "post", "stone", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 60, UP * 0, UP, 124),
    "boat": eye(Z * 960 - X * 40 + UP * 60, at(0, 0.66) * 760, UP, 84),
    "line": eye(X * 800 + Z * 60 + UP * 90, -Z * 860 + X * 60, UP, 112),
    "extra": eye(-X * 640 - Z * 260 + UP * 30, at(-0.20, 4.30) * 780, UP, 96),
    "roof": eye(Z * 700 - X * 200 + UP * 60, UP * 900, UP, 112),
}
PARTS = {"nucleus": "Batroost", "membrane": "Dinghies", "cytoplasm": ("Quietafternoon", "streams"), "sky": "Stalagmites"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
    {"species": "Midge", "element": "Mass", "count": 2},
]
HIVES = []
