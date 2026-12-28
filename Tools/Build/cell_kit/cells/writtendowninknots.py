"""A stone room high up in the Andes, in about 1500, where the strings are kept."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "writtendowninknots"
SEED = 5277
NAME = "It Was All Written Down in Knots"
DESCRIPTION = "They had ten million people and twenty-five thousand miles of road and they never wrote anything down. That is what the people said who turned up afterwards. They asked to see the books, and there were not any books, there was a man with some string. So they said oh, and they burned a good deal of the string. But it was all in there. One knot is one. A knot with four turns is four. The ones near the top are thousands. A red string is soldiers and a yellow one is gold, and there is one for potatoes, and one for how many of the potatoes were bad. If a village had thirty-one llamas then it was tied in the string, and a boy ran with it, as fast as he could for about two miles, and shouted, and the next boy ran out of a hut and took it without stopping. It went a hundred and fifty miles a day. You could have a fresh fish on top of a mountain. We can read the numbers. There are some strings that are not numbers. They have the wrong sort of knots in the wrong places, and somebody thinks that they are stories. There are about six hundred of them left, and nobody is alive who knows. The core is all of the string that there is. It is not a tangle. It only looks like one from here."
ORIGIN = {
    "maker": "a keeper of strings with a very good memory",
    "today": "if you cannot read it then do not say that it is not writing",
    "needs": "dozens of long strings hanging down in rings from one thick rope that goes all the way round, in three colours, with knots on every one, single ones and fat ones with four turns and little ones like an eight, some strings with smaller strings tied on them, a stone wall fitted together without any gaps, with windows that are narrower at the top, a hanging bridge made of grass rope with a boy running over it, another boy with his hand out, two llamas with tassels on, an old man reading a string with his eyes shut, baskets with string in, a heap of potatoes and a small heap of bad ones, and in the middle an enormous ball of string",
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



FL = -600.0


def string_ball(w):
    """bands of cord wound round and round, each on its own great circle, the later ones on top"""
    w.part = "ball of string"; coat(w, lambda x, y, d: W.BLUE, 520, 470, size=(62, 14, 80)); r = np.random.default_rng(1500)
    for b, (n, T, lift) in enumerate((((0.35, 0.90, 0.25), W.BLUE, 492), ((-0.80, 0.52, 0.30), GOLD, 507), ((0.62, 0.55, -0.56), JADE, 522), ((0.15, -0.62, 0.77), RUBY, 537), ((0.92, 0.25, 0.30), GOLD, 552))):
        k = W.unit(np.array(n)); s = W.unit(np.cross(k, UP)); t = np.cross(k, s)
        for q in range(-3, 4):
            h = 0.074 * q; c = math.sqrt(1 - h * h); m = 46
            for i in range(m):
                g = math.tau * (i + 0.5 * (q % 2)) / m; d = (s * math.cos(g) + t * math.sin(g)) * c + k * h; w.plate(d * (lift - 7 * abs(q) * 0.5), d, W.unit(-s * math.sin(g) + t * math.cos(g)), (31, 19, math.tau * lift * c / m * 0.95), T if q % 3 else (W.BLUE if T != W.BLUE else JADE))


def knot(w, p, o, k, T):
    """k turns in one knot; 0 is a figure of eight"""
    s = np.cross(UP, o)
    if k == 0:
        for e in (-1, 1):
            w.ring(p + UP * 11 * e, W.unit(o + 0.3 * e * s), 13, 12, 9, 7, T)
    else:
        for q in range(k):
            w.ring(p + UP * (q - (k - 1) / 2) * 14, W.unit(UP + s * 0.35), 14, 12, 11, 7, T)


def strings(w):
    r = np.random.default_rng(600)
    for ring, (R, y0, n, L0) in enumerate(((700, 520, 40, 760), (890, 430, 50, 700))):
        w.part = "one thick rope"; m = 88
        for i in range(m):
            a = math.tau * i / m
            if math.sin(a) > 0.86:
                continue
            for q in range(2):
                g = i * 0.9 + q * math.pi; w.plate(on_(a, y0 + 14 * math.cos(g), R + 14 * math.sin(g)), on_(a, 0.3, 1), W.unit(on_(a + 1.5708, 0, 1) + UP * 0.42 * math.cos(g + 1.57)), (21, 19, math.tau * R / m * 1.02), GOLD if q else RUBY)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if math.sin(a) > 0.80:
                continue
            o = -on_(a, 0, 1); T = (GOLD, JADE, W.BLUE, RUBY, JADE, W.BLUE)[int(r.integers(6))]; L = L0 * r.uniform(0.55, 1.0); L = min(L, y0 - FL - 40); w.part = "string"; m = int(L / 58)
            sw = lambda t: on_(a, y0 - 22 - L * t, R + 10 * math.sin(3 * t + i)) + on_(a + 1.5708, 0, 9 * math.sin(4 * t + 2 * i))
            for q in range(m):
                A, B = sw(q / m), sw((q + 1) / m); w.plate((A + B) / 2, o, W.unit(B - A), (10, 10, float(np.linalg.norm(B - A)) * 0.98), T)
            w.part = "knot"; K = GOLD if T == W.BLUE else W.BLUE if T == GOLD else GOLD
            for lv in (0.18, 0.40, 0.62, 0.86):
                if r.random() < 0.78:
                    knot(w, sw(lv + r.uniform(-0.03, 0.03)), o, int(r.integers(0, 5)), K)
            if i % 4 == 1:
                w.part = "smaller string tied on"; A = sw(0.30); v = on_(a + 1.5708, 0, 1); w.rod([A, A + v * 34 - UP * 26, A + v * 38 - UP * 190], 8, 8, 40, RUBY if T != RUBY else JADE, normal=o); knot(w, A + v * 38 - UP * 120, o, 2, W.BLUE)


def stone_room(w):
    r = np.random.default_rng(25000); n = 24; w.part = "stone wall with no gaps"
    for j in range(8):
        y = FL + 62 + 128 * j; R = min(1010, math.sqrt(1150 ** 2 - (abs(y) + 64) ** 2)); off = r.uniform(0, 1); cut = np.sort(np.concatenate([[0], np.cumsum(r.uniform(0.75, 1.25, n))])); cut = cut / cut[-1] * math.tau + off
        for i in range(n):
            a = (cut[i] + cut[i + 1]) / 2; wd = (cut[i + 1] - cut[i]) * R
            if math.sin(a) > 0.76:
                continue
            if j in (3, 4) and i % 6 == 2:
                w.part = "window that is narrower at the top"
                for e in (-1, 1):
                    w.plate(on_(a, y, R) + on_(a + 1.5708, 0, e * (62 - (20 if j == 4 else 0))), on_(a, 0, 1), W.unit(UP - on_(a + 1.5708, 0, 0.17 * e)), (26, 44, 126), JADE)
                w.part = "stone wall with no gaps"; continue
            w.plate(on_(a, y, R + r.uniform(-8, 8)), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (123, 34, wd * 0.97), W.BLUE if r.random() < 0.92 else RUBY)
    w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i + 52 * (j % 2), 104.0 * j
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (99, 18, 99), W.BLUE)


def llama(w, c, f, T):
    f = W.unit(f); s = np.cross(UP, f); w.part = "llama"
    for i in range(4):
        w.plate(c + f * (-54 + 30 * i) + UP * 96, f, s, (62, 28, 52), W.BLUE); w.plate(c + f * (-54 + 30 * i) + UP * 131, UP, f, (56, 9, 28), T if i % 2 else GOLD)
    for q in range(4):
        w.plate(c + f * (56 + 5 * q) + UP * (118 + 34 * q), f, UP, (32, 32, 34), W.BLUE)
    w.plate(c + f * 84 + UP * 250, W.unit(UP), f, (30, 30, 58), W.BLUE); w.plate(c + f * 116 + UP * 244, f, UP, (20, 9, 16), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 62 + s * 11 * e + UP * 282, f, W.unit(UP + s * 0.3 * e), (12, 9, 36), T); w.plate(c + f * 84 + s * 19 * e + UP * 254, s, UP, (11, 9, 11), JADE)
        for x in (-50, 34):
            w.rod([c + f * x + s * 16 * e + UP * 66, c + f * x + s * 16 * e], 15, 15, 34, W.BLUE, normal=f)


def people(w):
    llama(w, np.array([430.0, FL + 6, 640.0]), np.array([-0.8, 0, 0.6]), RUBY); llama(w, np.array([-560.0, FL + 6, 430.0]), np.array([0.7, 0, 0.7]), JADE)
    w.part = "old man reading with his eyes shut"; c = np.array([210.0, FL + 6, 720.0]); f = W.unit(np.array([-0.4, 0, 1.0])); s = np.cross(UP, f); man(w, c, f, RUBY, 0.92, GOLD, ((0.75, 0.10), (0.75, 0.10)), JADE); w.plate(c + UP * 192, UP, f, (62, 22, 62), JADE); A = c + f * 88 + UP * 122; w.rod([A - s * 60, A + s * 60], 11, 11, 40, GOLD, normal=UP)
    for q in range(6):
        w.plate(A + s * (-50 + 20 * q) - UP * 52, f, UP, (7, 7, 90), (JADE, W.BLUE, GOLD)[q % 3])
    w.part = "bridge made of grass rope"; P = lambda t: np.array([-560 + 640 * t, FL + 176 - 120 * 4 * t * (1 - t) * 0.6, 840 - 110 * (2 * t - 1) ** 2])
    for q in range(17):
        t = q / 16; c = P(t); d = W.unit(P(min(1, t + 0.02)) - P(max(0, t - 0.02))); s = np.cross(UP, d); s = W.unit(s); w.plate(c, W.unit(np.cross(d, s)), s, (26, 9, 84), GOLD if q % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + s * 42 * e + UP * 44, W.unit(np.cross(d, s)), d, (9, 9, 41), GOLD); w.plate(c + s * 42 * e + UP * 22, d, UP, (7, 7, 38), JADE)
    w.part = "boy running with a string"; c = P(0.52) + UP * 8; man(w, c, X, JADE, 0.58, GOLD, ((0.8, 0.2), (0.5, 0.8)), RUBY); w.rod([c + UP * 70 + X * 46, c + UP * 60 + X * 60, c + UP * 24 + X * 58], 8, 8, 24, RUBY, normal=Z); w.part = "boy with his hand out"; man(w, np.array([130.0, FL + 6, 850.0]), W.unit(np.array([1.0, 0, 0.15])), GOLD, 0.58, JADE, ((0.5, 0.1), (-0.8, 0.2)), RUBY)
    w.part = "basket of string"; r = np.random.default_rng(6)
    for x, z in ((-250.0, 640.0), (-330.0, 700.0), (330.0, 560.0)):
        c = np.array([x, FL + 6, z])
        for q in range(3):
            w.ring(c + UP * (12 + 20 * q), UP, 32 + 5 * q, 24, 9, 10, GOLD if q % 2 else RUBY)
        for q in range(7):
            w.plate(c + on_(q, 62 + 5 * (q % 3), 17), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (10, 10, 40), (JADE, W.BLUE, RUBY)[q % 3])
    w.part = "potato"
    for i in range(26):
        good = i < 21; b = np.array([560.0, FL + 16, 300.0]) if good else np.array([640.0, FL + 16, 180.0]); w.plate(b + np.array([r.uniform(-46, 46), 24 * (i % 3), r.uniform(-40, 40)]) * (1 if good else 0.5), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (24, 22, 32), GOLD if good else RUBY)


def build(w):
    string_ball(w)
    people(w)
    strings(w)
    stone_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of string", "one thick rope", "string", "knot", "smaller string tied on", "stone wall with no gaps", "window that is narrower at the top", "floor", "llama", "old man reading with his eyes shut", "bridge made of grass rope", "boy running with a string", "boy with his hand out", "basket of string", "potato")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Nothingtowear", "cytoplasm": ("Highpasture", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "Llareta", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "TorchLily", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.47},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Vulture", "element": "Time", "count": 3},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "WeaverBird", "element": "Space", "count": 4},
]
HIVES = []
