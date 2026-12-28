"""A wig maker's shop, on the afternoon of a ball."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "somebodyinthetallone"
SEED = 5098
NAME = "There Is Somebody Living in the Tall One"
DESCRIPTION = "Everybody who is anybody has got to have a tall one. Last year it was as high as a dog. This year you have to sit on the floor of the carriage. It is made out of horse, mostly, and wire, and a cushion, and lard, and then you go into a little cupboard with a paper cone over your face and they blow flour at you. It has to last for a month. You may not lie down. There is a stick, with a small ivory hand on the end of it, for the itch. On the shelves there are the ordinary ones, for judges and for uncles, on wooden heads, and at night the heads all look at each other. The core is the Duchess. She has got the tallest one in the country. It has four storeys, and curls like drainpipes, and a balcony, and on the top there is a ship, with all of its sails up, because of a battle that somebody won. She has just been told that it looks very natural. She has said thank you. There was a small light on in the second floor, a minute ago. It has gone out now. Somebody up there has drawn the curtains."
ORIGIN = {
    "maker": "a queen who was in a bad mood and had a cushion",
    "today": "if it itches then use the little hand",
    "needs": "a round shop with shelves of white wigs on wooden heads with no faces, long ones and short ones and ones with tails tied in bows, a wig as tall as a house made of rows of fat curls going up in storeys, with small lit windows, a balcony with a mouse on it, a ladder of ribbon, pearls in loops, feathers, and a ship in full sail on the top, clouds of flour, curling irons on a stove, combs, a mirror, a paper cone, a stick with a small hand on it, and in the middle a grand face with a spot on her cheek, pink cheeks and her eyes going up",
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


def duchess(w):
    """She has just been told that it looks very natural."""
    w.part = "duchess"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.10) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.56 * e, y + 0.24) < 0.19 for e in (-1, 1)):
                return RUBY
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, 0.10, [(98, 22, JADE), (72, 24, W.BLUE)], 512)
        p, m = spot(FACE, 0.34 * e, 0.17, 526); w.ring(p, m, 26, 27, 26, 8, JADE)
        for k in range(5):
            g = math.pi * (0.18 + 0.64 * k / 4)
            a, b = [spot(FACE, 0.34 * e + R * math.cos(g), 0.10 + R * math.sin(g), 524)[0] for R in (0.215, 0.29)]
            w.rod([a, b], 14, 14, 40, JADE, normal=FACE)
        w.rod([spot(FACE, 0.36 * e + (t - 0.5) * 0.38, 0.49 + 0.09 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 6)], 22, 24, 36, GOLD, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, 0.06, 515)[0], spot(FACE, 0, -0.10, 545)[0], spot(FACE, 0, -0.20, 540)[0]], 54, 42, 38, W.BLUE, normal=FACE, taper=lambda t: 0.6 + 0.6 * t)
    w.part = "mouth"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.0, -0.43, 520)[0], spot(FACE, 0.07 * e, -0.40, 520)[0], spot(FACE, 0.17 * e, -0.45, 518)[0]], 32, 30, 32, RUBY, normal=FACE); w.rod([spot(FACE, 0.0, -0.54, 518)[0], spot(FACE, 0.10 * e, -0.52, 518)[0], spot(FACE, 0.17 * e, -0.46, 518)[0]], 28, 30, 32, RUBY, normal=FACE)
    p, m = spot(FACE, -0.40, -0.44, 520); w.plate(p, m, UP, (38, 28, 38), JADE); w.plate(p + m * 4, m, W.unit(UP + X), (38, 28, 38), JADE)
    w.part = "earring"
    for e in (-1, 1):
        for q in range(3):
            ball(w, X * 530 * e - UP * (60 + 74 * q) + Z * 60, 30 + 5 * q, UP, GOLD, 19, 12)


def curl(w, c, ax, R, L, t):
    n = 8
    for q in range(max(1, int(L / 44))):
        w.ring(c + ax * (q - (max(1, int(L / 44)) - 1) / 2) * 44, ax, R, 41, 15, n, t)
    for e in (-1, 1):
        w.ring(c + ax * e * (L / 2 + 2), ax, R * 0.42, 14, 14, 5, GOLD)


def tall_one(w):
    """Four storeys, and curls like drainpipes."""
    for q in range(5):
        y = 470 + 104 * q
        r = (330, 330, 300, 250, 200)[q]
        n = (12, 12, 11, 9, 7)[q]
        w.part = "curl"
        for k in range(n):
            a = math.pi / 2 + math.tau * (k + 0.5 * (q % 2)) / n
            c = on_(a, y, r)
            if np.linalg.norm(c) < 545:
                c = c * 560 / np.linalg.norm(c)
            curl(w, c, on_(a + math.pi / 2, 0, 1), 47, math.tau * r / n * 0.80, W.BLUE if (k + q) % 4 else JADE)
        w.part = "lit window"
        if q in (1, 3):
            for a in (math.pi / 2 - 0.42, math.pi / 2, math.pi / 2 + 0.42):
                c = on_(a, y + 8, r + 74); o = on_(a, 0, 1); v = on_(a + math.pi / 2, 0, 1)
                for e in (-1, 1):
                    w.plate(c + v * 24 * e, o, UP, (10, 14, 70), GOLD); w.plate(c + UP * 34 * e, o, v, (10, 14, 42), GOLD)
                w.plate(c - o * 6, o, UP, (34, 8, 54), RUBY if a == math.pi / 2 and q == 1 else GOLD)
    w.part = "balcony"
    for k in range(-2, 3):
        a = math.pi / 2 + 0.15 * k
        w.plate(on_(a, 600, 445), UP, on_(a, 0, 1), (62, 14, 90), GOLD); w.rod([on_(a, 608, 505), on_(a, 660, 505)], 10, 10, 48, GOLD, normal=on_(a, 0, 1)); w.plate(on_(a, 668, 505), UP, on_(a + math.pi / 2, 0, 1), (14, 12, 72), GOLD)
    w.part = "mouse"
    c = on_(math.pi / 2 - 0.3, 640, 470); ball(w, c, 30, UP, RUBY, 20, 12, tall=1.25)
    ball(w, c + UP * 52, 23, UP, RUBY, 16, 10)
    for e in (-1, 1):
        w.ring(c + UP * 80 + X * 22 * e, Z, 13, 11, 10, 7, RUBY)
    w.part = "pearls"
    for q, (y, r) in enumerate(((560, 420), (770, 350))):
        for k in range(5):
            a0 = math.pi / 2 + math.tau * k / 5 - 0.63
            for j in range(9):
                t = (j + 0.5) / 9
                a = a0 + math.tau / 5 * t
                w.plate(on_(a, y - 60 * math.sin(math.pi * t), r + 14), on_(a, 0, 1), UP, (22, 20, 22), RUBY)
    w.part = "ship"                                                  # because of a battle that somebody won
    b = UP * 985
    for q in range(3):
        L = (120, 160, 190)[q]
        for e in (-1, 1):
            w.rod([b + UP * 22 * q - X * L / 2 + Z * 8 * e, b + UP * 22 * q + Z * (18 + 8 * q) * e, b + UP * 22 * q + X * L / 2 + Z * 8 * e], 21, 12, 40, GOLD if q == 2 else RUBY, normal=Z)
    for i, x in enumerate((-50, 10, 66)):
        w.rod([b + UP * 60 + X * x, b + UP * (150 - 14 * abs(i - 1)) + X * x], 8, 8, 44, GOLD, normal=Z)
        for q in range(2):
            w.plate(b + UP * (84 + 40 * q) + X * x + Z * 9, W.unit(Z + UP * 0.1), UP, (46 - 12 * q, 7, 34), W.BLUE)
    w.part = "ringlet"                                               # and down the sides
    for e in (-1, 1):
        for j in range(3):
            P = [X * e * (505 + 62 * j) + UP * (230 - 60 * j) - UP * 26 * s + (X * math.cos(1.1 * s) + Z * math.sin(1.1 * s)) * 30 - Z * 60 * j for s in np.linspace(0, 17, 40)]
            w.rod(P, 38, 14, 34, W.BLUE if j % 2 == 0 else JADE, normal=UP, taper=lambda t: 1.1 - 0.4 * t)
    w.part = "feather"
    for i, (e, k) in enumerate(((-1, 1.0), (1, 0.9), (-1, 0.7))):
        P = [UP * 760 + X * e * 250, UP * 880 + X * e * 330 * k, UP * 940 + X * e * 430 * k, UP * 910 + X * e * 520 * k]
        w.rod(P, 74, 10, 40, RUBY if i != 1 else JADE, normal=Z, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * (0.1 + 0.8 * t)))


def shop(w):
    A0, A1 = math.pi / 2 + 0.72, math.pi / 2 + math.tau - 0.72
    i = 0
    for q, y in enumerate((-400, -50, 310)):
        r = min(860, math.sqrt(1040 ** 2 - (abs(y) + 130) ** 2))
        w.part = "shelf"
        n = int((A1 - A0) * r / 104)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y - 116, r), UP, on_(a + math.pi / 2, 0, 1), (170, 18, (A1 - A0) * r / n * 0.95), W.BLUE if k % 6 else GOLD)
        n = int((A1 - A0) * r / 300)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            i += 1
            c, o, v = on_(a, y, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            w.part = "wooden head"
            t = (GOLD, W.BLUE, RUBY, W.BLUE)[i % 4]
            w.rod([c - UP * 106, c - UP * 50], 44, 42, 28, t, normal=o)
            ball(w, c, 66, UP, t, 38, 18, tall=1.22)
            w.part = "wig"
            h = W.BLUE if t != W.BLUE else (JADE, RUBY)[(i // 2) % 2]
            for kk in range(22):
                z = 1 - 0.92 * (kk + 0.5) / 22; g = 2.39996 * kk; s = math.sqrt(1 - z * z)
                d = UP * z + (v * math.cos(g) + o * math.sin(g)) * s
                if d @ o > 0.55 and z < 0.62:
                    continue
                w.plate(c + UP * 16 + d * 96, d, W.unit(np.cross(d, UP + 0.1 * o)), (50, 28, 50), h)
            for e in (-1, 1):
                for j in range(2 if i % 3 else 4):
                    curl(w, c + v * 104 * e - UP * (8 + 50 * j) + o * 12, v, 22, 44, h)
    w.part = "back wall"
    for q in range(9):
        y = -560 + 130 * q
        R = min(1000, math.sqrt(1112 ** 2 - (abs(y) + 64) ** 2))
        n = 28
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.93, 12, 122), JADE if q % 3 == 1 and k % 4 == 1 else W.BLUE)
    w.part = "flour"
    for (x, y, z) in ((-560, -600, 430), (590, -560, 440)):
        c = np.array([x, y, z], float)
        for j in range(5):
            ball(w, c + np.array([70 * math.cos(2.4 * j), 34 * j - 50, 70 * math.sin(2.4 * j)]), 58 - 5 * j, UP, W.BLUE, 24, 12)
    w.part = "paper cone"
    c = np.array([-330.0, -560.0, 640.0]); d = W.unit(np.array([0.5, 0.3, 0.6]))
    for q in range(5):
        w.ring(c + d * 40 * q, d, 74 - 13 * q, 38, 10, 12 - 2 * q, GOLD)
    w.part = "little hand"                                           # for the itch
    a, b = np.array([330.0, -690.0, 560.0]), np.array([470.0, -240.0, 700.0]); d = W.unit(b - a); s = W.unit(np.cross(d, Z))
    w.rod([a, b], 17, 17, 56, RUBY, normal=Z); w.plate(b + d * 34, Z, d, (52, 18, 54), GOLD)
    for j in range(4):
        w.rod([b + d * 60 + s * (j - 1.5) * 14, b + d * 100 + s * (j - 1.5) * 16, b + d * 112 + s * (j - 1.5) * 16 + Z * 24], 11, 12, 24, GOLD, normal=Z)


def build(w):
    duchess(w)
    tall_one(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "duchess", "eye", "nose", "mouth", "earring", "curl", "lit window", "balcony", "mouse", "pearls", "ship", "ringlet", "feather", "shelf", "wooden head", "wig", "back wall", "flour", "paper cone", "little hand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Upforthewedding", "cytoplasm": ("Coronation", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
