"""A statue in a square, which was hollow, and nobody had thought about it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "beesinthegeneral"
SEED = 5023
NAME = "There Are Bees in the General"
DESCRIPTION = "He is made of bronze and he is on a horse. He won something. It is on the plate, but there is a bush. He has been pointing at the shoe shop for a hundred and twenty years. He is hollow, as it is cheaper, and there is a small hole in one ear where the man had a bit of trouble. Well, in May some bees went by, looking for somewhere, and one of them went in and had a look round, and came out, and told everybody. There are sixty thousand in there now. They have done out the head, and they are half way down the horse. You can hear him from the bus stop. He hums. When it gets hot, he drips. It comes out of his nose, quite slowly, and it is very good honey, and the baker puts a pan under it on Fridays. The mayor got up on a ladder to have a word. He came down with a jar. The core is the General. He was always said to be a hard sort of man. But he has got a warm feeling, in his head, and it has been there since May, and he does not want anybody to do anything about it."
ORIGIN = {
    "maker": "a sculptor who was saving on bronze",
    "today": "if he hums then do not lean on him",
    "needs": "huge curved sheets of honeycomb hanging all round one behind another with six sided cells some full and some with a lid on, files of bees looping in and out of a bronze ear in long lines, honey coming down in slow gold ropes, a town square below with a fountain and lamp posts and a bus stop, a mayor in a chain up a ladder with a jar, a baker with a pan, a brass band looking up, pigeons who have moved out, a big stone plinth with a wreath on it, and in the middle the head of a general with a cocked hat and a great moustache and honey on the end of his nose",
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


def general(w):
    """He has got a warm feeling."""
    w.part = "bronze"
    def skin_(x, y, d):
        if d[1] > 0.56:
            return None
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.33 * e, y - 0.20) < 0.14:
                    return None
        if d[1] < -0.74:
            return RUBY if int(math.atan2(d[2], d[0]) * 8) % 2 else JADE         # his collar
        return JADE if math.sin(5 * d[0] + 2) * math.sin(6 * d[1] + 3 * d[2]) > -0.22 else W.BLUE   # he has gone green
    coat(w, skin_, 1250, 490)
    w.part = "hat"                                                   # cocked, both ends
    for q in range(7):
        n = 34
        for k in range(n):
            a = math.tau * k / n
            r = 330 - 30 * q
            c = on_(a, 0, 1)
            x = c[0] * r * (1.62 - 0.05 * q)
            up = 262 + 44 * q + 150 * (abs(c[0]) ** 3) * (1 - q / 9)
            z = c[2] * r * 1.18
            w.plate(np.array([x, up, z]), W.unit(np.array([c[0], 0.4, c[2]])), UP, (math.tau * r * 1.3 / n * 0.86, 24, 43), GOLD if q == 0 or q == 6 else RUBY)
    p = UP * 430 + FACE * 390
    for R, t in ((58, GOLD), (36, JADE), (16, GOLD)):
        w.ring(p + FACE * (60 - R) * 0.5, W.unit(FACE + UP * 0.3), R, 20, 17, max(6, int(math.tau * R / 24)), t)
    for q in range(5):
        w.rod([UP * 560 + X * 60 * (q - 2), UP * 650 + X * 100 * (q - 2) - Z * 20, UP * 690 + X * 160 * (q - 2) - Z * 60], 36, 14, 44, W.BLUE if q % 2 else JADE, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.33 * e, 0.20, [(72, 20, GOLD), (48, 18, W.BLUE), (24, 17, RUBY)], 508)
        P = [spot(FACE, (0.16 + 0.36 * t) * e, 0.40 + 0.06 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 7)]
        w.rod(P, 40, 30, 38, RUBY, normal=FACE)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.02, 540)
    ball(w, p, 62, UP, W.BLUE, 25, 12, tall=1.35)
    w.part = "moustache"
    for e in (-1, 1):
        for q in range(3):
            P = [spot(FACE, (0.06 + 0.72 * t) * e, -0.27 - 0.09 * q - 0.10 * math.sin(math.pi * t) + 0.32 * t ** 3, 520 + 50 * math.sin(math.pi * t) - 9 * q)[0] for t in np.linspace(0, 1, 10)]
            w.rod(P, 42, 28, 48, RUBY, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "ear"
    for e in (-1, 1):
        for R in (76, 44):
            w.ring(X * (505 + (76 - R) * 0.2) * e + UP * 40, X * e, R, 34, 24, max(8, int(math.tau * R / 34)), GOLD)
    w.part = "honey"                                                 # when it gets hot
    p, n = spot(FACE, 0, -0.13, 610)
    w.rod([p, p - UP * 90, p - UP * 210 + X * 6, p - UP * 330 - X * 6, p - UP * 440], 34, 34, 40, GOLD, normal=FACE, taper=lambda t: 1.25 - 0.75 * t)
    ball(w, p - UP * 480, 38, UP, GOLD, 21, 12)


def comb(w, a, y0, y1, half, r, i):
    """One sheet, both sides open."""
    s6 = 56.0
    rows = int((y1 - y0) / (s6 * 0.866 * 1.0))
    for q in range(rows):
        y = y1 - s6 * 0.866 * (q + 0.5)
        x = (y1 - y) / (y1 - y0)
        h = half * math.sqrt(max(0.02, 1 - x ** 2.4))
        m = int(h * r / s6)
        for k in range(-m, m + 1):
            g = a + (k + 0.5 * (q % 2)) * s6 / r
            c = on_(g, y, r + 22 * math.sin(2.4 * x + 3 * (g - a)))
            if np.linalg.norm(c) > 1110 or np.linalg.norm(c) < 640:
                continue
            v = (q * 5 + k * 3) % 9
            if v == 4 and x > 0.3:
                continue
            w.ring(c, on_(g, 0, 1), 23.5, 40, 6.5, 6, (GOLD, RUBY, JADE)[i % 3] if x > 0.55 or v in (0, 5) else W.BLUE)
            if x < 0.42 and v % 2:
                w.plate(c - on_(g, 0, 16), on_(g, 0, 1), UP, (28, 9, 28), GOLD)


def combs(w):
    w.part = "comb"
    for i, (a, r, h) in enumerate(((0.36, 830, 0.27), (-0.20, 960, 0.27), (-0.74, 830, 0.27), (-1.30, 960, 0.27), (-1.86, 830, 0.27), (-2.42, 960, 0.27), (-2.96, 830, 0.27), (-3.46, 940, 0.22))):
        comb(w, a, -330 + 70 * math.sin(2 * i), 600 if r < 900 else 540, h * 1.12, r, i)
    w.part = "drip"
    for i in range(16):
        a = 2.75 + 0.27 * i * 1.02
        c = on_(a, -300 + 50 * math.sin(2.2 * i), 890)
        L = 90 + 130 * abs(math.sin(1.7 * i))
        w.rod([c, c - UP * L * 0.5, c - UP * L], 24, 22, 44, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.6 * t)
        ball(w, c - UP * (L + 22), 23, UP, GOLD, 16, 9)


def bee(w, c, f, k, i):
    s = W.unit(np.cross(UP, f))
    for q, (R, t) in enumerate(((15, W.BLUE), (20, GOLD), (21, RUBY), (15, GOLD))):
        w.plate(c + f * (22 - 15 * q) * k, f, UP, (R * 1.7 * k, 13 * k, R * 1.7 * k), t)
    for e in (-1, 1):
        w.plate(c + UP * 24 * k + s * 24 * e * k - f * 2, W.unit(UP + s * 0.5 * e), W.unit(s * e - f * 0.4), (17 * k, 7, 40 * k), JADE if i % 2 else W.BLUE)


def bees(w):
    w.part = "bee"                                                   # one of them told everybody
    for e in (-1, 1):
        P0 = X * 560 * e + UP * 40
        for j in range(3):
            for i in range(13):
                t = i / 12
                a = (0.0 if e > 0 else math.pi) - e * (0.35 + 0.75 * j) * t * 1.35
                F = lambda t_: on_((0.0 if e > 0 else math.pi) - e * (0.35 + 0.75 * j) * t_ * 1.35, 40 + 250 * math.sin(2.6 * t_ + j) * (1 if j % 2 else -1) * t_, 580 + 170 * t_ + 40 * math.sin(9 * t_))
                c, c2 = F(t), F(t + 0.03)
                bee(w, c, W.unit((c2 - c) * (1 if i % 2 else -1)), 1.2, i + j)


def square(w):
    w.part = "mayor"
    c = np.array([-560.0, -330.0, 560.0])
    g = W.unit(np.array([0.7, 0, -0.4]))
    s = np.cross(UP, g)
    for e in (-1, 1):
        w.rod([c + s * 34 * e + g * 34 - UP * 430, c + s * 30 * e + g * 50 + UP * 130], 14, 14, 52, JADE, normal=g)
    for q in range(11):
        w.plate(c + g * (34 + 1.5 * q) + UP * (-400 + 46 * q), g, s, (12, 11, 60), JADE)
    person(w, c, UP, g, RUBY, legs=W.BLUE, k=2.0, arms=((1.6, 0.2), (1.2, 0.4)))
    w.ring(c + UP * 128, W.unit(UP + g * 0.5), 40, 11, 12, 13, GOLD)
    w.ring(c + UP * 186, UP, 33, 38, 13, 10, RUBY)
    b = c + UP * 118 + g * 100
    for q in range(2):
        w.ring(b + UP * 28 * q, UP, 26, 25, 10, 9, GOLD if q == 0 else W.BLUE)
    w.part = "baker"
    c = np.array([260.0, -740.0, 660.0])
    g = W.unit(np.array([-0.7, 0, 0.35]))
    person(w, c, UP, g, W.BLUE, legs=JADE, k=2.0, arms=((1.4, 0.2), (1.4, 0.2)))
    for q, R in enumerate((30, 40, 36)):
        w.ring(c + UP * (184 + 22 * q), UP, R, 20, 14, 10, W.BLUE)
    w.ring(c + UP * 104 + g * 106, UP, 46, 16, 12, 15, RUBY)
    w.part = "band"
    for i in range(7):
        a = 3.55 + 0.36 * i
        c = on_(a, -570, 800)
        g = -on_(a, 0, 1)
        person(w, c, UP, g, (RUBY, JADE)[i % 2], legs=W.BLUE, k=1.6, arms=((1.5, 0.2), (1.3, 0.3)))
        b = c + UP * 100 + g * 62
        for q, R in enumerate((14, 18, 30, 46)):
            w.ring(b + g * 24 * q + UP * 9 * q, W.unit(g + UP * 0.4), R, 22, 10, max(6, int(math.tau * R / 24)), GOLD)
    w.part = "lamp post"
    for i, a in enumerate((0.62, 0.12, -0.42, 2.52, 3.02, -1.10, -2.05)):
        c = on_(a, -600, 900)
        w.rod([c, c + UP * 270], 17, 17, 48, JADE, normal=X)
        for q, R in enumerate((20, 28, 18)):
            w.ring(c + UP * (292 + 23 * q), UP, R, 20, 11, 7, GOLD if q == 1 else JADE)
    w.part = "stone"
    for q in range(4):
        r = 520 + 118 * q
        for k in range(int(math.tau * r / 96)):
            a = math.tau * (k + 0.5 * (q % 2)) / int(math.tau * r / 96)
            w.plate(on_(a, -620 - 4 * q, r), UP, on_(a, 0, 1), (106, 20, 86), RUBY if (k + 3 * q) % 9 == 0 else W.BLUE)
    w.part = "pigeon"                                                # who have moved out
    for i in range(10):
        a = 2.65 + 0.47 * i
        c = on_(a, 640 + 40 * math.sin(3 * i), 620)
        f = W.unit(on_(a + math.pi / 2, 0.15, 1))
        s = W.unit(np.cross(UP, f))
        w.rod([c - f * 36, c, c + f * 32], 28, 25, 31, W.BLUE, normal=UP, taper=lambda t: 0.8 + 0.4 * t)
        for e in (-1, 1):
            w.rod([c + s * 12 * e, c + s * 56 * e + UP * 34, c + s * 98 * e + UP * 18], 36, 8, 48, JADE if i % 2 else RUBY, normal=UP, taper=lambda t: 1.1 - 0.5 * t)


def build(w):
    general(w)
    square(w)
    bees(w)
    combs(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bronze", "hat", "eye", "nose", "moustache", "ear", "honey", "comb", "drip", "bee", "mayor", "baker", "band", "lamp post", "stone", "pigeon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Honeycomb", "cytoplasm": ("Ancientgames", "streams"), "sky": "Whosnext"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
