"""One crack in one rock at the top of a hill, in January, and ten million ladybirds."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "allinonecrack"
SEED = 4421
NAME = "They Are All Asleep, Mind"
DESCRIPTION = "They come up here in the autumn. They come from all over, from every garden there is, and they go up the same hill to the same rock and into the same crack. None of them has ever been here before. It was their great grandmother who came last time. They go in at the bottom, and they climb on top of whoever is there already, and they fold up their legs, and that is that until the spring. There are ten million of them. They are holding on to each other so that nobody rolls off. If you put your ear against it you can hear nothing at all, ten million times. The core is the middle of the heap. It was here first, and it is lovely and warm, and it cannot move its arms. About half way down on the left there is somebody who has got a cough. They are all being very nice about it."
ORIGIN = {
    "maker": "a good crack and a very long family habit",
    "today": "if you are small and it is cold then be a great many",
    "needs": "a tall split in dark rock with frost on the edges and a little grey light down one side, heaped to the top with ladybirds packed shoulder to shoulder in gold and red and green with spots on, more of them hanging down in bunches from the roof like grapes, a line of late ones still walking in with one carrying a suitcase, long icicles, dry leaves blown in, and a great round ball of them in the middle with one awake",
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


def ladybird(w, c, n, f, k, t, spots, awake=False):
    """Legs folded up."""
    n = W.unit(n)
    f = W.unit(f - n * (f @ n))
    s = np.cross(n, f)
    w.part = "wingcase"
    for q, (R, h, lean, m) in enumerate(((44, 8, 0.25, 12), (37, 25, 0.85, 10), (20, 37, 2.2, 6))):
        for j in range(m):
            g = math.tau * (j + 0.5) / m
            o = f * math.cos(g) * 1.12 + s * math.sin(g)
            t2 = spots if (q == 1 and j in (1, 3, 6, 8)) or (q == 2 and j == 0) else t
            w.plate(c + (o * R + n * h) * k, W.unit(o + n * lean), W.unit(np.cross(n, o)), (19 * k, 8 * k, math.tau * R / m * 0.92 * k), t2)
    w.part = "head"
    w.plate(c + (f * 70 + n * 14) * k, W.unit(n + f), s, (24 * k, 13 * k, 40 * k), spots)
    if awake:
        w.part = "awake"
        for e in (-1, 1):
            w.ring(c + (f * 82 + n * 26 + s * 15 * e) * k, W.unit(n + f), 11 * k, 13 * k, 7 * k, 8, W.BLUE)
            w.rod([c + (f * 82 + n * 34 + s * 8 * e) * k, c + (f * 104 + n * 50 + s * 26 * e) * k, c + (f * 118 + n * 46 + s * 44 * e) * k], 6 * k, 6 * k, 24 * k, GOLD, normal=n)


COAT = ((RUBY, JADE), (GOLD, RUBY), (RUBY, GOLD), (GOLD, JADE), (JADE, RUBY))


def heap(w):
    r = np.random.default_rng(3)
    m = 44
    for i in range(m):                                               # the middle of the heap
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        a, b = W.tangent_pair(d)
        h = r.uniform(0, math.tau)
        up = d @ FACE > 0.988
        ladybird(w, d * 494, d, a * math.cos(h) + b * math.sin(h), 1.75, *COAT[i % 5])
    p, n = spot(FACE, 0.0, 0.02, 590)
    ladybird(w, p, n, W.unit(-UP + FACE * 0.2), 2.7, GOLD, RUBY, awake=True)


def crowd(w):
    """Whoever is there already."""
    r = np.random.default_rng(9)
    done = []
    i = 0
    for q in range(2600):
        a = r.uniform(0, math.tau)
        R = 1000 * math.sqrt(r.uniform(0.02, 1))
        c = on_(a, 0, R)
        # two slopes, high at the back and sides, and a way through the middle
        c[1] = -760 + 0.00062 * c[0] ** 2 + 0.25 * max(0, -c[2]) + 26 * math.sin(0.02 * c[0] + 0.013 * c[2])
        L = np.linalg.norm(c)
        if L > 1040 or L < 640 or any(np.linalg.norm(c - z) < 150 for z in done):
            continue
        done.append(c)
        i += 1
        n = W.unit(np.array([-0.00124 * c[0], 1, 0.25 if c[2] < 0 else 0]) + r.normal(0, 0.16, 3))
        ladybird(w, c, n, on_(r.uniform(0, math.tau), 0, 1), 1.55, *COAT[i % 5])
    for q in range(11):                                              # like grapes
        a = 2.39996 * q + 0.5
        R = 340 + 42 * q
        if math.sin(a) > 0.7 and R > 500:
            continue
        top = on_(a, math.sqrt(1092 ** 2 - R * R) - 30, R)
        m = 8
        for j in range(m):
            t = j / m
            g = 2.39996 * j
            o = on_(g, 0, 1)
            ladybird(w, top - UP * (40 + 250 * t) + o * 64 * (1 - 0.75 * t), W.unit(o - UP * (0.2 + t)), UP + 1e-3 * X, 1.25, *COAT[(q + j) % 5])


def late(w):
    """One of them has got a suitcase."""
    w.part = "track"
    n = 15
    P = lambda t: on_(1.05 - 2.5 * t, -90 + 60 * math.sin(4 * t), 985)
    for i in range(46):
        a, b = P(i / 46), P((i + 1) / 46)
        w.plate((a + b) / 2 - UP * 13, UP, b - a, (110, 22, np.linalg.norm(b - a) * 0.93), W.BLUE)
    for i in range(n):
        a, b = P((i + 0.5) / n), P((i + 0.6) / n)
        o = -W.unit(np.array([a[0], 0, a[2]]))
        ladybird(w, a + UP * 18, UP, b - a, 1.35, *COAT[(2 * i) % 5], awake=i % 3 == 0)
        if i == 4:
            c = a + o * 88 + UP * 22
            f = W.unit(b - a)
            w.part = "case"
            for x in (-1, 1):
                w.plate(c + o * 13 * x, o, f, (50, 9, 74), GOLD)
                w.plate(c + f * 38 * x, f, UP, (24, 9, 50), RUBY)
                w.plate(c + UP * 27 * x, UP, f, (24, 9, 74), RUBY)
            w.rod([c + UP * 32 - f * 18, c + UP * 50 - f * 10, c + UP * 50 + f * 10, c + UP * 32 + f * 18], 8, 8, 20, JADE, normal=o)


def crack(w):
    r = np.random.default_rng(17)
    w.part = "frost"
    for i in range(220):
        d = at(r.uniform(0.1, 1.3), r.uniform(0, math.tau))
        if d @ Z > 0.86:
            continue
        a, b = W.tangent_pair(d)
        for q in range(3):
            g = math.tau * q / 3 + i
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 1104 + o * 25, d, o, (9, 8, 44), JADE if i % 3 else W.BLUE)
    w.part = "icicle"
    for k in range(46):
        a, R = 2.39996 * k + 0.2, 300 + 560 * math.sqrt((k + 0.5) / 46)
        top = on_(a, math.sqrt(1092 ** 2 - R * R) - 8, R)
        if top @ Z > 700:
            continue
        L = r.uniform(80, 220)
        w.rod([top, top - UP * L], 28, 28, 44, W.BLUE if k % 3 else JADE, normal=X, taper=lambda t: 1.1 - 0.95 * t)
    w.part = "leaf"
    for i in range(34):
        a = r.uniform(0, math.tau)
        d = W.unit(on_(a, r.uniform(-0.5, 0.7), 1))
        c = d * r.uniform(700, 980)
        n = W.unit(r.normal(0, 1, 3))
        f = W.tangent_pair(n)[0]
        if c @ Z < 700:
            w.rod([c - f * 50, c, c + f * 50], 52, 7, 34, (GOLD, RUBY)[i % 2], normal=n, taper=lambda t: 0.4 + 0.75 * math.sin(math.pi * t))
            w.rod([c + f * 52, c + f * 88], 8, 7, 32, GOLD, normal=n)


def build(w):
    heap(w)
    late(w)
    crowd(w)
    crack(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wingcase", "head", "awake", "case", "frost", "icicle", "leaf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Constellation", "cytoplasm": ("Snowflake", "braid"), "sky": "Grooves"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
