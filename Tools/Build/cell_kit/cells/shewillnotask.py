"""A hospital for dolls, in a basement with one window, at the end of visiting time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "shewillnotask"
SEED = 5083
NAME = "She Will Not Ask How It Came Off"
DESCRIPTION = "There is a drawer of eyes. There is one of left hands and one of right hands, and a very big one that says, not sure. They come in shoe boxes and in pillow cases, and the people who bring them do not say very much. They stand there. She writes it down in the book, and she does not ask how it came off. She gives them a ticket. Then she gets the lamp and pulls it down. A soldier has been in since the spring with his leg. A china lady had a fall, in 1911, and another one last week. The giraffe is only tired. They all have a little bed, and a card on the end, and at night when she has gone up to bed they talk about what they will do when they get out. In the window there is a row of boots, going past. One pair has stopped. It is small and it is red and it has been there every day this week. The core is the rabbit. He has got one ear on and one ear nearly on. He would like it to be the same ear. It does not matter if it is not straight. It never was."
ORIGIN = {
    "maker": "a lady with a very small needle, who does not ask",
    "today": "if somebody small is at the window then sew faster",
    "needs": "a round basement with shelves of little beds one above the other all the way round, a doll in each with a sling or a bandage, long rows of spare arms and legs hanging on hooks, a wall of small drawers with a knob on each, one drawer open and full of eyes, a sewing machine, reels of thread as big as barrels, buttons, a lamp on a bent arm, scissors, a wooden soldier on crutches, a giraffe lying down, a high window with small red boots in it, and in the middle a patched rabbit with a button for an eye, and a needle and thread half way through sewing on his ear",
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


def rabbit(w):
    """It never was straight."""
    w.part = "rabbit"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.12) < 0.14 for e in (-1, 1)):
                return None
            if x > 0.30 and y < -0.20 and x - y < 1.10:
                return RUBY if (int(20 * x) + int(20 * (y + 2))) % 2 else W.BLUE     # a patch, it was a tablecloth
            if (x / 0.36) ** 2 + ((y + 0.32) / 0.26) ** 2 < 1:
                return W.BLUE
        if -0.75 < d[0] < -0.35 and d[1] > 0.45:
            return JADE
        return W.BLUE if math.sin(31 * d[0]) * math.sin(29 * d[1]) > 0.35 else GOLD
    coat(w, skin_, 1300, 490)
    w.part = "stitch"
    for P in ([(0.31, -0.20 - 0.10 * j) for j in range(6)], [(0.31 + 0.10 * j, -0.19) for j in range(6)], [(0.0, 0.95 - 0.11 * j) for j in range(7)]):
        for x, y in P:
            if x * x + y * y > 0.95:
                continue
            p, m = spot(FACE, x, y, 520)
            w.plate(p, m, X if P[0][0] == P[1][0] else UP, (14, 18, 56), JADE)
    w.part = "eye"
    p, m = spot(FACE, -0.36, 0.12, 516); u = W.unit(np.cross(UP, m)); v = np.cross(m, u)
    w.ring(p, m, 84, 34, 28, 17, RUBY); w.ring(p - m * 4, m, 52, 32, 18, 11, RUBY)
    for e in (-1, 1):
        w.rod([p + (u + v) * 24 * e + m * 18, p - (u - v) * 0 + m * 22, p - (u + v) * 0 + (v - u) * 24 * e + m * 18], 11, 13, 26, JADE, normal=m)
    for e in (-1, 1):                                                # and a cross, for now
        w.rod([spot(FACE, 0.36 - 0.12, 0.12 - 0.12 * e, 520)[0], spot(FACE, 0.36 + 0.12, 0.12 + 0.12 * e, 520)[0]], 26, 26 if e > 0 else 40, 42, JADE, normal=FACE)
    w.part = "nose"
    for q in range(3):
        for k in range(3 - q):
            p, m = spot(FACE, (k - (2 - q) / 2) * 0.075, -0.13 - 0.06 * q, 532)
            w.plate(p, m, UP, (36, 34, 30), RUBY)
    w.rod([spot(FACE, 0, -0.30, 520)[0], spot(FACE, 0, -0.42, 524)[0]], 15, 18, 30, JADE, normal=FACE)
    for e in (-1, 1):
        w.rod([spot(FACE, 0.0 + 0.22 * e * t, -0.42 - 0.10 * math.sin(math.pi * t * 0.8), 522)[0] for t in np.linspace(0.05, 1, 6)], 18, 20, 26, JADE, normal=FACE)
        for j in range(3):
            w.rod([spot(FACE, 0.24 * e, -0.22 - 0.05 * j, 520)[0], spot(FACE, 0.24 * e, -0.22 - 0.05 * j, 520)[0] + X * 190 * e + UP * (30 - 34 * j) + FACE * 26], 9, 9, 58, W.BLUE, normal=FACE)
    w.part = "ear"
    def ear(P, t, inner):
        w.rod(P, 150, 40, 54, t, normal=FACE, taper=lambda s: 0.62 + 0.62 * math.sin(math.pi * min(1, 0.1 + 0.9 * s)) - 0.25 * s ** 4)
        w.rod([p + FACE * 34 for p in P[1:-1]], 66, 20, 50, inner, normal=FACE)
    ear([UP * 480 - X * 210, UP * 640 - X * 260, UP * 800 - X * 290, UP * 960 - X * 280], GOLD, RUBY)
    ear([UP * 545 + X * 300, UP * 640 + X * 430, UP * 640 + X * 600, UP * 520 + X * 730], GOLD, RUBY)
    w.part = "needle"
    a, b = UP * 760 + X * 520 + Z * 180, UP * 470 + X * 170 + Z * 330
    w.rod([a, b], 24, 20, 50, W.BLUE, normal=Z, taper=lambda t: 1.35 - 1.0 * t)
    for i in range(6):
        c = UP * (478 + 20 * i) + X * (210 + 26 * i) + Z * (150 - 6 * i)
        w.rod([c - X * 34 + UP * 30, c + UP * 14 + Z * 24, c + X * 34 - UP * 30], 13, 13, 30, JADE, normal=Z)
    P = [a, a + X * 90 + UP * 60, a + X * 210 - UP * 40, a + X * 190 - UP * 230 + Z * 60, a + X * 300 - UP * 420 + Z * 60, np.array([660.0, -330.0, 480.0])]
    w.rod(P, 13, 12, 46, JADE, normal=Z)


def ward(w):
    A0, A1 = math.pi / 2 + 0.70, math.pi / 2 + math.tau - 0.70
    for q in range(4):
        y = -440 + 250 * q
        r = min(860, math.sqrt(1010 ** 2 - (abs(y) + 60) ** 2))
        n = (15, 16, 16, 12)[q]
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            c = on_(a, y, r)
            L = (A1 - A0) * r / n * 0.86
            w.part = "bed"
            w.plate(c, UP, v, (120, 16, L), W.BLUE)
            w.plate(c + UP * 34 + v * L * 0.5, v, UP, (110, 12, 74), GOLD); w.plate(c + UP * 22 - v * L * 0.5, v, UP, (110, 12, 50), GOLD)
            if (k * 3 + q) % 7 == 5:
                continue                                             # went home on Friday
            w.part = "patient"
            t = (RUBY, JADE, GOLD, RUBY)[(k + 2 * q) % 4]
            w.plate(c + UP * 34 - v * L * 0.12, UP, v, (100, 26, L * 0.62), t)
            w.plate(c + UP * 50 + v * L * 0.18, UP, v, (104, 10, 26), W.BLUE)
            h = c + UP * 60 + v * L * 0.36
            ball(w, h, 27, UP, W.BLUE if k % 3 else GOLD, 18, 11)
            kind = (k * 5 + q * 2) % 4
            if kind == 0:
                w.ring(h + UP * 8, W.unit(UP + v * 0.4), 32, 19, 12, 8, RUBY)
            elif kind == 1:
                for e in (-1, 1):
                    w.plate(h + UP * 34 + o * 14 * e, o, UP, (14, 10, 40), t)
            elif kind == 2:
                w.rod([c + UP * 50 - v * L * 0.30, c + UP * 110 - v * L * 0.36, c + UP * 160 - v * L * 0.36], 25, 23, 34, W.BLUE, normal=o)
                w.rod([c + UP * 168 - v * L * 0.36, c + UP * 215 - v * L * 0.36], 8, 8, 44, JADE, normal=o)
    w.part = "drawer"
    n, rows = 60, 5
    for q in range(rows):
        y = -560 + 0 * q + 262 * q + 0
        for j in range(2):
            yy = -590 + 125 * (2 * q + j) * 0.98
            R = min(980, math.sqrt(1090 ** 2 - yy * yy))
            for k in range(n):
                a = A0 + (A1 - A0) * (k + 0.5) / n
                w.plate(on_(a, yy, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.86, 18, 104), W.BLUE if (k * 7 + q * 5 + j) % 23 else JADE)
                if (k + j) % 2:
                    w.plate(on_(a, yy, R - 20), on_(a, 0, 1), UP, (20, 19, 20), GOLD)
    w.part = "spare"                                                 # left ones, and right ones
    for i in range(26):
        a = A0 + (A1 - A0) * (i + 0.5) / 26
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, 690, 640)
        t = (GOLD, RUBY, JADE, GOLD)[i % 4]
        if i % 2:
            P = [c, c - UP * 60, c - UP * 120, c - UP * 128 + o * 40]
        else:
            P = [c, c - UP * 50 + v * 10, c - UP * 100 + v * 34, c - UP * 128 + v * 50]
        w.rod(P, 32, 30, 32, t, normal=v, taper=lambda s: 1.15 - 0.35 * s)
        w.rod([c + UP * 8, c + UP * 44], 9, 9, 30, W.BLUE, normal=o)
    for q in range(36):
        a = A0 + (A1 - A0) * (q + 0.5) / 36
        w.plate(on_(a, 740, 640), UP, on_(a + math.pi / 2, 0, 1), (17, 17, (A1 - A0) * 640 / 36 * 0.92), GOLD)


def table(w):
    w.part = "reel"
    for c, t in ((np.array([660.0, -430.0, 480.0]), JADE), (np.array([-540.0, -560.0, 560.0]), RUBY), (np.array([-700.0, -540.0, 380.0]), GOLD)):
        for q in range(6):
            w.ring(c + UP * (-80 + 32 * q), UP, 96 if q in (0, 5) else 66, 44, 26, 18 if q in (0, 5) else 12, W.BLUE if q in (0, 5) else t)
    w.part = "drawer of eyes"
    c = np.array([330.0, -600.0, 640.0]); o = W.unit(np.array([-0.2, 0.55, 0.8])); u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
    for i in range(6):
        for j in range(3):
            p = c + u * (i - 2.5) * 66 + v * (j - 1) * 66
            w.plate(p - o * 24, o, u, (62, 10, 62), W.BLUE)
            w.ring(p, o, 20, 17, 18, 8, (JADE, RUBY, GOLD)[(i + 2 * j) % 3])
    w.part = "lamp"
    P = [np.array([-880.0, -200.0, 330.0]), np.array([-860.0, 330.0, 420.0]), np.array([-560.0, 640.0, 520.0])]
    w.rod(P, 24, 24, 62, JADE, normal=Z)
    f = W.unit(np.array([0.5, -0.8, -0.1]))
    for q in range(5):
        w.ring(P[2] + f * (10 + 34 * q), f, 28 + 25 * q, 40, 12, 9 + 3 * q, RUBY)
    w.part = "soldier"
    c = np.array([-330.0, -640.0, 690.0])
    person(w, c, UP, W.unit(np.array([0.2, 0, -0.9])), RUBY, legs=W.BLUE, k=1.9, arms=((0.6, 0.1), (0.6, 0.1)))
    w.rod([c + UP * 226, c + UP * 330], 62, 56, 36, JADE, normal=Z)
    for e in (-1, 1):
        w.rod([c + X * 96 * e, c + X * 70 * e + UP * 150], 15, 15, 50, GOLD, normal=Z); w.plate(c + X * 68 * e + UP * 158, UP, X, (20, 14, 56), GOLD)
    w.part = "red boots"                                             # every day this week
    o = W.unit(np.array([0.1, -0.55, 0.8]))
    c = np.array([-140.0, 700.0, -640.0])
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + X * 200 * e + UP * (q - 1) * 100, Z, UP, (28, 24, 94), GOLD); w.plate(c + UP * 150 * e + X * (q - 1) * 130, Z, X, (28, 24, 122), GOLD)
        b = c + X * 62 * e - UP * 110
        w.rod([b + UP * 170, b + UP * 90, b + UP * 24], 72, 66, 40, RUBY, normal=Z)
        w.rod([b + UP * 6 - Z * 20, b + Z * 86], 70, 42, 38, RUBY, normal=UP)


def build(w):
    rabbit(w)
    table(w)
    ward(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rabbit", "stitch", "eye", "nose", "ear", "needle", "bed", "patient", "drawer", "spare", "reel", "drawer of eyes", "lamp", "soldier", "red boots")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Stitches", "cytoplasm": ("Dust", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
