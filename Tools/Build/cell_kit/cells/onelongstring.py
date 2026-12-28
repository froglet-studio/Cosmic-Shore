"""A cellar near Liverpool, with sandbags at the window, in the spring of 1944."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onelongstring"
SEED = 5228
NAME = "One Long String Knows When the Sea Is Coming In"
DESCRIPTION = "The sea comes in because of the Moon. But the Moon goes round a bit crooked, and the Sun pulls as well, and the bottom of the sea has got lumps in it, so if you want to know when it will come in on a Tuesday in June, on a beach, then it is a great many sums. So there is a machine. Every wheel in it is one of the things that pull. There is one for the Moon, and one for the Moon being late, and one for the Sun, and one that only matters every eighteen years. They all go up and down at their own speed, and there is one long string that goes over the first and under the next and over the next, all the way along, and at the end of it there is a pen. You turn the handle, and it does a year in a day and a half. Two young women did the turning. Somebody in the Navy had sent a letter with some numbers in it, and it said that it was for a place called Position Z, and that they were not to ask. They thought that it was probably a beach. They kept their two machines at opposite ends of the town in case of bombs. The pen went up and down, and it said the sixth. The core is the Moon. It had no idea that it was a secret."
ORIGIN = {
    "maker": "a man who could not hear, and two people who could keep quiet",
    "today": "if a thing goes up and down then there is a wheel for it",
    "needs": "a round cellar of brick, with a low roof and a small window with sandbags in it, the Moon in the middle, as big as a house, held in a brass frame with screws, brass wheels all round it in two rows, one above and one below, each on its own crank and no two the same size, and one long string that goes over and under every single one of them, round and round, and comes down at last to a pen, drawing a wave on a very long roll of paper that goes right across the floor and off up the wall, a handle with two hands on it, somebody turning, somebody writing it down, a clock with a face for the Moon, a map with one beach on it and no name, two cups of tea, and a tin hat on a hook",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -680.0


def moon(w):
    r = np.random.default_rng(17); K = [(W.unit(r.normal(size=3)), r.uniform(0.10, 0.24)) for _ in range(30)] + [(W.unit(np.array([0.4, 0.3, 0.87])), 0.25), (W.unit(np.array([-0.35, -0.25, 0.9])), 0.19), (W.unit(np.array([-0.3, 0.5, 0.8])), 0.13)]
    seas = [(W.unit(np.array([0.05, 0.05, 1.0])), 0.30), (W.unit(np.array([0.55, -0.35, 0.75])), 0.28), (W.unit(np.array([-0.7, 0.2, 0.68])), 0.22)]
    def skin_(x, y, d):
        for c, a in K:
            g = math.acos(max(-1.0, min(1.0, float(d @ c))))
            if g < a:
                return RUBY if g > a - 0.075 else JADE
        for c, a in seas:
            if math.acos(max(-1.0, min(1.0, float(d @ c)))) < a * (1 + 0.2 * math.sin(6 * x)):
                return JADE
        return GOLD if d[2] > -0.12 else W.BLUE
    w.part = "Moon"
    coat(w, skin_, 2450, 488)
    w.part = "edge of a crater"
    for c, a in K:
        e1 = W.unit(np.cross(c, UP + X * 0.1)); e2 = np.cross(c, e1); m = max(7, int(math.tau * 500 * math.sin(a) / 48))
        for k in range(m):
            g = math.tau * k / m; o = c * math.cos(a) + (e1 * math.cos(g) + e2 * math.sin(g)) * math.sin(a); w.plate(o * 518, o, W.unit(np.cross(c, o)), (20, 22, math.tau * 500 * math.sin(a) / m * 0.9), GOLD)
    w.part = "brass frame"
    for ax in (Z,):
        w.ring(np.zeros(3), ax, 552, 46, 24, 74, RUBY)
    for d in (UP, -UP, X, -X):
        w.rod([d * 565, d * 640], 40, 40, 36, RUBY, normal=Z)


SIZE = (96, 62, 80, 50, 70, 104, 56, 88, 66)


def wheels(w):
    P = []; n = 22
    for k in range(n):
        a = 2.20 + (math.tau - 1.26) * k / (n - 1); up = k % 2 == 0; r = SIZE[k % 9] * 1.12; y = (330 + 70 * math.sin(1.7 * k)) if up else (-330 + 60 * math.sin(2.3 * k)); c = on_(a, y, 742); o = on_(a, 0, 1); s = np.cross(UP, o); P.append((a, c, o, s, r, up)); w.part = "brass wheel"
        w.ring(c, o, r, 30, 18, max(10, int(math.tau * r / 34)), GOLD if k % 3 else RUBY); w.ring(c, o, 20, 40, 13, 8, RUBY if k % 3 else GOLD); m = 3 + k % 3
        for i in range(m):
            g = math.tau * i / m + k; v = s * math.cos(g) + UP * math.sin(g); w.plate(c + v * (r * 0.5 + 6), o, v, (12, 12, r - 38), GOLD if k % 3 else RUBY)
        w.part = "crank"; e = 1 if up else -1
        w.rod([c + UP * e * 30 + o * 34, c + UP * e * (r + 60) + o * 34, c + UP * e * (r + 100) + o * 60], 18, 18, 46, JADE, normal=o)
    w.part = "one long string"
    for i in range(n - 1):
        a, c, o, s, r, up = P[i]; a2, c2, o2, s2, r2, up2 = P[i + 1]; e, e2 = (1 if up else -1), (1 if up2 else -1); m = 5
        for q in range(m):
            g = -0.9 + 1.8 * q / (m - 1); v = UP * e * math.cos(g) + s * math.sin(g); w.plate(c + v * (r + 18), v, W.unit(-UP * e * math.sin(g) + s * math.cos(g)), (11, 9, (r + 18) * 0.42), W.BLUE)
        dirn = 1 if float((c2 - c) @ s) > 0 else -1; p, q_ = c + s * dirn * (r + 16), c2 - s2 * dirn * (r2 + 16); L = float(np.linalg.norm(q_ - p)); m = max(1, int(L / 66)); d = (q_ - p) / L
        for q in range(m):
            w.plate(p + d * L * (q + 0.5) / m, o, d, (9, 9, L / m * 0.95), W.BLUE)


def paper(w):
    w.part = "very long roll of paper"
    pts = [(-560 + 62.0 * i, 700 - 0.00055 * (-560 + 62.0 * i) ** 2) for i in range(19)]
    for i, (x, z) in enumerate(pts):
        w.plate(np.array([x, FL + 22, z]), W.unit(UP + Z * 0.12), X, (150, 8, 59), W.BLUE)
    w.part = "wave that it is drawing"
    f = lambda x: 40 * math.sin(x * 0.016) + 17 * math.sin(x * 0.029 + 1)
    for i in range(46):
        x = -470 + 22.0 * i; x2 = x + 22; p, q = (np.array([v, FL + 34, 700 - 0.00055 * v * v + f(v)]) for v in (x, x2)); w.plate((p + q) / 2, UP, W.unit(q - p), (12, 9, float(np.linalg.norm(q - p)) * 0.94), RUBY)
    w.part = "pen"
    p = np.array([545.0, FL + 48, 700 - 0.00055 * 545 ** 2 + f(545)]); w.plate(p, UP, X, (20, 28, 20), GOLD); w.rod([p + UP * 16, p + np.array([60.0, 130, -60]), p + np.array([90.0, 300, -160])], 15, 15, 48, GOLD, normal=Z)


def cellar(w):
    n = 54; w.part = "cellar brick"
    for k in range(n):
        for j in range(19):
            th = -0.62 + 0.083 * j; a = math.tau * (k + 0.5 * (j % 2)) / n; o = on_(a, 0, 1); R = 1080 * math.cos(th)
            if math.sin(a) > 0.76 or (abs(math.atan2(math.sin(a + 0.55), math.cos(a + 0.55))) < 0.17 and 0.26 < th < 0.50):
                continue
            w.plate(on_(a, 1080 * math.sin(th), R), W.unit(o * math.cos(th) + UP * math.sin(th)), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * 0.94, 14, 84), W.BLUE)
    w.part = "sandbag in the window"
    for j in range(3):
        for i in range(3 - (j % 2)):
            a = -0.55 + 0.085 * (i - 1 + 0.5 * (j % 2)); c = on_(a, 300 + 44 * j, 1000 - 16 * j); w.plate(c, on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (40, 66, 78), GOLD)
    w.part = "stone floor"
    for R in range(60, 860, 86):
        m = max(6, int(math.tau * R / 100))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.95, 18, 81), W.BLUE)
    w.part = "map with no name on it"
    a = -2.55; c = on_(a, 190, 985); o = on_(a, 0, 1); s = np.cross(UP, o)
    for i in range(-3, 4):
        for j in range(-2, 3):
            sea = j + 0.8 * math.sin(i * 1.1) > 0.4; w.plate(c + s * 40 * i + UP * 42 * j, o, UP, (38, 12, 40), JADE if sea else GOLD)
    w.ring(c - o * 18 + UP * 22, o, 30, 10, 10, 9, RUBY)
    w.part = "clock with a face for the Moon"
    a = -0.05; c = on_(a, 250, 960); o = on_(a, 0, 1); s = np.cross(UP, o); w.ring(c, o, 96, 30, 20, 18, RUBY)
    for i in range(12):
        g = math.tau * i / 12; v = s * math.cos(g) + UP * math.sin(g); w.plate(c + v * 72, o, v, (9, 9, 20), GOLD)
    w.plate(c - o * 8 + UP * 24, o, UP, (11, 9, 58), GOLD); w.plate(c - o * 8 + s * 20, o, s, (11, 9, 40), GOLD)


def people(w):
    w.part = "somebody turning"
    p, f, u, s = man(w, np.array([470.0, FL, 560.0]), W.unit(np.array([0.7, 0, -0.5])), RUBY, 0.80, GOLD, ((0.9, 0.2), (0.9, 0.5)), W.BLUE); w.ring(p(0, 96, 0), u, 60, 84, 13, 11, RUBY)
    for i in range(8):
        g = 0.7 + (math.tau - 1.4) * i / 7; v = f * math.cos(g) + s * math.sin(g); w.plate(p(0, 312, 0) + v * 38, W.unit(v + u * 0.4), u, (28, 12, 46), RUBY)
    w.part = "handle"
    c = p(116, 270, 0); w.ring(c, s, 66, 18, 14, 14, GOLD); w.plate(c + u * 66 + s * 20, s, u, (18, 40, 18), JADE); w.plate(c, s, u, (14, 12, 110), GOLD)
    w.part = "somebody writing it down"
    c = np.array([-600.0, FL, 470.0]); f = W.unit(np.array([0.7, 0, 0.5])); s = np.cross(UP, f)
    for i in range(3):
        w.plate(c + f * 96 + s * 66 * (i - 1) + UP * 138, UP, s, (118, 14, 62), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 96 + s * 86 * e + UP * 66, s, UP, (90, 14, 126), GOLD)
    p, f, u, s = man(w, c - f * 26, f, JADE, 0.74, GOLD, ((0.8, -0.3), (0.8, -0.2)), JADE); w.plate(c + f * 104 + UP * 152, UP, f, (70, 8, 88), W.BLUE)
    for i in range(8):
        g = 0.7 + (math.tau - 1.4) * i / 7; v = f * math.cos(g) + s * math.sin(g); w.plate(p(0, 312, 0) + v * 36, W.unit(v + u * 0.4), u, (26, 12, 44), RUBY)
    w.part = "cup of tea"
    for e in (-1, 1):
        w.ring(c + f * 120 + s * 78 * e + UP * 164, UP, 14, 22, 7, 7, JADE)
    w.part = "tin hat on a hook"
    a = 3.45; c = on_(a, 60, 1000); o = on_(a, 0, 1); s = np.cross(UP, o); w.ring(c, W.unit(o + UP * 0.2), 66, 12, 26, 12, JADE); w.ring(c - o * 18, W.unit(o + UP * 0.2), 40, 26, 14, 9, JADE); w.plate(c - o * 34, o, UP, (54, 12, 54), JADE)


def build(w):
    moon(w)
    wheels(w)
    paper(w)
    cellar(w)
    people(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Moon", "edge of a crater", "brass frame", "brass wheel", "crank", "one long string", "very long roll of paper", "wave that it is drawing", "pen", "cellar brick", "sandbag in the window", "stone floor", "map with no name on it", "clock with a face for the Moon", "somebody turning", "handle", "somebody writing it down", "cup of tea", "tin hat on a hook")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Compasses", "cytoplasm": ("Drop", "streams"), "sky": "Upforamoment"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Heron", "element": "Mass", "count": 4},
    {"species": "Tern", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Gull", "element": "Space", "count": 4},
]
HIVES = []
