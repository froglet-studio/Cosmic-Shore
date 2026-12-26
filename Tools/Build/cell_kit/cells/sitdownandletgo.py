"""The quick way to work in a salt mine, which is a slide."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "sitdownandletgo"
SEED = 4369
NAME = "Sit Down and Let Go"
DESCRIPTION = "There are a thousand steps down to the salt. The miners looked at the steps, and they looked at each other, and somebody went and got two long tree trunks. You put on leather trousers. You sit down on the two trunks, one leg on each side, and you hold on to the rope with a big glove, and you let go. That is all. It goes from one floor to the next, and then there is a little flat bit where you can say some words, and then there is another one. They went to work like that every morning for four hundred years, in a long row, with a candle each, and all of them were grown men with beards, and all of them went wheee. Coming home was the steps. The core is a lump of the salt. It is pink, and it is made of cubes, and somebody has left a light on inside. It has seen everybody go past. It thinks that people are always this happy."
ORIGIN = {
    "maker": "a thousand steps and somebody who did not fancy them",
    "today": "if there is a slide then there will be a queue for it",
    "needs": "long polished double slides swooping round and round the walls of a tall salt cavern from the roof to the floor with miners in rows on them, legs out, hats coming off and candles streaming, small flat landings with a gate, flights of thin steps going the other way with one tired man on them, white salt hanging in cubes from the roof, a still black pool, and one huge lump of pink salt in the middle made of cubes on cubes with a light inside it",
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


def salt(w):
    """Somebody has left a light on inside."""
    g = 92.0
    n = 7
    def full(p):
        q = np.linalg.norm(p)
        return q < 545 + 34 * math.sin(p[0] * 0.011 + 1) * math.sin(p[1] * 0.013) * math.cos(p[2] * 0.012)
    A = Q_ = np.array([[0.80, 0.0, 0.60], [0.0, 1.0, 0.0], [-0.60, 0.0, 0.80]])
    tilt = np.array([[1, 0, 0], [0, math.cos(0.42), -math.sin(0.42)], [0, math.sin(0.42), math.cos(0.42)]])
    A = A @ tilt
    w.part = "cube"
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                p = np.array([i, j, k]) * g
                if not full(p) or np.linalg.norm(p) < 380:
                    continue
                for ax in range(3):
                    for e in (-1, 1):
                        q = p.copy()
                        q[ax] += e * g
                        if full(q):
                            continue
                        o = np.zeros(3)
                        o[ax] = e
                        c = A @ (p + o * g * 0.42)
                        if np.linalg.norm(c) < 478:
                            continue
                        b = np.zeros(3)
                        b[(ax + 1) % 3] = 1
                        lit = ax == 1
                        w.plate(c, A @ o, A @ b, (78, 14, 78), GOLD if lit else RUBY if ax == 0 else (RUBY if (i + j + k) % 5 else JADE))


def track(j):
    """From one floor to the next."""
    a0 = (1.36, 2.52, 4.45)[j]
    def p(t):
        a = a0 + 3.5 * t
        y = 640 - 1230 * t + 46 * math.sin(4 * math.pi * t)
        R = math.sqrt(1092 ** 2 - y * y) - 150 - 60 * math.sin(math.pi * t)
        return on_(a, y, R)
    return p


def slide(w, j):
    p = track(j)
    n = 118
    col, two = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[j]
    for i in range(n):
        a, b = p(i / n), p((i + 1) / n)
        f = W.unit(b - a)
        c = (a + b) / 2
        o = W.unit(np.array([c[0], 0, c[2]]))
        u = W.unit(np.cross(np.cross(f, UP), f))
        s = np.cross(u, f)
        L = np.linalg.norm(b - a)
        w.part = "rail"
        for e in (-1, 1):
            w.plate(c + s * 30 * e, W.unit(u + s * 0.35 * -e), f, (34, 20, L * 0.92), col)
        if i % 3 == 0:
            w.part = "sleeper"
            w.plate(c - u * 24, u, s, (18, 12, 104), W.BLUE)
        w.part = "handrope"
        w.plate(c + s * 76 + u * (58 - 9 * math.cos(i * math.pi / 6)), u, f, (9, 9, L * 0.9), two)
        if i % 12 == 0:
            w.part = "sleeper"
            w.rod([c + s * 76 - u * 20, c + s * 76 + u * 44], 13, 13, 30, W.BLUE, normal=f)
    r = np.random.default_rng(j + 3)
    for i in range(13):
        t = 0.05 + 0.072 * i
        a, b = p(t), p(t + 0.01)
        f = W.unit(b - a)
        u = W.unit(np.cross(np.cross(f, UP), f))
        s = np.cross(u, f)
        k = 1.5
        P = lambda x, y, z=0: a + (f * x + u * y + s * z) * k
        coat = (JADE, RUBY, GOLD)[(i + j) % 3]
        if coat == col:
            coat = two
        w.part = "miner"                                             # and all of them went wheee
        limb(w, [P(-8, 14), P(-18, 40), P(-28, 62)], 17 * k, coat, 25, taper=lambda x: 1.1 - 0.15 * x)
        ball(w, P(-30, 82), 13 * k, u, W.BLUE, 17, 8)
        for e in (-1, 1):
            w.rod([P(-4, 14, 9 * e), P(22, 24, 15 * e), P(52, 20 + 14 * (e > 0), 17 * e)], 13 * k, 12 * k, 28, W.BLUE, normal=u)
            w.plate(P(58, 28 + 14 * (e > 0), 17 * e), f, u, (13 * k, 9, 20 * k), two)
            if i % 3 or e > 0:
                w.rod([P(-24, 58, 16 * e), P(-14, 78, 30 * e), P(-6, 104, 36 * e)], 9 * k, 9 * k, 27, coat, normal=f)
        w.part = "hat"
        h = P(-46 - 8 * (i % 3), 106 + 10 * (i % 3), 5)
        w.ring(h, W.unit(u - f * 0.6), 20 * k, 6, 9 * k, 10, two)
        w.ring(h + W.unit(u - f * 0.6) * 10 * k, W.unit(u - f * 0.6), 11 * k, 13 * k, 6 * k, 8, two)
        w.part = "candle"
        c = P(-6, 114, 36)
        w.plate(c, f, u, (8, 8, 17), W.BLUE)
        w.rod([c + u * 14, c + u * 26 - f * 26, c + u * 24 - f * 62], 13, 9, 30, GOLD, normal=s, taper=lambda x: 1.2 - 0.9 * x)
    w.part = "landing"
    for t in (0.0, 1.0):
        a, b = p(t), p(t + 0.01)
        f = W.unit((b - a) * np.array([1, 0, 1]))
        c = a + f * (70 if t else -70) - UP * 20
        for x in range(-1, 2):
            for z in range(-2, 3):
                w.plate(c + f * 54 * x + np.cross(UP, f) * 54 * z, UP, f, (50, 22, 50), W.BLUE)
        for z in (-1, 1):
            w.rod([c + np.cross(UP, f) * 118 * z, c + np.cross(UP, f) * 118 * z + UP * 190], 22, 22, 48, two, normal=f)
        w.rod([c + np.cross(UP, f) * -140 + UP * 204, c + np.cross(UP, f) * 140 + UP * 204], 24, 24, 56, col, normal=f)


def steps(w):
    """Coming home was the steps."""
    w.part = "step"
    for i in range(96):
        t = i / 96
        a = 1.15 - 6.9 * t
        y = -640 + 1300 * t
        R = math.sqrt(1092 ** 2 - y * y) - 40
        c = on_(a, y, R)
        if c @ Z > 900 and abs(y) < 330:
            continue
        w.plate(c, UP, on_(a, 0, 1), (R * 0.052, 19, 78), W.BLUE if i % 4 else GOLD)
    t = 0.21
    a, y = 1.15 - 6.9 * t, -640 + 1300 * t
    c = on_(a, y + 16, math.sqrt(1092 ** 2 - y * y) - 52)
    person(w, c, UP, W.unit(-np.cross(UP, on_(a, 0, 1)) * -1), RUBY, k=1.7, arms=((0.3, -1.2), (0.5, -0.9)))


def hang(w):
    w.part = "crystal"
    r = np.random.default_rng(6)
    for i in range(90):
        a, R = 2.39996 * i, 700 * math.sqrt((i + 0.5) / 90)
        top = on_(a, math.sqrt(1092 ** 2 - R * R) - 20, R)
        m = int(r.integers(1, 5))
        for q in range(m):
            k = 54 - 9 * q
            c = top - UP * (24 + 46 * q)
            g = r.uniform(0, 1.5)
            for e in range(4):
                o = on_(g + math.pi / 2 * e, 0, 1)
                w.plate(c + o * k * 0.42, o, UP, (k * 0.78, 9, k * 0.84), (W.BLUE, W.BLUE, JADE, RUBY)[(i + q) % 4])
            w.plate(c - UP * k * 0.46, -UP, on_(g, 0, 1), (k * 0.8, 9, k * 0.8), GOLD)
    w.part = "pool"
    for i in range(150):
        a, R = 2.39996 * i, 560 * math.sqrt((i + 0.5) / 150)
        w.plate(on_(a, -905, R), UP, np.cross(UP, on_(a, 0, 1)), (24, 8, 70), JADE if i % 3 else W.BLUE)


def build(w):
    salt(w)
    for j in range(3):
        slide(w, j)
    steps(w)
    hang(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cube", "rail", "handrope", "miner", "hat", "candle", "landing", "crystal", "pool")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Columns", "cytoplasm": ("Kitchen", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Duskbat", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Chelifer", "element": "Space", "count": 4},
]
HIVES = []
