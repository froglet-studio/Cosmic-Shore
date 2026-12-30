"""The tasting room of a tea company, at ten in the morning, with the door shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "mostlyinthenoise"
SEED = 5094
NAME = "It Is Mostly in the Noise"
DESCRIPTION = "There are two hundred and six cups and he has to try them all before lunch. You do not drink it. That would be a disaster. You take a spoon, and you make a noise. It is a very loud noise and it is quite rude, and it goes from a low sort of rip up to a whistle, and the tea arrives in the mouth as a kind of weather. Then you look at the ceiling. Then you say a word. The words are bright, and brisk, and biscuity, and there is one that is only used for teas that have let themselves down. Then you turn round and there is a bucket on wheels. The new boy laughed on his first day. He has been practising at home since then, with soup, and his mother has asked him to stop. The core is the taster. He can tell you which hill it was, and which side of the hill, and whether it rained on the Tuesday. He has got to number ninety-one. He has gone very quiet. He has looked at the ceiling for quite a long time. He is going to say biscuity. No. He is going to have to make the noise again."
ORIGIN = {
    "maker": "somebody who was always being told not to slurp",
    "today": "if you laugh then you have to do the washing up",
    "needs": "a round white room with counters going round it in steps, on every step a row of white cups with a disc of tea in each from pale gold to nearly black, a small pot lying on its side behind each cup, a stack of tea chests with marks on, steel spoons, a big kettle, a bucket on wheels, a pair of scales, steam, a clock, a new boy trying not to laugh, bunches of tea leaves with two leaves and a bud, and in the middle a face with his eyes turned up to the ceiling, his lips pushed out into a tube and a great spoon in front of it",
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


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def taster(w):
    """He is going to say biscuity. No."""
    w.part = "taster"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.26) < 0.16 for e in (-1, 1)):
                return None
            if math.hypot(x, y + 0.36) < 0.17:
                return None
            if any(math.hypot(x - 0.50 * e, y + 0.22) < 0.16 for e in (-1, 1)):
                return RUBY                                          # there is a good deal of wind in there
        if d[1] > 0.70 and d @ FACE < 0.55 or (d @ FACE < 0.1 and d[1] > -0.1):
            return JADE
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.26, [(84, 24, W.BLUE), (112, 22, JADE)], 512)
        p, m = spot(FACE, 0.34 * e, 0.36, 526); w.ring(p, m, 30, 30, 28, 9, JADE)       # looking at the ceiling
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.38, 0.60 + 0.09 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 40, 32, 36, JADE, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, 0.04, 530)[0], 56, UP, W.BLUE, 26, 18, tall=1.3)
    w.part = "lips"
    c, m = spot(FACE, 0, -0.36, 505)
    for q in range(4):
        w.ring(c + m * (14 + 30 * q), m, (92, 80, 72, 82)[q], 30, 24, (18, 16, 15, 16)[q], RUBY)
    w.part = "spoon"
    s = c + m * 190 - UP * 20
    for q in range(4):
        for k in range(max(1, 5 + 6 * q)):
            g = math.tau * k / max(1, 5 + 6 * q)
            R = 22 + 28 * q
            p = s + X * 1.25 * R * math.cos(g) + m * R * math.sin(g) - UP * (46 - 0.0042 * R * R)
            w.plate(p, W.unit(UP - (p - s) * 0.004 * np.array([1, 0, 1])), W.unit(-X * math.sin(g) * 1.25 + m * math.cos(g)), (24, 11, math.tau * R * 1.1 / (5 + 6 * q) * 0.9), GOLD)
    w.rod([s - X * 140 - UP * 6, s - X * 220 + UP * 26, s - X * 330 + UP * 80, s - X * 440 + UP * 100], 36, 20, 50, GOLD, normal=UP, taper=lambda t: 0.8 + 0.7 * t)
    w.part = "slurp"                                                 # as a kind of weather
    for i in range(44):
        t = (i + 0.5) / 44; g = 2.39996 * i
        d = X * math.cos(g) + UP * math.sin(g)
        w.plate(s + (c + m * 100 - s) * t + d * (74 - 40 * t) * (0.4 + 0.6 * ((i * 7) % 10) / 10) - UP * 10 * (1 - t), W.unit(d + m * 0.3), m, (12, 11, 24), JADE if i % 3 else GOLD)


def cup(w, c, o, v, t, i):
    w.part = "cup"
    for q in range(2):
        w.ring(c + UP * (17 + 30 * q), UP, 31 + 9 * q, 27, 10, 8, W.BLUE)
    w.part = "tea"
    w.plate(c + UP * 52, UP, o, (56, 12, 56), t)
    if i % 3 == 0:
        w.part = "cup"
        w.rod([c + v * 40 + UP * 44, c + v * 60 + UP * 30, c + v * 38 + UP * 14], 10, 10, 24, W.BLUE, normal=o)


def tasting_room(w):
    A0, A1 = math.pi / 2 + 0.64, math.pi / 2 + math.tau - 0.64
    w.part = "counter"
    idx = 0
    for q, (y, r) in enumerate(((-560, 640), (-420, 745), (-280, 840), (-140, 920))):
        n = int((A1 - A0) * r / 104)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            v = on_(a + math.pi / 2, 0, 1); o = -on_(a, 0, 1)
            w.part = "counter"
            w.plate(on_(a, y, r + 10), UP, on_(a, 0, 1), ((A1 - A0) * r / n * 0.94, 18, 92), W.BLUE); w.plate(on_(a, y - 72, r - 34), o, UP, ((A1 - A0) * r / n * 0.94, 14, 112), JADE if (k // 3) % 4 == 0 else W.BLUE)
            idx += 1
            s = (a - A0) / (A1 - A0)
            cup(w, on_(a, y + 12, r - 4), o, v, (GOLD, GOLD, RUBY, JADE)[int(s * 7 + 0.7 * q) % 4], idx)
            if q > 0 and k % 2 == 0:                                 # its pot, lying on its side
                w.part = "pot"
                p = on_(a, y + 40, r + 58)
                if np.linalg.norm(p) < 1060:
                    w.rod([p - v * 28, p + v * 28], 62, 56, 30, (JADE, RUBY, W.BLUE)[(k // 2) % 3], normal=UP); w.plate(p + v * 48, v, UP, (44, 14, 44), GOLD)
    w.part = "tea chest"
    L = []
    for q in range(3):
        for k in range(17 - q):
            a = math.pi / 2 + 0.72 + 0.14 * q + (math.tau - 1.44 - 0.28 * q) * (k + 0.5) / (17 - q)
            if (k * 5 + q * 3) % 7 == 2 and q > 0:
                continue
            L.append((a, 40 + 178 * q, 1.0))
    for i, (a, y, k) in enumerate(L):
        r = math.sqrt(1030 ** 2 - (y + 60) ** 2) - 30
        c = on_(a, y, r - 30); o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        t = (GOLD, W.BLUE, RUBY, W.BLUE, W.BLUE)[i % 5]
        for j in range(3):
            w.plate(c + UP * (j - 1) * 54, o, v, (50, 16, 196), t)
        for e in (-1, 1):
            w.plate(c + v * 104 * e + o * 6, o, UP, (22, 22, 166), JADE); w.plate(c + UP * 84 * e + o * 6, o, v, (18, 22, 180), JADE)
        for j in range(3):
            b = (j - 1) * 0.75
            d = UP * math.cos(b) + v * math.sin(b)
            w.plate(c + o * 20 - UP * 26 + d * 38, o, d, (22, 9, 54), JADE if t != JADE else GOLD)
    w.part = "wall"
    for q in range(6):
        y = -40 + 104 * q
        R = math.sqrt(1110 ** 2 - (abs(y) + 54) ** 2)
        n = 40
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.92, 14, 96), W.BLUE)


def rest(w):
    w.part = "two leaves and a bud"
    for i in range(11):
        a = math.pi / 2 + 0.75 + (math.tau - 1.5) * i / 10
        c = on_(a, 610 + 50 * (i % 2), 740)
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        w.rod([c + UP * 150, c], 14, 14, 50, JADE, normal=o)
        for e in (-1, 1):
            for q in range(3):
                d = W.unit(v * e - UP * (0.35 + 0.30 * q))
                p = c + UP * 30 + v * e * (30 + 46 * q) - UP * (6 + 20 * q + 8 * q * q)
                w.plate(p, W.unit(o + 0.3 * UP), d, ((40, 58, 32)[q], 11, 50), JADE)
        w.rod([c, c - UP * 90], 30, 24, 45, GOLD if i % 2 else RUBY, normal=o, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "kettle"
    c = np.array([600.0, -640.0, 440.0])
    for q in range(5):
        w.ring(c + UP * 38 * q, UP, (112, 118, 112, 92, 56)[q], 37, 18, (16, 17, 16, 13, 9)[q], RUBY)
    w.rod([c - X * 112 + UP * 30, c - X * 170 + UP * 90, c - X * 190 + UP * 160], 36, 32, 44, RUBY, normal=Z, taper=lambda t: 1.2 - 0.5 * t)
    w.rod([c + UP * (180 + 80 * math.sin(g)) + X * 90 * math.cos(g) for g in np.linspace(0, math.pi, 8)], 20, 20, 36, GOLD, normal=Z)
    w.part = "bucket"
    c = np.array([-560.0, -700.0, 480.0])
    for q in range(4):
        w.ring(c + UP * 42 * q, UP, 78 + 10 * q, 40, 16, 13, JADE if q == 2 else W.BLUE)
    for e in (-1, 1):
        w.ring(c - UP * 40 + X * 70 * e, X, 24, 18, 16, 7, GOLD)
    w.part = "new boy"                                               # he laughed on his first day
    person(w, np.array([-330.0, -720.0, 610.0]), UP, W.unit(np.array([0.4, 0, 0.9])), GOLD, legs=JADE, k=1.6, arms=((2.3, 1.2), (0.4, 0.3)))
    w.part = "steam"
    for i in range(16):
        a = math.pi / 2 + 0.8 + (math.tau - 1.6) * i / 15
        P = [on_(a + 0.05 * math.sin(1.4 * s + i), -420 + 78 * s, 700 - 10 * s) for s in np.linspace(0, 4, 9)]
        w.rod(P, 16, 8, 38, W.BLUE if i % 3 else JADE, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    taster(w)
    rest(w)
    tasting_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "taster", "eye", "nose", "lips", "spoon", "slurp", "counter", "cup", "tea", "pot", "tea chest", "wall", "two leaves and a bud", "kettle", "bucket", "new boy", "steam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Teapot", "membrane": "Bakehouse", "cytoplasm": ("Brewup", "streams"), "sky": "Winterroom"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
