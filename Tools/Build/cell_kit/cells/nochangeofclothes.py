"""A telephone box on a wet night, with a superhero stuck half way through changing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "nochangeofclothes"
SEED = 1231
NAME = "There Is Somebody in Here"
DESCRIPTION = "A telephone box, in the rain, on the corner by the bank. The bank is being robbed. The core is the telephone, and it has been ringing since he came in. He has done this a thousand times. You go in as one person and you come out as the other. But they were bigger, before, and he has got one arm in the cape and one leg in the good trousers, and the door opens inwards. There is a lady outside with a shilling. She has knocked. She can see that somebody is in there, and what appears to be a boot against the glass, and she has a very low opinion of the pair of them. It is his mother on the telephone. He is going to have to answer that."
ORIGIN = {
    "maker": "a corner, a coin slot, and a great deal of weather",
    "today": "one thing goes into a cell and another comes out; it does need a certain amount of room",
    "needs": "glass on every side with the night behind it, a cord to follow, and one tangled hero",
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

FACE = W.unit(Z + UP * 0.04)


def phone(w):
    """Ring ring. Ring ring."""
    side = np.cross(UP, FACE)
    w.part = "dial"
    m = W.unit(FACE - UP * 0.16)
    a = W.unit(np.cross(UP, m))
    b = np.cross(m, a)
    for r, team in ((30, RUBY), (74, RUBY)):
        many = int(math.tau * r / 40)
        for k in range(many):
            g = math.tau * k / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(m * 500 + o * r, m, o, (math.tau * r / many * 0.92, 22, 41), team)
    for k in range(10):                                         # ten holes
        g = math.pi * 0.36 + math.tau * 0.84 * k / 9
        o = a * math.cos(g) + b * math.sin(g)
        c = m * 500 + o * 158
        w.ring(c, m, 41, 18, 20, 11, GOLD, fill=0.94)
        w.plate(c - m * 14, m, o, (30, 10, 30), W.BLUE)
    w.ring(m * 492, m, 232, 34, 30, 44, GOLD, fill=0.95)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.32 + UP * 0.55)
        c = n * 484
        for j, (r, team) in enumerate(((22, RUBY), (54, W.BLUE))):
            many = (5, 12)[j]
            for k in range(many):
                g = math.tau * k / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                o = W.unit(o - n * float(o @ n))
                w.plate(c + n * (18 - 7 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 31), team)
    w.part = "handset"                                          # hopping
    pts = [X * 500 * math.sin(t) + UP * (560 + 150 * math.cos(t)) + Z * 60 for t in np.linspace(-1.05, 1.05, 11)]
    limb(w, pts, 52, JADE, 44, lambda t: 1.0 + 0.12 * math.cos(math.tau * t))
    for e in (-1, 1):
        c = pts[0 if e < 0 else -1]
        turned(w, c + UP * 20, -UP, [(0, 78), (40, 106), (92, 112), (104, 60)], lambda t, q: JADE if t < 0.6 else GOLD, course=36, pane=38, thick=14)
    w.part = "ringing"
    for e in (-1, 1):
        for j in range(3):
            for k in range(-3, 4):
                g = 0.13 * k
                o = X * e * math.cos(g) + UP * math.sin(g)
                q = UP * 600 + o * (640 + 72 * j) + Z * 40
                if np.linalg.norm(q) < 1090:
                    w.plate(q, o, UP * math.cos(g) - X * e * math.sin(g), (20, 14, 78), RUBY)
    w.part = "cord"
    last = None
    for k in range(150):
        t = k / 149
        ctr = at(-0.16 + 0.34 * math.sin(5.2 * t), 3.35 + 2.55 * t) * 780
        h = math.tau * 17 * t
        rad = W.unit(ctr)
        q = ctr + rad * 44 * math.cos(h) + UP * 44 * math.sin(h)
        if last is not None:
            w.plate((q + last) / 2, rad, q - last, (15, 15, float(np.linalg.norm(q - last)) * 0.93), JADE)
        last = q


def hero(w):
    """Nearly. No. Nearly."""
    c = X * 560 + Z * 560 - UP * 240
    p, f, u, s = loose(c, UP * 0.85 - X * 0.52, -X * 0.35 + Z * 0.80)
    b = Big(w, c, 2.2)
    w.part = "hero"
    limb(b, [p(0, -10), p(6, 26), p(10, 58)], 28, RUBY, 14, lambda t: 0.86 + 0.42 * t)
    ball(b, p(16, 92), 22, u, GOLD, 12, 10)
    for k in range(5):
        b.plate(p(16 - 5, 116, 10 * (k - 2)), W.unit(u + s * 0.25 * (k - 2)), f, (10, 10, 36), W.BLUE)
    for e in (-1, 1):
        b.plate(p(37, 96, 9 * e), f, s, (15, 7, 11), JADE)      # he did get the mask on
    A = ((0, 1), (1, 1), (2, 1), (1, 0), (1, -1))
    for x, y in A:
        b.plate(p(40, 44 + 11 * y, 11 * (x - 1)), f, u, (10, 6, 10), GOLD)
    limb(b, [p(8, 54, 32), p(30, 84, 62), p(12, 128, 70)], 11, RUBY, 15)
    limb(b, [p(8, 54, -32), p(-6, 30, -62), p(26, 10, -74)], 11, W.BLUE, 15)
    limb(b, [p(0, -26, 14), p(46, -30, 26), p(92, -12, 30)], 14, RUBY, 17)      # against the glass
    b.plate(p(104, -6, 30), f, u, (22, 16, 40), GOLD)
    limb(b, [p(0, -26, -14), p(-4, -66, -18), p(-14, -104, -18)], 14, W.BLUE, 17)
    b.plate(p(-4, -112, -18), u, f, (20, 14, 38), JADE)
    w.part = "trousers"
    limb(b, [p(-14, -66, 6), p(-30, -92, 22), p(-24, -118, 44)], 18, JADE, 16, lambda t: 0.9 + 0.3 * t)
    w.part = "cape"
    for i in range(9):
        for j in range(8):
            q = p(-34 - 5 * j - 9 * math.sin(i * 1.4 + 0.5 * j), 62 - 19 * j, 15 * (i - 2.4) * (1 + 0.05 * j) + 26)
            b.plate(q, W.unit(-f + s * 0.45 * math.cos(i * 1.4 + 0.5 * j)), u, (15, 5, 18), JADE if (i + j) % 7 else GOLD)


def kiosk(w):
    """In case of emergency."""
    w.part = "pane"
    n = 24
    for k in range(n):
        lo = math.tau * k / n
        o = X * math.cos(lo) + Z * math.sin(lo)
        pillar = k % 6 == 3
        w.rod([at(la, lo) * (1080 if not pillar else 1070) for la in np.linspace(-1.0, 0.86, 26)], 60 if pillar else 24, 22 if pillar else 18, 78, RUBY, normal=lambda q: W.unit(q), fill=0.96)
    for la in (-1.0, -0.72, -0.44, -0.16, 0.12, 0.40, 0.66):
        w.ring(UP * 1080 * math.sin(la), UP, 1080 * math.cos(la), 24, 16, int(math.tau * 1080 * math.cos(la) / 74), RUBY, fill=0.96)
    w.part = "roof"
    for a in range(6):
        la = 0.92 + 0.115 * a
        many = max(6, int(math.tau * 1085 * math.cos(la) / 110))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            w.plate(d * 1088, d, UP - d * d[1], (math.tau * 1085 * math.cos(la) / many * 0.95, 26 if a == 1 else 11, 116), GOLD if a == 1 else RUBY)
    w.part = "base"
    for a in range(6):
        la = -1.06 - 0.10 * a
        many = max(5, int(math.tau * 1085 * math.cos(la) / 104))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            w.plate(d * 1088, d, UP - d * d[1], (math.tau * 1085 * math.cos(la) / many * 0.95, 26, 100), W.BLUE)
    w.part = "rain"
    for k in range(260):
        d = at(0.85 - 1.6 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        w.plate(d * 1142, d, UP * 0.96 + X * 0.28, (8, 8, 62 + 40 * ((k * 0.31) % 1)), JADE if k % 4 == 0 else W.BLUE)
    w.part = "book"                                             # somebody has had the page with the pizzas
    p, f, u, s = loose(X * 640 - Z * 460 + UP * 40, UP, -X * 0.8 + Z * 0.6)
    for e in (-1, 1):
        for i in range(3):
            for j in range(4):
                w.plate(p(-20 + 8 * i, 58 * (j - 1.5), e * (34 + 58 * i)), W.unit(f + s * e * -0.25), u, (55, 15, 55), W.BLUE if (i + j) % 2 else GOLD)
    w.part = "coins"
    p, f, u, s = loose(-X * 620 - Z * 470 + UP * 60, UP, X * 0.8 + Z * 0.6)
    box(w, p(0, 0), f, s, u, (110, 200, 290), JADE)
    for k in range(3):
        w.plate(p(66, 90, 56 * (k - 1)), f, u, (30, 12, 48), GOLD)
    for k in range(4):
        w.plate(p(66, -74, 38 * (k - 1.5)), f, u, (34, 12, 60), RUBY)


def lady(w):
    """She has knocked."""
    c = -X * 700 + Z * 760 - UP * 130
    p, f, u, s = loose(c, UP, X * 0.62 - Z * 0.72)
    b = Big(w, c, 1.9)
    w.part = "lady"
    turned(b, p(0, -86), u, [(0, 40), (50, 36), (96, 30), (134, 28), (146, 14)], lambda t, q: JADE, course=20, pane=19, thick=9)
    ball(b, p(4, 84), 21, u, GOLD, 12, 9)
    turned(b, p(0, 94), u, [(0, 32), (6, 30), (8, 22), (24, 18), (30, 6)], lambda t, q: RUBY, course=11, pane=14, thick=7)
    for e in (-1, 1):
        b.plate(p(24, 86, 9 * e), f, u, (9, 6, 6), W.BLUE)
    b.plate(p(24, 72), f, s, (6, 6, 15), RUBY)
    limb(b, [p(4, 44, 26), p(34, 50, 34), p(56, 74, 22)], 9, JADE, 14)
    ball(b, p(60, 82, 20), 9, u, GOLD, 9, 6)
    limb(b, [p(4, 44, -26), p(20, 24, -36), p(34, 40, -34)], 9, JADE, 14)
    w.part = "umbrella"
    q = p(34, 40, -34)
    b.rod([q - u * 34, q + u * 96], 6, 6, 22, GOLD, normal=f, fill=0.95)
    t = p(34, 140, -30)
    for k in range(12):
        g = math.tau * k / 12
        o = f * math.cos(g) + s * math.sin(g)
        for j in range(3):
            th = 0.30 + 0.42 * j
            b.plate(t - u * 74 * 1.9 + (u * math.cos(th) + o * math.sin(th)) * 74 * 1.9, W.unit(u * math.cos(th) + o * math.sin(th)), W.unit(o * math.cos(th) - u * math.sin(th)), (math.tau * 74 * math.sin(th) / 12 * 0.95, 6, 30), RUBY if k % 2 else GOLD)


def build(w):
    phone(w)
    hero(w)
    lady(w)
    kiosk(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.58)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1040, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dial", "eye", "handset", "hero", "trousers", "cape", "lady", "umbrella", "coins", "book", "cord", "ringing", "roof", "base", "pane", "rain")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 - X * 60 + UP * 90, UP * 20, UP, 114),
    "phone": eye(FACE * 960 + UP * 40, UP * 70, UP, 94),
    "hero": eye(-X * 40 + Z * 880 - UP * 100, X * 560 + Z * 520 - UP * 220, UP, 96),
    "lady": eye(X * 60 + Z * 800 - UP * 40, -X * 700 + Z * 700 - UP * 80, UP, 92),
    "cord": eye(-X * 160 - Z * 900 + UP * 60, X * 500 - Z * 560 + UP * 20, UP, 104),
    "out": eye(-Z * 560 + UP * 330 + X * 100, -Z * 1100 - X * 300 + UP * 100, UP, 104),
}
PARTS = {"nucleus": "Knot", "membrane": "Itisforyou", "cytoplasm": ("Linen", "clumps"), "sky": "Phonographs"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Silkmoth", "Space"), ("Isopod", "Mass"), ("Olm", "Time"))]
HIVES = []
