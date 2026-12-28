"""A larder in a big old house, with the door shut, at a quarter to four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "savingitforsomething"
SEED = 5120
NAME = "They Are Saving It for Something Nice"
DESCRIPTION = "It is cold in here, and it smells of apples and string. There are nine shelves, and they go all of the way round. There is jam from every summer since the war, and there is a jar at the back that just says no. There is a ham. There are onions in a plait, and a cheese that has to have a wash on Fridays, and a jelly in the shape of a castle, and nobody has ever been able to work out how the pheasant got in. It is all being saved. If you ask them what for, they say, for something nice. Last year they had something nice, and they had it with toast. There are six mice, and they do not take very much. They have a rota. And there is a small boy sitting on the flour bin with the door shut behind him. He is not hungry. He only wanted to see. The core is the blancmange. It is for Sunday. It is pink, and it is a rabbit, because that is the only mould that they have got, and it looked perfect from the front this morning, and it still does. He has been going in from behind, with a dessert spoon, since Wednesday. It has started to lean. There is one more spoonful in it, and then it is going to look round."
ORIGIN = {
    "maker": "a very careful cook and one small boy",
    "today": "if you go in from the back then nobody will know until Sunday",
    "needs": "round and round shelves reaching up to a ceiling with hooks, hundreds of jam jars with cloth hats on tied with string, plaits of onions, hams and sausages and a pheasant hanging, wheels of cheese with a wedge gone, a jelly like a castle, pies with crimped edges and steam holes, a tower of eggs, bottles, sacks, a marble slab with a fish on it, six mice in a line carrying one biscuit, a boy on a bin with cream on his face and a spoon behind his back, a key, and in the middle a colossal pink wobbly rabbit made in a mould, with ribs, long ears laid back, currants for eyes, sitting on a frilly plate, and with its whole back scooped out",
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
    """It looked perfect from the front this morning, and it still does."""
    w.part = "blancmange"
    def skin_(x, y, d):
        if d @ FACE < -0.50 and y > -0.5:
            return None                                              # he has been going in from behind
        if d @ FACE > 0 and any(math.hypot(x - 0.34 * e, y - 0.18) < 0.10 for e in (-1, 1)):
            return None
        return W.BLUE if d[1] < -0.62 else RUBY
    coat(w, skin_, 1300, 490)
    w.part = "rib of the mould"
    for k in range(13):
        g = math.pi / 2 + (k - 6) * 0.40
        if abs(k - 6) < 2:
            continue
        P = [np.array([math.cos(t) * math.cos(g), math.sin(t), math.cos(t) * math.sin(g)]) * 520 for t in np.linspace(-0.62, 0.86, 13)]
        w.rod([p for p in P if not (W.unit(p) @ FACE < -0.5)], 40, 34, 56, RUBY, normal=on_(g, 0, 1))
    w.part = "ear"
    for e in (-1, 1):
        b = W.unit(X * 0.30 * e + UP * 0.95) * 500; u = W.unit(UP + X * (0.30 * e + 0.12) - FACE * 0.18); s = W.unit(np.cross(u, FACE))
        for q in range(7):
            wd = 130 * math.sin(math.pi * (0.22 + 0.70 * q / 6)) + 26
            for k in (-1, 0, 1):
                w.plate(b + u * (34 + 58 * q) + s * k * wd / 3 + FACE * (0 if k else -12), FACE, u, (wd / 3 * 0.93, 46 if k else 28, 54), RUBY if k else W.BLUE)
    w.part = "currant eye"
    for e in (-1, 1):
        ball(w, spot(FACE, 0.34 * e, 0.18, 520)[0], 58, UP, JADE, 30, 18); p = spot(FACE, 0.31 * e, 0.22, 590)[0]; w.plate(p, FACE, UP, (18, 12, 18), GOLD)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 528)[0], 44, UP, GOLD, 24, 16)
    for e in (-1, 1):
        w.rod([spot(FACE, e * (0.02 + 0.15 * t), -0.22 - 0.10 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 26, 26, 34, JADE, normal=FACE)
        ball(w, spot(FACE, 0.30 * e, -0.24, 528)[0], 74, UP, RUBY, 34, 18)
    w.part = "paw"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.34 * e, -0.66, 520)[0], spot(FACE, 0.30 * e, -0.74, 590)[0], spot(FACE, 0.28 * e, -0.78, 650)[0]], 104, 76, 50, RUBY, normal=UP)
    w.part = "frilly plate"
    for q in range(3):
        R = (420, 510, 596)[q]; n = 44
        for k in range(n):
            g = math.tau * k / n; d = on_(g, 0, 1); w.plate(d * R + UP * (-432 + 14 * q + (18 * math.cos(math.pi * k) if q == 2 else 0)), W.unit(UP - d * 0.2), d, (math.tau * R / n * 0.9, 20, 82), JADE if q == 2 and k % 2 else W.BLUE)
    w.part = "spoon"
    b = -FACE * 560 + UP * 130; w.ring(b, W.unit(UP - Z * 0.4), 42, 14, 34, 12, JADE); w.rod([b - Z * 50 + UP * 10, b - Z * 240 + UP * 110], 20, 12, 56, JADE, normal=UP)


def shelves(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    m = 0
    for q in range(7):
        y = -560 + 176 * q
        R = min(860, math.sqrt(1050 ** 2 - (abs(y) + (150 if y > 0 else 0)) ** 2))
        w.part = "shelf"
        n = 38
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n; w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (112, 17, (A1 - A0) * R / n * 0.93), W.BLUE)
            if k % 5 == 0:
                w.plate(on_(a, y - 40, R + 36), on_(a + math.pi / 2, 0, 1), W.unit(UP + on_(a, 0, 0.8)), (15, 17, 78), W.BLUE)
        L = 0.0; T = (A1 - A0) * R
        while L < T - 70:
            h = math.sin(12.9898 * m + 5) * 43758.5453; h -= math.floor(h); m += 1
            kind = int(h * 53) % 9; W_ = 92 if kind < 5 else 190
            a = A0 + (L + W_ / 2) / R; L += W_
            c = on_(a, y + 10, R - 4); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); t = (RUBY, GOLD, JADE)[int(h * 977) % 3]
            if kind < 5:                                             # jam
                w.part = "jam jar"
                for j in range(2):
                    w.ring(c + UP * (22 + 36 * j), UP, 32, 35, 14, 6, t)
                w.part = "cloth hat"
                w.ring(c + UP * 80, UP, 31, 13, 24, 6, (GOLD, JADE, W.BLUE)[int(h * 311) % 3]); w.plate(c + UP * 90, UP, s, (44, 10, 44), (GOLD, JADE, W.BLUE)[int(h * 311) % 3])
                if m % 3 == 0:
                    w.plate(c + UP * 40 + o * 44, o, s, (32, 7, 36), W.BLUE)
            elif kind == 5:                                          # it has to have a wash on Fridays
                w.part = "cheese"
                for j in range(13):
                    if j in (9, 10):
                        continue
                    g = math.tau * j / 13; d = s * math.cos(g) + o * math.sin(g); w.plate(c + UP * 40 + d * 58, d, UP, (32, 24, 66), GOLD)
                w.ring(c + UP * 78, UP, 32, 10, 52, 10, GOLD)
            elif kind == 6:
                w.part = "pie"
                w.ring(c + UP * 24, W.unit(UP), 66, 34, 18, 11, W.BLUE); w.ring(c + UP * 48, UP, 78, 15, 21, 13, GOLD); ball(w, c + UP * 44, 52, UP, GOLD, 34, 13, skip=lambda d: d[1] < 0.2)
            elif kind == 7:
                w.part = "jelly like a castle"
                for j in range(3):
                    w.ring(c + UP * (18 + 30 * j), UP, 60 - 8 * j, 27, 22, 9, RUBY)
                for j in range(5):
                    g = math.tau * j / 5; w.plate(c + UP * 112 + (s * math.cos(g) + o * math.sin(g)) * 36, o, UP, (22, 20, 34), RUBY)
            else:
                w.part = "egg"
                for lay, nn_ in enumerate((4, 3, 2)):
                    for j in range(nn_):
                        w.plate(c + UP * (24 + 36 * lay) + s * 42 * (j - (nn_ - 1) / 2), o, UP, (24, 34, 40), W.BLUE); w.plate(c + UP * (24 + 36 * lay) + s * 42 * (j - (nn_ - 1) / 2), o, s, (24, 24, 37), W.BLUE)


def hanging(w):
    w.part = "hook"
    kinds = "osphsohpsoh"
    for i, k_ in enumerate(kinds):
        a = math.pi / 2 + (i - 5) * 0.50 + 0.25; top = on_(a, 820, 390); o, s = W.unit(on_(a, 0, 1)), on_(a + math.pi / 2, 0, 1)
        w.part = "hook"; w.rod([top + UP * 40, top - UP * 20], 12, 12, 40, W.BLUE, normal=o)
        c = top + o * 130 - UP * 30; w.rod([top - UP * 10, c], 8, 8, 50, W.BLUE, normal=UP)
        if k_ == "o":
            w.part = "plait of onions"
            for j in range(6):
                p = c - UP * 46 * j + s * 24 * (-1) ** j; ball(w, p, 25, UP, GOLD, 15, 10)
        elif k_ == "s":
            w.part = "sausages"
            for e in (-1, 1):
                for j in range(4):
                    w.rod([c + s * (24 + 8 * j) * e - UP * (20 + 58 * j), c + s * (32 + 8 * j) * e - UP * (66 + 58 * j)], 30, 28, 46, RUBY, normal=o)
        elif k_ == "p":
            w.part = "pheasant"
            w.rod([c, c - UP * 70, c - UP * 150], 60, 52, 48, JADE, normal=o, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t)); ball(w, c - UP * 190, 24, UP, RUBY, 15, 10)
            for j in range(3):
                w.rod([c + s * 14 * (j - 1), c + UP * 60 + s * 40 * (j - 1), c + UP * 100 + s * 70 * (j - 1)], 14, 7, 44, GOLD, normal=o)
        else:
            w.part = "ham"
            w.rod([c, c - UP * 60, c - UP * 130, c - UP * 190], 90, 74, 48, RUBY, normal=o, taper=lambda t: 0.45 + 0.75 * t); w.ring(c - UP * 4, UP, 22, 16, 11, 8, GOLD)


def floor_(w):
    w.part = "small boy"
    c = np.array([-420.0, -600.0, 560.0]); f = W.unit(np.array([0.35, 0, 1.0])); s = np.cross(UP, f)
    w.ring(c - UP * 90, UP, 84, 60, 20, 17, W.BLUE); w.ring(c - UP * 34, UP, 90, 24, 22, 18, GOLD)
    person(w, c - UP * 14, UP, f, JADE, legs=RUBY, k=1.35, arms=((0.4, 0.2), (0.4, 0.2))); w.plate(c + UP * 146 + f * 34, f, s, (17, 11, 52), W.BLUE)
    w.part = "mouse"                                                 # they have a rota
    for i in range(6):
        x = -170 + 118 * i; p = np.array([x, -860.0 + 0.0006 * x * x, 480.0])
        w.rod([p - X * 40, p + X * 30], 40, 36, 34, W.BLUE, normal=UP, taper=lambda t: 1.15 - 0.4 * t); w.plate(p + X * 52, X, UP, (15, 20, 15), RUBY); w.rod([p - X * 50, p - X * 80 + UP * 16, p - X * 100 + UP * 6], 7, 7, 28, RUBY, normal=Z)
        for e in (-1, 1):
            w.ring(p + X * 14 + UP * 30 + Z * 15 * e, X, 13, 9, 9, 7, RUBY)
    w.part = "biscuit"
    for i in range(5):
        w.plate(np.array([-110 + 118 * i, -802.0, 480.0]), UP, X, (96, 20, 108), GOLD)
    w.part = "sack"
    for (x, z, t) in ((560.0, 480.0, W.BLUE), (680.0, 330.0, GOLD)):
        c = np.array([x, -640.0, z])
        for q in range(5):
            w.ring(c + UP * 42 * q, UP, (76, 86, 82, 62, 34)[q], 39, 20, 16, t if q != 2 else JADE)


def build(w):
    rabbit(w)
    floor_(w)
    hanging(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "blancmange", "rib of the mould", "ear", "currant eye", "nose", "paw", "frilly plate", "spoon", "shelf", "jam jar", "cloth hat", "cheese", "pie", "jelly like a castle", "egg", "hook", "plait of onions", "sausages", "pheasant", "ham", "small boy", "mouse", "biscuit", "sack")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cheeseboard", "membrane": "Attic", "cytoplasm": ("Larder", "clumps"), "sky": "Pantry"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
