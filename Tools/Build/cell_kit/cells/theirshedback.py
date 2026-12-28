"""The shed at the bottom of a garden, that nobody has been able to get into since March."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "theirshedback"
SEED = 5111
NAME = "They Would Like Their Shed Back"
DESCRIPTION = "He only went down for the mower. He opened the door, and he shut it again, and he went back up the path rather quietly and told his wife. They have not cut the grass this year. It is up to the washing line. They have bought a new spade, and hung it in the kitchen. There are four of them. One has eaten a glove. One lives in a flowerpot and thinks that he cannot be seen, and he is right as far as his ears. One of them has killed the hose. The fourth one has found the bicycle bell, and he found it at ten to five this morning. There are deckchairs, and there are the paints for every room that the house has ever been, and there is a wasp who was here first. They put out a bowl of dog food every night with a plate over it. They say that it is for a dog. They have not got a dog. The core is the mother. She has got one eye open. She has seen him come down the path every evening and stand there with his hands in his pockets. She thinks that he is probably lonely. She might let him have the mower."
ORIGIN = {
    "maker": "a door that somebody did not quite shut in March",
    "today": "if there are ears coming out of it then it is not a flowerpot",
    "needs": "a round wooden shed with light coming through the gaps between the boards, garden tools hanging in a row on nails, a spade and a fork and a rake and a saw, towers of flowerpots with two ears sticking out of one, a bicycle, a lawn mower with long grass growing up through it, deckchairs with stripes, shelves of paint tins with drips down them, a hosepipe in loops with a bite out of it, a cobweb in the window, seed packets, a chewed glove, four fox cubs, and in the middle a big orange fox face with white cheeks and pointed ears, one eye open and one shut",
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


def mother(w):
    """She might let him have the mower."""
    w.part = "mother"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x + 0.38, y - 0.16) < 0.14:
                return None
            if y < 0.12 - 1.15 * (0.62 - abs(x)) * (abs(x) < 0.62) * 0 and (abs(x) > 0.24 - 0.5 * y) and y < 0.05:
                return W.BLUE                                        # white cheeks
        if d[1] < -0.55:
            return W.BLUE
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "snout"
    for q in range(5):
        c = spot(FACE, 0, -0.16, 490 + 42 * q)[0]
        R = 126 - 21 * q
        for k in range(16 - 2 * q):
            g = math.tau * k / (16 - 2 * q); d = X * math.cos(g) + UP * math.sin(g)
            w.plate(c + d * R * (0.9 if abs(d[1]) > 0.7 else 1), W.unit(d + FACE * 0.4), FACE, (math.tau * R / (16 - 2 * q) * 0.92, 20, 42), GOLD if d[1] > 0.1 else W.BLUE)
    ball(w, spot(FACE, 0, -0.13, 690)[0], 38, UP, JADE, 20, 15)
    w.part = "eye"
    round_eye(w, -0.38, 0.16, [(74, 24, JADE), (46, 26, W.BLUE)], 512)
    p, m = spot(FACE, -0.38, 0.16, 528); w.plate(p, m, UP, (22, 26, 66), JADE)
    w.rod([spot(FACE, 0.38 + 0.18 * math.cos(g), 0.18 - 0.09 * math.sin(g), 522)[0] for g in np.linspace(0, math.pi, 9)], 34, 28, 34, JADE, normal=FACE)
    w.part = "ear"
    for e in (-1, 1):
        b = W.unit(X * 0.62 * e + UP * 0.74 + FACE * 0.18) * 500; u = W.unit(X * 0.34 * e + UP); s = W.unit(np.cross(u, FACE))
        for q in range(5):
            wd = 290 * (1 - q / 5.4)
            n = max(1, int(wd / 48))
            for k in range(n):
                x = (k - (n - 1) / 2) * wd / n
                inn = abs(x) < wd * 0.22 and q < 4
                w.plate(b + u * (44 + 58 * q) + s * x + FACE * (10 if not inn else -6), FACE, u, (wd / n * 0.92, 30, 54), (W.BLUE if inn else GOLD) if q < 4 else JADE)
    w.part = "whiskers"
    for e in (-1, 1):
        for j in range(3):
            b = spot(FACE, 0.24 * e, -0.22 - 0.05 * j, 560)[0]
            w.rod([b, b + X * e * 130 + UP * (24 - 24 * j) + FACE * 20, b + X * e * 260 + UP * (30 - 40 * j)], 9, 9, 56, JADE, normal=FACE)
    w.part = "tail"
    P = [on_(a, -560 + 40 * math.sin(2 * a), 480 + 30 * math.sin(a)) for a in np.linspace(3.3, 7.1, 18)]
    w.rod(P, 150, 112, 62, GOLD, normal=UP, taper=lambda t: 0.45 + 0.8 * math.sin(math.pi * (0.1 + 0.8 * t))); w.rod([on_(a, -560 + 40 * math.sin(2 * a), 480 + 30 * math.sin(a)) for a in np.linspace(7.22, 7.6, 4)], 96, 80, 54, W.BLUE, normal=UP, taper=lambda t: 1.0 - 0.6 * t)


def cub(w, c, f, k, body=True):
    f = W.unit(f); s = W.unit(np.cross(UP, f))
    ball(w, c, 50 * k, UP, GOLD, 26, 16 * k)
    w.rod([c + f * 50 * k - UP * 8 * k, c + f * 92 * k - UP * 14 * k], 32 * k, 28 * k, 26 * k, W.BLUE, normal=UP, taper=lambda t: 1.1 - 0.5 * t); w.plate(c + f * 108 * k - UP * 12 * k, f, UP, (15 * k, 13, 15 * k), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 62 * k + s * 30 * k * e, W.unit(f + s * e * 0.2), W.unit(UP + s * e * 0.3), (30 * k, 11, 46 * k), GOLD); w.plate(c + UP * 12 * k + f * 48 * k + s * 24 * k * e, W.unit(f + s * e * 0.6), UP, (13 * k, 12, 16 * k), JADE)
    if body:
        w.rod([c - f * 30 * k - UP * 40 * k, c - f * 100 * k - UP * 60 * k, c - f * 150 * k - UP * 50 * k], 66 * k, 62 * k, 40 * k, GOLD, normal=UP)
        for z in (-50, -140):
            for e in (-1, 1):
                w.rod([c + f * z * k + s * 24 * k * e - UP * 84 * k, c + f * (z + 6) * k + s * 26 * k * e - UP * 140 * k], 19 * k, 19 * k, 30 * k, JADE, normal=f)
        w.rod([c - f * 160 * k - UP * 40 * k, c - f * 220 * k + UP * 10 * k, c - f * 250 * k + UP * 80 * k], 36 * k, 32 * k, 36 * k, GOLD, normal=s)


def shed(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    w.part = "board"
    n = 42
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n
        h = math.sin(12.9898 * k) * 43758.5453; h -= math.floor(h)
        for q in range(5):
            y = -480 + 232 * q
            r = min(960, math.sqrt(1110 ** 2 - (abs(y) + 112) ** 2))
            if q == 3 and any(abs(a - b) < 0.17 for b in (3.7, 5.72)):
                continue
            w.plate(on_(a, y + 20 * h, r + 8 * h), on_(a, 0, 1), UP, ((A1 - A0) * r / n * (0.78 + 0.12 * h), 17, 222), (W.BLUE, W.BLUE, RUBY, W.BLUE, W.BLUE, JADE, W.BLUE)[(k * 5 + q) % 7])
    w.part = "rail"
    for y in (-330, 130):
        r = 925
        w.rod([on_(a, y, r) for a in np.linspace(A0, A1, 44)], 40, 26, 100, W.BLUE, normal=UP)
    w.part = "window"
    for a in (3.7, 5.72):
        c, o, v = on_(a, 216, 930), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            w.plate(c + v * 130 * e, o, UP, (22, 24, 250), RUBY); w.plate(c + UP * 124 * e, o, v, (22, 24, 250), RUBY)
        w.part = "cobweb"
        for j in range(8):
            g = math.tau * j / 8; d = v * math.cos(g) + UP * math.sin(g); w.rod([c + d * 14, c + d * 116], 5, 5, 50, W.BLUE, normal=o)
        for R in (40, 74, 106):
            w.ring(c, o, R, 6, 5, 8, W.BLUE)
        w.part = "window"
    w.part = "tool"
    for i, a in enumerate((2.38, 2.66, 2.94, 3.22, 4.26, 4.54, 4.86, 5.14, 6.24, 6.50, 6.76, 7.0)):
        c, o, v = on_(a, 110, 890), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        t = (GOLD, RUBY)[i % 2]
        w.rod([c + UP * 20, c - UP * 250], 20, 18, 66, t, normal=o); w.plate(c + UP * 34, o, v, (18, 20, 74), t)
        b = c - UP * 270
        if i % 4 == 0:                                               # the spade
            for j in range(3):
                w.plate(b - UP * (30 + 42 * j), o, v, (39, 14, 92 - 16 * max(0, j - 1)), JADE)
        elif i % 4 == 1:                                             # the fork
            w.plate(b - UP * 10, o, v, (16, 16, 100), JADE)
            for j in range(4):
                w.plate(b - UP * 74 + v * (j - 1.5) * 28, o, UP, (10, 11, 116), JADE)
        elif i % 4 == 2:                                             # the rake
            w.plate(b - UP * 8, o, v, (18, 18, 170), JADE)
            for j in range(7):
                w.plate(b - UP * 34 + v * (j - 3) * 25 + o * 8, o, UP, (9, 10, 40), JADE)
        else:                                                        # the saw
            for j in range(4):
                w.plate(b + UP * 60 - UP * 48 * j + v * 24, o, UP, (74 - 12 * j, 8, 46), JADE)
    w.part = "paint tin"
    for q, y in enumerate((-300, 170)):
        n = 26
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if q == 1 and any(abs(a - b) < 0.20 for b in (3.7, 5.72)):
                continue
            if (k * 5 + q) % 4 == 3:
                continue
            c = on_(a, y, 850)
            t = (RUBY, GOLD, JADE)[(k + q) % 3]
            for j in range(2):
                w.ring(c + UP * (30 + 38 * j), UP, 38, 37, 13, 9, t if j else W.BLUE)
            w.plate(c + UP * 90, UP, X, (58, 9, 58), W.BLUE); w.plate(c - on_(a, 0, 47) + UP * 30, on_(a, 0, 1), UP, (12, 9, 50), t)
        w.rod([on_(a, y, 860) for a in np.linspace(A0, A1, 50)], 84, 14, 92, W.BLUE, normal=UP)


def clutter(w):
    w.part = "flowerpot"
    for i, (x, z, n_) in enumerate(((-540.0, 540.0, 4), (-700.0, 330.0, 6), (-420.0, 640.0, 1))):
        c = np.array([x, -650.0 - 20 * (i == 2), z])
        for q in range(n_):
            w.ring(c + UP * 52 * q, UP, 62, 34, 17, 12, RUBY); w.ring(c + UP * (52 * q + 26), UP, 72, 20, 17, 13, RUBY if q % 2 else GOLD)
    w.part = "cub"
    cub(w, np.array([-420.0, -590.0, 640.0]), np.array([0.5, 0.1, 0.7]), 0.95, body=False)       # right as far as his ears
    cub(w, np.array([260.0, -640.0, 640.0]), np.array([-0.8, 0, 0.5]), 1.0)
    cub(w, np.array([-640.0, 60.0, 560.0]), np.array([0.6, -0.2, 0.6]), 0.95)
    cub(w, np.array([690.0, -330.0, -430.0]), np.array([-0.4, 0, 0.8]), 1.0)
    w.part = "shelf"
    w.plate(np.array([-690.0, -90.0, 500.0]), UP, X, (230, 20, 300), W.BLUE)
    w.part = "bicycle"
    c = np.array([640.0, -430.0, 430.0]); f = W.unit(np.array([-0.62, 0, 0.62])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.ring(c + f * 150 * e, s, 108, 22, 17, 24, JADE)
        for j in range(5):
            g = math.pi * j / 5; d = f * math.cos(g) + UP * math.sin(g); w.rod([c + f * 150 * e - d * 96, c + f * 150 * e + d * 96], 6, 6, 64, W.BLUE, normal=s)
    w.rod([c - f * 150, c - f * 50 + UP * 130, c + f * 110 + UP * 130, c + f * 150], 18, 18, 52, RUBY, normal=s); w.rod([c - f * 50 + UP * 130, c - f * 10, c + f * 110 + UP * 120], 18, 18, 52, RUBY, normal=s); w.rod([c - f * 150, c - f * 10], 14, 14, 52, RUBY, normal=s)
    w.plate(c - f * 56 + UP * 160, UP, f, (30, 17, 74), GOLD); w.rod([c + f * 112 + UP * 176 - s * 70, c + f * 112 + UP * 184, c + f * 112 + UP * 176 + s * 70], 14, 14, 42, GOLD, normal=UP)
    w.part = "hosepipe"                                              # one of them has killed it
    P = [np.array([(120 + 10 * s) * math.cos(1.5 * s) - 40, -760 + 6 * s, 480 + (120 + 6 * s) * math.sin(1.5 * s)]) for s in np.linspace(0, 11, 60)]
    w.rod([p for p in P if 575 < np.linalg.norm(p) < 1060], 24, 24, 40, JADE, normal=UP)
    w.part = "deckchair"
    for i, (a, r) in enumerate(((2.80, 760), (4.70, 780), (6.0, 770))):
        c, o, v = on_(a, -560, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        u = W.unit(UP - o * 0.45); nn = np.cross(v, u)
        for j in range(5):
            w.plate(c + u * 110 + v * (j - 2) * 36, nn, u, (33, 9, 250), (RUBY, W.BLUE, GOLD)[(j + i) % 3])
        for e in (-1, 1):
            w.rod([c + v * 98 * e - u * 40, c + v * 98 * e + u * 260], 17, 17, 72, GOLD, normal=nn); w.rod([c + v * 98 * e + UP * 110 + o * 30, c + v * 98 * e - UP * 60 + o * 110], 15, 15, 60, GOLD, normal=v)


def build(w):
    mother(w)
    clutter(w)
    shed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mother", "snout", "eye", "ear", "whiskers", "tail", "board", "rail", "window", "cobweb", "tool", "paint tin", "flowerpot", "cub", "shelf", "bicycle", "hosepipe", "deckchair")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Palmhouse", "cytoplasm": ("Daisychain", "layers"), "sky": "Woodland"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Harvestman", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
