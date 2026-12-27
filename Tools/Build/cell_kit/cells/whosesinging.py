"""The bottom of a dwarf mine, a minute before knocking off, with a difficulty about the song."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "whosesinging"
SEED = 1229
NAME = "Whose Turn Is It to Sing"
DESCRIPTION = "The bottom of a mine, at a minute to five. The core is the head dwarf. There are six more, round the walls, and they have found a great many diamonds, which is a nuisance, because it is coal that they are after. At five o'clock they put it all in the truck and go home up the hill in a line, singing. They only know the one song. They have sung it twice a day since they were ninety. Nobody will say so, but none of them can stand it any more. The head dwarf has looked at the watch. He has breathed in. All round the mine there is a very small sound, of six people pretending to look for a boot."
ORIGIN = {
    "maker": "a hill with something shiny in it, and seven brothers",
    "today": "a cell repeats itself to keep going; so do they, and they would like a word with somebody",
    "needs": "a dark round working, six lamps, and stones in the wall as big as the truck",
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


def head(w):
    """Five. Four. Three."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.30 + UP * 0.20)
        c = n * 486
        for j, (r, team) in enumerate(((22, RUBY), (56, W.BLUE))):
            many = (5, 12)[j]
            for k in range(many):
                g = math.tau * k / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (20 - 7 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 32), team)
        w.rod([spot(FACE, e * x, y, 516)[0] for x, y in ((0.10, 0.36), (0.28, 0.46), (0.48, 0.38))], 46, 34, 40, JADE, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.04, 530)[0], 74, UP, RUBY, 34, 16)
    w.part = "mouth"                                            # he has breathed in
    q0, m0 = spot(FACE, 0, -0.40, 560)
    for r in (22, 54):
        many = max(6, int(math.tau * r / 30))
        for k in range(many):
            g = math.tau * k / many
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(q0 + o * r + m0 * 20, m0, o, (math.tau * r / many * 0.9, 24, 30), RUBY)
    w.part = "beard"
    for a in range(9):
        for k in range(-8, 9):
            x = 0.105 * k
            y = -0.24 - 0.105 * a - 0.0 * abs(k)
            if abs(x) > 0.86 - 0.066 * a or (a < 4 and abs(x) < 0.17) or (a == 0 and abs(k) < 4):
                continue
            t = W.unit(FACE * math.sqrt(max(0.02, 1 - x * x)) + side * x)
            q = t * (500 - 10 * a) + UP * (500 * y)
            if np.linalg.norm(q) < 492:
                q = W.unit(q) * 492
            w.plate(q, W.unit(t + UP * 0.12), W.unit(UP + side * 0.02 * k), (47, 26 + 8 * ((k + a) % 2), 58), JADE)
    for k in range(-3, 4):                                      # and it goes on for some time
        pts = [FACE * 510 - UP * (430 + 90 * t) + side * (54 * k * (1 - 0.18 * t)) + FACE * 34 * math.sin(2 * t + k) for t in np.linspace(0, 3.4, 8)]
        w.rod(pts, 44, 26, 58, JADE, normal=FACE, fill=0.94)
    w.part = "helmet"
    turned(w, UP * 262, UP, [(0, 442), (26, 452), (60, 410), (130, 380), (210, 300), (262, 160), (276, 30)], lambda t, q: GOLD, course=54, pane=62, thick=20)
    q, m = spot(FACE, 0, 0.80, 560)
    for j, r in enumerate((18, 48, 76)):
        many = (5, 11, 17)[j]
        for k in range(many):
            g = math.tau * k / many
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(q + FACE * (30 + 10 * j) + o * r, W.unit(FACE - o * 0.3 * j), o, (math.tau * r / many * 0.9, 16, 28), W.BLUE if j < 2 else RUBY)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.96 - UP * 0.24 + Z * 0.08) * 500
        p1 = X * e * 690 - UP * (260 if e > 0 else 330) + Z * 180
        h = X * 540 - UP * 60 + Z * 560 if e > 0 else -X * 420 - UP * 420 + Z * 560
        limb(w, [s, p1, h], 54, RUBY, 42, lambda t: 1.12 - 0.25 * t)
        ball(w, h + W.unit(h - p1) * 30, 52, UP, GOLD, 28, 14)
    c = X * 450 + UP * 10 + Z * 640
    n = W.unit(Z * 0.3 - X * 0.1 + UP * 0.2 + Z)
    t = W.unit(np.cross(UP, n))
    v = np.cross(n, t)
    for j, r in enumerate((24, 62)):                            # a minute to
        many = (6, 14)[j]
        for k in range(many):
            g = math.tau * k / many
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(c + UP * 60 + o * r, n, o, (math.tau * r / many * 0.9, 16, 36), W.BLUE)
    w.ring(c + UP * 60, n, 94, 28, 24, 20, GOLD, fill=0.94)
    w.plate(c + UP * 88 + n * 18, n, v, (12, 12, 52), RUBY)
    w.plate(c + UP * 74 - t * 15 + n * 18, n, W.unit(t * 0.9 - v * 0.5), (12, 12, 34), RUBY)


def dwarf(w, c, look, team, trim, swing, size=1.75):
    """Not looking at anybody."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "dwarf"
    limb(b, [p(0, -10), p(4, 26), p(4, 48)], 31, team, 16, lambda t: 1.15 - 0.2 * t)
    ball(b, p(8, 76), 24, u, GOLD if team != GOLD else W.BLUE, 13, 10)
    turned(b, p(6, 86), u, [(0, 31), (8, 27), (20, 20), (30, 6)], lambda t, q: trim, course=12, pane=15, thick=8)
    for k in range(-2, 3):
        b.plate(p(32 - 2 * abs(k), 48 + 5 * abs(k), 10 * k), W.unit(f + s * 0.2 * k), u, (10, 9, 46 - 7 * abs(k)), W.BLUE if trim != W.BLUE else JADE)
    b.plate(p(36, 78), f, u, (11, 10, 11), RUBY if team != RUBY else JADE)
    b.plate(p(31, 104), f, u, (13, 8, 13), W.BLUE)
    for e in (-1, 1):
        limb(b, [p(0, -34, 14 * e), p(2, -66, 16 * e)], 13, W.BLUE, 16)
        b.plate(p(10, -78, 16 * e), u, f, (20, 14, 38), trim)
        limb(b, [p(6, 40, 30 * e), p(36, 44 + 20 * swing, 36 * e), p(52, 56 + 50 * swing, 10 * e)], 10, team, 15)
    hx = W.unit(u * (0.9 * swing + 0.1) + f * (1 - swing * 0.6))
    a = p(52, 56 + 50 * swing)
    b.rod([a - hx * 40, a + hx * 110], 8, 8, 24, GOLD, normal=s, fill=0.95)
    for z in (-1, 1):
        g = W.unit(np.cross(s, hx))
        b.rod([a + hx * 104, a + hx * 108 + g * 42 * z, a + hx * 92 + g * 84 * z], 13, 9, 24, trim, normal=s, fill=0.94)


def gem(w, c, n, r, team):
    """That is a nuisance."""
    n = W.unit(n)
    u, v = W.tangent_pair(n)
    w.part = "gem"
    for (h0, r0), (h1, r1) in (((-0.1, 1.0), (0.42, 0.62)), ((-0.75, 0.25), (-0.1, 1.0))):
        for k in range(8):
            g = math.tau * (k + 0.5) / 8
            o = u * math.cos(g) + v * math.sin(g)
            lo, hi = o * r * r0 + n * r * h0, o * r * r1 + n * r * h1
            w.plate(c + (lo + hi) / 2, W.unit(np.cross(np.cross(hi - lo, o), hi - lo) * (1 if (np.cross(np.cross(hi - lo, o), hi - lo) @ o) > 0 else -1)), hi - lo, (r * (r0 + r1) * 0.39 * 0.96, 12, float(np.linalg.norm(hi - lo)) * 0.92), team)
    for k in range(4):
        g = math.tau * k / 4
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(c + n * r * 0.44 + o * r * 0.27, n, o, (r * 0.44, 11, r * 0.46), team)


def mine(w):
    for k in range(6):
        lo = math.pi / 2 + 0.92 + (math.tau - 1.84) * k / 5
        d = at(-0.36 + 0.10 * (k % 2), lo)
        dwarf(w, d * 900, W.unit(d * np.array([1, 0, 1])) + np.cross(UP, d) * (0.5 if k % 2 else -0.4), (RUBY, JADE, GOLD)[k % 3], (GOLD, RUBY, JADE)[k % 3], (0.9, 0.2, 0.6)[k % 3])
        w.part = "ledge"
        o = W.unit(d * np.array([1, 0, 1]))
        t = np.cross(UP, o)
        for i in range(-2, 3):
            for j in range(-1, 2):
                q = d * 900 - UP * 168 + t * 84 * i + o * 74 * j
                w.plate(q, UP, o, (80, 26, 70), W.BLUE)
    for k in range(34):
        d = at(1.05 - 1.55 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        if d @ Z > 0.88:
            continue
        gem(w, d * 1055, -d + W.tangent_pair(d)[0] * 0.3 * math.sin(k), 46 + 34 * ((k * 0.377) % 1), (JADE, RUBY, GOLD)[k % 3] if k % 5 else JADE)
    w.part = "prop"
    for k in range(5):
        lo = math.tau * (k + 0.75) / 5
        a, b = at(-0.70, lo) * 1040, at(0.86, lo) * 1040
        pts = [at(la, lo) * 1062 for la in np.linspace(-0.78, 1.0, 22)]
        w.rod(pts, 50, 38, 88, GOLD, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "truck"
    c = -X * 330 - UP * 660 + Z * 560
    p, f, u, s = loose(c, UP, X + Z * 0.15)
    box(w, c, f, s, u, (290, 190, 150), RUBY, cut=((2, 1),))
    for x in (-1, 1):
        for z in (-1, 1):
            w.ring(p(88 * x, -104, 84 * z), s, 46, 28, 20, 12, GOLD, fill=0.94)
    for k in range(7):
        gem(w, p(-96 + 64 * (k % 4), 92 + 26 * (k // 4), 48 * (1 if k % 2 else -1)), u + f * 0.3 * math.sin(k * 2), 40, JADE if k % 3 else W.BLUE)
    w.part = "rail"
    for e in (-1, 1):
        w.rod([X * x - UP * 806 + Z * (560 + 84 * e) + UP * 0.00025 * x * x for x in np.linspace(-520, 520, 14)], 16, 16, 70, GOLD, normal=UP, fill=0.95)
    for k in range(12):
        x = -500 + 91 * k
        w.plate(X * x - UP * 826 + Z * 560 + UP * 0.00025 * x * x, UP, Z, (40, 16, 250), W.BLUE)


def build(w):
    head(w)
    mine(w)
    wall(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.2 else (RUBY if d[1] < 0.35 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and d[1] < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.30, 0.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "beard", "helmet", "arm", "dwarf", "truck", "rail", "ledge", "prop", "gem")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 940 + X * 160 + UP * 90, UP * -10, UP, 112),
    "head": eye(FACE * 960 - X * 60, UP * 30, UP, 94),
    "truck": eye(X * 60 + Z * 940 - UP * 330, -X * 300 - UP * 600 + Z * 480, UP, 92),
    "dwarf": eye(X * 330 + Z * 800 + UP * 160, at(-0.30, math.pi / 2 - 0.92) * 900, UP, 96),
    "gems": eye(X * 560 - Z * 420 + UP * 200, X * 300 - Z * 1000 + UP * 160, UP, 104),
    "back": eye(-Z * 860 - X * 200 + UP * 160, UP * -30, UP, 110),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Minecarts", "cytoplasm": ("Roost", "clumps"), "sky": "Icecave"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"), ("Olm", "Space"))]
HIVES = []
