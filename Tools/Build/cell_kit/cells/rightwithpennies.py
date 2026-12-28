"""The room at the top of a clock tower, behind the faces, at four minutes to twelve."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "rightwithpennies"
SEED = 5138
NAME = "They Keep It Right with Pennies"
DESCRIPTION = "There are four of them, and they are as big as a house, and from in here they are all back to front. The light comes in through the glass. They have got the glass out of the front one, to clean it, and so that is the way in. You can see the hands go by outside, very slowly, like somebody walking past a window who does not want to be asked in. There is a pigeon that gets on at a quarter to and gets off at a quarter past. It has done it for years. It thinks that it is travelling. There is a man on a rope outside with a sponge, and he is doing the seven, and he has got one hour before something comes round and takes his bucket off him. Everybody in the town looks up and puts their watch right. Nobody has ever wondered who tells the clock. The core is the weight on the bottom of the pendulum. It is as heavy as eleven horses, and it goes over there, and then it comes back, and that is the whole of what time is. There is a little shelf on the top of it with a pile of old pennies on. If you put one more on then it goes faster by two fifths of a second a day. If you take one off then everybody in the town is late. There are nine on at the moment. There were ten. It is Mr Bell. He was short for the bus, and he is going to put it back."
ORIGIN = {
    "maker": "Mr Bell, and somebody in 1859 who was very good at sums",
    "today": "if you put a penny on then it goes a little bit faster",
    "needs": "a tall square room at the top of a tower whose four walls are enormous round clock faces of glass seen from behind, with iron ribs and big numerals the wrong way round and the shadows of the hands, long rods going out from a box of wheels to the middle of every face, a pigeon riding on a minute hand, a man on a rope outside with a sponge, a bucket, an iron stair winding up the corner, big bells high up in the dark, ropes, an oil can, a ledger, sandwiches, and in the middle a colossal round pendulum weight on a rod, banded in iron, with a small shelf on it and a neat pile of nine pennies",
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


def weight(w):
    """It goes over there, and then it comes back, and that is the whole of what time is."""
    w.part = "weight"
    coat(w, lambda x, y, d: W.BLUE if abs(d[1]) > 0.20 else RUBY, 1300, 490)
    w.part = "iron band"
    for y in (-0.72, -0.24, 0.24, 0.72):
        r = math.sqrt(1 - y * y) * 520; w.ring(UP * y * 520, UP, r, 52, 26, int(math.tau * r / 70), GOLD)
    for k in range(8):
        g = math.tau * (k + 0.5) / 8
        for s in (-1, 1):
            w.rod([np.array([math.cos(t) * math.cos(g), math.sin(t), math.cos(t) * math.sin(g)]) * 520 for t in np.linspace(0.32 * s, 0.76 * s, 6)], 40, 24, 44, GOLD, normal=lambda p: W.unit(p))
    w.part = "rod of the pendulum"
    for y in range(6):
        w.ring(UP * (548 + 86 * y), UP, 46, 80, 20, 9, GOLD if y % 3 == 0 else W.BLUE)
    w.part = "shelf"
    c = FACE * 180 + UP * 556
    w.ring(UP * 560, UP, 168, 18, 62, 22, JADE); w.ring(UP * 560, UP, 98, 18, 56, 14, JADE)
    w.part = "penny"
    c = np.array([-10.0, 580.0, 150.0])
    for j in range(9):
        w.ring(c + UP * 13 * j + X * 3 * math.sin(2 * j), UP, 26, 10, 24, 9, GOLD if j % 2 else RUBY)
    w.part = "where it goes"
    for i in range(-9, 10):
        a = math.pi / 2 + 0.076 * i * 1.0; w.plate(np.array([64.0 * i, -640 + 0.00042 * (64 * i) ** 2, 0.0]), W.unit(UP - X * 0.00084 * 64 * i), X, (150 if i % 3 == 0 else 86, 13, 16), GOLD if i % 3 == 0 else W.BLUE)


def face(w, q):
    """One of the four, from behind."""
    a = math.pi / 2 + math.pi / 2 * q; o = -on_(a, 0, 1); s = np.cross(UP, o); c = -o * 792; R = 560
    def fit(p):
        return np.linalg.norm(p) < 1120
    w.part = "glass"
    for r_, n, t in ((0.20, 8, W.BLUE), (0.38, 16, W.BLUE), (0.56, 24, W.BLUE)) if q else ():
        for k in range(n):
            g = math.tau * (k + 0.5) / n; d = s * math.cos(g) + UP * math.sin(g); w.plate(c + d * R * r_, o, d, (math.tau * R * r_ / n * 0.88, 9, R * 0.165), t if (k * 5 + q) % 7 else JADE)
    w.part = "iron rib"
    for r_, th, t in ((0.29, 14, GOLD), (0.47, 14, GOLD), (0.66, 26, GOLD), (0.99, 34, GOLD))[0 if q else 2:]:
        n = int(math.tau * R * r_ / 62)
        for k in range(n):
            g = math.tau * k / n; d = s * math.cos(g) + UP * math.sin(g); p = c + d * R * r_
            if fit(p):
                w.plate(p, o, W.unit(-s * math.sin(g) + UP * math.cos(g)), (th, 26, 57), t)
    for k in range(60):
        g = math.tau * k / 60; d = s * math.cos(g) + UP * math.sin(g); p = c + d * R * 0.925
        if fit(p):
            w.part = "minute"; w.plate(p, o, d, (13 if k % 5 else 34, 14, 42), W.BLUE if k % 5 else RUBY)
    w.part = "numeral, back to front"
    N = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for h in range(12):
        g = math.pi / 2 + math.tau * h / 12                          # the wrong way round from in here
        d = -s * -math.cos(g) + UP * math.sin(g); u = -s * math.sin(g) * -1.0; v = W.unit(np.cross(o, d)); b = c + d * R * 0.795; W_ = {"I": 1, "V": 2, "X": 2}; tot = sum(W_[z] for z in N[h]); x = -tot / 2
        for z in N[h]:
            p = b + v * 27 * (x + W_[z] / 2); x += W_[z]
            if not fit(p + d * 50):
                continue
            if z == "I":
                w.plate(p, o, d, (13, 18, 100), RUBY)
            else:
                for e in (-1, 1):
                    w.plate(p + v * (12 * e if z == "V" else 0) + (o * 4 * e if z == "X" else 0), o, W.unit(d + v * 0.26 * e * (1 if z == "V" else 1)), (12, 9 if z == "X" else 18, 100), RUBY)
    if not q:
        return c, o, s                                               # you came in through this one
    w.part = "shadow of a hand"
    b = c + o * -34
    for (g, L, wd) in ((math.pi / 2 + 0.42 - 0.0 * q, 500, 44), (math.pi / 2 + 0.05, 330, 66)):
        d = s * math.cos(g) + UP * math.sin(g); w.rod([b - d * 90, b + d * L], wd, 14, 70, JADE, normal=o, taper=lambda t: 1.25 - 0.75 * t)
    w.ring(c + o * 20, o, 44, 44, 22, 10, GOLD)
    w.part = "rod to the hands"
    P0 = c + o * 60; P1 = np.array([0.0, 0.0, 0.0]) + o * -600; w.rod([P0, P1], 30, 30, 60, GOLD, normal=UP); w.ring(P1 - o * 30, o, 62, 30, 24, 14, RUBY)
    return c, o, s


def tower(w):
    for q in range(4):
        c, o, s = face(w, q)
        if q in (1, 3):
            w.part = "pigeon that is travelling"
            g = math.pi / 2 + 0.42; d = s * math.cos(g) + UP * math.sin(g); p = c + d * 360 + UP * 44 - o * 10; w.rod([p - s * 40, p + s * 34], 46, 42, 36, JADE if q == 1 else GOLD, normal=UP); ball(w, p + s * 50 + UP * 36, 20, UP, JADE if q == 1 else GOLD, 14, 9); w.plate(p + s * 76 + UP * 34, s, UP, (10, 9, 16), RUBY)
        if q == 3:
            w.part = "man on a rope"
            p = c - o * 60 - s * 240 - UP * 120; w.rod([p, p + UP * 90], 66, 50, 44, RUBY, normal=o); ball(w, p + UP * 130, 34, UP, W.BLUE, 22, 13); w.rod([p + UP * 160, p + UP * 420], 10, 10, 60, GOLD, normal=o); w.rod([p + UP * 74 + s * 30, p + UP * 120 + s * 90], 20, 20, 36, RUBY, normal=o); w.plate(p + UP * 130 + s * 108, o, UP, (44, 26, 34), GOLD)
    w.part = "corner of the tower"
    for q in range(4):
        a = math.pi / 4 + math.pi / 2 * q
        for j in range(11):
            y = -560 + 112 * j; r = min(985, math.sqrt(1120 ** 2 - (abs(y) + 56) ** 2) - 40)
            for e in (-1, 1):
                w.plate(on_(a, y, r) + on_(a + math.pi / 2, 0, 62 * e), on_(a + 0.42 * e, 0, 1), UP, (116 if (j + e) % 2 else 88, 44, 104), W.BLUE)
    w.part = "iron stair"
    for k in range(40):
        a = 0.7 * k * 0.5; c = np.array([0.0, -560 + 28.0 * k, -860.0 + 0.00030 * (-560 + 28.0 * k) ** 2]); d = on_(a, 0, 1); w.plate(c + d * 66, UP, d, (40, 13, 104), JADE if k % 2 else GOLD)
        if k % 4 == 0:
            w.plate(c, d, UP, (22, 22, 100), W.BLUE)
    w.part = "bell"
    for i, (x, z, k) in enumerate(((-330, -140, 1.0), (330, -140, 0.86), (-300, 330, 0.72), (320, 320, 0.62), (0, -430, 0.8))):
        c = np.array([float(x), 880.0 - 30 * k, float(z)])
        for j in range(5):
            w.ring(c - UP * 44 * k * j, UP, (44, 74, 86, 98, 128)[j] * k, 42 * k, 18, 14, (GOLD, RUBY, GOLD)[i % 3] if j != 3 else JADE)
        w.rod([c - UP * 150 * k, c - UP * 220 * k], 26, 26, 30, W.BLUE, normal=Z)
        if i in (2, 3):
            w.part = "bell rope"; w.rod([c - UP * 230 * k + X * 4 * math.sin(t) - UP * 1000 * t for t in np.linspace(0.02, 1, 12)], 12, 12, 62, lambda q, n: RUBY if n - 4 < q < n - 1 else W.BLUE, normal=Z); w.part = "bell"
    w.part = "beam"
    for x in (-330, 0, 330):
        h = math.sqrt(1100 ** 2 - 940 ** 2 - min(abs(x), 560) ** 2) if abs(x) < 560 else 0
        w.rod([np.array([float(x), 940.0, -h]), np.array([float(x), 940.0, h])], 48, 40, 92, W.BLUE, normal=UP)


def belongings(w):
    w.part = "floor board"
    for i in range(-7, 8):
        z0 = 700 * math.sqrt(max(0, 1 - (i / 7.8) ** 2)); 
        for e in (-1, 1):
            w.rod([np.array([96.0 * i, -752.0, 110.0 * e]), np.array([96.0 * i, -752.0, z0 * e])] if z0 > 170 else [], 86, 18, 150, W.BLUE if i % 4 else JADE, normal=UP) if z0 > 170 else None
    w.part = "Mr Bell"
    c = np.array([-360.0, -738.0, 560.0]); w.rod([c, c + UP * 100], 64, 52, 48, W.BLUE, normal=Z); w.rod([c + UP * 106, c + UP * 220], 92, 66, 42, JADE, normal=Z); ball(w, c + UP * 270, 44, UP, W.BLUE, 27, 15); w.ring(c + UP * 296, UP, 48, 18, 16, 13, JADE); w.rod([c + UP * 300 + Z * 40, c + UP * 296 + Z * 74], 50, 10, 30, JADE, normal=UP)
    w.rod([c + UP * 200 + X * 46, c + UP * 160 + X * 90 + Z * 30, c + UP * 210 + X * 130 + Z * 40], 24, 22, 36, JADE, normal=Z); w.ring(c + UP * 238 + X * 140 + Z * 40, Z, 13, 9, 13, 7, GOLD)
    w.part = "oil can"
    c = np.array([240.0, -734.0, 640.0]); w.ring(c + UP * 24, UP, 44, 46, 13, 12, RUBY); w.ring(c + UP * 60, UP, 28, 26, 13, 9, RUBY); w.rod([c + UP * 76, c + UP * 130 + X * 40, c + UP * 150 + X * 100], 12, 12, 40, GOLD, normal=Z); w.ring(c + UP * 40 - X * 62, Z, 26, 12, 9, 9, GOLD)
    w.part = "sandwiches"
    c = np.array([60.0, -732.0, 700.0])
    for j in range(3):
        w.plate(c + UP * (6 + 17 * j), UP, W.unit(X + Z * 0.3 * j), (72, 13, 72), (W.BLUE, JADE, W.BLUE)[j])
    w.plate(c - UP * 10, UP, X, (120, 7, 130), RUBY)
    w.part = "ledger"
    c = np.array([420.0, -640.0, 470.0]); w.rod([c - UP * 90, c - UP * 20], 34, 34, 60, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.plate(c + X * 50 * e, W.unit(UP + Z * 0.5 - X * 0.12 * e), X, (120, 14, 92), W.BLUE); w.plate(c + X * 50 * e + UP * 14 + Z * 6, W.unit(UP + Z * 0.5 - X * 0.12 * e), X, (84, 6, 60), GOLD)


def build(w):
    weight(w)
    belongings(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "weight", "iron band", "rod of the pendulum", "shelf", "penny", "where it goes", "glass", "iron rib", "minute", "numeral, back to front", "shadow of a hand", "rod to the hands", "pigeon that is travelling", "man on a rope", "corner of the tower", "iron stair", "bell", "bell rope", "beam", "floor board", "Mr Bell", "oil can", "sandwiches", "ledger")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swifts", "membrane": "Runningout", "cytoplasm": ("Ringing", "layers"), "sky": "Eggtimers"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
