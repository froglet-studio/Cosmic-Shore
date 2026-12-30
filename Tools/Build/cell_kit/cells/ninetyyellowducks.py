"""A hole in a glacier that a whole river goes down, and what was sent after it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "ninetyyellowducks"
SEED = 4341
NAME = "Ninety Yellow Ducks"
DESCRIPTION = "In the summer the top of the glacier melts, and there is a river on it, and the river goes along quite happily until it comes to a hole. Then it goes down the hole. Nobody knows where it comes out. So the scientists thought about it for some time, and had a meeting, and put ninety yellow ducks down. This is true. Each duck had a label on it, in three languages, that said please ring us up. That was a long time ago. They have got the telephone on the table, and somebody sits by it in the holidays. Nobody has ever rung. But the ducks are all still in here, going round and round and down and down, with their labels on. They are having a lovely time. The core is the one that got stuck. It is a good deal bigger than it was, because of the ice. It has been told about the telephone."
ORIGIN = {
    "maker": "a river, a hole in the ice and a very small budget",
    "today": "if you send a duck down a hole then you should leave a number",
    "needs": "a blue shaft in the ice cut into scoops all the way down, a river falling round and round the outside of it in a broad ribbon of many strands from the light at the top to the dark at the bottom, dozens of toy ducks riding on it with labels round their necks, two scientists on a ledge at the top, one of them on the telephone, long icicles, and a duck as big as a house in the middle with its beak open",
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


TURNS = 3.0


def way(t):
    """The river, from the light to the dark."""
    y = 880 - 1700 * t
    return on_(math.pi / 2 + math.tau * TURNS * t, y, min(810, math.sqrt(1000 ** 2 - y * y) - 40))


def duck(w, c, f, u, k, coat=GOLD, label=JADE):
    p, f, u, s = loose(c, u, f)
    w.part = "duck"
    limb(w, [p(-46 * k, 34 * k), p(-24 * k, 20 * k), p(14 * k, 18 * k), p(40 * k, 24 * k)], 34 * k, coat, 27 * k, taper=lambda t: (0.45 + 1.0 * math.sin(math.pi * min(0.86, t + 0.16))))
    ball(w, p(26 * k, 66 * k), 25 * k, u, coat, 21 * k, 9 * k)
    w.part = "beak"
    w.plate(p(74 * k, 60 * k), u, f, (34 * k, 9 * k, 30 * k), RUBY)
    w.part = "label"
    w.ring(p(24 * k, 42 * k), u, 25 * k, 7 * k, 6 * k, 9, label)
    w.plate(p(48 * k, 20 * k, 30 * k), W.unit(f + s), u, (26 * k, 5 * k, 32 * k), label)


def river(w):
    n = 230
    for q in range(6):
        off = (q - 2.5) * 27
        w.part = "river"
        for i in range(n):
            if (i * 7 + q * 5) % 17 == 0:
                continue
            a, b = way(i / n), way((i + 1) / n)
            m = (a + b) / 2
            f = W.unit(b - a)
            out = W.unit(np.array([m[0], 0, m[2]]))
            up = W.unit(np.cross(np.cross(f, out), f) * 0 + UP - f * (UP @ f))
            c = m + out * off + up * (9 * math.sin(0.55 * i + 1.3 * q) + 0.012 * off * off)
            if np.linalg.norm(c) < 1100:
                w.plate(c, W.unit(up + out * 0.12 * (2.5 - q) * -0.4), f, (24, 9, np.linalg.norm(b - a) * (0.80 + 0.1 * math.sin(i + q))), (JADE, RUBY, JADE, W.BLUE, JADE, RUBY)[q])
    r = np.random.default_rng(3)
    for i in range(44):
        t = 0.03 + 0.945 * i / 44
        a, b = way(t), way(t + 0.004)
        f = W.unit(b - a)
        out = W.unit(np.array([a[0], 0, a[2]]))
        up = W.unit(UP - f * (UP @ f))
        g = r.normal(0, 0.5)
        duck(w, a + up * 32 + out * r.uniform(-30, 30), f * math.cos(g) + out * math.sin(g), W.unit(up + out * r.normal(0, 0.12)), 1.25, label=(JADE, RUBY, W.BLUE)[i % 3])


def stuck(w):
    """It has been told about the telephone."""
    s = np.cross(UP, FACE)
    w.part = "feather"
    m = 340
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ FACE > 0.6 and (min(math.hypot(d @ s - 0.28 * e, d @ UP - 0.27) for e in (-1, 1)) < 0.17 or (abs(d @ s) < 0.33 and -0.34 < d @ UP < 0.10)):
            continue
        along = W.unit(UP * -1 + d * (UP @ d) + 1e-3 * X)
        w.plate(d * 496, W.unit(d + along * 0.16), along, (58, 14, 68), GOLD)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.29 * e, 0.24, ((70, 26, JADE), (42, 28, RUBY), (13, 18, JADE)))
    w.part = "bill"                                                  # open, as if to say something
    for jaw, (y0, tilt, col) in enumerate(((0.05, 0.30, RUBY), (-0.20, -0.42, RUBY))):
        for i in range(5):
            wide = (260, 262, 240, 196, 120)[i] * (1 if jaw == 0 else 0.86)
            p = FACE * (512 + 34 * i) + UP * (500 * y0 + tilt * 34 * i * (1 - 0.13 * i * (jaw == 0)))
            m = max(3, int(wide / 44))
            for k in range(m):
                x = (k - (m - 1) / 2) / m
                w.plate(p + s * wide * x - UP * 60 * x * x * (1 if jaw == 0 else -1), W.unit(UP + FACE * -tilt), s, (31, 18, wide / m * 0.93), col if i % 4 else GOLD)
    for i in range(3):
        p = FACE * (512 + 34 * i) - UP * 46
        w.plate(p, UP, FACE, (90 - 20 * i, 10, 30), JADE)


def shaft(w):
    w.part = "scoop"
    r = np.random.default_rng(8)
    for row in range(-7, 8):
        la = row * 0.165
        n = max(8, int(math.tau * math.cos(la) * 1090 / 330))
        for k in range(n):
            a = math.tau * (k + 0.5 * (row % 2)) / n
            d = at(la, a)
            if d @ Z > 0.88:
                continue
            s = np.cross(UP, d)
            v = np.cross(d, s)
            pts = [d * 1090 + s * 150 * x + v * (78 * (x * x) - 50) for x in (-1, -0.55, 0, 0.55, 1)]
            w.rod(pts, 20, 28, 82, JADE if (k + row) % 5 == 0 else W.BLUE, normal=d, taper=lambda t: 0.5 + 0.6 * math.sin(math.pi * t))
    w.part = "icicle"
    for k in range(34):
        a = 2.39996 * k
        q = 250 + 560 * ((k * 0.618) % 1)
        top = on_(a, math.sqrt(1085 ** 2 - q * q), q)
        L = r.uniform(80, 190)
        w.rod([top, top - UP * L], 26, 26, 46, (W.BLUE, JADE, RUBY)[k % 3], normal=X, taper=lambda t: 1.1 - 0.95 * t)
    w.part = "light"                                                 # the top of the hole
    for q in range(5):
        w.ring(UP * (1000 - 26 * q), UP, 200 + 22 * q, 12, 24, 22, GOLD if q % 2 == 0 else RUBY)


def table(w):
    """Somebody sits by it in the holidays."""
    a = 1.02
    c = on_(a, 420, 760)
    w.part = "ledge"
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + W.unit(on_(a, 0, 1)) * 66 * j + np.cross(UP, W.unit(on_(a, 0, 1))) * 66 * i, UP, on_(a, 0, 1), (62, 22, 62), W.BLUE)
    o, s = W.unit(on_(a, 0, 1)), np.cross(UP, W.unit(on_(a, 0, 1)))
    person(w, c + s * 100 + UP * 12, UP, -s, RUBY, k=1.5, arms=((0.9, 0.1), (0.3, 1.0)))
    person(w, c - s * 100 + UP * 12, UP, s, JADE, k=1.5, arms=((1.0, 0.0), (0.5, 0.3)))
    w.part = "phone"
    w.plate(c + UP * 62, UP, s, (70, 8, 92), GOLD)
    for e in (-1, 1):
        w.rod([c + s * 36 * e + UP * 12, c + s * 36 * e + UP * 56], 9, 9, 44, GOLD, normal=o)
    w.plate(c + UP * 78, UP, s, (30, 18, 36), RUBY)
    w.rod([c - s * 30 + UP * 100, c + UP * 104, c + s * 30 + UP * 100], 12, 10, 30, RUBY, normal=UP)


def build(w):
    stuck(w)
    river(w)
    table(w)
    shaft(w)
    w.part = "ice"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "river", "duck", "beak", "label", "feather", "eye", "bill", "scoop", "icicle", "light", "phone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Ripples", "cytoplasm": ("Bathtime", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Glasscud", "element": "Charge", "count": 4},
    {"species": "Tardigrade", "element": "Space", "count": 4},
]
HIVES = []
