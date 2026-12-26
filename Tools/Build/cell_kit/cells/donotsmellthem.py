"""A workshop at the top of a house near Dresden, in 1891, with the shutters closed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "donotsmellthem"
SEED = 5229
NAME = "You May Look but There Is Nothing to Smell"
DESCRIPTION = "A professor in America wanted to teach people about flowers, but in winter there were not any, and if you pressed them they were brown and flat, and if you made them out of wax they fell over in the summer. He saw some jellyfish made of glass, on a shelf, in a shop for museums. So he went all the way to Dresden and rang the bell. It was a father and a son. They said no. They did very well out of jellyfish. He sat there, and he talked, and in the end they made him four, and the post dropped them, and they were still so good that he cried. After that they did not do anything else. They did it for fifty years. They made four thousand, with every hair, and the dust on the dust, and the bit that has gone brown because a beetle has been at it, and a bee, to show where it stands. There are only the two of them. People wrote to ask for the secret, and the son said that there was not one, and that all you needed was a father who did it, whose father did it. Then the son got old, and he did not have any children. They are all still there, in the museum. A bee goes for one sometimes, if a window is open. The core has not got a smell. It is the best one they ever did, and you can not tell."
ORIGIN = {
    "maker": "a father and a son, by a small lamp",
    "today": "if it is very good then the bees will want to have a word",
    "needs": "an attic with a sloping roof and shelves all round, and on the shelves a flower in every place, and no two of them alike, bells and stars and trumpets and one with a tongue, all of them glass, the biggest one in the middle, a round pink one half open with a great gold middle, its petals folded one behind the other and pale round the edges, a bee as big as a dog who has just found out, a bench with a lamp and a long blue flame, rods of coloured glass in jars, a father with a beard blowing down a pipe, a son with tweezers holding his breath, a wooden box full of straw with a label that says this way up, and it is not",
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



FL = -690.0
OUT = W.unit(np.array([0.0, 0.10, 1.0]))
O1 = W.unit(np.cross(UP, OUT))
O2 = np.cross(OUT, O1)


def best_one(w):
    """petals one behind the other: th is how far from the way it looks"""
    at = lambda th, g, r: (OUT * math.cos(th) + (O1 * math.cos(g) + O2 * math.sin(g)) * math.sin(th)) * r
    w.part = "gold middle"
    for i in range(120):
        th = 0.36 * math.sqrt((i + 0.5) / 120); g = 2.39996 * i; d = at(th, g, 1.0); h = 34 + 26 * th; w.plate(d * (492 + h / 2), np.cross(d, UP + X * 0.1), d, (17, 17, h), GOLD); w.plate(d * (500 + h), d, UP - d * d[1], (24, 15, 24), GOLD if i % 3 else JADE)
    w.part = "petal"
    for q, (th0, m, wd, ln) in enumerate(((0.42, 6, 0.50, 0.44), (0.70, 8, 0.40, 0.48), (1.02, 10, 0.36, 0.52), (1.36, 10, 0.38, 0.54), (1.74, 9, 0.42, 0.56), (2.14, 8, 0.42, 0.56), (2.54, 5, 0.42, 0.50))):
        for k in range(m):
            g0 = math.tau * (k + 0.5 * (q % 2)) / m
            for i in range(9):
                t = (i + 0.5) / 9; half = wd * math.sin(math.pi * (0.10 + 0.72 * t)) * 0.92
                n = 5
                for j in range(n):
                    v = (j - (n - 1) / 2) / (n / 2); th = th0 + ln * t - 0.07 * v * v; sn = max(0.30, math.sin(min(th, 3.0))); g = g0 + half * v / sn * 0.55; lift = 494 + 62 * (1 - t) * (1.0 if th0 < 1.5 else 0.7) + 8 * (k % 2) + 14 * (1 - v * v)
                    c = at(th, g, lift); d = W.unit(c); al = W.unit(at(th + 0.03, g, lift - 5) - c); edge = i == 0 or (abs(v) > 0.7 and i < 6); w.plate(c, d, al, (half * 2 * 500 / n * 0.60, 9, ln * 500 / 9 * 0.93), W.BLUE if edge else RUBY)


def bee(w):
    w.part = "bee who has just found out"
    c = np.array([-170.0, 330.0, 640.0]); f = W.unit(np.array([0.55, -0.45, -0.55])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(7):
        t = i / 6; R = 62 * math.sin(math.pi * (0.16 + 0.70 * t)); w.ring(c - f * (150 - 29 * i), f, R, 27, 18, max(8, int(math.tau * R / 30)), GOLD if i % 2 else RUBY)
    ball(w, c + f * 66, 40, u, RUBY, 20, 11)
    for e in (-1, 1):
        w.plate(c + f * 86 + s * 34 * e + u * 8, W.unit(f + s * e), u, (24, 12, 32), W.BLUE); w.rod([c + f * 100 + s * 12 * e + u * 22, c + f * 146 + s * 30 * e + u * 50], 7, 7, 30, RUBY, normal=u)
        for L, a, z in ((190, 0.35, 0), (130, -0.35, 0)):
            d = W.unit(s * e + u * 0.55 + f * a)
            for i in range(4):
                w.plate(c - f * (46 + 20 * (a < 0)) + u * 52 + d * (30 + L / 4 * i), W.unit(np.cross(d, f)), d, ((44, 66, 70, 44)[i], 7, L / 4 * 0.94), W.BLUE)


def flower(w, c, o, kind, t, t2):
    s = np.cross(UP, o); w.part = "flower made of glass"
    w.rod([c, c + UP * 84 - o * 6], 9, 9, 42, JADE, normal=o)
    for e in (-1, 1):
        w.plate(c + UP * (30 + 10 * e) + s * 22 * e, o, W.unit(s * e + UP * 0.8), (17, 6, 44), JADE)
    h = c + UP * 104 - o * 12
    if kind == 0:
        for i in range(7):
            g = math.tau * i / 7; v = s * math.cos(g) + UP * math.sin(g); w.plate(h + v * 28, W.unit(o - v * 0.3), v, (19, 7, 36), t)
        w.plate(h - o * 8, o, UP, (20, 12, 20), t2)
    elif kind == 1:
        for i in range(3):
            q = c + UP * (56 + 30 * i) + s * 28 * (1 if i % 2 else -1); w.ring(q, UP, 17, 24, 7, 7, t); w.ring(q - UP * 18, UP, 22, 11, 6, 8, t2)
    elif kind == 2:
        for i in range(4):
            w.ring(h - o * (14 * i) + UP * 4 * i, o, 11 + 9 * i, 13, 7, 6 + 2 * i, t if i < 3 else t2)
    elif kind == 3:
        for i in range(5):
            g = math.pi / 2 + math.tau * i / 5; v = s * math.cos(g) + UP * math.sin(g); w.plate(h + v * 24, o, v, (15, 7, 40), t); w.plate(h + v * 44 - o * 9, o, np.cross(o, v), (8, 6, 24), t2)
    else:
        for i in range(9):
            w.plate(c + UP * (66 + 8 * i) + on_(2.4 * i, 0, 15), on_(2.4 * i, 0, 1), UP, (15, 9, 16), t if i % 3 else t2)


def attic(w):
    n = 17; r = np.random.default_rng(11)
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.74:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 880 / n * 0.92
        for j in range(8):
            y = FL + 90 + 182 * j; R = 880 if y < 420 else 880 - 0.95 * (y - 420)
            if math.hypot(y, R) > 1090 or y > 760:
                continue
            w.part = "shelf"; w.plate(on_(a, y, R - 20), UP, s, (92, 14, W2), W.BLUE); w.part = "back of a shelf"
            for i in range(3):
                R2 = R if y < 330 else R - 86
                w.plate(on_(a, y + 88, (R + R2) / 2 + 34) + s * W2 * (i - 1) / 3, W.unit(o + UP * (0.0 if y < 330 else 0.9)), W.unit(UP - o * (0.0 if y < 330 else 0.9)), (W2 / 3 * 0.96, 11, 160 if y < 330 else 210), W.BLUE)
            for i in range(3):
                q = int(r.integers(0, 5)); t = (GOLD, RUBY, W.BLUE, GOLD, RUBY)[(k + 2 * i + j) % 5]; flower(w, on_(a, y + 12, R - 26) + s * W2 * (i - 1) / 3.2, o, q, t, GOLD if t != GOLD else RUBY)
    w.part = "floor board"
    for i in range(-8, 9):
        x = 96.0 * i; half = math.sqrt(max(0, 830 ** 2 - x * x)); m = max(1, int(2 * half / 200))
        for j in range(m):
            w.plate(np.array([x, FL - 14, -half + 2 * half * (j + 0.5) / m]), UP, Z, (90, 20, 2 * half / m * 0.96), W.BLUE)


def bench(w):
    w.part = "bench"
    c = np.array([470.0, FL, 600.0]); f = W.unit(np.array([0.55, 0, 0.83])); s = np.cross(UP, f)
    for i in range(4):
        w.plate(c + s * (-120 + 80 * i) + UP * 170, UP, f, (76, 18, 130), JADE)
    for e in (-1, 1):
        w.plate(c + s * 140 * e + UP * 80, s, UP, (110, 18, 156), JADE)
    w.part = "long blue flame"
    q = c + UP * 184 - s * 40; w.ring(q + UP * 16, UP, 22, 30, 10, 8, GOLD)
    for i in range(6):
        w.plate(q + UP * (48 + 6 * i) + s * 30 * i, f, W.unit(s + UP * 0.25), (26 - 4 * i, 18 - 2 * i, 28), W.BLUE)
    w.part = "rod of coloured glass"
    q = c + UP * 184 + s * 110; w.ring(q + UP * 30, UP, 26, 58, 6, 9, W.BLUE)
    for i in range(6):
        g = math.tau * i / 6; w.plate(q + UP * 76 + on_(g, 0, 16), on_(g + 1.57, 0, 1), W.unit(UP + on_(g, 0, 0.25)), (8, 8, 110), (RUBY, GOLD, JADE)[i % 3])
    w.part = "father blowing down a pipe"
    p, f2, u, s2 = man(w, c - f * 110 - s * 50, f, RUBY, 0.86, GOLD, ((0.8, 0.4), (0.8, 0.3)), W.BLUE); w.rod([p(56, 286, 0), p(150, 270, 0)], 11, 11, 46, GOLD, normal=u)
    for i in range(5):
        w.plate(p(44 - 5 * abs(i - 2), 258 - 5 * (i % 2), 13 * (i - 2)), f2, W.unit(-u + f2 * 0.2), (12, 10, 52), W.BLUE)
    w.part = "son holding his breath"
    p, f2, u, s2 = man(w, np.array([-420.0, FL, 640.0]), W.unit(np.array([0.5, 0, -0.6])), JADE, 0.84, GOLD, ((0.9, 0.7), (0.9, 0.7)), W.BLUE); w.plate(p(136, 330, 8), s2, f2, (8, 8, 60), GOLD); w.plate(p(136, 322, -8), s2, f2, (8, 8, 60), GOLD); w.plate(p(176, 326, 0), f2, u, (30, 9, 40), RUBY); w.ring(p(0, 324, 0), u, 38, 20, 14, 9, RUBY)
    w.part = "box the wrong way up"
    c = np.array([-620.0, FL, 420.0]); f = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, f)
    for j in range(3):
        for e in (-1, 1):
            w.plate(c + UP * (30 + 50 * j) + f * 78 * e, f, s, (45, 12, 150), GOLD); w.plate(c + UP * (30 + 50 * j) + s * 78 * e, s, f, (45, 12, 140), GOLD)
    w.plate(c + UP * 78 + f * 90, f, UP, (16, 9, 70), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 56 + f * 90 + s * 17 * e, f, W.unit(-UP - s * e * 0.0 + s * e * -0.9), (13, 9, 42), RUBY)
    r = np.random.default_rng(3)
    for q in range(16):
        w.plate(c + UP * 162 + np.array([r.uniform(-60, 60), r.uniform(0, 34), r.uniform(-60, 60)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (6, 6, 62), GOLD)


def build(w):
    best_one(w)
    bee(w)
    attic(w)
    bench(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gold middle", "petal", "bee who has just found out", "flower made of glass", "shelf", "back of a shelf", "floor board", "bench", "long blue flame", "rod of coloured glass", "father blowing down a pipe", "son holding his breath", "box the wrong way up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Plumage", "cytoplasm": ("Petal", "braid"), "sky": "Dawn"}
FLORA = [
    {"species": "Quill", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "Gentian", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Macroglossum", "element": "Time", "count": 3},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Glasscud", "element": "Space", "count": 4},
]
HIVES = []
