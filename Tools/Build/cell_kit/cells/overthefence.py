"""A model village in somebody's garden, where a ball has landed on the green."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "overthefence"
SEED = 5077
NAME = "It Came Over the Fence on Sunday"
DESCRIPTION = "The church comes up to your knee. There are ninety-one people who live here, and each of them was painted by Mr Pym with a brush that had three hairs. They have a pub and a railway and a cricket match that has been going on since 1958. On Sunday, at about teatime, it went dark, and then there was a very large noise, and then there was this. It is round. It is stripy. It is bigger than the church. Nobody was hurt, but the vicar has had to lie down. They held a meeting. Some of them say it is a planet, and it has come to be near them. Some of them say that it is an egg. They have put a ladder up it and planted a flag, and the band played. The man from the pub has painted a sign, and it is a penny to go round. There is a hole in the fence, and an eye at it. She only wants her ball back. She has been told not to climb over, and she is doing her best to think what to do about it. The core is the ball. It has never been so important."
ORIGIN = {
    "maker": "Mr Pym, who had a small garden and a very small brush",
    "today": "if it goes dark then look up",
    "needs": "a bowl of little streets with houses in rows on three steps of green, a church with a tall spire, a windmill, a pub with a sign, a railway going all the way round on a bridge with a train on it, a cricket match, tiny people in a crowd with ropes and ladders and a brass band, a flag, garden flowers as tall as towers behind them, a watering can like a castle, a wooden fence round the whole of the world with one knot hole and a big eye looking in through it, and in the middle an enormous stripy ball",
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


def the_ball(w):
    """It has never been so important."""
    w.part = "ball"
    T = W.unit(UP * 0.52 + X * 0.34 + Z * 0.78)
    u = W.unit(np.cross(T, Z)); v = np.cross(T, u)
    def skin_(x, y, d):
        q = d @ T
        if abs(q) > 0.972:
            return RUBY
        g = math.atan2(d @ v, d @ u) + 0.25 * q
        i = int((g % math.tau) / (math.tau / 6))
        return (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)[i]
    coat(w, skin_, 1700, 490)
    w.part = "valve"
    w.ring(T * 516, T, 44, 34, 24, 10, W.BLUE)
    w.part = "flag"
    c = UP * 510
    w.rod([c, c + UP * 330], 16, 16, 46, GOLD, normal=X)
    for i in range(6):
        for j in range(4):
            w.plate(c + UP * (306 - 36 * j + 14 * math.sin(i)) + X * (30 + 42 * i) + Z * 16 * math.sin(1.2 * i), Z, X, (33, 10, 39), RUBY if i == 2 or j == 1 else W.BLUE)
    person(w, c - X * 70 + UP * 4, UP, Z, JADE, legs=RUBY, k=1.0, arms=((1.3, 0.2), (1.5, 1.5)))
    w.part = "ladder"
    for g0, y0 in ((2.45, -470), (0.72, -470)):
        o, v2 = on_(g0, 0, 1), on_(g0 + math.pi / 2, 0, 1)
        P = [on_(g0, y0 + 640 * t, 640 - 110 * t) for t in np.linspace(0, 1, 13)]
        for e in (-1, 1):
            w.rod([P[0] + v2 * 26 * e, P[-1] + v2 * 26 * e], 12, 12, 58, GOLD, normal=o)
        for q, p in enumerate(P):
            w.plate(p, o, v2, (11, 11, 42), GOLD)
        for q in (3, 7):
            person(w, P[q] + o * 34, UP, -o, (RUBY, JADE)[q % 2], legs=W.BLUE, k=0.85, arms=((1.3, 0.5), (1.3, 0.1)))


def house(w, c, o, k, wd, t, roof, tall=1):
    """o points at the ball."""
    v = np.cross(UP, o)
    h = 74 * k * tall
    w.part = "house"
    for e in (-1, 1):
        w.plate(c + UP * h / 2 + o * 40 * k * e, o, UP, (wd, 11, h), t)
        w.plate(c + UP * h / 2 + v * wd / 2 * e, v, UP, (66 * k, 11, h), t)
        w.part = "roof"
        w.plate(c + UP * (h + 26 * k) + o * 25 * k * e, W.unit(UP + o * 0.95 * e), v, (76 * k, 11, wd * 1.12), roof)
        w.part = "house"
    for x in (-0.27, 0.27):
        for q in range(tall):
            w.plate(c + UP * (h * (q + 0.62) / tall) + o * 48 * k + v * wd * x, o, UP, (18 * k, 8, 21 * k), GOLD if t != GOLD else JADE)
    w.plate(c + UP * 20 * k + o * 48 * k, o, UP, (17 * k, 9, 38 * k), RUBY if t != RUBY else JADE)
    w.rod([c + UP * (h + 30 * k) + v * wd * 0.36, c + UP * (h + 88 * k) + v * wd * 0.36], 18 * k, 18 * k, 30 * k, RUBY if roof != RUBY else GOLD, normal=o)


def village(w):
    A0, A1 = math.pi / 2 + 0.46, math.pi / 2 + math.tau - 0.46
    S = ((-545, 690), (-440, 850), (-320, 990))
    w.part = "green"
    for q, (y, r) in enumerate(S):
        n = int(math.tau * r / 92)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            w.plate(on_(a, y - 8, min(r, 985)), W.unit(UP - on_(a, 0, 0.10)), on_(a, 0, 1), (80, 15, 136), JADE if (k + q) % 5 else W.BLUE)
            if q and math.sin(a) < 0.90:
                w.plate(on_(a, y - 52, r - 78), on_(a, 0, 1), UP, (80, 14, 70), W.BLUE)
    for q, (y, r) in enumerate(S):
        n = (15, 19, 23)[q]
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if q == 1 and k in (4, 13) or q == 0 and k == 10:
                continue
            house(w, on_(a, y, r - (0 if q < 2 else 14)), -on_(a, 0, 1), 1.12 if q < 2 else 1.0, 104 + 24 * math.sin(3 * k + q), (W.BLUE, RUBY, W.BLUE, GOLD)[(k + q) % 4], (RUBY, GOLD, RUBY, JADE)[(k * 3 + q) % 4], 1 + (k * 7 + q) % 3 % 2)
    w.part = "church"
    a = A0 + (A1 - A0) * 4.5 / 19
    c, o = on_(a, -440, 840), -on_(a, 0, 1)
    v = np.cross(UP, o)
    for y in range(5):
        for e in (-1, 1):
            w.plate(c + UP * (30 + 62 * y) + o * 46 * e, o, UP, (92, 12, 56), W.BLUE); w.plate(c + UP * (30 + 62 * y) + v * 52 * e, v, UP, (72, 12, 56), W.BLUE)
    for q in range(5):
        R = 54 * (1 - q / 5.4)
        for j in range(4):
            d = (o, v, -o, -v)[j]
            w.plate(c + UP * (346 + 60 * q) + d * R * 0.9, W.unit(d + UP * 0.2), UP, (1.7 * R, 12, 56), RUBY)
    w.ring(c + UP * 250 + o * 56, o, 27, 15, 10, 10, GOLD)
    w.part = "mill"
    a = A0 + (A1 - A0) * 13.5 / 19
    c, o = on_(a, -440, 840), -on_(a, 0, 1)
    v = np.cross(UP, o)
    for q in range(5):
        w.ring(c + UP * (30 + 56 * q), UP, 62 - 6 * q, 50, 12, 9, W.BLUE if q % 2 else RUBY)
    h = c + UP * 292 + o * 74
    w.ring(c + UP * 310, UP, 26, 50, 22, 7, GOLD)
    for j in range(4):
        d = v * math.cos(math.pi / 2 * j + 0.4) + UP * math.sin(math.pi / 2 * j + 0.4)
        w.rod([h, h + d * 190], 11, 11, 44, GOLD, normal=o)
        for q in range(4):
            w.plate(h + d * (56 + 38 * q) + np.cross(o, d) * 24, o, d, (36, 9, 33), W.BLUE)
    w.part = "railway"                                               # all the way round on a bridge
    n = 60
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.86:
            continue
        w.plate(on_(a, -196, 905), UP, on_(a + math.pi / 2, 0, 1), (60, 13, 82), GOLD)
        if k % 3 == 0:
            w.rod([on_(a, -206, 905), on_(a, -330, 915)], 26, 26, 50, W.BLUE, normal=on_(a, 0, 1))
    for i in range(6):
        a = 2.74 + 0.115 * i
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, -148, 905)
        t = JADE if i == 0 else RUBY
        for e in (-1, 1):
            w.plate(c + o * 24 * e, o, v, (52, 12, 88), t)
        w.plate(c + UP * 32, UP, v, (62, 11, 92), GOLD if i else JADE)
        if i == 0:
            w.rod([c + UP * 36 - v * 26, c + UP * 92 - v * 26], 24, 24, 28, GOLD, normal=o)
            for q in range(4):
                ball(w, c + UP * (118 + 30 * q) + v * 34 * q * 0.9, 15 + 6 * q, UP, W.BLUE, 15 + 2 * q, 9)
        else:
            for x in (-24, 24):
                w.plate(c + o * 33 + v * x + UP * 6, o, UP, (22, 7, 20), W.BLUE)


def crowd(w):
    w.part = "villager"
    for i in range(30):
        a = 2.05 + (math.tau - 0.96) * (i + 0.5) / 30 + 0.03 * math.sin(5 * i)
        r = 566 + 26 * math.sin(3.1 * i)
        person(w, on_(a, -528, r), UP, -on_(a, 0, 1), (RUBY, GOLD, W.BLUE)[i % 3], legs=(W.BLUE, RUBY, GOLD)[i % 3], k=0.78, arms=((1.4 if i % 4 == 0 else 0.3, 0.9), (0.4, 0.1 + (i % 3) * 0.5)))
    w.part = "band"
    for i in range(6):
        c = np.array([-300.0 + 120 * i, -520.0, 640.0])
        person(w, c, UP, W.unit(np.array([0.0, 0.0, -1.0])), RUBY, legs=GOLD, k=0.95, arms=((1.1, 0.0), (1.1, 0.0)))
        w.ring(c + UP * 84 - Z * 40, -Z + UP * 0.3, 22 + 5 * (i % 3), 15, 14, 8, GOLD)


def garden(w):
    w.part = "fence"
    n = 60
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        r = 1040
        for q in range(5):
            y = -230 + 128 * q
            if abs(k - 23) <= 1 and q in (2, 3):
                continue                                             # a knot hole
            R = min(r, math.sqrt(1118 ** 2 - y * y))
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, (92, 15, 120), W.BLUE)
        w.plate(on_(a, 392, 1024), on_(a, 0, 1), W.unit(UP + 0.0 * X), (60, 15, 60), JADE)
    w.part = "her eye"
    a = math.tau * 23.5 / n
    o, c = -on_(a, 0, 1), on_(a, 92, 1050)
    for R, t in ((118, GOLD), (74, W.BLUE), (30, JADE)):
        w.ring(c + o * (30 if R > 100 else 6), o, R, 34, 14, max(7, int(math.tau * R / 40)), t)
    w.part = "flower"
    for i in range(9):
        a = 2.55 + 0.56 * i
        if math.sin(a) > 0.7:
            continue
        y = 300 + 90 * math.sin(2.4 * i)
        c = on_(a, y, 850)
        o = W.unit(-on_(a, 0, 1) + UP * 0.35)
        w.rod([on_(a, -260, 970), on_(a, 60, 940), c - o * 30], 24, 24, 62, JADE, normal=on_(a, 0, 1))
        u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
        t = (RUBY, GOLD)[i % 2]
        for j in range(9):
            g = math.tau * j / 9
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(c + d * 80, W.unit(o + d * 0.25), d, (52, 13, 92), t)
        w.ring(c + o * 12, o, 20, 26, 20, 7, W.BLUE)
    w.part = "can"
    c = on_(4.2, 40, 800); o = -on_(4.2, 0, 1); v = np.cross(UP, o)
    for q in range(5):
        w.ring(c + UP * (-260 + 62 * q), UP, 108, 54, 14, 14, RUBY)


def build(w):
    the_ball(w)
    crowd(w)
    village(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball", "valve", "flag", "ladder", "house", "roof", "green", "church", "mill", "railway", "villager", "band", "fence", "her eye", "flower", "can")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Flowerbed", "cytoplasm": ("Shelling", "whorl"), "sky": "Hamlet"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
