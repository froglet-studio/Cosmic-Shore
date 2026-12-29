"""A dragon's cave, with the dragon out, and a hen."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned, line

KEY = "willhatch"
SEED = 3677
NAME = "It Will Hatch When It Is Ready"
DESCRIPTION = "The dragon has only gone to see about some cows. She did not leave a note. And a hen had got out of a yard in the spring, and it came on to rain, and there was a cave, and in the cave somebody had gone off and left all of these. Well. You do not just walk past. They were stone cold. Some of them were as big as she was. She has got round to every one of them, twice a day, and turned it over, and told it about the yard. The ones in the big nest she does herself. The core is the hen. One of them has started to tap. She has heard about tapping. It is a good sign. She does think that it is a bit loud, and that chicks do not as a rule make the floor warm, but they are all different, and she is not going to say anything to put it off."
ORIGIN = {
    "maker": "a dragon in a hurry and a hen with nothing on",
    "today": "you can be a mother to anything if you do not look at it too closely",
    "needs": "a cave floor of round stone nests with rims, each one full of great coloured eggs, points of rock hanging down with water dripping off them, and one very large pleased hen sitting on the biggest nest of all",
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


def egg(w, c, r, team, axis):
    """Some of them were as big as she was."""
    ball(w, c, r, axis, team, 27, 11)


def nests(w):
    """Somebody had gone off and left all of these."""
    r = np.random.default_rng(12)
    n = 0
    for d in W.fibonacci(66):
        if d[1] > 0.30 or d @ Z > 0.70:
            continue
        up = -d
        c = d * 1090
        R = 108 + 24 * math.sin(5 * n)
        a, b = W.tangent_pair(up)
        team = (GOLD, JADE, RUBY)[n % 3]
        w.part = "rim"
        for j, (h, g) in enumerate(((14, 0.0), (40, 10.0), (64, 4.0))):
            k = int(math.tau * (R + g) / 42)
            for q in range(k):
                f = math.tau * (q + 0.5 * (j % 2)) / k
                o = a * math.cos(f) + b * math.sin(f)
                w.plate(c + o * (R + g) + up * h, W.unit(o + up * 0.2 * (j - 1)), up, (math.tau * (R + g) / k * 0.93, 15, 24), team if j == 2 else W.BLUE)
        w.part = "clutch"
        s = 41 + 5 * math.sin(3 * n)
        spots = [(0.0, 0.0)] + [(R * 0.62, math.tau * q / 4 + n) for q in range(4)]
        for q, (e, f) in enumerate(spots[1:4 + n % 2]):
            egg(w, c + (a * math.cos(f) + b * math.sin(f)) * e + up * (30 + s + (14 if q == 0 else 0)), s, (GOLD, JADE, RUBY)[(n + 1 + q % 2) % 3], W.unit(r.normal(0, 1, 3)))
        n += 1


def drips(w):
    """It came on to rain."""
    r = np.random.default_rng(8)
    for k, d in enumerate(W.fibonacci(170)):
        if d[1] < 0.18 or d @ Z > 0.74:
            continue
        w.part = "tooth"
        long = r.uniform(120, 330) * (0.5 + 0.7 * d[1])
        a = d * 1115
        end = a - UP * long
        if np.linalg.norm(end) < 760 or abs(end[0]) < 330 and end[2] > -200:
            end = a - UP * long * 0.4
        limb(w, [a, end], 34, (W.BLUE, W.BLUE, JADE)[k % 3], 40, lambda t: 1.05 - 0.85 * t)
        if k % 2:
            w.part = "drip"
            for g in (40, 96, 180):
                c = end - UP * g
                if np.linalg.norm(c) > 600:
                    w.plate(c, W.unit(Z + X * 0.4), UP, (11, 9, 26), JADE)


def hen(w):
    """You do not just walk past."""
    s = np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.34, ((20, W.BLUE, 26), (54, JADE, 27)), lift=486)
        arc(w, FACE, UP, [(0.24 * e, 0.60), (0.42 * e, 0.62), (0.58 * e, 0.52)], 24, 18, RUBY, lift=486)
    w.part = "beak"
    p, o = spot(FACE, 0, 0.06, 470)
    for half, team in ((1, GOLD), (-1, GOLD)):
        for t in range(5):
            wd = 92 * (1 - t / 5.6)
            for q in (-1, 0, 1):
                c = p + FACE * (12 + 40 * t) + UP * (half * (30 - 4.5 * t) - 5 * t) + s * q * wd * 0.62
                w.plate(c, W.unit(UP * half + s * 0.55 * q + FACE * 0.25), FACE, (wd * 0.60, 15, 37), team)
    w.part = "comb"
    for g in (-1, 0, 1):                                         # what hangs under the beak
        for t in range(3 if g else 4):
            c, n = spot(FACE, 0.075 * g, -0.14 - 0.085 * t, 492)
            w.plate(c, n, UP, (36 - 5 * t, 20, 38), RUBY)
    for q in range(6):                                           # and what stands on top
        d = W.unit(FACE * (0.62 - 0.22 * q) + UP * 0.80)
        for t in range(2 + (q in (1, 2, 3, 4))):
            w.plate(d * (494 + 50 * t), X, d, (62 - 13 * t, 74 - 10 * t, 47), RUBY)
    w.part = "feather"                                           # the tips of her wings stick out behind
    for e in (-1, 1):
        for q in range(5):
            c, n = spot(FACE, e * (1.62 + 0.03 * q), 0.18 - 0.17 * q, 520)
            w.plate(c + W.unit(X * e - Z * 0.5) * 44, W.unit(Z + X * e * 0.3), W.unit(X * e - UP * 0.35), (66, 14, 128), (JADE, GOLD)[q % 2])
    w.part = "tail"
    for q in range(-4, 5):
        a = W.unit(UP * math.cos(0.24 * q) + X * math.sin(0.24 * q))
        for t in range(6 - abs(q) // 2):
            c = -Z * (300 + 10 * t) + a * (400 + 66 * t)
            if np.linalg.norm(c) > 455:
                w.plate(c, W.unit(Z + UP * 0.2), a, (60 + 5 * t, 13, 62), (RUBY, JADE, GOLD)[abs(q) % 3])


def coat(d):
    """Feathers laid like tiles down each side."""
    if abs(d[0]) < 0.66 or not -0.62 < d[1] + 0.35 * d[2] < 0.42:
        return None
    return (JADE, RUBY, JADE, GOLD)[int((d[1] + 0.35 * d[2] + 0.62) / 0.145) % 4]


def nest(w):
    """She has turned them all, twice a day."""
    w.part = "egg"
    for k in range(13):
        f = math.tau * (k + 0.5) / 13
        d = at(-0.50, f)
        c = d * 560
        ball(w, c, 82, W.unit(UP + d * 0.4), (RUBY, JADE, GOLD)[k % 3], 34, 13, tall=1.15, skip=lambda o, d=d: o @ d < -0.55)
    w.part = "straw"
    r = np.random.default_rng(3)
    for k in range(230):
        f = math.tau * k / 230
        d = at(r.uniform(-0.92, -0.66), f)
        t = W.unit(np.cross(UP, d) + UP * r.uniform(-0.5, 0.5))
        c = d * (600 + 70 * r.random())
        w.rod([c - t * 70, c + t * 70], 13, 12, 72, (GOLD, GOLD, JADE)[k % 3], normal=d)


def build(w):
    hen(w)
    nest(w)
    nests(w)
    drips(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1138, tall=92, wide=104)
    w.part = "floor"
    floor(w, UP, FLOOR, coat)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beak", "comb", "face", "feather", "tail", "egg", "straw", "clutch", "rim", "tooth", "drip")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Neurons", "cytoplasm": ("Vespers", "layers"), "sky": "Castles"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "WeaverBird", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
