"""Nine days underground, and nobody has seen the sun, and everybody is hungry at a different time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, line

KEY = "mightbebreakfast"
SEED = 4347
NAME = "It Might Be Breakfast"
DESCRIPTION = "It is four miles in. It took two days to carry everything. There are five tents, and a river, and a washing line with some socks on it that are never going to be dry. For the first day they kept to the time. Then Martin's watch stopped, and after that they just went to sleep when they were tired, and got up when they were not, and it all came loose. Some of them are having days that are thirty hours long. Priya thinks that it is Thursday. There is a pan of something on the stove, and it is either breakfast or it is supper, and they have agreed to call it soup. They are quite happy. They have found half a mile of new cave, and they have named most of it after the soup. The core is Martin. He is still asleep. He has got his helmet on, and the lamp is on too, and he said to wake him in the morning."
ORIGIN = {
    "maker": "a very long cave, five tents and a watch that stopped",
    "today": "if you cannot see the sun then it is whatever time you are hungry",
    "needs": "a big dark chamber with a river winding right round it on a bank of pebbles, five round tents glowing on their ledges with their doors open, a long washing line from wall to wall with odd socks and one large pair of long johns on it, a stove with a pan and three people round it, coils of rope, drips, and in the middle a sleeping face as big as a house with a beard and a caver's helmet and the lamp left on",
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


def martin(w):
    """He said to wake him in the morning."""
    s = np.cross(UP, FACE)
    brim = lambda d: d @ UP - 0.30 * (d @ FACE)
    w.part = "helmet"
    rows = 26
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 64))
        for k in range(n):
            d = at(la, math.pi / 2 + math.tau * (k + 0.5 * (i % 2)) / n)
            if brim(d) < 0.10:
                continue
            rib = abs(d @ s) < 0.07 or abs(abs(d @ s) - 0.42) < 0.05
            w.plate(d * (506 if not rib else 516), d, W.unit(np.cross(UP, d)), (57, 18, 58), RUBY if rib else GOLD)
    w.part = "brim"
    for k in range(62):
        a = math.tau * k / 62
        o = s * math.cos(a) + FACE * math.sin(a)
        d = W.unit(o + UP * (0.10 + 0.30 * max(-1, o @ FACE)))
        w.plate(d * 530, W.unit(UP - d * 0.3), np.cross(UP, o), (46, 14, 50), RUBY)
    w.part = "lamp"
    p, n = spot(FACE, 0, 0.72, 545)
    for q, (R, t) in enumerate(((78, RUBY), (56, GOLD), (32, W.BLUE))):
        w.ring(p + n * (12 + 4 * q), n, R, 44 - 8 * q, 20, max(8, int(R / 4.6)), t)
    for i in range(14):                                              # left on
        a = math.tau * i / 14
        o = s * math.cos(a) + np.cross(n, s) * math.sin(a)
        for q in range(2):
            c = p + n * (70 + 62 * q) + o * (74 + 26 * q)
            w.plate(c, o, W.unit(n + o * 0.42), (13, 6, 44), GOLD)
    w.part = "lids"
    for e in (-1, 1):
        for q in range(2):
            arc(w, FACE, UP, [((0.12 + 0.062 * i) * e, 0.13 - 0.085 * math.sin(math.pi * i / 4) - 0.10 * q) for i in range(5)], 36, 26, (JADE, RUBY)[q], lift=508)
    w.part = "nose"
    for q, (x, y, R) in enumerate(((0, 0.02, 44), (0, -0.09, 62))):
        p, n = spot(FACE, x, y, 520 + 12 * q)
        ball(w, p, R, n, RUBY, 31, 13)
    w.part = "beard"
    r = np.random.default_rng(6)
    for i in range(420):
        x, y = r.uniform(-0.78, 0.78), r.uniform(-1.05, 0.02)
        if y > -0.17 - 0.55 * (0.55 - abs(x)) * (abs(x) < 0.55) + 0.34 * max(0, abs(x) - 0.42):
            continue
        if abs(x) < 0.15 and abs(y + 0.50) < 0.055:
            continue
        p, n = spot(FACE, x, y, 502)
        g = W.unit(-UP + s * 0.55 * x + s * 0.5 * math.sin(9 * x + 7 * y))
        w.rod([p, p + g * 34 + n * 12, p + g * 66 + n * 5], 25, 13, 32, GOLD if i % 5 == 0 else JADE, normal=n, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "tache"
    for e in (-1, 1):
        for q in range(4):
            arc(w, FACE, UP, [((0.03 + 0.07 * i) * e, -0.23 - 0.045 * q - 0.012 * i * i + 0.03 * math.sin(i)) for i in range(5)], 23, 24, GOLD if q % 2 else JADE, lift=524)
    w.part = "mouth"
    p, n = spot(FACE, 0, -0.50, 506)
    w.ring(p, n, 46, 18, 16, 12, RUBY)
    w.part = "bag"                                                   # and the top of the sleeping bag
    for q in range(4):
        w.ring(-UP * (455 - 26 * q) - FACE * 40, UP, 262 + 40 * q, 24, 34, 40, (RUBY, GOLD)[q % 2])


def tent(w, c, f, k, t, t2):
    p, f, u, s = loose(c, UP, f)
    w.part = "tent"
    rows = 7
    for i in range(rows):
        la = math.pi / 2 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 130 * k / 44))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = f * math.cos(a) + s * math.sin(a)
            if o @ f * math.cos(la) > 0.72 and i < 5 and abs(o @ s) < 0.48 - 0.07 * i:
                continue
            d = o * math.cos(la) + u * math.sin(la) * 0.86
            band = abs(((a * 4 / math.tau) % 1) - 0.5) > 0.42
            w.plate(c + d * 130 * k, W.unit(d), W.unit(np.cross(u, o)), (30 * k, 10, 40), t2 if band else t)
    w.part = "door"
    pts = [p(108 * k, 0, 62 * k), p(116 * k, 52 * k, 46 * k), p(108 * k, 90 * k, 0), p(116 * k, 52 * k, -46 * k), p(108 * k, 0, -62 * k)]
    w.rod(pts, 17, 14, 42, t2, normal=f)
    for q in range(3):
        w.plate(p((60 + 40 * q) * k, 6, 0), u, s, (32 * k, 12, 88 * k), GOLD if t != GOLD else JADE)
    w.part = "guy"
    for a in (0.8, 2.3, -0.8, -2.3):
        o = f * math.cos(a) + s * math.sin(a)
        w.rod([c + o * 122 * k + u * 40 * k, c + o * 196 * k - u * 4], 6, 6, 56, W.BLUE, normal=u)
    w.part = "ledge"
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 11:
                w.plate(p(58 * i * k, -16, 58 * j * k), u, f, (54 * k, 20, 54 * k), W.BLUE)


def sock(w, c, along, k, t, t2):
    """One of a pair. Nobody knows where the other one is."""
    n = np.cross(along, UP)
    w.part = "sock"
    for q in range(5):
        w.plate(c - UP * (13 + 21 * q) * k, n, along, (19 * k, 12, 34 * k), t2 if q in (0, 2) else t)
    for q in range(2):
        w.plate(c - UP * 112 * k + along * (4 + 27 * q) * k, n, along, (26 * k, 12, 25 * k), t2 if q else t)
    w.plate(c + UP * 6, n, UP, (7, 16, 26), W.BLUE)


def line_(w):
    A, B = np.array([830.0, 590.0, 330.0]), np.array([-830.0, 640.0, 300.0])
    q = lambda t: A + (B - A) * t - UP * 90 * math.sin(math.pi * t) + Z * 230 * math.sin(math.pi * t)
    w.part = "string"
    w.rod([q(t) for t in np.linspace(0, 1, 30)], 7, 7, 62, W.BLUE, normal=UP)
    cols = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE), (RUBY, JADE), (JADE, GOLD))
    k = 0
    for i in range(18):
        t = 0.09 + 0.82 * i / 17
        if i in (11, 12, 13):
            continue
        c = q(t)
        sock(w, c - UP * 8, W.unit(q(t + 0.01) - q(t - 0.01)), 1.15, *cols[k % 5])
        k += 1
    w.part = "johns"                                                 # one large pair
    c, a = q(0.09 + 0.82 * 12 / 17) - UP * 10, W.unit(q(0.71) - q(0.69))
    n = np.cross(a, UP)
    for y in range(3):
        for x in range(4):
            w.plate(c + a * (x - 1.5) * 37 - UP * (18 + 35 * y), n, a, (32, 13, 34), W.BLUE if y else RUBY)
    for e in (-1, 1):
        for y in range(5):
            w.plate(c + a * (46 + 7 * y) * e - UP * (124 + 35 * y), n, a, (32, 13, 52 - 4 * y), RUBY if y == 4 else W.BLUE)


def river(w):
    """Four miles in."""
    n = 150
    for q in range(5):
        w.part = "river"
        for i in range(n):
            if (3 * i + 7 * q) % 13 == 0:
                continue
            a = math.tau * i / n
            y = -640 + 50 * math.sin(3 * a)
            R = 800 + 60 * math.sin(4 * a + 1) + (q - 2) * 31
            f = W.unit(on_(a + 0.02, 0, 1) - on_(a, 0, 1))
            c = on_(a, y + 8 * math.sin(17 * a + q), R)
            if np.linalg.norm(c) < 1105:
                w.plate(c, UP, f, (27, 8, math.tau * R / n * 0.86), (JADE, W.BLUE, JADE, RUBY, JADE)[q])
    w.part = "pebble"
    r = np.random.default_rng(9)
    for i in range(230):
        a = r.uniform(0, math.tau)
        R = 800 + 60 * math.sin(4 * a + 1) + r.choice((-1, 1)) * r.uniform(108, 190)
        c = on_(a, -650 + 50 * math.sin(3 * a), R)
        if np.linalg.norm(c) < 1100:
            w.plate(c, W.unit(UP + r.normal(0, 0.25, 3)), on_(r.uniform(0, 6), 0, 1), (r.uniform(24, 46), 20, r.uniform(28, 54)), W.BLUE if i % 4 else GOLD)


def soup(w):
    """They have agreed to call it soup."""
    c = np.array([360.0, -455.0, 700.0])
    w.part = "ledge"
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 12:
                w.plate(c + X * 56 * i + Z * 56 * j - UP * 14, UP, X, (52, 20, 52), W.BLUE)
    w.part = "stove"
    for q in range(3):
        a = math.tau * q / 3
        w.rod([c + on_(a, 0, 54), c + on_(a, 40, 34)], 9, 9, 40, GOLD, normal=on_(a, 0, 1))
        w.rod([c + on_(a + 1, 6, 20), c + on_(a + 1, 36, 12)], 22, 8, 34, RUBY, normal=on_(a + 1, 0, 1), taper=lambda t: 1.1 - 0.8 * t)
    w.part = "pan"
    for h, R in ((52, 52), (80, 56)):
        w.ring(c + UP * h, UP, R, 25, 10, 14, JADE)
    w.ring(c + UP * 78, UP, 30, 9, 34, 9, GOLD)
    w.rod([c + UP * 86 + X * 60, c + UP * 96 + X * 160], 14, 9, 50, RUBY, normal=UP)
    for q in range(3):
        g = on_(2.1 * q, 0, 1)
        w.rod([c + UP * (104 + 16 * u) + g * (14 + 10 * math.sin(1.3 * u)) for u in range(9)], 13, 6, 30, W.BLUE, normal=g, taper=lambda t: 1.1 - 0.7 * t)
    for i, t in enumerate((RUBY, JADE, GOLD)):
        a = 0.6 + math.tau * i / 3
        f = c + on_(a, 0, 138)
        person(w, f, UP, on_(a + math.pi, 0, 1), t, k=1.5, arms=((1.2, 0.2), (0.6, -0.4)))
        w.part = "hat"
        w.ring(f + UP * 140, UP, 19, 16, 9, 9, GOLD if t != GOLD else JADE)
        w.plate(f + UP * 145 + on_(a + math.pi, 0, 24), on_(a + math.pi, 0, 1), UP, (14, 9, 14), W.BLUE)


def rope(w):
    for i, (a, y) in enumerate(((1.98, 640), (3.4, -330), (5.0, 420), (0.25, -300))):
        c = on_(a, y, math.sqrt(1050 ** 2 - y * y) - 30)
        n = W.unit(-c)
        w.part = "rope"
        for q in range(4):
            w.ring(c + n * 13 * (q - 1.5), W.unit(n + W.tangent_pair(n)[0] * 0.12 * (q - 1.5)), 66 + 5 * (q % 2), 11, 11, 18, (GOLD, RUBY, JADE)[i % 3])
        w.rod([c - UP * 66, c - UP * 130 + n * 12, c - UP * 200 - n * 4], 12, 12, 50, (GOLD, RUBY, JADE)[i % 3], normal=n)


def drips(w):
    w.part = "straw"
    r = np.random.default_rng(14)
    for k in range(90):
        a = 2.39996 * k
        q = 130 + 760 * math.sqrt((k + 0.5) / 90)
        top = on_(a, math.sqrt(1092 ** 2 - q * q), q)
        L = r.uniform(70, 190) * (1 if top @ Z < 700 else 0.4)
        w.rod([top, top - UP * L], 34, 34, 42, (W.BLUE, W.BLUE, JADE, RUBY)[k % 4], normal=X, taper=lambda t: 1.1 - 0.85 * t)
        w.plate(top - UP * (L + 26), X, UP, (9, 9, 17), GOLD)


def build(w):
    martin(w)
    for i, (a, y, R) in enumerate(((2.55, -120, 790), (3.60, 90, 800), (4.65, -110, 800), (5.65, 120, 800), (0.32, 40, 800))):
        c = on_(a, y, R)
        tent(w, c, W.unit(-c * np.array([1, 0, 1]) + on_(a + 1.57, 0, 500)), 1.05, (RUBY, GOLD, JADE, RUBY, GOLD)[i], (GOLD, JADE, RUBY, JADE, RUBY)[i])
    line_(w)
    river(w)
    soup(w)
    rope(w)
    drips(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "helmet", "brim", "lamp", "lids", "nose", "beard", "tache", "mouth", "bag", "tent", "door", "sock", "johns", "river", "pan", "rope", "straw")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Veins", "cytoplasm": ("Breakfast", "layers"), "sky": "Overhang"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "Chelifer", "element": "Time", "count": 4},
    {"species": "Deinopis", "element": "Charge", "count": 3},
    {"species": "CaveFish", "element": "Space", "count": 4},
]
HIVES = []
