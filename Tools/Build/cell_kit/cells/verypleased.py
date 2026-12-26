"""A small hole in a lot of snow, about as big as a wardrobe."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "verypleased"
SEED = 4003
NAME = "Somebody Is Coming and He Is Very Pleased"
DESCRIPTION = "It came down the whole mountain and now it is quiet. You have got a hole to sit in, and that is lucky. You can see your own breath. You do not know which way is up, so you dribble, and it goes sideways, and that is how you find out that you are lying down. Then you wait. You think about a sandwich. There are forty people up there in a line with long thin poles, and they push them in, and take one step, and push them in, and nobody is talking. One goes past your ear. And then there is a noise like somebody digging up a flower bed in a great hurry, and a bit of blue falls in, and a nose. The core is the dog. He has found you. He is not interested in how you got here. He would just like to say that it is the best thing that has ever happened to anybody."
ORIGIN = {
    "maker": "a whole mountain that came down at once, and a dog",
    "today": "if you keep still and think about a sandwich then somebody will come",
    "needs": "a hollow in deep snow, with blocks and lumps of it packed on every side, a ragged hole overhead with the sky in it and a row of people looking down, long thin poles pushed in through the roof, a ski, a glove, a woolly hat, somebody sitting curled up with a torch, and an enormous dog coming in with his tongue out",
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


HOLE = W.unit(np.array([0.10, 1.0, 0.22]))


def dog(w):
    """It is the best thing that has ever happened to anybody."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.24, [(20, RUBY, 38), (56, GOLD, 28)])
    w.part = "muzzle"
    c = FACE * 520 - UP * 62
    for r, n, up_ in ((96, 17, 0), (62, 12, 22), (28, 6, 34)):
        for k in range(n):
            a = math.tau * k / n
            q = c + (s * math.cos(a) * 1.25 + UP * math.sin(a) * 0.85) * r + FACE * up_
            w.plate(q, W.unit(FACE + (s * math.cos(a) + UP * math.sin(a)) * (0.7 if r > 50 else 0.2)), UP, (33, 26, 33), W.BLUE)
    w.part = "nose"
    g = c + FACE * 62 + UP * 52
    for x, y in ((-1, 0), (0, 0), (1, 0), (-0.5, 1), (0.5, 1)):
        w.plate(g + s * x * 31 - UP * y * 27, FACE, UP, (29, 34, 25), RUBY)
    w.part = "tongue"
    pts = [c + FACE * (30 + 26 * t) - UP * (70 + 175 * t) + s * 14 * t for t in np.linspace(0, 1, 7)]
    w.rod(pts, 88, 22, 33, RUBY, normal=FACE, taper=lambda t: 1.0 if t < 0.7 else 0.75)
    w.part = "ear"
    for e in (-1, 1):
        for q in range(3):
            pts = [W.unit(FACE * (0.42 - 0.10 * q) + s * e * (0.72 + 0.10 * t + 0.1 * q) + UP * (0.66 - 0.95 * t)) * (505 + 30 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
            w.rod(pts, 70, 26, 52, GOLD, normal=lambda p: W.unit(p), taper=lambda t: 0.9 + 0.35 * math.sin(math.pi * t))
    w.part = "patch"
    for d in W.fibonacci(900):
        x, y = float(d @ s), float(d @ UP)
        if d @ FACE > -0.2 and y > 0.42 and abs(x) > 0.13:
            w.plate(d * 482, d, UP, (44, 20, 44), GOLD)
    w.part = "collar"
    a = W.unit(UP + FACE * 0.25)
    w.ring(-a * 330, a, 366, 62, 26, 24, JADE)
    w.part = "barrel"                                                # it is not for you. It is for the man with the pole
    b = FACE * 470 - UP * 405
    for q in range(5):
        w.ring(b + s * (q - 2) * 37, s, (46, 58, 62, 58, 46)[q], 34, 18, 13, GOLD if q in (1, 3) else JADE)


def buried(w):
    """You think about a sandwich."""
    foot = np.array([-560.0, -520.0, 380.0])
    k = 2.7
    p0, f, u, s = loose(foot, UP, W.unit(np.array([0.75, 0, 0.35])))
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "you"
    limb(w, [p(-8, 14), p(-6, 48)], 17 * k, RUBY, 17 * k)
    ball(w, p(2, 72), 13 * k, u, W.BLUE, 11 * k, 9)
    for e in (-1, 1):
        limb(w, [p(2, 10, 9 * e), p(28, 36, 9 * e)], 8 * k, JADE, 15 * k)
        limb(w, [p(32, 32, 9 * e), p(36, 4, 9 * e)], 7 * k, JADE, 14 * k)
        w.plate(p(43, 2, 9 * e), u, f, (13 * k, 7 * k, 24 * k), GOLD)
        limb(w, [p(-2, 46, 16 * e), p(18, 34, 19 * e), p(36, 40, 7 * e)], 5.5 * k, RUBY, 14 * k)
    w.part = "hat"
    for q in range(3):
        w.ring(p(0, 80 + 8 * q), u, (15 - 4 * q) * k, 7.5 * k, 5 * k, 10 - 2 * q, GOLD if q % 2 == 0 else JADE)
    ball(w, p(0, 108), 5.5 * k, u, JADE, 6 * k, 5)
    w.part = "torch"
    w.rod([p(38, 48), p(52, 54)], 7 * k, 7 * k, 15 * k, JADE, normal=u)
    for q in range(3):
        d = W.unit(p(52, 54) - p(38, 48))
        w.ring(p(52, 54) + d * (30 + 42 * q), d, 15 + 15 * q, 9, 9, 7 + 3 * q, GOLD)


def lost(w):
    """A glove, a ski, somebody's sandwich."""
    w.part = "ski"
    for a, b, t in ((np.array([720.0, -560.0, 250.0]), np.array([905.0, 160.0, 60.0]), JADE), (np.array([800.0, -470.0, -260.0]), np.array([740.0, 60.0, -560.0]), JADE)):
        d = W.unit(b - a)
        n = -W.unit((a + b) / 2)
        w.rod([a, b, b + d * 60 + n * 44, b + d * 92 + n * 104], 52, 15, 66, t, normal=n)
        m = (a + b) / 2 + n * 26
        w.plate(m, n, d, (46, 26, 96), GOLD)
    w.part = "pole"
    a, b = np.array([590.0, -560.0, 430.0]), np.array([640.0, 10.0, 520.0])
    w.rod([a, b], 13, 13, 62, GOLD, normal=Z)
    w.ring(a + (b - a) * 0.12, W.unit(b - a), 32, 10, 12, 9, RUBY)
    w.part = "glove"
    c = np.array([-810.0, -60.0, 330.0])
    n = W.unit(-c)
    v = W.unit(UP - n * float(UP @ n))
    s = np.cross(v, n)
    w.plate(c, n, v, (76, 26, 84), RUBY)
    w.plate(c - v * 62, n, v, (84, 30, 26), GOLD)
    for q in range(4):
        w.plate(c + v * 76 + s * (q - 1.5) * 20, n, v, (17, 24, 56 - 8 * abs(q - 1.6)), RUBY)
    w.plate(c + s * 55 + v * 8, n, W.unit(v + s * 0.8), (18, 24, 50), RUBY)


def above(w):
    """There are forty people up there in a line."""
    s = W.unit(np.cross(HOLE, Z))
    v = np.cross(HOLE, s)
    w.part = "rim"
    r = np.random.default_rng(4)
    for j in range(3):
        for k in range(26):
            a = math.tau * (k + 0.5 * j) / 26
            big = 330 + 66 * j + 34 * math.sin(5 * a) + 18 * math.sin(9 * a + j)
            c = HOLE * (985 - 26 * j) + (s * math.cos(a) + v * math.sin(a)) * big
            if np.linalg.norm(c) < 1112:
                w.plate(c, W.unit(-c + r.normal(0, 130, 3)), s, (74, 44, 66), W.BLUE if (k + j) % 6 else JADE)
    w.part = "poles"
    for k in range(13):
        a = math.tau * k / 13 + 0.2
        top = HOLE * 900 + (s * math.cos(a) + v * math.sin(a)) * 520
        if top[2] > 620:
            continue
        top = W.unit(top) * 1085
        end = W.unit(top) * (620 + 90 * (k % 3))
        w.rod([top, end], 12, 12, 72, GOLD if k % 2 else RUBY, normal=s)
        w.plate(end, W.unit(top), s, (18, 26, 18), JADE)
    for k in range(9):
        a = math.tau * k / 9
        q = HOLE * 1035 + (s * math.cos(a) + v * math.sin(a)) * 250
        if np.linalg.norm(q) > 1080:
            q = W.unit(q) * 1078
        inn = -(s * math.cos(a) + v * math.sin(a))
        person(w, q, inn, W.unit(-HOLE * 0.8 + inn * 0.4), (GOLD, RUBY, JADE)[k % 3], k=1.35, arms=((0.9, 0.7), (0.8, 0.2)))


def snow(w):
    """It came down the whole mountain."""
    w.part = "snow"
    r = np.random.default_rng(11)
    for d in W.fibonacci(1500):
        if d @ Z > 0.80 or d @ HOLE > 0.93:
            continue
        lump = 70 * abs(math.sin(3.1 * d[0] + 2) * math.sin(2.7 * d[1] + 1) * math.sin(3.3 * d[2])) + 34 * r.random()
        w.plate(d * (1120 - lump), W.unit(d + r.normal(0, 0.24, 3)), W.unit(r.normal(0, 1, 3)), (90, 40 + 30 * r.random(), 90), (RUBY if d[1] < -0.3 and r.random() < 0.0 else W.BLUE))
    w.part = "flake"
    for q in range(9):
        a = 0.6 + 0.72 * q
        c = np.array([math.cos(a) * 700, 250 * math.sin(2.3 * q), math.sin(a) * 700])
        if c[2] > 430:
            continue
        n = W.unit(Z + X * 0.4 * math.sin(q))
        s = W.unit(np.cross(UP, n))
        v = np.cross(n, s)
        for k in range(6):
            b = math.tau * k / 6
            g = s * math.cos(b) + v * math.sin(b)
            t = np.cross(n, g)
            w.rod([c + g * 9, c + g * 58], 9, 9, 48, (JADE, GOLD)[q % 2], normal=n)
            for e in (-1, 1):
                w.rod([c + g * 37 + t * 5 * e, c + g * 53 + t * 21 * e], 7, 8, 24, (JADE, GOLD)[q % 2], normal=n)


def build(w):
    dog(w)
    buried(w)
    lost(w)
    above(w)
    snow(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: RUBY if d @ Z < -0.45 else (GOLD if d @ Z < -0.05 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose", "eye", "tongue", "ear", "muzzle", "collar", "barrel", "patch", "you", "hat", "torch", "ski", "pole", "glove", "poles", "flake", "rim")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Mudflat", "cytoplasm": ("Snowflake", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Ram", "element": "Charge", "count": 4},
    {"species": "Siskin", "element": "Space", "count": 4},
]
HIVES = []
