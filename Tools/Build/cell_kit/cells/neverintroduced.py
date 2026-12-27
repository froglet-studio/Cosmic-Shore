"""A cave with a border running through it, and one very large web."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "neverintroduced"
SEED = 4273
NAME = "They Have Never Been Introduced"
DESCRIPTION = "There are two countries in here, but it is all one web. It covers the whole wall. It is made of trumpets, one next to another, all grown together at the edges, like a street, and there is somebody at the back of each. There are sixty-nine thousand of the first kind and forty-two thousand of the second. Anywhere else, the first kind eats the second kind. It is well known. It is in the books. But there is no light at all in here, and there are so many midges, off the warm water, that nobody has ever needed to go and find out who is next door. They feel a tap through the wall sometimes. They tap back. The core is where all of the threads end up. It can feel both of them at once. It knows what the books say. It has decided that it is none of its business."
ORIGIN = {
    "maker": "some midges, a warm smelly stream and no light",
    "today": "if there is enough for everybody then you need not ask",
    "needs": "the inside of a dark cave all lined with one vast thick web, made of trumpet shaped funnels side by side facing inwards, half of the cave in gold and the other half in red with a wavy border between the two, a pair of legs or a whole big spider sitting in the mouth of every funnel, long threads running from the wall to the middle, thick clouds of midges, a green steaming stream at the bottom with yellow crusts and strings, and one very small person with a lamp who has just stopped",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def side(d):
    """The border."""
    return d[0] + 0.16 * math.sin(4.2 * d[1] + 0.6) + 0.10 * math.sin(5 * d[2]) > 0.02


HOLES = []
for _i in range(74):
    _y = 1 - 2 * (_i + 0.5) / 74
    _g = 2.39996 * _i + 0.9
    _d = np.array([math.sqrt(1 - _y * _y) * math.cos(_g), _y, math.sqrt(1 - _y * _y) * math.sin(_g)])
    if _d @ Z < 0.88 and _y > -0.80:
        HOLES.append(_d)


def spider(w, c, n, f, k, t, legs=True):
    """Somebody at the back of each."""
    s = np.cross(n, f)
    w.part = "spider"
    ball(w, c - f * 26 * k + n * 8 * k, 25 * k, n, t, 20 * k, 9 * k, tall=1.1)
    ball(w, c + f * 16 * k, 16 * k, n, t, 15 * k, 8 * k)
    for e in (-1, 1):
        w.plate(c + f * 32 * k + s * 7 * k * e + n * 4 * k, f, n, (8 * k, 6, 8 * k), JADE)
        for q in range(4):
            o = W.unit(s * e + f * (0.95 - 0.62 * q))
            p = c + f * (18 - 8 * q) * k + o * 13 * k
            w.rod([p, p + o * 44 * k + n * 30 * k, p + o * 88 * k + n * 4 * k, p + o * 112 * k - n * 22 * k], 7 * k, 7 * k, 36 * k, t, normal=n)


def street(w):
    """Trumpets, one next to another, like a street."""
    for i, d in enumerate(HOLES):
        t, o = (GOLD, JADE) if side(d) else (RUBY, W.BLUE)
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        v = v if v @ UP > 0 else -v
        w.part = "funnel"
        big = 150 + 10 * math.sin(3.0 * i)
        for q, (R, r) in enumerate(((big, 985), (big * 0.72, 1018), (big * 0.52, 1056), (big * 0.40, 1100))):
            w.ring(d * r, d, R, 11 if q else 15, 14, max(9, int(math.tau * R / 52)), t if q != 1 else o)
        for k in range(9):
            g = math.tau * k / 9 + 0.35 * i
            h = s * math.cos(g) + v * math.sin(g)
            w.rod([d * 978 + h * big * 1.10, d * 1008 + h * big * 0.80, d * 1040 + h * big * 0.60, d * 1096 + h * big * 0.42], 8, 8, 44, t if k % 3 else o, normal=h)
        spider(w, d * (1030 if i % 3 else 992), -d, W.unit(v * -1 + s * math.sin(2.0 * i)), 0.80 if i % 3 else 1.05, t)


def threads(w):
    """The core is where all of the threads end up."""
    w.part = "thread"
    for i, d in enumerate(HOLES):
        if i % 2:
            continue
        t = GOLD if side(d) else RUBY
        a, b = W.unit(d + 0.25 * W.unit(np.cross(d, UP))), d
        pts = [a * 505, a * 600, W.unit(a + b) * 740 - UP * 16, b * 880]
        w.rod(pts, 8, 8, 64, t, normal=UP)
    w.part = "knot"
    for i in range(170):
        y = 1 - 2 * (i + 0.5) / 170
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        t1, t2 = W.tangent_pair(d)
        h = 1.7 * i
        e = t1 * math.cos(h) + t2 * math.sin(h)
        w.rod([W.unit(d - e * 0.17) * 494, d * 500, W.unit(d + e * 0.17) * 494], 11, 11, 56, GOLD if side(d) else RUBY, normal=d)
    for k in range(60):                                              # and the border, on the core too
        a = math.tau * k / 60
        d = W.unit(np.array([0.02 - 0.16 * math.sin(4.2 * math.cos(a) + 0.6) - 0.10 * math.sin(5 * math.sin(a)), math.cos(a), math.sin(a)]))
        w.part = "border"
        w.plate(d * 508, d, X, (40, 18, 44), JADE)
        if W.unit(d) @ Z < 0.88 and d[1] > -0.74:
            w.plate(d * 962, d, X, (74, 13, 30), JADE)


def midges(w):
    w.part = "midge"
    r = np.random.default_rng(17)
    for j, (la, lo, m) in enumerate(((-0.42, 1.0, 780), (-0.30, 2.5, 760), (0.40, 0.45, 740), (0.35, 3.4, 760), (-0.36, 4.6, 780), (0.72, 1.9, 760))):
        c0 = at(la, lo) * m
        for i in range(34):
            c = c0 + r.normal(0, 62, 3)
            if np.linalg.norm(c) < 590 or W.unit(c) @ Z > 0.85:
                continue
            f = W.unit(r.normal(0, 1, 3))
            n = W.tangent_pair(f)[0]
            w.plate(c, n, f, (6, 6, 20), JADE if i % 3 else W.BLUE)
            w.plate(c + n * 9, W.unit(n + f * 0.4), np.cross(n, f), (10, 3, 34), W.BLUE)


def stream(w):
    """Off the warm water."""
    w.part = "stream"
    for ix in range(-9, 10):
        for iz in range(-9, 10):
            x, z = 74.0 * ix, 74.0 * iz
            bend = x - 150 * math.sin(0.005 * z)
            m = math.hypot(x, z)
            if m > 640:
                continue
            y = -math.sqrt(1085 ** 2 - m * m) + 40
            p = np.array([x, y, z])
            n = W.unit(-p + UP * 300)
            if abs(bend) < 150:
                w.plate(p + UP * 26, UP, W.unit(Z + X * 0.7 * math.cos(0.005 * z)), (62, 10, 70), JADE if (ix + 2 * iz) % 4 else W.BLUE)
            elif abs(bend) < 330:
                w.ring(p + n * 6, n, 25, 26, 20, 6, GOLD if (ix * iz) % 3 else RUBY if x < 0 else W.BLUE)
    w.part = "steam"
    for k in range(9):
        z = -560 + 140 * k
        x = 150 * math.sin(0.005 * z)
        pts = [np.array([x + 26 * math.sin(1.1 * q + k), -860 + 0.12 * abs(z) + 62 * q, z * 0.92]) for q in range(5)]
        pts = [p for p in pts if np.linalg.norm(p) > 620]
        if len(pts) > 2 and W.unit(pts[-1]) @ Z < 0.8:
            w.rod(pts, 22, 9, 42, W.BLUE, normal=X, taper=lambda t: 0.6 + 0.9 * t)
    c = np.array([-250.0, -800.0, 520.0])                            # who has just stopped
    u = W.unit(UP - c / 3000)
    person(w, c, u, W.unit(np.array([0.5, 0.2, 0.6])), JADE, k=1.7, arms=((0.9, 0.9), (1.2, 1.0)))
    w.part = "lamp"
    for q, big in enumerate((14, 34, 56)):
        w.ring(c + u * 130 + X * (60 + 34 * q) + Z * (30 + 20 * q), W.unit(X + Z * 0.6), big, 9, 9, 8 + 4 * q, GOLD)


def build(w):
    threads(w)
    street(w)
    stream(w)
    midges(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "funnel", "spider", "thread", "knot", "border", "midge", "stream", "steam", "lamp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Spiders", "cytoplasm": ("Quayside", "layers"), "sky": "Parting"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Chelifer", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
