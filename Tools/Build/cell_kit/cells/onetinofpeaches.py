"""The bit of air that is left in the top of a ship, a long way down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned, hull, line

KEY = "onetinofpeaches"
SEED = 4231
NAME = "One Tin of Peaches"
DESCRIPTION = "The ship turned over in the night and went to the bottom, and nearly everybody got off. The cook was in the galley, looking for a tin opener. A ship upside down is a sort of a cup, and there was some air in it, up by the floor, and now the floor is the ceiling. So that is where he is. He is sitting on a table that he has tied together, in the dark, in the last four feet of it. He has got a torch, and one tin of peaches, and a duck that he found, a rubber one, who has been very good about it. Some fish have been in to look. He has sung everything that he knows. The core is the bubble. It has been getting a little smaller. It has not said so to him. Three days it has held on to its edges, and just now there was a tap on the side of the ship, and it was from the outside, and it was a person knocking, with manners."
ORIGIN = {
    "maker": "a ship the wrong way up and some air that did not want to leave",
    "today": "if you hold on to your edges then somebody will knock",
    "needs": "the inside of a ship's kitchen upside down, tables and stoves hanging from what is now the ceiling, pans on hooks standing straight up, portholes with green light and fish looking in, a flat silver skin of water with the air above it, a man on a raft of boards with a torch and a tin and a rubber duck, plates and spoons floating, ladders that go the wrong way, a diver in the doorway with a lamp, and in the middle an enormous wobbling bubble that is trying hard",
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


L = 330.0                                                            # where the water stops


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def bubble(w):
    """It has been getting a little smaller, and it has not said so."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.22 * e, 0.04, [(17, W.BLUE, 32), (48, JADE, 28), (78, GOLD, 24)])
        w.part = "brow"
        arc(w, FACE, UP, [(0.10 * e, 0.36), (0.24 * e, 0.30), (0.38 * e, 0.19)], 22, 18, RUBY, lift=496)
    w.part = "mouth"                                                 # holding on
    arc(w, FACE, UP, [(-0.18, -0.29), (-0.09, -0.25), (0.0, -0.29), (0.09, -0.25), (0.18, -0.29)], 24, 19, RUBY, lift=490)
    w.part = "shine"
    for x, y, a, b, t in ((-0.42, 0.52, 150, 44, W.BLUE), (-0.60, 0.30, 90, 36, W.BLUE), (0.55, -0.50, 110, 34, JADE)):
        p, n = spot(FACE, x, y, 498)
        w.plate(p, n, W.unit(s * -y + UP * x), (b, 16, a), t)
    w.part = "wobble"
    for j, la in enumerate((-1.05, -0.72, 0.80, 1.12)):
        m = int(44 * math.cos(la)) + 6
        for k in range(m):
            a = math.tau * k / m
            d = at(la + 0.06 * math.sin(4 * a + j), a)
            w.plate(d * 497, d, np.cross(UP, d), (30, 16, math.tau * 497 * math.cos(la) / m * 0.86), (JADE, GOLD, JADE, RUBY)[j])
    w.part = "small"
    r = np.random.default_rng(5)
    for i in range(30):
        a = 2.39996 * i
        c = on_(a, r.uniform(-620, 240), r.uniform(600, 900))
        if W.unit(c) @ Z < 0.8 and np.linalg.norm(c) > 600:
            w.ring(c, W.unit(Z - c / 2000), r.uniform(16, 38), 14, 10, 10, JADE if i % 3 else W.BLUE)


def skin_(w):
    """The flat silver skin of the water."""
    w.part = "water"
    R = 500
    while R < 1010:
        m = int(math.tau * R / 78)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 48) % 2)) / m
            q = on_(a, L + 7 * math.sin(6 * a + R * 0.03), R)
            if np.linalg.norm(q) > 590 and W.unit(q) @ Z < 0.80 and math.hypot(q[0] + 40, q[2] - 690) > 40:
                w.plate(q, UP, np.cross(UP, on_(a, 0, 1)), (36, 8, 70), JADE if (k + R // 48) % 3 else W.BLUE)
        R += 48


def cook(w):
    """In the last four feet of it."""
    c = np.array([-430.0, L + 26, 560.0])
    f = W.unit(np.array([0.7, 0, 0.7]))
    s = np.cross(UP, f)
    w.part = "raft"
    for x in range(-2, 3):
        w.plate(c + s * 42 * x, UP, f, (38, 18, 230), GOLD)
    for z in (-70, 70):
        w.plate(c + f * z + UP * 14, UP, s, (24, 12, 214), RUBY)
    w.part = "cook"
    b = c + UP * 24 - f * 30
    limb(w, [b + UP * 20, b + UP * 66, b + UP * 104], 31, W.BLUE, 24)
    ball(w, b + UP * 142, 30, UP, GOLD, 20, 10)
    for q, big in enumerate((29, 31, 40, 43)):
        w.ring(b + UP * (170 + 20 * q), UP, big, 20, 12, 10, W.BLUE if q else RUBY)
    for e in (-1, 1):
        limb(w, [b + UP * 14 + s * 17 * e, b + UP * 40 + f * 52 + s * 24 * e, b + UP * 6 + f * 88 + s * 26 * e], 14, JADE, 24)
        limb(w, [b + UP * 98 + s * 30 * e, b + UP * 66 + f * 24 + s * 44 * e, b + UP * 84 + f * 62 + s * 22 * e], 12, W.BLUE, 22)
        w.plate(b + UP * 146 + f * 30 + s * 11 * e, f, UP, (8, 7, 10), JADE)
    w.part = "tin"
    for q in range(2):
        w.ring(b + UP * (82 + 22 * q) + f * 84 - s * 20, UP, 20, 21, 10, 9, RUBY if q else GOLD)
    w.part = "torch"
    p = b + UP * 86 + f * 76 + s * 30
    w.rod([p, p + f * 44], 17, 17, 22, RUBY, normal=UP)
    for q in range(4):
        w.ring(p + f * (62 + 46 * q), f, 18 + 15 * q, 12, 9, 9 + 3 * q, GOLD)
    w.part = "duck"                                                  # who has been very good about it
    d = c + f * 66 - s * 74 + UP * 44
    ball(w, d, 30, UP, GOLD, 18, 9)
    ball(w, d + UP * 40 + f * 14, 20, UP, GOLD, 14, 8)
    w.plate(d + UP * 38 + f * 40, UP, f, (20, 9, 20), RUBY)
    w.rod([d - f * 26 + UP * 8, d - f * 48 + UP * 28], 20, 9, 22, GOLD, normal=UP)


def galley(w):
    """Up by the floor, and now the floor is the ceiling."""
    r = np.random.default_rng(9)
    w.part = "tilefloor"
    for ix in range(-9, 10):
        for iz in range(-9, 10):
            x, z = ix * 92.0, iz * 92.0
            y = math.sqrt(max(0, 1090 ** 2 - x * x - z * z))
            if y < 640:
                continue
            n = W.unit(np.array([x, y, z]))
            w.plate(n * 1090, n, W.unit(X - n * (X @ n)), (88, 14, 88), RUBY if (ix + iz) % 2 else W.BLUE)
    for i, (x, z) in enumerate(((330, 330), (-360, -260), (420, -300), (-20, -560), (-90, 230))):
        top = math.sqrt(1080 ** 2 - x * x - z * z)
        o = np.array([float(x), top, float(z)])
        if i in (0, 1, 3):                                           # a table, legs up
            w.part = "table"
            b = o - UP * 170
            for q in range(4):
                w.plate(b + X * (q - 1.5) * 56, UP, Z, (52, 18, 190), GOLD)
            for e in (-1, 1):
                for g in (-1, 1):
                    w.rod([b + X * 96 * e + Z * 80 * g, b + X * 96 * e + Z * 80 * g + UP * 168], 20, 20, 54, GOLD, normal=X)
        else:                                                        # and a stove
            w.part = "stove"
            b = o - UP * 110
            for e in (-1, 1):
                for g in range(-1, 2):
                    w.plate(b + X * 88 * e + Z * 56 * g, X, UP, (52, 18, 170), JADE)
                    w.plate(b + Z * 88 * e + X * 56 * g, Z, UP, (52, 18, 170), JADE)
            for e in (-1, 1):
                for g in (-1, 1):
                    w.ring(b - UP * 94 + X * 42 * e + Z * 42 * g, UP, 31, 14, 14, 10, RUBY)
    w.part = "rail"
    for a0 in (2.4, 3.6, 5.5):
        pts = [on_(a0 + 0.08 * q, 545, 830) for q in range(9)]
        w.rod(pts, 15, 15, 62, GOLD, normal=UP)
        for q in range(1, 9, 2):                                     # pans that stand straight up from their hooks
            c = pts[q]
            o = W.unit(c * np.array([1, 0, 1]))
            w.part = "pan"
            w.rod([c + UP * 10, c + UP * 84], 14, 10, 38, RUBY, normal=o)
            for big in (50, 32, 13):
                w.ring(c + UP * 134, o, big, 14, 18, max(6, int(big / 4)), JADE if q % 4 == 1 else RUBY)
            w.part = "rail"
    w.part = "crockery"
    for i in range(26):
        a = 2.39996 * i + 0.4
        m = r.uniform(640, 960)
        c = on_(a, L + (12 if i % 3 else -r.uniform(60, 520)), m)
        if W.unit(c) @ Z > 0.76 or np.linalg.norm(c) < 600:
            continue
        n = W.unit(UP + np.array([r.normal(0, 0.3), 0, r.normal(0, 0.3)]) * (1 if i % 3 else 3))
        if i % 2:
            for big, t in ((44, GOLD), (26, W.BLUE)):
                w.ring(c, n, big, 18, 8, 11 if big > 30 else 7, t)
        else:
            t1 = W.tangent_pair(n)[0]
            w.rod([c, c + t1 * 74], 9, 6, 36, GOLD, normal=n)
            w.ring(c + t1 * 92, n, 15, 14, 6, 7, GOLD)


def hull(w):
    """Some fish have been in to look."""
    w.part = "frame"
    for k in range(9):
        a = math.tau * (k + 0.5) / 9 + math.pi / 2
        pts = [at(la, a) * 1078 for la in np.linspace(-1.42, 0.58, 22)]
        if W.unit(at(0, a)) @ Z < 0.9:
            w.rod(pts, 44, 46, 92, RUBY, normal=lambda q: W.unit(q))
    for k in range(9):
        a = math.tau * k / 9 + math.pi / 2
        for la in (0.08, -0.48):
            if abs(a - math.pi / 2) < 0.1 or (la < 0 and k % 2):
                continue
            d = at(la, a)
            n = -d
            c = d * 1072
            w.part = "porthole"
            for big, back, t in ((112, 0, GOLD), (90, -10, RUBY)):
                w.ring(c + n * back, n, big, 28, 34, 20 if big > 100 else 16, t)
            t1 = W.unit(np.cross(UP, d))
            up = np.cross(d, t1)
            for q in range(8):
                g = math.tau * q / 8 + 0.2
                w.plate(c + n * 18 + t1 * 112 * math.cos(g) + up * 112 * math.sin(g), n, up, (18, 14, 18), JADE)
            w.part = "visitor"                                       # a fish, looking in
            f = t1 * (1 if k % 2 else -1)
            b = c - n * 10
            t = (GOLD, JADE)[k % 2]
            for q, big in enumerate((14, 28, 34, 30, 17)):
                w.plate(b + f * (22 * (2 - q)), n, up, (21, 26, 2 * big), t if q != 2 else W.BLUE)
            for e in (-1, 1):
                w.plate(b - f * 66 + up * 17 * e, n, W.unit(up * e - f * 0.6), (22, 9, 40), t)
            w.ring(b + f * 36 + up * 9 + n * 20, n, 9, 9, 8, 6, RUBY)
    w.part = "ladder"
    for a in (0.66, 2.62):
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        for e in (-1, 1):
            w.rod([on_(a, -560, 830) + s * 44 * e, on_(a, L - 30, 830) + s * 44 * e], 17, 17, 72, GOLD, normal=o)
        for q in range(13):
            y = -530 + 64 * q
            w.plate(on_(a, y, 830), o, s, (15, 15, 76), GOLD)
    d = at(-0.34, 0.98)                                              # a person knocking, with manners
    c, n = d * 985, W.unit(-d * np.array([1, 0.3, 1]))
    s = W.unit(np.cross(UP, n))
    w.part = "hatch"
    w.ring(d * 1076, d, 168, 40, 40, 24, JADE)
    w.part = "diver"
    limb(w, [c - UP * 70, c - UP * 10, c + UP * 40], 40, JADE, 30)
    for q, big in enumerate((34, 46, 46, 32)):
        w.ring(c + UP * (62 + 25 * q), UP, big, 24, 15, 13, GOLD)
    w.ring(c + UP * 98 + n * 48, n, 23, 14, 14, 10, RUBY)
    for e in (-1, 1):
        limb(w, [c - UP * 66 + s * 22 * e, c - UP * 130 + s * 30 * e - n * 30, c - UP * 176 + s * 34 * e - n * 84], 18, JADE, 28)
        w.plate(c - UP * 190 + s * 36 * e - n * 110, UP, n, (44, 9, 76), RUBY)
    limb(w, [c + UP * 34 + s * 40, c + UP * 24 + s * 84 + n * 30, c + UP * 90 + s * 96 + n * 60], 15, JADE, 26)
    limb(w, [c + UP * 34 - s * 40, c + UP * 0 - s * 70 + n * 40, c + UP * 24 - s * 60 + n * 96], 15, JADE, 26)
    w.part = "beam"
    for q in range(5):
        w.ring(c + UP * 24 - s * 60 + n * (124 + 52 * q), n, 18 + 14 * q, 12, 10, 10 + 3 * q, GOLD)


def shoal(w):
    """Little red ones, going round and round the kitchen."""
    w.part = "shoal"
    for i in range(46):
        t = i / 46
        a = 1.75 + 5.6 * t
        for j in range(2):
            c = on_(a + 0.05 * j, -150 - 150 * math.sin(1.7 * a) - 84 * j + 20 * math.sin(5.0 * i), 760 + 70 * j)
            if W.unit(c) @ Z > 0.72:
                continue
            f = np.cross(UP, on_(a, 0, 1))
            n = on_(a, 0, 1)
            w.plate(c + f * 20, n, f, (24, 15, 36), RUBY)
            w.plate(c - f * 17, n, f, (34, 17, 34), GOLD if i % 4 == 0 else RUBY)
            w.plate(c - f * 50, n, UP, (22, 8, 40), RUBY)
    w.part = "keel"                                                  # and what fell down
    for i in range(26):
        g, m = 2.39996 * i, 88 * math.sqrt(i + 0.6)
        q = on_(g, 0, m)
        c = q - UP * (math.sqrt(1075 ** 2 - m * m) - 60)
        if i % 3 == 0:
            for h in range(2):
                w.ring(c + UP * 42 * h, W.unit(UP + X * 0.2 * math.sin(i)), 36, 40, 14, 10, (GOLD, JADE, RUBY)[(i // 3) % 3])
        elif i % 3 == 1:
            ball(w, c + UP * 12, 46, W.unit(UP + X * 0.4), W.BLUE, 34, 11, tall=1.25)
            w.ring(c + UP * 72 + X * 20, W.unit(UP + X * 0.4), 20, 20, 12, 8, GOLD)
        else:
            for x in (-1, 0, 1):
                w.plate(c + on_(g + 1.0, 0, 34 * x), on_(g, 0.6, 1), UP, (30, 14, 130), GOLD)


def build(w):
    bubble(w)
    shoal(w)
    cook(w)
    skin_(w)
    hull(w)
    galley(w)
    w.part = "hull"
    courses(w, lambda d, i, k: W.BLUE, base=1152, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "mouth", "wobble", "small", "shine", "cook", "raft", "tin", "torch", "duck", "table", "stove", "pan", "rail", "tilefloor", "crockery", "frame", "porthole", "visitor", "ladder", "hatch", "shoal", "keel", "diver", "beam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Bottles", "cytoplasm": ("Overboard", "streams"), "sky": "River"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Squid", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Crab", "element": "Space", "count": 4},
]
HIVES = []
