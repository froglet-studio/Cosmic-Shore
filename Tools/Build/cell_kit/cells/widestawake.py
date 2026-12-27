"""A cave full of sleeping bats at ten past one in the afternoon, and one who is not."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "widestawake"
SEED = 1153
NAME = "Is Anybody Else Awake"
DESCRIPTION = "The roof of a cave, at ten past one in the afternoon. Everybody is asleep. They have all dropped off, in rows, with their feet up, and one of them snores. The core is the one who is not. She has tried it with her wings in and with her wings out. She has counted moths. She has thought of a thing that she said to somebody in August. There is a crack in the roof, and a stripe of sun comes in at it and goes across the floor an inch at a time, and she has been watching that. If she goes off now she can still have five hours. She has asked, very quietly, whether anybody else is awake. It went all the way round the cave and came back."
ORIGIN = {
    "maker": "forty bats, and rain, working at a roof for a very long time",
    "today": "a cell rests with everything in it still running; so does she",
    "needs": "a roof of sleepers in rows, stone hanging down between them, and one bar of sun to fly along",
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
CRACK = W.unit(UP * 0.72 + X * 0.60 - Z * 0.20)
SPOT = X * 330 + Z * 640 - UP * 700


def awake(w):
    """The right way up, for her."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.36 - UP * 0.16)
        c = n * 486
        for j, (r, team) in enumerate(((20, RUBY), (52, JADE), (84, JADE), (114, RUBY))):
            many = (5, 11, 17, 22)[j]
            for k in range(many):
                g = math.tau * (k + 0.5 * (j % 2)) / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (28 - 8 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 28), team)
        w.rod([spot(FACE, e * x, y, 508)[0] for x, y in ((0.18, -0.55), (0.36, -0.60), (0.54, -0.52))], 30, 24, 42, RUBY, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "nose"                                             # leaf pattern, much admired
    for k, (y, h) in enumerate(((0.06, 60), (0.16, 100), (0.26, 74))):
        for x in (-1, 1):
            q, m = spot(FACE, x * h * 0.00055, y, 504)
            w.plate(q, m, UP, (h * 0.55, 32, 44), RUBY)
    w.part = "mouth"
    for k in range(-3, 4):
        q, m = spot(FACE, 0.075 * k, 0.42 - 0.012 * k * k, 480)
        w.plate(q, m, UP, (37, 22, 24), RUBY)
    for e in (-1, 1):
        q, m = spot(FACE, e * 0.13, 0.345, 486)
        w.plate(q, m, UP, (18, 20, 34), JADE)
    w.part = "ear"                                              # they point down, where the sound is
    for e in (-1, 1):
        d = W.unit(side * e * 0.62 - UP * 0.78 + FACE * 0.10)
        o = W.unit(-UP + side * e * 0.50)
        t = W.unit(np.cross(FACE, o))
        for j in range(6):
            h = 118 * (1 - (j / 6.3) ** 1.7)
            for x in (-1, 0, 1):
                w.plate(d * 452 + o * (30 + 52 * j) + t * h * 0.66 * x + FACE * 18 * abs(x), W.unit(FACE - t * x * 0.4), o, (h * 0.62, 21, 49), RUBY if x == 0 and j < 5 else GOLD)
    w.part = "foot"
    for e in (-1, 1):
        a = UP * 470 + X * e * 120
        limb(w, [a, UP * 700 + X * e * 128, UP * 900 + X * e * 120], 34, GOLD, 40)
        for k in (-1, 0, 1):
            limb(w, [UP * 890 + X * (e * 120 + 34 * k), UP * 975 + X * (e * 120 + 48 * k) + Z * 30, UP * 1000 + X * (e * 120 + 48 * k) - Z * 36], 14, RUBY, 27)
    w.part = "wing"                                             # in. No, out
    for e in (-1, 1):
        a = W.unit(X * e * 0.96 + UP * 0.20 - Z * 0.10) * 500
        b = X * e * 760 + UP * 430 - Z * 160
        tip = [X * e * (900 - 90 * k) - UP * (60 + 235 * k - 26 * k * k) - Z * (190 + 60 * k) for k in range(4)]
        limb(w, [a, b], 34, GOLD, 42, lambda t: 1.1 - 0.3 * t)
        for q in tip:
            limb(w, [b, q], 20, GOLD, 44, lambda t: 1.0 - 0.5 * t)
        for p0, p1 in zip([a] + tip[::-1], tip[::-1] + [None]):
            if p1 is None:
                continue
            for i in range(1, 9):                               # skin between the fingers
                t0 = (i + 0.3) / 9
                m = b + ((p0 + p1) / 2 - b) * t0
                across = (p1 - p0) * t0
                n = W.unit(np.cross(p0 - b, p1 - b))
                wide = float(np.linalg.norm(across)) - 34
                many = max(1, int(round(wide / 74)))
                for j in range(many):
                    w.plate(m + across * ((j + 0.5) / many - 0.5) * 0.9, n, across, (float(np.linalg.norm((p0 + p1) / 2 - b)) / 9 * 0.92, 11, max(20, wide / many * 0.92)), RUBY)


def sun(w):
    """Ten past one."""
    w.part = "sun"
    side = W.unit(np.cross(UP, CRACK))
    top = CRACK * 1080
    go = W.unit(SPOT - top)
    long = float(np.linalg.norm(SPOT - top))
    n = int(long / 88)
    for k in range(n):
        q = top + go * (k + 0.5) * long / n
        s = 0.55 + 0.6 * k / n
        for e in (-1, 1):
            for j in range(2):
                w.plate(q + side * e * (54 + 62 * j) * s + np.cross(go, side) * 20 * (j - 0.5) * s, np.cross(go, side), go, (10, 9, 74), GOLD)
    for i in range(-3, 4):                                      # and where it has got to
        for j in range(-1, 2):
            if abs(i) + abs(j) < 4:
                w.plate(SPOT + X * 74 * i + Z * 74 * j - UP * 6, UP, Z, (68, 14, 68), GOLD)
    w.part = "crack"
    v = np.cross(CRACK, side)
    for k in range(-5, 6):
        for e in (-1, 1):
            q = W.unit(CRACK + side * 0.075 * k + v * (e * (0.10 - 0.012 * abs(k)) + 0.03 * math.sin(k * 2.1))) * 1086
            w.plate(q, W.unit(q), W.unit(v + side * 0.4 * math.sin(k * 1.7)), (74, 40, 40), GOLD)


def bat(w, c, team, size=1.25):
    """Dropped off."""
    p, f, u, s = loose(c, -UP, W.unit(-c * np.array([1, 0, 1]) + X * 0.01))
    b = Big(w, c, size)
    w.part = "bat"
    limb(b, [p(0, -40), p(0, 0), p(0, 34)], 22, team, 17, lambda t: 0.75 + 0.35 * t)
    ball(b, p(4, 62), 17, u, team, 12, 9)
    for e in (-1, 1):
        b.plate(p(2, 84, e * 11), f, W.unit(u + s * e * 0.3), (12, 7, 22), RUBY if team != RUBY else GOLD)
        b.rod([p(0, -44, e * 8), p(0, -66, e * 8)], 6, 6, 20, RUBY if team != RUBY else GOLD, normal=f, fill=0.92)
        for j in range(3):                                      # wrapped up
            b.plate(p(14 - 7 * j, 6 - 10 * j, e * (15 + 9 * j)), W.unit(f * (1 - 0.3 * j) + s * e * (0.3 + 0.35 * j)), W.unit(u + s * e * 0.12), (18, 8, 74 - 10 * j), team)


def roost(w):
    for i, (la, many) in enumerate(((0.92, 9), (0.60, 14), (0.28, 18))):
        for j in range(many):
            lo = math.tau * (j + 0.5 * (i % 2)) / many
            d = at(la, lo)
            if d @ CRACK > 0.86 or (la < 0.5 and d @ Z > 0.72):
                continue
            bat(w, d * 945 - UP * 24, JADE, 1.35)


def stone(w):
    """An inch in a hundred years. It is not in any hurry."""
    for k in range(46):
        la = 0.98 - 0.76 * ((k * 0.7549) % 1)
        d = at(la, math.tau * k * 0.5698)
        if d @ CRACK > 0.86 or d @ Z > 0.86 or abs(d[0]) < 0.30 and d[1] > 0.8:
            continue
        w.part = "drip"
        a = d * 1100
        long = 130 + 210 * ((k * 0.377) % 1)
        n = int(long / 46)
        for j in range(n):
            r = 46 * (1 - j / n) ** 0.8 + 9
            w.ring(a - UP * (30 + 46 * j), UP, r, 44, 12, max(4, int(r / 7)), W.BLUE if j < n - 1 else GOLD, fill=0.94)
    for k in range(30):
        d = at(-0.62 - 0.42 * ((k * 0.7549) % 1), math.tau * k * 0.5698 + 0.6)
        if abs(float(d @ W.unit(SPOT))) > 0.93:
            continue
        w.part = "stump"
        a = d * 1090
        n = 3 + int(5 * ((k * 0.377) % 1))
        for j in range(n):
            r = 66 * (1 - j / n) ** 0.7 + 14
            w.ring(a + UP * (24 + 46 * j), UP, r, 44, 12, max(5, int(r / 7)), W.BLUE if j % 3 else RUBY, fill=0.94)
    w.part = "pool"                                             # plink
    for k, (la, lo, r) in enumerate(((-0.94, 3.5, 150), (-0.80, 5.1, 120), (-1.12, 1.0, 130))):
        c = at(la, lo) * 1010
        for ring in range(4):
            many = max(1, int(math.tau * r * ring / 4 / 46))
            for j in range(many):
                g = math.tau * j / many
                w.plate(c + (X * math.cos(g) + Z * math.sin(g)) * r * ring / 4, UP, X * math.cos(g) + Z * math.sin(g), (max(24, math.tau * r * ring / 4 / many * 0.9), 10, r / 4 * 0.9), JADE)


def fur(d):
    if d @ FACE < -0.10:
        return JADE if d @ FACE > -0.45 else None
    return W.BLUE if d @ FACE > 0.97 else GOLD                  # a pale nose


def build(w):
    awake(w)
    sun(w)
    roost(w)
    stone(w)
    wall(w, hole=lambda d: abs(float(d @ np.cross(CRACK, W.unit(np.cross(UP, CRACK))))) < 0.085 and abs(float(d @ W.unit(np.cross(UP, CRACK)))) < 0.40 and d @ CRACK > 0.8)
    w.part = "floor"
    floor(w, UP, FLOOR, fur)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < -0.1 and d[1] > -0.8:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.10, -0.24)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "ear", "foot", "wing", "crack", "bat", "sun", "drip", "stump", "pool")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 - X * 230 + UP * 110, UP * 20, UP, 112),
    "her": eye(FACE * 1030, UP * 0, UP, 92),
    "sun": eye(-X * 240 + Z * 880 - UP * 300, X * 420 + Z * 340 + UP * 120, UP, 104),
    "bats": eye(-X * 640 - Z * 620 + UP * 60, at(0.60, 4.9) * 940, UP, 104),
    "pool": eye(-X * 300 - Z * 690 - UP * 300, at(-0.94, 3.5) * 1000, UP, 100),
    "back": eye(-Z * 890 + X * 230 + UP * 60, UP * 30, UP, 108),
}
PARTS = {"nucleus": "Batroost", "membrane": "Bats", "cytoplasm": ("Midnight", "streams"), "sky": "Icecave"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Charge"), ("Firefly", "Time"), ("Olm", "Space"), ("Isopod", "Mass"))]
HIVES = []
