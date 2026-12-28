"""Under a colander, in a garden, at eleven minutes past eleven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, loose, seen, stare

KEY = "throughtheholes"
SEED = 2833
NAME = "You Are Not to Look Straight at It"
DESCRIPTION = "You are not to look straight at it. Everybody has been told. There are glasses, made of card, and there were not enough. It has gone rather cold. The birds have gone to bed, and they are embarrassed about it. The core is a potato. It was in the colander, on the step, because somebody had been going to do the potatoes. Nobody has thought of it since ten o'clock. They are all out on the grass with their backs to it, and their mouths open. And it came in by the holes. There are three hundred holes in a colander, and through each one of them, on to the wall, and the step, and all over the potato, came the sun. It is the whole sun, every time. It is about as big as a button. And somebody has taken a bite out of it. There are three hundred suns in here with a bite out of every one. It is the only potato that has ever seen it. It does not think that they have noticed."
ORIGIN = {
    "maker": "a moon in the way, and a kitchen thing with holes in",
    "today": "you can see the greatest thing there is through a hole that was meant for water",
    "needs": "a round metal bowl overhead with rings and stars of holes in it, and three hundred little crescent suns, all bitten on the same side, shining over everything, with a new potato gazing up",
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

HOLES = []
for ring_, (la_, many_) in enumerate(((1.32, 7), (1.12, 13), (0.92, 18), (0.72, 24), (0.50, 27), (0.28, 30), (0.06, 30), (-0.17, 30), (-0.40, 27), (-0.62, 24), (-0.84, 18), (-1.06, 13))):
    HOLES += [(la_, math.tau * (i_ + 0.5 * (ring_ % 2)) / many_) for i_ in range(many_)]


def sun(w, c, n, r, team, bite=0.55):
    """It is the whole sun, every time. And somebody has taken a bite out of it."""
    a = W.unit(np.cross(UP, n)) if abs(n @ UP) < 0.98 else X
    b = np.cross(n, a)
    way = a * math.cos(0.7) + b * math.sin(0.7)
    side = np.cross(n, way)
    for i in range(7):
        g = (i - 3) / 3.0 * 1.95
        thick = r * bite * (math.cos(g * 0.72) ** 1.2 + 0.10)
        o = -way * math.cos(g) + side * math.sin(g)
        t = way * math.sin(g) + side * math.cos(g)
        w.plate(c + o * (r - thick / 2), n, t, (thick, 12, r * 0.65 * 0.95), team)


def light(w):
    """There are three hundred suns in here."""
    for k, (la, g) in enumerate(HOLES):
        d = at(la, g)
        if d @ Z > 0.80:
            continue
        w.part = "sun"
        sun(w, d * 1060, d, 66 if la > -0.3 else 58, GOLD)
        w.part = "hole"
        w.ring(d * 1118, d, 82, 13, 12, 18, JADE, fill=0.95)


def bowl(w):
    """There are three hundred holes in a colander."""
    w.part = "bowl"
    spots = np.array([at(*h) for h in HOLES])
    rows = 40
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 112)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.80 or np.max(spots @ d) > math.cos(0.088):
                continue
            w.plate(d * (WALL + 14), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.93, 14, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)


def beams(w):
    """And it came in by the holes."""
    w.part = "beam"
    for k, (la, g) in enumerate(HOLES):
        d = at(la, g)
        if la < 0.45 or k % 4 or d @ Z > 0.62:
            continue
        a, b = d * 1030, d * 1030 - W.unit(UP * 0.9 + X * 0.35 - Z * 0.1) * 420
        if np.linalg.norm(b) < 560:
            b = a + (b - a) * 0.5
        for i in range(4):
            t = (i + 0.5) / 4
            q = a + (b - a) * t
            if np.linalg.norm(q) > 540:
                w.plate(q, W.unit(np.cross(b - a, X)), W.unit(b - a), (9, 7, np.linalg.norm(b - a) / 4 * 0.6), RUBY)


def potato(w):
    """It does not think that they have noticed."""
    look = W.unit(Z + UP * 0.28)
    up = W.unit(UP - look * (UP @ look))
    w.part = "face"
    for e in (-1, 1):
        stare(w, look, up, 0.33 * e, 0.06, ((22, JADE, 34), (62, W.BLUE, 32), (84, JADE, 14)))
        c, d = spot(look, 0.33 * e, 0.06, 512)
        sun(w, c + d * 14, d, 26, GOLD)                         # one in each eye
        arc(w, look, up, [(0.16 * e, 0.44), (0.33 * e, 0.50), (0.50 * e, 0.43)], 22, 18, JADE)
    p, d = spot(look, 0, -0.34, 486)
    w.ring(p, d, 36, 24, 18, 12, JADE, fill=0.95)
    w.part = "sprout"
    for x, y in ((0.95, 0.55), (-1.05, 0.30), (0.30, 1.15), (-0.50, 1.00), (1.20, -0.30)):
        p, d = spot(Z, x, y, 450)
        limb(w, [p, p + d * 50 + UP * 16, p + d * 78 + UP * 62], 15, JADE, 24, lambda t: 1.2 - 0.6 * t)
        for k in (-1, 1):
            w.plate(p + d * 84 + UP * 78 + np.cross(d, UP) * 20 * k, d, W.unit(UP + np.cross(d, UP) * 0.9 * k), (20, 9, 42), JADE)
    w.part = "spot"                                             # and all over the potato
    for i, d in enumerate(W.fibonacci(46)):
        if d @ look < 0.62 and d[1] > -0.75:
            sun(w, d * 478, d, 44, GOLD)


def step(w):
    """Nobody has thought of it since ten o'clock."""
    w.part = "peeler"
    p, f, u, s = loose(np.array([-430.0, -560.0, 420.0]), UP, W.unit(np.array([0.9, 0.0, 0.3])))
    limb(w, [p(-110, 0), p(0, 0)], 21, RUBY, 27)
    for k in (-1, 1):
        limb(w, [p(0, 0), p(40, 0, 36 * k), p(120, 0, 36 * k)], 7, JADE, 25)
    w.plate(p(84, 0), W.unit(u + f * 0.3), s, (22, 9, 68), JADE)
    w.part = "peel"
    c = np.array([410.0, -600.0, 330.0])
    pts = [c + X * 74 * math.cos(1.0 * k) + Z * 74 * math.sin(1.0 * k) + UP * 17 * k for k in range(13)]
    for a, b in zip(pts, pts[1:]):
        w.plate((a + b) / 2, W.unit((a + b) / 2 - c - UP * ((a + b) / 2 - c)[1]), W.unit(b - a), (34, 9, np.linalg.norm(b - a) * 0.96), RUBY)


def build(w):
    potato(w)
    step(w)
    light(w)
    beams(w)
    bowl(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.25 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "sprout", "spot", "peeler", "peel", "sun", "hole", "beam")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Bighat", "cytoplasm": ("Foragers", "even"), "sky": "Eclipse"}
FLORA = [
    {"species": "Ginkgo", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Willow", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Siskin", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
