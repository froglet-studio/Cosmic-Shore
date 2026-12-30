"""The inside of a thundercloud, on moving day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "movingfurniture"
SEED = 1181
NAME = "Only Moving the Furniture"
DESCRIPTION = "The inside of a thundercloud. Everybody was told, when they were small, that it is only somebody moving the furniture. It is. The core is the foreman. He has a cap and a pencil, and he has been saying left a bit since the coast. There is a wardrobe on its way through and there is a piano on the stairs, and it is the piano that you can hear. It has got away from them twice. Every time it lands the lights flicker. Somebody a long way below is counting under a blanket, one, two, three, and working out how far away it is. Four miles. It is only the sideboard. There is a cup of tea at the end of this."
ORIGIN = {
    "maker": "warm air, going up, with a piano",
    "today": "a cell's weather comes from what lives in it; here they are getting paid by the hour",
    "needs": "soft walls that go off like flashbulbs, and large things coming the other way",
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

FACE = W.unit(Z + UP * 0.08)


def foreman(w):
    """To you. To you. To YOU."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.27 + UP * 0.14)
        ball(w, n * 476, 52, n, W.BLUE, 26, 14)
        w.plate(n * 534 + side * 14 - UP * 6, n, UP, (24, 14, 30), RUBY)
        w.rod([spot(FACE, e * x, y, 516)[0] for x, y in ((0.10, 0.26 + 0.04 * (e > 0)), (0.28, 0.36), (0.46, 0.30))], 30, 24, 40, JADE, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.08, 505)[0], 54, UP, RUBY, 28, 14)
    w.part = "tash"
    for e in (-1, 1):
        for a in range(2):
            for k in range(6):
                q, m = spot(FACE, e * (0.05 + 0.080 * k), -0.29 - 0.10 * a + 0.004 * k * k - 0.02 * k, 500 - 8 * a)
                w.plate(q, W.unit(m + UP * 0.15), W.unit(UP + np.cross(UP, m) * e * 0.35), (37, 30, 60 - 5 * k), JADE)
    w.part = "mouth"
    for k in range(-2, 3):
        for j in range(2):
            q, m = spot(FACE, 0.080 * k, -0.52 - 0.085 * j - 0.0 * k, 478)
            if j and abs(k) == 2:
                continue
            w.plate(q, m, UP, (37, 22, 38), RUBY)
    w.part = "cap"
    turned(w, UP * 300, UP, [(0, 372), (52, 402), (110, 396), (158, 300), (182, 90)], lambda t, q: GOLD, course=52, pane=60, thick=20)
    for a in range(3):
        for k in range(-4 + a, 5 - a):
            o = W.unit(FACE + side * 0.17 * k)
            w.plate(o * (430 + 54 * a) + UP * (322 - 18 * a), W.unit(UP + o * 0.3), o, (74, 16, 52), GOLD)
    w.part = "pencil"
    c = X * 452 + UP * 220 + Z * 160
    limb(w, [c - Z * 160 - UP * 30, c + Z * 110 + UP * 26], 16, RUBY, 34)
    limb(w, [c + Z * 112 + UP * 27, c + Z * 160 + UP * 37], 16, GOLD, 22, lambda t: 1.0 - 0.8 * t)
    w.part = "arm"
    for e in (-1, 1):                                           # left a bit
        a = W.unit(X * e * 0.95 + Z * 0.25 - UP * 0.32) * 500
        b = X * e * 660 + Z * 260 - UP * (60 if e < 0 else 230)
        h = (-X * 700 + Z * 480 + UP * 230) if e < 0 else (X * 450 + Z * 600 - UP * 120)
        limb(w, [a, b, h], 48, RUBY, 42, lambda t: 1.15 - 0.35 * t)
        go = W.unit(h - b)
        ball(w, h + go * 24, 47, go, GOLD, 26, 13)
        if e < 0:
            limb(w, [h + go * 50, h + go * 90 - X * 40, h + go * 110 - X * 100], 15, GOLD, 25)
        else:
            up = W.unit(UP - Z * 0.2)
            for k in range(4):                                  # and the list
                for i in range(3):
                    w.plate(h + up * (64 + 46 * k) + X * 50 * (i - 1) + Z * 40, W.unit(Z * -0.1 + Z * -1), up, (47, 12, 43), W.BLUE)
                w.plate(h + up * (64 + 46 * k) + X * -6 + Z * 26, -Z, X, (12, 9, 110 - 22 * (k % 3)), JADE)


def mover(w, c, look, team, trim, lift, size=2.0):
    """Mind your back."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "mover"
    limb(b, [p(-14, 0), p(2, 34), p(14, 60)], 26, team, 17, lambda t: 1.05 + 0.1 * t)
    ball(b, p(26, 88), 20, u, GOLD if team != GOLD else JADE, 13, 10)
    turned(b, p(26, 96), u, [(0, 23), (12, 22), (20, 6)], lambda t, q: trim, course=11, pane=13, thick=8)
    b.plate(p(50, 98), u, s, (18, 7, 28), trim)
    for e in (-1, 1):
        limb(b, [p(-14, -6, e * 15), p(20 * e, -46, e * 18), p(20 * e - 12, -88, e * 18)], 12, W.BLUE, 17)
        b.plate(p(20 * e - 2, -94, e * 18), u, f, (18, 12, 34), trim)
        limb(b, [p(12, 52, e * 28), p(40, 34 + 20 * lift, e * 36), p(70, 40 + 52 * lift, e * 30)], 9, team, 15)


def slab(w, c, n, u, size, many, team, trim):
    """A panel, with a moulding round it. They do not make them like this."""
    n, u = W.unit(n), W.unit(u)
    s = np.cross(u, n)
    a, b = size
    i, j = many
    for x in range(i):
        for y in range(j):
            edge = x in (0, i - 1) or y in (0, j - 1)
            w.plate(c + s * ((x + 0.5) / i - 0.5) * a + u * ((y + 0.5) / j - 0.5) * b, n, u, (a / i * 0.95, 18, b / j * 0.95), trim if edge else team)


def furniture(w):
    w.part = "piano"                                            # it has got away from them twice
    c = X * 640 + Z * 330 - UP * 520
    p, f, u, s = loose(c, UP * 0.86 + X * 0.45, Z * 0.75 - X * 0.55)
    slab(w, p(-54, 50), -f, u, (440, 330), (9, 7), RUBY, RUBY)
    slab(w, p(54, 118), f, u, (440, 190), (9, 4), RUBY, GOLD)
    slab(w, p(0, 218), u, f, (440, 124), (9, 2), RUBY, RUBY)
    for e in (-1, 1):
        slab(w, p(0, 50, 226 * e), s * e, u, (112, 330), (2, 7), RUBY, RUBY)
        w.rod([p(122, -10, 200 * e), p(122, -112, 200 * e)], 26, 26, 36, GOLD, normal=f, fill=0.95)
    for k in range(17):
        x = -200 + 25 * k
        w.plate(p(112, 6, x), u, f, (22, 15, 98), W.BLUE)
        if k % 7 not in (2, 6):
            w.plate(p(90, 24, x + 12), u, f, (13, 16, 54), JADE)
    w.part = "note"
    for k in range(7):                                          # that was a low G
        q = p(170 + 40 * k, 190 + 46 * k, 90 * math.sin(k * 1.9))
        if np.linalg.norm(q) > 1080 or np.linalg.norm(q) < 520:
            continue
        ball(w, q, 21, u, GOLD if k % 2 else JADE, 15, 9, tall=0.8)
        w.rod([q + s * 19, q + s * 19 + u * 84], 8, 8, 26, GOLD if k % 2 else JADE, normal=f, fill=0.94)
        w.plate(q + s * 36 + u * 74, f, W.unit(s - u * 0.6), (18, 9, 40), GOLD if k % 2 else JADE)
    w.part = "wardrobe"
    c = -X * 640 - Z * 520 + UP * 60
    p, f, u, s = loose(c, UP * 0.92 - X * 0.35, X * 0.8 + Z * 0.55)
    slab(w, p(-86, 0), -f, u, (330, 480), (6, 9), GOLD, GOLD)
    for e in (-1, 1):
        slab(w, p(0, 0, 168 * e), s * e, u, (174, 480), (3, 9), GOLD, GOLD)
        slab(w, p(0, 246 * e), u * e, s, (174, 330), (3, 6), GOLD, JADE)
    slab(w, p(90, 0, -84), f, u, (160, 470), (3, 9), GOLD, JADE)
    o = W.unit(f * 0.8 + s * 0.6)                               # this door never did shut
    slab(w, p(90, 0, 168) + o * 80, W.unit(np.cross(u, o)), u, (160, 470), (3, 9), GOLD, JADE)
    ball(w, p(112, 0, -22), 15, f, RUBY, 12, 8)
    w.part = "lamp"
    c = X * 520 - Z * 700 + UP * 260
    p, f, u, s = loose(c, UP * 0.75 + X * 0.5 + Z * 0.2, -Z)
    w.ring(p(0, -190), u, 62, 24, 20, 12, JADE, fill=0.94)
    w.rod([p(0, -180), p(0, 90)], 16, 16, 46, GOLD, normal=f, fill=0.95)
    turned(w, p(0, 70), u, [(0, 112), (60, 84), (120, 60)], lambda t, q: RUBY, course=31, pane=32, thick=12)
    w.part = "chair"
    c = -X * 500 + UP * 480 - Z * 560
    p, f, u, s = loose(c, UP * 0.5 - X * 0.8, Z * 0.9 + X * 0.3)
    slab(w, p(0, 0), u, f, (190, 170), (4, 4), JADE, JADE)
    slab(w, p(-88, 110), W.unit(f + u * 0.2), u, (190, 200), (4, 4), JADE, GOLD)
    for e in (-1, 1):
        ball(w, p(0, 54, 108 * e), 42, f, GOLD, 25, 12, tall=1.9)
        for x in (-1, 1):
            w.rod([p(72 * x, -18, 76 * e), p(80 * x, -86, 82 * e)], 18, 18, 32, RUBY, normal=f, fill=0.94)


def crew(w):
    mover(w, X * 380 + Z * 700 - UP * 480, W.unit(X * 0.9 - Z * 0.55), JADE, GOLD, 0.6)
    mover(w, X * 880 + Z * 40 - UP * 280, W.unit(-X * 0.7 + Z * 0.8), JADE, RUBY, 0.2, 1.7)
    mover(w, -X * 380 - Z * 790 - UP * 150, W.unit(-X * 0.9 + Z * 0.7), RUBY, JADE, 0.4)
    mover(w, -X * 820 - Z * 170 - UP * 230, W.unit(X * 0.5 - Z * 0.9), RUBY, GOLD, 0.8)


def cloud(w):
    """Somebody is going to have to hoover."""
    w.part = "puff"
    for k, d in enumerate(W.fibonacci(88)):
        r = 96 + 40 * math.sin(k * 2.3)
        if any(float(d @ b) > 0.955 for b in BOLTS) or d[1] < -0.86 or d @ Z > 0.90 or d @ W.unit(-X * 0.25 - Z * 0.95 + UP * 0.22) > 0.95:
            continue
        ball(w, d * (1056 - 0.35 * r), r, -d, W.BLUE if k % 9 else JADE, 58, 17, skip=lambda q, d=d: float(q @ d) > 0.25)
    w.part = "bolt"
    for k, d in enumerate(BOLTS):                               # there it goes
        t = W.unit(np.cross(UP, d))
        q = d * 1080 + UP * 60
        for j in range(8):
            s = 1 if j % 2 else -0.55
            nx = q - UP * 100 + t * 74 * s - d * 10
            m = (q + nx) / 2
            if np.linalg.norm(m) < 1120 and np.linalg.norm(nx) < 1140:
                w.plate(m, W.unit(d), nx - q, (46 - 4.5 * j, 26, float(np.linalg.norm(nx - q)) * 1.0), GOLD)
            q = nx
    w.part = "rain"
    for k in range(70):
        d = at(-0.62 - 0.55 * ((k * 0.618) % 1), k * 2.4)
        r = 700 + 330 * ((k * 0.377) % 1)
        w.plate(d * r, np.cross(UP, d) + d * 0.01, UP + X * 0.12, (9, 9, 66), JADE)


BOLTS = [at(la, lo) for la, lo in ((0.42, 0.35), (0.46, 2.75), (0.40, 4.15), (0.36, 5.35))]


def build(w):
    foreman(w)
    furniture(w)
    crew(w)
    cloud(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.15 and d[1] > -0.62 else (RUBY if d[1] < -0.30 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.5:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.75, 0.05)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ Z < 0.85:
            w.sow(d * 900, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "tash", "mouth", "cap", "pencil", "arm", "piano", "wardrobe", "lamp", "chair", "mover", "note", "bolt", "puff", "rain")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 - X * 160 + UP * 160, UP * 10, UP, 112),
    "foreman": eye(FACE * 1020 + UP * 30, UP * 20, UP, 90),
    "piano": eye(X * 130 + Z * 860 - UP * 170, X * 640 + Z * 300 - UP * 460, UP, 96),
    "wardrobe": eye(-X * 170 - Z * 950 + UP * 190, -X * 660 - Z * 480 + UP * 60, UP, 92),
    "lamp": eye(-X * 60 - Z * 830 + UP * 100, X * 520 - Z * 700 + UP * 260, UP, 96),
    "bolt": eye(X * 330 + Z * 720 + UP * 330, BOLTS[0] * 1080 - UP * 160, UP, 100),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Puzzle", "cytoplasm": ("Ring", "clumps"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Swift", "Space"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
