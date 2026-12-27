"""A dry cave full of flowers, and not one of them has ever seen the sun."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "fromthewrongend"
SEED = 5131
NAME = "It Grows from the Wrong End"
DESCRIPTION = "They are made of stone. A plant grows at the tip, and it goes up, and it has some idea of where it is going. These grow at the bottom. The rock pushes them out from behind, a hair in a hundred years, and one side of the petal is always a little bit quicker than the other, and so it curls. Nobody planned it. There are some like lilies and some like rams' horns and there is one that has come out as a perfectly good question mark. There is hair on the ceiling, stone hair, a yard long, and it moves when you breathe out. It moves when you think. A man has been lying on his front in the passage since this morning with a lamp on his hat, going in a finger at a time, and he has got an itch on his ear, and he has decided to have it for the rest of his life. The core is the first one. It began before there was anybody. It has never had a wall to come out of, so it has come out of itself, all of the way round, and it has been opening for a quarter of a million years. It is about half way."
ORIGIN = {
    "maker": "a very little water, and a wall that will not stop pushing",
    "today": "if you breathe out then you will have to wait for it to stop",
    "needs": "a round dry cave crusted white and gold with stone flowers growing out of every wall, each with petals that split and curl right over like shavings off a plane, chandeliers of clear crystal branching down from the ceiling like antlers, long fine stone hairs hanging in tufts and leaning the same way, fallen petals on a sandy floor, a path marked with string on little pegs, one man lying flat on his front with a lamp on his hat, his boots left neatly by the way in, a cricket with long feelers, and in the middle an enormous round stone flower with hundreds of curling petals opening out in every direction",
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


def petal(w, b, d, side, L, wd, th, t, turn=3.6, n=9, tip=None):
    """A strip pushed out of b along d that curls over toward `side`, tighter and tighter."""
    d = W.unit(d); side = W.unit(side - d * (side @ d)); p = np.array(b, float); g = 0.0; P = [p.copy()]
    for k in range(n * 2):
        g += turn * (0.35 + 1.3 * k / (2 * n)) / (2 * n); p = p + (d * math.cos(g) + side * math.sin(g)) * L / (2 * n); P.append(p.copy())
    a = np.cross(d, side)
    P2 = np.array(P); m = len(P) - 1
    for k in range(0, m, 2):
        ab = P2[k + 2] - P2[k]; c = (P2[k] + P2[k + 2]) / 2; f = 1.0 - 0.62 * (k / m); w.plate(c, W.unit(np.cross(a, ab)), ab, (wd * f, th * (0.6 + 0.4 * f), np.linalg.norm(ab) * 0.95), tip if tip is not None and k > m * 0.6 else t)


def dirs(n):
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n; r = math.sqrt(1 - y * y); g = 2.399963 * k; yield k, np.array([math.cos(g) * r, y, math.sin(g) * r])


def first_one(w):
    """It is about half way."""
    w.part = "first flower"
    def skin_(x, y, d):
        return RUBY if math.sin(9 * d[0] + 4 * d[1]) * math.sin(8 * d[2] - 5 * d[1]) < 0.35 else GOLD
    coat(w, skin_, 900, 478)
    w.part = "opening petal"
    for k, d in dirs(84):
        q = math.sin(3 * d[0] + 1) * math.cos(4 * d[1] - 1) * 0.5 + 0.5
        u, v = W.unit(np.cross(d, UP + X * 0.01)), None; v = np.cross(d, u); g = 1.7 * k; s = u * math.cos(g) + v * math.sin(g)
        petal(w, d * 510, W.unit(d + s * 0.10), s, 330 + 120 * q, 100, 20, GOLD if k % 3 else RUBY, turn=2.9 + 0.5 * q, n=8, tip=RUBY if k % 3 else GOLD)


def cave(w):
    w.part = "crusted wall"
    for q in range(19):
        th = -1.02 + 0.121 * q; n = max(6, int(46 * math.cos(th)))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)])
            if d @ FACE > 0.80:
                continue
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h); r = 1096 + 34 * h
            w.plate(d * r, d, UP, (math.tau * 1090 * math.cos(th) / n * 0.90, 17, 122), W.BLUE)
    for i, d in dirs(46):
        if d @ FACE > 0.74 or d[1] > 0.90 or d[1] < -0.72:
            continue
        o = -d; u = W.unit(np.cross(o, UP + X * 0.05)); v = np.cross(o, u); h = math.sin(41.3 * i) * 0.5 + 0.5; t = JADE if i % 3 else W.BLUE; m = 5 + i % 4
        w.part = "stone flower"
        b = d * 1075
        for j in range(m):
            g = math.tau * j / m + i; s = u * math.cos(g) + v * math.sin(g); petal(w, b + s * 18, W.unit(o + s * (0.30 + 0.35 * (j % 2))), s, 230 + 120 * h, 60 + 18 * h, 15, t, turn=3.0 + 1.4 * ((j * 7 + i) % 5) / 5, n=7, tip=W.BLUE if t != W.BLUE else JADE)
        ball(w, b + o * 26, 28, UP, GOLD, 16, 10)
    w.part = "perfectly good question mark"
    c = on_(math.pi / 2 - 1.02, 210, 850); o, s = -on_(math.pi / 2 - 1.02, 0, 1), on_(math.pi / 2 - 1.02 + math.pi / 2, 0, 1)
    w.rod([c + s * 74 * math.cos(g) + UP * (90 + 74 * math.sin(g)) for g in np.linspace(2.9, -1.3, 14)] + [c + UP * -10, c - UP * 50], 38, 28, 34, RUBY, normal=o); w.plate(c - UP * 106, o, UP, (40, 28, 40), RUBY)


def chandeliers(w):
    w.part = "crystal chandelier"
    def branch(p, d, L, k, t):
        e = p + d * L; w.rod([p, e], 24 * k, 24 * k, 44, t, normal=Z, taper=lambda q: 1.1 - 0.35 * q)
        if k > 0.45:
            u = W.unit(np.cross(d, X + Z * 0.3)); v = np.cross(d, u); m = 3
            for j in range(m):
                g = math.tau * j / m + 9 * k + p[0]; branch(e, W.unit(d * 0.75 + (u * math.cos(g) + v * math.sin(g)) * 0.75 - UP * 0.10), L * 0.72, k * 0.72, JADE if k < 0.8 else W.BLUE)
        else:
            w.plate(e + d * 18, W.unit(np.cross(d, X)), d, (9, 9, 30), GOLD)
    for (x, z, y) in ((-430, 380, 830), (440, 330, 830), (40, -260, 930), (-560, -330, 780), (560, -360, 780), (0, 330, 950)):
        branch(np.array([float(x), float(y), float(z)]), W.unit(np.array([-x * 0.0002, -1, -z * 0.0002])), 96, 1.0, W.BLUE)
    w.part = "stone hair"
    for i in range(16):
        a = math.pi / 2 + 0.6 + (math.tau - 1.2) * i / 15; r = 600 + 90 * math.sin(3 * i); y = math.sqrt(1060 ** 2 - r * r) - 20
        for j in range(9):
            p = on_(a + 0.045 * (j % 3 - 1), y, r + 26 * (j // 3 - 1)); L = 200 + 70 * math.sin(5 * j + i)
            w.rod([p + X * 70 * t * t - UP * L * t for t in np.linspace(0, 1, 5)], 7, 7, 60, W.BLUE if j % 4 else GOLD, normal=Z)


def floor_(w):
    w.part = "sandy floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92.0 * i + 46 * (j % 2), 80.0 * j; r = math.hypot(x, z)
            if 240 < r < 700:
                h = math.sin(12.9898 * i + 78.233 * j) * 43758.5453; h -= math.floor(h); w.plate(np.array([x, -806 + 20 * math.sin(x / 130) * math.cos(z / 150), z]), W.unit(UP + X * 0.12 * math.cos(x / 130)), X, (86, 14, 74), W.BLUE)
    w.part = "string on pegs"
    for e in (-1, 1):
        P = [np.array([110.0 * e + 60 * math.sin(z / 160), -742.0, float(z)]) for z in range(180, 660, 80)]
        for p in P:
            w.plate(p - UP * 10, Z, UP, (11, 11, 62), GOLD)
        w.rod([p + UP * 22 for p in P], 6, 6, 60, RUBY, normal=UP)
    w.part = "man lying very still"
    c = np.array([10.0, -752.0, 560.0]); f = W.unit(np.array([0.25, 0, -1.0])); s = np.cross(UP, f)
    w.rod([c - f * 70, c, c + f * 60], 84, 44, 44, RUBY, normal=UP)
    for e in (-1, 1):
        w.rod([c - f * 76 + s * 22 * e, c - f * 150 + s * 40 * e], 32, 28, 38, JADE, normal=UP); w.rod([c + f * 50 + s * 44 * e, c + f * 96 + s * 74 * e, c + f * 150 + s * 40 * e], 20, 20, 38, RUBY, normal=UP)
    ball(w, c + f * 100 + UP * 16, 32, UP, W.BLUE, 21, 13); w.ring(c + f * 100 + UP * 34, UP, 36, 16, 18, 11, GOLD); w.plate(c + f * 140 + UP * 40, f, UP, (20, 16, 20), GOLD)
    w.part = "boots left neatly"
    for e in (-1, 1):
        b = np.array([250.0 + 32 * e, -744.0, 610.0]); w.rod([b + UP * 64, b], 36, 36, 32, JADE, normal=Z); w.rod([b - UP * 14, b - UP * 14 - Z * 46], 36, 26, 30, JADE, normal=UP)
    w.part = "cave cricket"
    c = np.array([-260.0, -742.0, 560.0]); w.rod([c - X * 40, c + X * 40], 34, 34, 28, GOLD, normal=UP, taper=lambda t: 0.8 + 0.4 * t)
    for e in (-1, 1):
        w.rod([c + X * 44 + UP * 10 + Z * 8 * e, c + X * 110 + UP * 80 + Z * 40 * e, c + X * 170 + UP * 100 + Z * 80 * e], 6, 6, 44, W.BLUE, normal=Z)
        w.rod([c - X * 24 + Z * 20 * e, c - X * 50 + UP * 74 + Z * 44 * e, c - X * 96 - UP * 24 + Z * 50 * e], 13, 11, 40, GOLD, normal=Z)
        for j in range(2):
            w.rod([c + X * 22 * j + Z * 18 * e, c + X * 26 * j + UP * 30 + Z * 50 * e, c + X * 34 * j - UP * 26 + Z * 72 * e], 8, 8, 32, GOLD, normal=X)


def build(w):
    first_one(w)
    floor_(w)
    chandeliers(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "first flower", "opening petal", "crusted wall", "stone flower", "perfectly good question mark", "crystal chandelier", "stone hair", "sandy floor", "string on pegs", "man lying very still", "boots left neatly", "cave cricket")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Canyon", "cytoplasm": ("Petal", "whorl"), "sky": "Sentries"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Centipede", "element": "Space", "count": 2},
]
HIVES = []
