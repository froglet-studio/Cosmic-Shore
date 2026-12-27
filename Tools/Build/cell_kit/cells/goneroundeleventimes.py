"""Underneath a very big airport, where the bags go after you have waved them goodbye."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "goneroundeleventimes"
SEED = 5051
NAME = "He Is Only Between Flights"
DESCRIPTION = "It is seventeen miles of belt. It goes up and over and under and round, and it was made by a clever man who has since moved to a farm. A bag comes in at the top, and something looks at its label, and it is told which way to go, and nine times in ten that is the right way. There is a grandfather clock down here, and it is right twice a day. There is a tuba. There is one brown case that has been to Reykjavik four times and has never been let off. And there is a parrot. Nobody packed him. There is no label. He was first seen on a Monday, on Belt Nine, in a cage, facing forwards. The men take it in turns to give him a grape as he goes by. He has learned to do the voice. He says would the last few passengers for Lisbon please go to Gate Forty, and they do. The core is the parrot. His name may be Colin. He is having a very nice time. He is not lost. He would like that to be understood."
ORIGIN = {
    "maker": "a clever man who has since moved to a farm",
    "today": "if it has gone past then it will be round again",
    "needs": "belts on legs going up and over and under one another all the way round like a knot, rollers all along them, and suitcases on every one, big and small and some of them open with a sleeve hanging out, a tuba going by with them, square holes in the wall with flaps on, two men with a trolley and one holding up a grape, labels, arrows, and in the middle a huge bright parrot in a cage with one eye shut and a hooked beak open to say something",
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


def colin(w):
    """He is not lost."""
    w.part = "feather"
    def skin_(x, y, d):
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.42 * e, y - 0.22) < 0.16:
                    return None
                if math.hypot(x - 0.42 * e, (y - 0.16) * 1.1) < 0.36:
                    return W.BLUE                                    # the bare bit round his eye
            if math.hypot(x / 0.25, (y + 0.02) / 0.34) < 1:
                return None
        if d[1] < -0.52:
            return GOLD
        return RUBY if d[2] < -0.45 or d[1] > 0.78 else JADE
    coat(w, skin_, 1250, 490)
    w.part = "eye"
    round_eye(w, 0.42, 0.22, [(78, 20, GOLD), (52, 20, W.BLUE), (26, 18, RUBY)], 512)
    P = [spot(FACE, -0.42 + 0.17 * math.cos(g), 0.23 - 0.07 * math.sin(g), 516)[0] for g in np.linspace(0, math.pi, 8)]
    w.rod(P, 26, 24, 32, RUBY, normal=FACE)                          # and one of them shut
    w.part = "beak"
    for q in range(8):                                               # it goes out, and then down
        t = q / 7
        g = 1.9 * t
        c = FACE * (500 + 150 * math.sin(g)) + UP * (130 - 190 * (1 - math.cos(g)))
        f = W.unit(FACE * math.cos(g) - UP * math.sin(g))
        n = W.unit(FACE * math.sin(g) + UP * math.cos(g))
        w.plate(c, n, f, (210 * (1 - 0.82 * t ** 1.6), 74 * (1 - 0.55 * t), 43), GOLD)
    for q in range(4):
        w.plate(FACE * (500 + 34 * q) - UP * (176 + 5 * q), W.unit(-UP + FACE * 0.4), FACE, (130 - 26 * q, 38, 33), RUBY)
    w.part = "crest"
    for q in range(7):
        a = -0.9 + 0.3 * q
        b = UP * 500 + X * 90 * a
        w.rod([b, b + UP * 90 + X * 60 * a - Z * 20, b + UP * 170 + X * 150 * a - Z * 90], 44, 16, 50, (GOLD, RUBY)[q % 2], normal=FACE, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "cage"
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        if abs(math.cos(a)) < 0.42 and math.sin(a) > 0:
            continue                                                 # the little door is open
        P = [on_(a, y, r) for y, r in ((-560, 480), (-420, 590), (-140, 640), (180, 640), (440, 560), (640, 380), (760, 170))]
        w.rod(P, 15, 15, 88, GOLD, normal=on_(a, 0, 1))
    for y, r in ((-560, 480), (760, 160)):
        w.ring(UP * y, UP, r, 62, 24, int(math.tau * r / 70), RUBY)
    w.ring(UP * 850, Z, 54, 34, 20, 11, GOLD)


def way(j, t):
    """Where belt j has got to, at t round it, and which way it is going."""
    def at_(t):
        a = math.pi / 2 + math.tau * t
        y = (-470, -230, 60, 330, 560)[j] + (90, 170, 210, 150, 60)[j] * math.sin((2 + j % 3) * a + 1.3 * j)
        r = 880 + (60, -70, 70, -60, -40)[j] * math.cos((2 + (j + 1) % 3) * a + j)
        r = min(r, math.sqrt(1025 ** 2 - y * y))
        return on_(a, y, r)
    p, q = at_(t), at_(t + 0.002)
    f = W.unit(q - p)
    s = W.unit(np.cross(UP, f))
    return p, f, W.unit(np.cross(f, s)), s


def bag(w, c, f, u, s, i):
    k = 0.8 + 0.5 * abs(math.sin(2.3 * i))
    t = (RUBY, GOLD, JADE, W.BLUE, RUBY, JADE)[i % 6]
    t2 = (GOLD, JADE, RUBY, GOLD, W.BLUE, W.BLUE)[i % 6]
    L, H, D = 112 * k, 78 * k, 56 * k
    if i % 7 == 5:                                                   # one of them has come open
        w.plate(c + u * 14 * k, u, f, (D * 1.3, 26 * k, L), t)
        w.plate(c + u * (24 + 32) * k + s * 42 * k, s, f, (62 * k, 15 * k, L), t)
        for q in range(4):
            w.plate(c + u * (36 + 5 * q) * k + f * (q - 1.5) * 25 * k, W.unit(u + 0.4 * s * math.sin(q)), f, (54 * k, 9, 24 * k), t2)
        w.rod([c + u * 36 * k - s * 30 * k, c + u * 26 * k - s * 62 * k, c - u * 30 * k - s * 70 * k], 24, 11, 32, t2, normal=s)
        return
    for q in (-1, 0, 1):
        w.plate(c + u * H / 2 + f * q * L / 3, f, u, (D, L / 3 * (0.88 if q else 0.8), H), t if q else t2)
    w.ring(c + u * (H + 9), s, 17 * k, 13, 9, 7, GOLD)
    w.plate(c + u * H * 0.5 + s * (D / 2 + 7) + f * 16, s, u, (24, 7, 32), W.BLUE if t != W.BLUE else RUBY)


def belts(w):
    i = 0
    for j in range(5):
        n = 88
        for k in range(n):
            t = (k + 0.5) / n
            p, f, u, s = way(j, t)
            if p[2] > 640 and abs(p[1]) < 420 and abs(p[0]) < 560:
                continue
            w.part = "belt"
            w.plate(p, u, s, (56, 13, 92), W.BLUE if k % 2 else (RUBY, JADE, GOLD, JADE, RUBY)[j])
            for e in (-1, 1):
                w.plate(p + s * 56 * e + u * 9, s, f, (24, 11, 60), GOLD if j % 2 else RUBY)
            if k % 8 == 0:
                w.part = "leg"
                q = p - UP * 150
                if np.linalg.norm(q) < 1120 and np.linalg.norm(q) > 640:
                    w.rod([p - UP * 14, q], 17, 17, 46, W.BLUE, normal=s)
            if k % 4 == j % 4:
                w.part = "bag"
                bag(w, p + u * 9, f, u, s, i)
                i += 1
    w.part = "tuba"                                                  # going by with them
    p, f, u, s = way(0, 0.10)
    c = p + u * 110
    for q in range(9):
        t = q / 8
        g = 4.4 * t
        w.ring(c + (f * math.cos(g) + u * math.sin(g)) * (46 + 26 * t), W.unit(-f * math.sin(g) + u * math.cos(g)), 13 + 40 * t ** 3, 25, 11, 6 + int(5 * t ** 2), GOLD)
    w.part = "hole"
    for i, a in enumerate((2.72, 3.55, 4.35, 5.07, 5.90, 6.70)):
        c = on_(a, 120 * math.sin(2 * i) - 60, 1050)
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(3):
            for e in (-1, 1):
                w.plate(c + UP * 130 * e + v * (q - 1) * 90, o, v, (40, 26, 82), GOLD if (q + i) % 2 else RUBY)
                w.plate(c + UP * (q - 1) * 74 + v * 160 * e, o, UP, (40, 26, 66), GOLD if (q + i) % 2 else RUBY)
        for q in range(7):
            w.plate(c + v * (q - 3) * 40 + o * 5 * math.sin(2 * q), W.unit(o + 0.25 * v * math.sin(3 * q + i)), UP, (34, 10, 208), JADE if q % 2 else W.BLUE)


def men(w):
    w.part = "man"
    person(w, np.array([-430.0, -700.0, 640.0]), UP, W.unit(np.array([0.7, 0.4, -0.6])), RUBY, legs=JADE, k=2.6, arms=((1.0, 1.2), (0.3, -0.5)))
    ball(w, np.array([-330.0, -330.0, 590.0]), 24, UP, JADE, 16, 9)  # a grape
    person(w, np.array([400.0, -710.0, 620.0]), UP, X, GOLD, legs=RUBY, k=2.4, arms=((1.2, 0.0), (1.2, 0.0)))
    w.part = "trolley"
    c = np.array([600.0, -690.0, 600.0])
    w.plate(c, UP, X, (120, 16, 200), JADE)
    for e in (-1, 1):
        for f in (-1, 1):
            w.ring(c + X * 74 * e + Z * 52 * f - UP * 26, Z, 19, 18, 13, 7, W.BLUE)
    w.rod([c - X * 100, c - X * 120 + UP * 130], 14, 14, 44, JADE, normal=Z)
    for q in range(3):
        bag(w, c + UP * (12 + 82 * q) + X * 10 * math.sin(q), X, UP, Z, q)


def build(w):
    colin(w)
    men(w)
    belts(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "feather", "eye", "beak", "crest", "cage", "belt", "leg", "bag", "tuba", "hole", "man", "trolley")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Circuit", "cytoplasm": ("Departures", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
