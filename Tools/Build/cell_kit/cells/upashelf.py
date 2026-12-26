"""A house with no outside, in a town where it is too hot to have one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, turned, angle, line

KEY = "upashelf"
SEED = 3607
NAME = "He Was Only Putting Up a Shelf"
DESCRIPTION = "It is a hundred and twenty degrees out there, so they live in the hill. It is easy enough. If you want a room, you make a hole. If you want a bigger room, you make a bigger hole. You are not allowed to dig for opals in the town. It is quite strict. But a man is allowed to put up a shelf. So he put up a shelf, and he found eight thousand dollars in the wall. She said that she had always wanted a pantry. The pantry paid for the bathroom. The bathroom has got a spare room, and the spare room has got a ballroom, and next door have begun to hear somebody humming behind their wardrobe. The core is the last lump. It has just begun to show at one corner. He has told the council that it is for his books. He has got one book."
ORIGIN = {
    "maker": "a hot town, a soft hill, and a strict council",
    "today": "people will do any amount of work if you tell them that they are not allowed to",
    "needs": "round rooms opening out of round rooms, with the marks of the digger going round and round on every wall, a bed and a bath and a lamp and a pantry, a man on a ladder with a hammer, and a flash of colour where the rock has cracked",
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


ROOMS = [W.unit(np.array(p, float)) for p in ((-0.86, 0.20, -0.10), (0.86, 0.22, -0.10), (-0.42, 0.30, -0.86), (0.46, 0.30, -0.84), (-0.70, -0.52, 0.24), (0.70, -0.52, 0.24), (0.0, -0.42, -0.90), (-0.50, 0.80, 0.10), (0.50, 0.80, 0.10), (0.0, -1.0, 0.05), (0.0, 0.86, -0.55))]


def rooms(w):
    """If you want a room, you make a hole."""
    for n, m in enumerate(ROOMS):
        a, b = W.tangent_pair(m)
        team = (JADE, GOLD, RUBY)[n % 3]
        for j, (r, deep) in enumerate(((296, 0), (262, 46), (222, 84), (176, 112), (124, 132), (66, 142))):
            w.part = "digger" if j % 2 == 0 else "round"
            many = max(6, int(math.tau * r / (54 if j else 46)))
            for k in range(many):
                f = math.tau * (k + 0.5 * (j % 2)) / many
                o = a * math.cos(f) + b * math.sin(f)
                c = W.unit(m * 1000 + o * r) * (960 + deep)
                if W.unit(c) @ Z > 0.80:
                    continue
                nrm = W.unit(m * (0.35 + 0.65 * j / 5) + o * (0.9 - 0.8 * j / 5))
                along = W.unit(np.cross(m, o))
                w.plate(c, nrm, along, (38 if j else 30, 14, math.tau * r / many * 0.88), team if j in (0, 2, 4) and (j or k % 2) else W.BLUE)


def frame(n, x=0.0, y=0.0, h=0.0):
    """A place in a room, and which way is up in there."""
    m = ROOMS[n]
    u = W.unit(UP - m * (m @ UP))
    s = np.cross(u, m)
    return m * (1010 - h) + s * x + u * y, m, u, s


def things(w):
    c, m, u, s = frame(0, 0, -70)                                # a bed
    w.part = "bed"
    box(w, c, s, m, u, (250, 100, 44), RUBY)
    w.plate(c + u * 32 - s * 92, u, m, (54, 12, 78), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 134 * e + u * 34, s, u, (96, 13, 112 if e < 0 else 74), GOLD)
    c, m, u, s = frame(1, 0, -64)                                # a bath
    w.part = "bath"
    for j, r in ((0, 74), (1, 92), (2, 98)):
        for k in range(16):
            f = math.tau * k / 16
            o = s * math.cos(f) * 1.35 + m * math.sin(f) * 0.62
            w.plate(c + o * r + u * (34 * j - 20), W.unit(s * math.cos(f) * 0.62 + m * math.sin(f) * 1.35), u, (34, 12, 30), JADE)
    w.rod([c - s * 150 - u * 20, c - s * 150 + u * 96, c - s * 108 + u * 96], 13, 13, 30, GOLD, normal=m)
    for k in range(6):
        ball(w, c + s * (-70 + 28 * k) + u * (66 + 14 * (k % 2)) - m * 12 * (k % 3), 15, u, W.BLUE if k % 2 else RUBY, 14, 7)
    c, m, u, s = frame(2, 0, 0)                                  # a pantry
    w.part = "pantry"
    for j in (-1, 0, 1):
        w.rod([c - s * 150 + u * 88 * j - u * 30, c + s * 150 + u * 88 * j - u * 30], 60, 13, 50, GOLD, normal=u)
        for k in range(5):
            q = c + s * (-120 + 60 * k) + u * (88 * j - 22)
            turned(w, q, u, [(0, 19), (34, 21), (46, 13), (54, 14)], lambda t, f, k=k, j=j: (JADE, RUBY, JADE, GOLD, RUBY)[(k + j) % 5], 20, 18, 8)
    c, m, u, s = frame(4, 0, -20, 40)                            # a chair and a lamp
    w.part = "chair"
    box(w, c, s, m, u, (120, 100, 44), JADE, cut=((2, -1),))
    w.plate(c + m * 58 + u * 58, m, u, (112, 16, 110), JADE)
    for e in (-1, 1):
        w.plate(c + s * 70 * e + u * 26, s, m, (62, 16, 104), JADE)
    w.part = "lamp"
    w.rod([c + s * 132 - u * 20, c + s * 132 + u * 168], 12, 12, 40, GOLD, normal=m)
    turned(w, c + s * 132 + u * 158, u, [(0, 52), (64, 27)], lambda t, f: GOLD, 34, 34, 9)
    c, m, u, s = frame(5, 0, -30, 40)                            # a telly and a cat
    w.part = "telly"
    box(w, c + u * 40, s, m, u, (170, 80, 124), RUBY, cut=((1, -1),))
    for j in range(4):
        w.plate(c + u * (-4 + 30 * j) - m * 34, m, s, (24, 9, 128), JADE if j % 2 else GOLD)
    for e in (-1, 1):
        w.rod([c + u * 106, c + u * 176 + s * 56 * e], 9, 9, 34, W.BLUE, normal=m)
    c, m, u, s = frame(3, 0, -30)                                # and he has got one book
    w.part = "shelf"
    w.rod([c - s * 160 + u * 34, c + s * 150 - u * 6], 78, 16, 52, GOLD, normal=u)
    w.plate(c - s * 40 + u * 64, s, u, (80, 26, 74), RUBY)


def digger(w):
    """A man is allowed to put up a shelf."""
    c, m, u, s = frame(3, 118, -196, 60)
    w.part = "man"
    person(w, c, u, W.unit(-s + m * 0.6), JADE, W.BLUE, 2.0, ((0.8, 1.2), (0.7, 0.4)))
    w.part = "hammer"
    q = c - s * 78 + u * 178 + m * 30
    w.rod([q, q + u * 70 - s * 12], 12, 12, 30, W.BLUE, normal=m)
    w.plate(q + u * 84 - s * 14, u, s, (32, 28, 76), GOLD)


def flash(w):
    """It has just begun to show at one corner."""
    w.part = "opal"
    r = np.random.default_rng(9)
    crack = [(-0.62, 0.50), (-0.40, 0.34), (-0.30, 0.42), (-0.06, 0.16), (0.06, 0.24), (0.24, -0.02), (0.40, 0.02), (0.56, -0.24)]
    for (x0, y0), (x1, y1) in zip(crack, crack[1:]):
        for t in (0.17, 0.5, 0.83):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            wide = 0.30 * math.sin(math.pi * min(1, max(0, (x + 0.70) / 1.34))) + 0.05
            for j in range(-2, 3):
                p, o = spot(FACE, x + 0.62 * wide * j / 2.0, y + 0.78 * wide * j / 2.0, 478 + 7 * ((j + int(10 * x)) % 3))
                w.plate(p, W.unit(o + W.unit(r.normal(0, 1, 3)) * 0.12), W.unit(UP + X * r.uniform(-0.6, 0.6)), (46, 18, 46), (JADE, RUBY, GOLD)[int(r.integers(3))])


def build(w):
    digger(w)
    flash(w)
    things(w)
    rooms(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1040, tall=72, wide=78, hole=lambda d: min(angle(d, m) for m in ROOMS) < 0.325)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "hammer", "opal", "bed", "bath", "pantry", "shelf", "chair", "lamp", "telly", "digger", "round")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Zellige", "cytoplasm": ("Grain", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "WhipSpider", "element": "Space", "count": 4},
]
HIVES = []
