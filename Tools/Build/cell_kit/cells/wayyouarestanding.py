"""A seam of opal, which is one colour from here and another colour from over there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, line

KEY = "wayyouarestanding"
SEED = 2909
NAME = "It Is Only the Way You Are Standing"
DESCRIPTION = "There is no colour in it. People do not like to be told that. They have come a very long way, and they have paid a man with a lamp. It is only little glass beads, he says, all the same size, ever so small, packed in rows. The light goes in and gets between the rows and comes out the wrong length. That is all it is. If you stand here then it is green. If you go and stand over there it is violet, and it was violet all along, for the people over there. A lady said, then which is it really? He said that he had been down here for thirty years. He said that he used to lie awake. Then he found that if he moved his head from side to side, just slowly, it went all the way across like a fire going through grass. He does that most evenings. He has stopped asking it."
ORIGIN = {
    "maker": "a dry sea, some very small beads, and six million years with nobody in a hurry",
    "today": "two people can look at one thing and both be right about the colour",
    "needs": "patches of thin standing blades that are one colour on the one side and another on the other, so that the whole wall changes as you fly along it, with rough brown stone in the cracks",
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

PATCH = [np.array(d) for d in W.fibonacci(62)]
rng = np.random.default_rng(5)
PATCH = [W.unit(d + rng.normal(0, 0.10, 3)) for d in PATCH]
PAIRS = ((JADE, RUBY), (GOLD, JADE), (RUBY, GOLD), (JADE, W.BLUE), (W.BLUE, RUBY), (GOLD, W.BLUE))


def nearest(d):
    """Which patch a place is in, and how far it is from the crack."""
    s = np.array([d @ m for m in PATCH])
    i, j = np.argsort(-s)[:2]
    return i, (math.acos(min(1, s[j])) - math.acos(min(1, s[i]))) / 2


def fire(w):
    """It was violet all along, for the people over there."""
    for i, m in enumerate(PATCH):
        w.part = "fire"
        f = rng.uniform(0, math.pi)
        go = W.unit(line(m, f))
        side = np.cross(go, m)
        one, two = PAIRS[i % len(PAIRS)]
        lean = rng.uniform(-0.35, 0.35)
        r = 1030 + rng.uniform(-60, 40)
        for a in range(-9, 10):
            for b in range(-6, 7):
                d = W.unit(m * r + side * a * 54 + go * b * 88)
                if d @ Z > 0.80:
                    continue
                k, gap = nearest(d)
                if k != i or gap < 0.038:
                    continue
                face = W.unit(side * math.cos(lean) + m * math.sin(lean))
                p = d * r
                w.plate(p + face * 8, face, go, (74, 11, 80), one)      # the one side of it
                w.plate(p - face * 8, -face, go, (74, 11, 80), two)     # and the other


def cracks(w):
    """Rough brown stone, that he has to throw away."""
    w.part = "crack"
    for d in W.fibonacci(4300):
        if d @ Z > 0.80:
            continue
        _i, gap = nearest(d)
        if gap < 0.020:
            q = W.unit(d + rng.normal(0, 0.12, 3))
            w.plate(d * (1010 + rng.uniform(-30, 60)), q, line(q, rng.uniform(0, 6)), (44, 30, 52), W.BLUE)


def build(w):
    fire(w)
    cracks(w)
    w.part = "stone"                                            # the one that he kept
    floor(w, UP, FLOOR, lambda d: PAIRS[nearest(d)[0] % 6][int(math.floor(7 * (d[0] + d[1]))) % 2] if nearest(d)[1] > 0.03 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.3:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for n, m in enumerate(PATCH):
        if m @ Z < 0.7:
            w.sow(m * 960, -m, (W.WATER, W.LEDGE)[n % 2])
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Mudflat", "cytoplasm": ("Splinter", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Lithops", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "DesertRose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "MapLichen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Moloch", "element": "Charge", "count": 2},
    {"species": "Monitor", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
    {"species": "Hummingbird", "element": "Time", "count": 3},
]
HIVES = []
