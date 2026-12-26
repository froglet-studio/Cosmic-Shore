"""The school hall, on the night of the Christmas play, with everybody in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "thebackofthedonkey"
SEED = 5119
NAME = "The Back Half of the Donkey Is Not Speaking to the Front"
DESCRIPTION = "It has gone very well so far. One of the kings has been sick, but he did it in the gold. There are nine angels, because nine people's mothers rang up. All of the shepherds have got a tea towel on, and one of the tea towels has got a recipe on it for scones, and he has been reading it out. The sheep are the little ones. They were told to sit still and be sheep, and one of them has laid an egg. The innkeeper has only the one line. He is supposed to say that there is no room. But he looked at her, and it was his best friend, and he said, yes, come in, there is plenty. So now nobody knows what happens. The teacher is behind the curtain with the book, and she is whispering it, louder and louder. There are a hundred and forty mothers and fathers on very small chairs. The core is the star. It is cardboard. It has got silver paper on it, and it is on a string, and it is a boy called Leonard with his arms and legs out. He has not got a line. He has just seen his gran. He has been told that whatever he does he is not to wave."
ORIGIN = {
    "maker": "nine rehearsals and a glue stick",
    "today": "if you can see your gran then you can wave a little bit",
    "needs": "a stage with heavy curtains pulled back in folds, a painted night with cardboard hills and palm trees, a stable made out of a clothes horse, three small kings in very big crowns, shepherds with tea towels on their heads and crooks, sheep of cotton wool in a row, angels with wings of wire and halos on sticks, a donkey in two halves that are walking different ways, rows of tiny chairs going up and back with people's heads and cameras flashing, a piano, paper stars on strings, and in the middle an enormous wonky five pointed star with a beaming face with a tooth missing",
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


def star(w):
    """He has just seen his gran."""
    w.part = "leonard"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.30 * e, y - 0.12) < 0.13 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.54 * e, y + 0.12) < 0.13 for e in (-1, 1)):
                return RUBY
            if math.hypot(x, y) < 0.74:
                return W.BLUE
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.30 * e + 0.13 * math.cos(g), 0.08 + 0.13 * math.sin(g), 524)[0] for g in np.linspace(0, math.pi, 9)], 34, 28, 34, JADE, normal=FACE)
    w.part = "grin"
    w.rod([spot(FACE, 0.44 * math.cos(g), -0.16 + 0.34 * math.sin(g), 522)[0] for g in np.linspace(math.pi, math.tau, 17)], 32, 28, 36, RUBY, normal=FACE); w.rod([spot(FACE, x, -0.16, 522)[0] for x in np.linspace(-0.42, 0.42, 11)], 26, 28, 40, RUBY, normal=FACE)
    for j in range(6):
        if j == 3:
            continue                                                 # there is one missing
        p, m = spot(FACE, -0.29 + 0.116 * j, -0.24, 520); w.plate(p, m, UP, (46, 22, 52), W.BLUE)
    w.part = "point of the star"
    for j in range(5):
        g = math.pi / 2 + math.tau * j / 5 + 0.07
        d = X * math.cos(g) + UP * math.sin(g); s = np.cross(FACE, d); L = 330 if j else 300
        for q in range(7):
            wd = 330 * (1 - q / 7.3)
            n = max(1, int(wd / 58))
            for k in range(n):
                x = (k - (n - 1) / 2) * wd / n
                p = d * (500 + L * (q + 0.5) / 7) + s * x + FACE * 40
                if np.linalg.norm(p) > 545:
                    w.plate(p, FACE, d, (wd / n * 0.92, 30, L / 7 * 0.92), GOLD if (q + k) % 4 else W.BLUE)
        w.part = "hand and foot" if j else "point of the star"
        if j:
            ball(w, d * (520 + L), 34, UP, RUBY if j in (1, 4) else JADE, 18, 12)
        w.part = "point of the star"
    w.part = "string"
    w.rod([UP * 850, UP * 1040], 12, 12, 60, W.BLUE, normal=Z)


def hall(w):
    A0, A1 = math.pi / 2 + 0.95, math.pi / 2 + math.tau - 0.95
    w.part = "curtain"
    for e in (-1, 1):
        for k in range(9):
            a = math.pi / 2 + e * (0.62 + 0.062 * k)
            for q in range(13):
                y = 760 - 122 * q
                R = min(960, math.sqrt(max(0, 1085 ** 2 - (abs(y) + 60) ** 2)))
                pinch = 0.10 * math.exp(-((y + 160) / 200) ** 2) * (8 - k) / 8
                p = on_(a + e * pinch, y, R + 26 * math.cos(math.pi * k))
                if np.linalg.norm(p) < 1090:
                    w.plate(p, W.unit(on_(a + 0.5 * math.cos(math.pi * k), 0, 1)), UP, (58 * (1 - 3 * pinch), 16, 116), RUBY if k % 4 != 3 else GOLD)
    w.part = "painted night"
    n = 30
    for q in range(9):
        y = -340 + 128 * q; R = min(1010, math.sqrt(1110 ** 2 - (abs(y) + 62) ** 2))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            hill = -120 + 130 * math.sin(2.2 * a) + 60 * math.sin(5 * a)
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.93, 13, 120), JADE if y < hill else W.BLUE)
            if y > hill + 200 and (k * 5 + q * 3) % 13 == 0:
                w.part = "paper star"
                c = on_(a, y, R - 60)
                for j in range(5):
                    g = math.tau * j / 5; d = on_(a + math.pi / 2, 0, 1) * math.cos(g) + UP * math.sin(g); w.plate(c + d * 24, on_(a, 0, 1), d, (17, 10, 42), GOLD)
                w.part = "painted night"
    w.part = "stage"
    for k in range(34):
        a = math.tau * (k + 0.5) / 34
        for q in range(2):
            r = (600, 760)[q]
            w.plate(on_(a, -600, r), UP, on_(a, 0, 1), (math.tau * r / 34 * 0.92, 26, 150), W.BLUE if (k + q) % 5 else GOLD)


def cast(w):
    def at(a, r=700, y=-586):
        return on_(a, y, r), W.unit(on_(a, 0, 1) * 0.5 + Z * 0.8 if math.sin(a) > -0.3 else -on_(a, 0, 1))
    w.part = "king"
    for i, a in enumerate((2.55, 2.78, 3.01)):
        c, f = at(a); t = (RUBY, JADE, GOLD)[i]
        person(w, c, UP, f, t, legs=W.BLUE, k=1.5, arms=((1.2, 0.3), (1.2, 0.3)))
        w.plate(c + UP * 80 - f * 40, f, UP, (100, 11, 150), t); w.part = "very big crown"
        for q in range(2):
            w.ring(c + UP * (212 + 24 * q), UP, 48, 23, 14, 12, GOLD)
        for j in range(6):
            g = math.tau * j / 6; w.plate(c + on_(g, 266, 48), on_(g, 0, 1), UP, (20, 12, 36), GOLD if j % 2 else RUBY)
        w.part = "king"
    w.part = "shepherd"
    for i, a in enumerate((3.35, 3.60, 3.85)):
        c, f = at(a); s = np.cross(UP, f)
        person(w, c, UP, f, (GOLD, RUBY, JADE)[i], legs=W.BLUE, k=1.45, arms=((1.3, 0.4), (0.4, 0.3)))
        w.plate(c + UP * 218, UP, s, (70, 12, 78), W.BLUE); w.plate(c + UP * 178 - f * 36, f, UP, (76, 11, 84), W.BLUE); w.ring(c + UP * 206, UP, 38, 14, 11, 11, (RUBY, JADE, GOLD)[i])
        b = c + s * 92 + f * 20; w.rod([b, b + UP * 250, b + UP * 300 + s * 26, b + UP * 296 + s * 66, b + UP * 250 + s * 70], 15, 15, 44, GOLD, normal=f)
    w.part = "angel"
    for i in range(9):
        a = 4.2 + 0.20 * i; c, f = at(a, 720); s = np.cross(UP, f)
        person(w, c, UP, f, W.BLUE, legs=W.BLUE, k=1.25 + 0.12 * (i % 2), arms=((0.9, 0.2), (0.9, 0.2)))
        for e in (-1, 1):
            for j in range(3):
                w.plate(c - f * 34 + UP * (120 + 22 * j) + s * e * (50 + 12 * j), f, W.unit(s * e + UP * (0.2 + 0.4 * j)), (30, 9, 84), JADE)
        w.ring(c + UP * 226, W.unit(UP + s * 0.3 * (-1) ** i), 32, 11, 10, 11, GOLD)
    w.part = "sheep"
    for i in range(6):
        x = -310 + 124 * i; c = np.array([x, -800.0 + 0.0004 * x * x, 520.0]); f = W.unit(np.array([0.25 * (-1) ** i, 0, 1.0]))
        ball(w, c, 52, UP, W.BLUE, 26, 16); ball(w, c + f * 54 + UP * 20, 28, UP, RUBY if i != 3 else GOLD, 16, 12)
        for e in (-1, 1):
            w.plate(c + f * 50 + UP * 40 + np.cross(UP, f) * 32 * e, UP, np.cross(UP, f), (15, 10, 30), RUBY)
    w.part = "egg"
    ball(w, np.array([150.0, -850.0, 620.0]), 26, UP, GOLD, 16, 11, tall=1.3)
    w.part = "donkey, front half"
    for h_, (a, g) in enumerate(((6.42, 0.5), (6.84, 3.3))):
        c = on_(a, -430, 730); f = on_(g + math.pi / 2, 0, 1); s = np.cross(UP, f)
        w.part = ("donkey, front half", "donkey, back half")[h_]; t = (JADE, GOLD)[h_]
        for q in range(3):
            w.ring(c + f * (40 * q - 40), f, 62, 38, 22, 13, t)
        for e in (-1, 1):
            w.rod([c + s * 34 * e - UP * 54, c + s * 36 * e - UP * 150], 30, 28, 46, t, normal=f); w.plate(c + s * 36 * e - UP * 166 + f * 8, UP, f, (34, 20, 56), RUBY)
        if h_ == 0:
            w.rod([c + f * 70 + UP * 20, c + f * 130 + UP * 110], 56, 48, 50, t, normal=s); w.rod([c + f * 120 + UP * 124, c + f * 210 + UP * 90], 56, 50, 44, t, normal=UP, taper=lambda q: 1.1 - 0.3 * q)
            for e in (-1, 1):
                w.rod([c + f * 112 + UP * 150 + s * 22 * e, c + f * 100 + UP * 240 + s * 40 * e], 26, 13, 44, RUBY, normal=f); w.plate(c + f * 160 + UP * 122 + s * 32 * e, W.unit(s * e), UP, (18, 12, 20), GOLD)
        else:
            w.rod([c - f * 70 + UP * 20, c - f * 110 - UP * 30, c - f * 116 - UP * 90], 15, 15, 40, t, normal=s); w.plate(c - f * 116 - UP * 116, f, UP, (28, 15, 38), RUBY)
    w.part = "head in the front rows"
    for r_ in range(3):
        for i in range(13):
            x = -480 + 80 * i + 40 * (r_ % 2); z = 640 + 44 * r_ ; y = -640 - 70 * r_ if False else -700 - 74 * r_
            p = np.array([x, y, z - 120 * r_])
            if 600 < np.linalg.norm(p) < 1060 and abs(p[2]) > 0 and not (r_ == 0 and abs(x) < 380):
                ball(w, p, 25, UP, (JADE, GOLD, RUBY, W.BLUE)[(i * 3 + r_) % 4], 14, 10)


def build(w):
    star(w)
    cast(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leonard", "eye", "grin", "point of the star", "hand and foot", "string", "curtain", "painted night", "paper star", "stage", "king", "very big crown", "shepherd", "angel", "sheep", "egg", "donkey, front half", "donkey, back half", "head in the front rows")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Constellation", "cytoplasm": ("Snowflake", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
