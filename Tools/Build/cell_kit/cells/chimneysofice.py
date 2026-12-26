"""A warm cave inside the ice, on top of a volcano, at the bottom of the world."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "chimneysofice"
SEED = 4919
NAME = "The Mountain Is Breathing Out"
DESCRIPTION = "Outside it is fifty below and the wind is trying doors. In here it is quite nice. The mountain breathes out through the cracks, and it is warm, and wet, and it has melted itself a set of rooms under the ice. Where the breath gets out at the top it freezes, straight away, on to whatever froze a minute ago. So every hole has built itself a chimney. Some of them are as tall as a church. Dr. Halvorsen came for two weeks to measure them. That was in November. She has got a kettle on a crack in the floor, and eleven socks on a line. There is moss, which nobody told anybody about. There is a mite the size of a full stop, and it has got no eyes and no worries. Every so often a chimney gets too tall and falls over. There is a crash, and everybody looks up, and then very quietly the mountain starts again. The core is the breath. It goes in for about an hour. You find that you are waiting."
ORIGIN = {
    "maker": "some fire under some ice",
    "today": "if your socks are dry then stay",
    "needs": "an ice cave with a scalloped roof of big shallow cups, tall crooked chimneys of ice with rings round them like stacks of collars and puffs of steam coming out of the tops, one that has just fallen over in pieces, cracks in the floor glowing, a kettle on a crack, a line with eleven socks on it all different, a tent, a woman with a notebook and a big hood, a sledge, a line of penguins who are only looking, cushions of moss, icicles, and in the middle a great slow curl of steam going round and round itself",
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


def breath(w):
    """You find that you are waiting."""
    w.part = "breath"
    n = 11
    for k in range(n):                                               # eleven long curls round it
        P = []
        for t in np.linspace(0.02, 0.985, 34):
            la = -math.pi / 2 + math.pi * t
            P.append(at(la, math.tau * k / n + 2.4 * math.sin(math.pi * t - math.pi / 2)) * (492 + 12 * math.sin(9 * t + k)))
        w.rod(P, 150, 17, 47, (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, W.BLUE)[k], normal=lambda p: W.unit(p), taper=lambda t: 0.16 + 0.98 * math.sin(math.pi * t))
    w.part = "curl"
    for i, (x, y, s0) in enumerate(((-0.42, 0.34, 1), (0.40, 0.06, -1), (-0.22, -0.42, 1))):
        P = []
        for t in np.linspace(0, 1, 26):
            r = 0.36 * (1 - 0.86 * t)
            g = s0 * 10.5 * t + 1.1 * i
            P.append(spot(FACE, x + r * math.cos(g), y + r * math.sin(g), 532 + 34 * t)[0])
        w.rod(P, 34, 22, 40, GOLD, normal=FACE, taper=lambda t: 1.15 - 0.5 * t)


STACK = [(0.10, 790, 560, 118), (0.62, 930, 330, 84), (2.52, 930, 420, 92), (3.02, 790, 620, 122), (3.55, 900, 380, 88), (4.10, 830, 640, 112), (4.72, 860, 470, 104), (5.30, 820, 690, 118), (5.86, 920, 360, 86)]


def chimneys(w):
    w.part = "chimney"
    for i, (a, r, h, k) in enumerate(STACK):
        y0 = -math.sqrt(max(0, 1090 ** 2 - (r + k) ** 2)) + 20
        y0 = max(y0, -640)
        n = int(h * 1.35 / 46)
        for q in range(n):
            t = q / (n - 1)
            R = k * (1.12 - 0.62 * t) + (16 if q % 3 == 0 else 0)
            c = on_(a, y0 + 46 * q, r) + X * 26 * math.sin(2.6 * t + i) + Z * 20 * math.sin(3.1 * t + 2 * i)
            w.ring(c, UP, R, 42, 20 if q % 3 else 30, max(7, int(math.tau * R / 42)), (JADE, RUBY, GOLD)[i % 3] if q % 3 == 0 else W.BLUE)
        w.part = "steam"
        top = on_(a, y0 + 46 * n, r)
        for q in range(4):
            c = top + UP * (30 + 62 * q) - on_(a, 0, 16 * q * q) + X * 30 * math.sin(2 * q + i)
            if np.linalg.norm(c) < 1030:
                ball(w, c, 34 + 11 * q, UP, W.BLUE, 24, 8)
        w.part = "chimney"
    w.part = "fallen"
    c = np.array([-620.0, -700.0, 440.0])
    for q in range(7):
        g = W.unit(np.array([0.9, 0.05 * math.sin(3 * q), -0.35]))
        w.ring(c + g * (62 * q + 30 * (q > 2) + 34 * (q > 4)) + UP * 10 * math.sin(2 * q), W.unit(g + UP * 0.2 * math.sin(4 * q)), 78 - 5 * q, 42, 22, 11, JADE if q % 3 == 0 else W.BLUE)


def camp(w):
    w.part = "socks"
    a0, b0 = np.array([-660.0, 40.0, 640.0]), np.array([660.0, 60.0, 640.0])
    L = lambda t: a0 + (b0 - a0) * t + UP * (560 - 150 * math.sin(math.pi * t)) + Z * 60 * math.sin(math.pi * t)
    w.rod([L(t) for t in np.linspace(0.02, 0.98, 26)], 8, 8, 44, RUBY, normal=Z)
    for i in range(11):
        p = L(0.08 + 0.084 * i)
        t, t2 = ((GOLD, RUBY), (JADE, GOLD), (RUBY, JADE))[i % 3]
        for q in range(4):
            w.plate(p - UP * (24 + 25 * q), Z, UP, (36, 12, 23), t if q % 2 else t2)
        e = 1 if i % 4 else -1
        w.plate(p - UP * 108 + X * 17 * e, Z, X, (25, 12, 64), t2)
    w.part = "doctor"
    c = np.array([390.0, -700.0, 610.0])
    g = W.unit(np.array([-0.6, 0, 0.8]))
    person(w, c, UP, g, GOLD, legs=JADE, k=2.4, arms=((1.1, 0.3), (1.1, 0.5)))
    w.ring(c + UP * 206 + g * 8, W.unit(g + UP * 0.15), 42, 40, 14, 13, GOLD)
    w.plate(c + UP * 124 + g * 92, W.unit(UP - g * 0.5), g, (58, 9, 42), W.BLUE)
    w.part = "kettle"
    b = np.array([110.0, -760.0, 700.0])
    ball(w, b + UP * 34, 48, UP, RUBY, 24, 13, tall=0.8)
    w.rod([b + UP * 34 + X * 46, b + UP * 74 + X * 92], 15, 15, 28, RUBY, normal=Z)
    w.rod([b + UP * (62 + 46 * math.sin(h)) + X * 40 * math.cos(h) for h in np.linspace(0, math.pi, 7)], 9, 9, 24, GOLD, normal=Z)
    w.part = "tent"
    p, f, u, s = loose(np.array([700.0, -590.0, 330.0]), UP, W.unit(np.array([-0.75, 0, 0.65])))
    for e in (-1, 1):
        for q in range(5):
            for i in range(4):
                w.plate(p(-90 + 60 * i, 20 + 40 * q, (118 - 25 * q) * e), W.unit(s * e + u * 0.62), f, (46, 12, 55), GOLD if (q + i) % 4 == 0 else RUBY)
    w.part = "sledge"
    p, f, u, s = loose(np.array([-330.0, -770.0, 680.0]), UP, W.unit(np.array([0.95, 0, 0.3])))
    for e in (-1, 1):
        w.rod([p(-110, 8, 38 * e), p(70, 8, 38 * e), p(112, 34, 38 * e), p(104, 62, 38 * e)], 13, 13, 38, GOLD, normal=s)
    for q in range(5):
        w.plate(p(-90 + 40 * q, 34), u, s, (30, 12, 96), RUBY)
    for q in range(3):
        w.plate(p(-64 + 58 * q, 68), u, f, (74, 48, 50), (JADE, GOLD, JADE)[q])


def others(w):
    w.part = "penguin"                                               # who are only looking
    for i in range(9):
        a = 2.16 + 0.125 * i
        c = on_(a, -640, 850 - 12 * (i % 3))
        o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        k = 1.5 if i % 4 else 1.0
        w.rod([c + UP * 6 * k, c + UP * 34 * k, c + UP * 64 * k], 42 * k, 36 * k, 30 * k, RUBY, normal=o, taper=lambda t: 1.1 - 0.3 * t)
        w.plate(c + UP * 34 * k + o * 22 * k, o, UP, (26 * k, 8, 48 * k), W.BLUE)
        w.plate(c + UP * 84 * k, UP, o, (27 * k, 26 * k, 27 * k), RUBY)
        w.plate(c + UP * 84 * k + o * 24 * k, UP, o, (9 * k, 9, 20 * k), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 42 * k + s * 28 * e * k, W.unit(s * e + UP * 0.3), UP, (20 * k, 8, 44 * k), RUBY)
            w.plate(c + s * 11 * e * k + o * 14 * k, UP, o, (14 * k, 9, 22 * k), GOLD)
    w.part = "moss"
    for i in range(16):
        a = 0.2 + 0.39 * i
        if math.sin(a) > 0.80:
            continue
        c = on_(a, -720 + 26 * math.sin(3 * i), 640)
        ball(w, c, 34 + 16 * abs(math.sin(2 * i)), UP, GOLD if i % 3 == 0 else JADE, 20, 13, tall=0.6)


def ice(w):
    w.part = "cup"                                                   # the roof is all shallow cups
    m = 62
    for i in range(m):
        z = 0.97 - 1.10 * (i + 0.5) / m
        a = 2.399963 * i
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)])
        if d @ Z > 0.76:
            continue
        s, v = W.tangent_pair(d)
        for q, R in enumerate((44, 88, 130)):
            n = max(7, int(math.tau * R / 46))
            for k in range(n):
                g = math.tau * k / n
                o = s * math.cos(g) + v * math.sin(g)
                c = W.unit(d * 1100 + o * R) * (1138 - 26 * q)
                w.plate(c, W.unit(d - o * 0.34 * q), np.cross(d, o), (38, 14, 41), (JADE if i % 5 else RUBY) if q == 2 and i % 2 == 0 else W.BLUE)
    w.part = "crack"
    for i in range(7):
        a = 0.45 + 0.9 * i
        P = [on_(a + 0.13 * math.sin(4 * t + i), -770 - 60 * t * 0, 300 + 480 * t) for t in np.linspace(0, 1, 11)]
        w.rod(P, 30, 11, 44, GOLD, normal=UP, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.36, hi=-0.16, base=1146, tall=92, wide=96, bump=lambda d: 18 * math.sin(9 * d[0] + 4 * d[1]) * math.sin(7 * d[2]))


def build(w):
    breath(w)
    camp(w)
    others(w)
    chimneys(w)
    ice(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "breath", "curl", "chimney", "steam", "fallen", "socks", "doctor", "kettle", "tent", "sledge", "penguin", "moss", "cup", "crack", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Beads", "cytoplasm": ("Feather", "whorl"), "sky": "Horizon"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
