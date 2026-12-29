"""A hot spring in the rain, in about the year two hundred."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "mygloves"
SEED = 4013
NAME = "To Whoever Has Got My Gloves"
DESCRIPTION = "She can do anything, so you have to be careful how you put it. You write it on a bit of lead, because lead is cheap, and you write it backwards, so that nobody else can read it, and you fold it up small, and you throw it in. Dear goddess. Somebody has had my gloves. May he not sleep. May he not sit down, or lie down, or go to the toilet, until he brings them back. I do not know who it was. Here is a list. They are nearly all like that. There is one about a bathing costume, and there are six about the same blanket. The water comes up hot, and green, and it has done it every day for ten thousand years, and nobody has ever found out why. The core is the goddess. She has read them all. She has got the gloves. She was cold."
ORIGIN = {
    "maker": "a hot spring, some lead, and a great many people who have lost things",
    "today": "if you write to the goddess then she will certainly read it",
    "needs": "an old bath house over a hot green spring, with fat columns and round arches, steam, steps going down into the water on every side, hundreds of little folded letters of lead falling and lying on the bottom, coins, bathers up to their necks, a lost blanket, a thief who cannot sit down, and a goddess with a helmet on and somebody's gloves",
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


WATER = -250.0


def on(a, r, y):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def columns(w):
    n = 12
    for k in range(n):
        a = math.tau * (k + 0.5) / n + math.pi / 2
        o = on(a, 1, 0)
        if o @ Z > 0.90:
            continue
        w.part = "column"
        for q in range(12):
            y = -330 + 62 * q
            big = 78 if q in (0, 11) else 56
            w.ring(o * 850 + UP * y, UP, big, 58, 20, 10, GOLD if q in (0, 11) else (RUBY if q == 10 else W.BLUE))
        w.part = "arch"
        b = on(a + math.tau / n, 1, 0)
        if b @ Z > 0.90:
            continue
        s = W.unit(b - o)
        m = (o + b) / 2 * 850 + UP * 405
        half = np.linalg.norm(b - o) * 425 - 28
        out = W.unit(o + b)
        for q in range(11):
            g = math.pi * (q + 0.5) / 11
            v = s * math.cos(g) + UP * math.sin(g)
            w.plate(m + v * half, v, out, (58, 40, 92), GOLD if q == 5 else (RUBY if q % 2 else W.BLUE))
    w.part = "frieze"
    for y, r, tm in ((670, 866, RUBY), (735, 820, GOLD)):
        w.ring(UP * y, UP, r, 56, 34, 50, tm)


def spring(w):
    """The water comes up hot, and green."""
    w.part = "step"
    for j in range(4):
        r = 800 - 62 * j
        y = -335 - 58 * j
        n = int(math.tau * r / 96)
        for k in range(n):
            a = math.tau * k / n
            w.plate(on(a, r, y), UP, on(a, 1, 0), (90, 40, 60), W.BLUE if j % 2 else GOLD)
    w.part = "bottom"
    for d in W.fibonacci(520):
        if d[1] < -0.55:
            w.plate(d * 1010, d, X, (64, 18, 70), W.BLUE)
    w.part = "ripple"
    for r in (535, 600, 665, 730):
        n = int(math.tau * r / 92)
        for k in range(n):
            if (k + r) % 5:
                w.plate(on(math.tau * k / n, r, WATER - 40 + 9 * math.sin(0.5 * k + r)), UP, on(math.tau * k / n, 1, 0), (24, 11, 78), JADE)
    w.part = "steam"
    for k in range(11):
        a = 0.3 + math.tau * k / 11
        pts = [on(a + 0.30 * math.sin(2.6 * t + k), 660 + 40 * math.sin(4 * t + 2 * k), WATER + 40 + 640 * t) for t in np.linspace(0, 1, 20)]
        if on(a, 1, 0) @ Z > 0.80:
            continue
        w.rod(pts, 34, 12, 46, JADE, normal=lambda q: W.unit(q * np.array([1, 0.01, 1])), taper=lambda t: 0.35 + 0.9 * math.sin(math.pi * min(0.96, t + 0.05)))


def letters(w):
    """You fold it up small, and you throw it in."""
    r = np.random.default_rng(17)
    for i in range(96):
        a = r.uniform(0, math.tau)
        rad = r.uniform(170, 780)
        y = -r.uniform(500, 900)
        c = on(a, rad, y)
        R = np.linalg.norm(c)
        if R < 560 or R > 975:
            c = c * (r.uniform(600, 960) / R)
        n = W.unit(r.normal(0, 1, 3) + UP * 0.8)
        v = W.unit(np.cross(n, r.normal(0, 1, 3)))
        s = np.cross(n, v)
        t = (RUBY, GOLD, RUBY, JADE)[i % 4]
        w.part = "letter"
        if i % 3 == 0:                                               # folded
            w.plate(c, n, v, (58, 10, 44), t)
            w.plate(c + n * 15 + s * 4, W.unit(n + s * 0.25), v, (50, 10, 38), t)
        else:
            w.plate(c, n, v, (74, 10, 56), t)
            for q in range(3):
                w.plate(c + n * 11 + s * (16 - 16 * q), n, v, (7, 8, 42 - 9 * (q == 2)), W.BLUE)
    w.part = "coin"
    for i in range(34):
        d = W.unit(np.array([r.uniform(-0.75, 0.75), -1, r.uniform(-0.75, 0.75)]))
        w.ring(d * 965, d, 15, 17, 12, 7, GOLD, face="axis")


def bathers(w):
    w.part = "bather"
    for i, (a, t) in enumerate(((0.55, RUBY), (2.75, GOLD), (-0.35, GOLD), (3.65, RUBY), (-2.1, JADE), (-1.05, JADE))):
        c = on(a, 672, WATER + 8)
        p0, f, u, s = loose(c, UP, W.unit(-on(a, 1, 0) + Z * 0.9))
        ball(w, c + u * 42, 38, u, t, 23, 12)
        w.ring(c - u * 6, u, 46, 24, 18, 11, t if i % 2 else W.BLUE)
        for e in (-1, 1):
            limb(w, [c + s * 52 * e, c + s * 88 * e + f * 20, c + s * 80 * e + f * 58 + u * 12], 14, t, 26)
        if i % 3 == 0:
            w.plate(c + u * 90, u, f, (56, 14, 56), W.BLUE)                      # with a flannel on
    w.part = "thief"                                                 # may he not sit down
    for a, t in ((2.25, RUBY),):
        c = on(a, 800, -306)
        person(w, c, UP, W.unit(-on(a, 1, 0) + Z), t, k=2.0, arms=((-0.9, -0.5), (-0.9, -0.5)))
    person(w, on(0.85, 800, -306), UP, W.unit(-on(0.85, 1, 0)), JADE, k=2.0, arms=((0.9, 1.2), (0.6, 0.4)))
    w.part = "letter"
    q = on(0.85, 800, -306) + UP * 250 - on(0.85, 1, 0) * 120
    w.plate(q, W.unit(Z + UP * 0.4), UP, (70, 11, 52), GOLD)


def goddess(w):
    """She was cold."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.24 * e, 0.10, [(17, RUBY, 32), (46, JADE, 24)], lid=0.25, colour=GOLD)
    w.part = "face"
    w.rod([spot(FACE, 0, y, 492)[0] for y in (0.14, 0.02, -0.09)], 34, 30, 40, GOLD, normal=FACE)
    arc(w, FACE, UP, [(-0.13, -0.22), (-0.05, -0.25), (0.05, -0.25), (0.13, -0.20)], 26, 20, RUBY, lift=488)
    w.part = "helmet"
    for d in W.fibonacci(1000):
        x, y = float(d @ s), float(d @ UP)
        if (y > 0.40 or (abs(x) > 0.62 and y > -0.45)) and d @ FACE > -0.75:
            w.plate(d * 484, d, UP, (43, 20, 43), GOLD)
    w.part = "crest"
    for k in range(17):
        g = 0.55 + 2.0 * k / 16
        d = FACE * math.cos(g) + UP * math.sin(g)
        w.rod([d * 500, d * 640], 44, 26, 68, RUBY if k % 2 else JADE, normal=s)
    w.part = "glove"                                                 # she has got the gloves
    for e in (-1, 1):
        p, o = spot(FACE, 0.52 * e, -0.52, 520)
        v = W.unit(UP - o * float(UP @ o) - s * 0.35 * e)
        g = np.cross(v, o)
        w.plate(p, o, v, (96, 36, 92), RUBY)
        w.plate(p - v * 70, o, v, (106, 42, 36), JADE)
        for q in range(4):
            w.plate(p + v * 82 + g * (q - 1.5) * 25, o, v, (21, 32, 62 - 9 * abs(q - 1.5)), RUBY)
        w.plate(p - g * 66 * e * -1 * -1 + v * 12, o, W.unit(v - g * 0.8 * e), (24, 32, 54), RUBY)


def build(w):
    goddess(w)
    spring(w)
    letters(w)
    bathers(w)
    columns(w)
    w.part = "wall"
    courses(w, lambda d, i, k: RUBY if i in (22, 23) and (k + i) % 4 < 2 else (JADE if i == 25 else W.BLUE), lo=-0.32, base=1140, tall=84, wide=130)
    w.part = "ground"
    for r in (895, 985):
        n = int(math.tau * r / 98)
        for k in range(n):
            w.plate(on(math.tau * k / n, r, -338), UP, on(math.tau * k / n, 1, 0), (92, 18, 82), W.BLUE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: (JADE if d[0] > 0 else RUBY) if d @ Z < -0.25 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "glove", "crest", "helmet", "letter", "coin", "bather", "steam", "ripple", "column", "arch", "frieze")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Knitting", "cytoplasm": ("Schoolroom", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Koi", "element": "Charge", "count": 2},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
