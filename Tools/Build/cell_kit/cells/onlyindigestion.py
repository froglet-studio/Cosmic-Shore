"""A hill with fire coming out of the cracks in it, and who is underneath."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "onlyindigestion"
SEED = 4337
NAME = "It Is Only Indigestion"
DESCRIPTION = "There is a hill by the sea where the rocks are on fire. They have been on fire for four thousand years. You can blow one out, and it goes pop and comes back. Sailors used to steer by it. People come up in the evening with sausages. Everybody in the village will tell you that there is a chimaera asleep under there, a lion at the front, and a goat in the middle, and a snake at the far end, and that a hero put her there with a horse and a very long spear. It was not like that. There was no hero. She came in one winter to have a lie down. It was the three of them. The lion will only eat meat, and the goat will eat anything, and nobody has ever asked the snake. The core is the front end. She has got her eyes shut. She is sorry about the noise. It is only indigestion, and she did tell the goat about the tin."
ORIGIN = {
    "maker": "a hill, some gas and three different ideas about dinner",
    "today": "if you eat a tin then somebody else will hear about it",
    "needs": "the inside of a hill of dark split rock with tall flames standing up out of every crack all round, a lion's face with a great mane of flames in the middle with her eyes shut, a goat's head on a long neck looking sideways with a tin in its mouth, a very long striped snake for a tail lying in loops round the whole cave and looking rather ill, people up on a ledge with sausages on sticks, a teapot on one flame, and a small ship far below the hole",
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


def lion(w):
    """She is sorry about the noise."""
    s = np.cross(UP, FACE)
    w.part = "lid"
    for e in (-1, 1):
        for q in range(2):
            arc(w, FACE, UP, [((0.13 + 0.052 * i) * e, 0.17 - 0.085 * q * 0.9 + (0.03 - 0.085) * math.sin(math.pi * i / 5) - 0.012 * i) for i in range(6)], 27 - 6 * q, 24, RUBY if q == 0 else GOLD, lift=500)
        arc(w, FACE, UP, [(0.12 * e, 0.36), (0.25 * e, 0.41), (0.39 * e, 0.33)], 30, 24, RUBY, lift=500)
    w.part = "nose"
    for q, (y, wide, lift) in enumerate(((0.24, 74, 506), (0.15, 80, 520), (0.06, 88, 536), (-0.03, 104, 550))):
        p, n = spot(FACE, 0, y, lift)
        for x in (-0.5, 0.5):
            w.plate(p + s * wide * 0.5 * x, n, s, (42, 26, wide * 0.47), GOLD)
    for q, wide in enumerate((132, 88, 40)):
        p, n = spot(FACE, 0, -0.10 - 0.055 * q, 562 - 6 * q)
        w.plate(p, n, s, (27, 26, wide), RUBY)
    w.part = "cheek"
    for e in (-1, 1):
        for R, m in ((0.045, 5), (0.115, 10), (0.18, 15)):
            for k in range(m):
                g = math.tau * k / m
                p, n = spot(FACE, 0.185 * e + R * math.cos(g), -0.31 + R * 0.82 * math.sin(g), 526 - 110 * R)
                w.plate(p, n, -s * math.sin(g) + UP * math.cos(g), (34, 22, 500 * R * math.tau / m * 0.88), GOLD if (k + m) % 4 else JADE)
        for q in range(3):
            p, n = spot(FACE, 0.30 * e, -0.27 - 0.07 * q, 520)
            w.rod([p, p + s * e * 90 + n * 30 - UP * 10 * q, p + s * e * 180 + n * 22 - UP * 30 * q], 8, 8, 46, W.BLUE, normal=n)
    w.part = "mane"                                                  # a great mane of flames
    for j, (la, long, m) in enumerate(((0.30, 180, 19), (0.02, 270, 23), (-0.34, 230, 23))):
        for k in range(m):
            g = math.tau * (k + 0.5 * (j % 2)) / m
            o = s * math.cos(g) + UP * math.sin(g)
            d = W.unit(o * math.cos(la) + FACE * math.sin(la))
            h = W.unit(o + UP * 0.42 - FACE * 0.25 * j)
            L = long * (0.8 + 0.32 * math.sin(4.1 * k + j))
            side_ = np.cross(FACE, o)
            pts = [d * 497, d * 520 + h * L * 0.35 + side_ * 15, d * 520 + h * L * 0.7 - side_ * 12, d * 520 + h * L + side_ * 14]
            w.rod(pts, 74, 22, 58, (RUBY, GOLD, RUBY)[j] if k % 3 else (GOLD, RUBY, JADE)[j], normal=lambda q: W.unit(q), taper=lambda t: 1.15 - 0.85 * t)


def goat(w):
    """It was the tin."""
    s = np.cross(UP, FACE)
    a = W.unit(UP * 0.72 + s * 0.50 - FACE * 0.10)
    pts = [a * 505, a * 610 + s * 24, a * 700 + s * 70 + UP * 30, a * 760 + s * 130 + UP * 90]
    w.part = "goat"
    limb(w, pts, 62, W.BLUE, 32, taper=lambda t: 1.25 - 0.45 * t)
    h = pts[-1] + UP * 52
    f = W.unit(s * 0.8 + FACE * 0.7 - UP * 0.25)
    u = W.unit(UP - f * (UP @ f))
    t = np.cross(u, f)
    limb(w, [h - f * 34, h + f * 30, h + f * 96, h + f * 140], 47, W.BLUE, 28, taper=lambda x: 1.15 - 0.45 * x)
    for e in (-1, 1):
        w.part = "horn"
        w.rod([h + u * 44 + t * 20 * e - f * 10, h + u * 112 + t * 34 * e - f * 36, h + u * 150 + t * 48 * e - f * 104, h + u * 128 + t * 58 * e - f * 164], 30, 28, 34, GOLD, normal=t, taper=lambda x: 1.15 - 0.8 * x)
        w.part = "goat"
        w.rod([h + t * 46 * e + u * 16 - f * 6, h + t * 112 * e - u * 8 - f * 20], 34, 12, 44, W.BLUE, normal=u)
        w.part = "goateye"
        w.ring(h + t * 50 * e + f * 34 + u * 22, W.unit(t * e + f * 0.3), 17, 14, 12, 8, GOLD)
        w.plate(h + t * 56 * e + f * 35 + u * 22, W.unit(t * e + f * 0.3), f, (8, 8, 22), RUBY)
    w.part = "beard"
    w.rod([h + f * 96 - u * 34, h + f * 100 - u * 80, h + f * 88 - u * 122], 26, 18, 38, JADE, normal=t, taper=lambda x: 1.1 - 0.7 * x)
    w.part = "tin"
    c = h + f * 172 - u * 6
    for q in (-1, 1):
        w.ring(c + t * 19 * q, t, 32, 34, 9, 12, RUBY if q > 0 else JADE)
    w.ring(c + t * 40, t, 18, 7, 17, 9, W.BLUE)


def snake(w):
    """Nobody has ever asked the snake."""
    def p(t):
        a = -2.0 + 8.5 * t
        r = 545 + 330 * min(1, 4 * t) + 34 * math.sin(11 * t)
        return on_(a, -190 - 330 * math.sin(math.pi * min(1, 1.25 * t)) ** 1.0 + 330 * max(0, t - 0.86) / 0.14 + 40 * math.sin(21 * t), r)
    pts = [p(t) for t in np.linspace(0, 1, 150)]
    pts = [q * max(1, 610 / np.linalg.norm(q)) for q in pts]
    q0 = W.resample(pts, 44)
    n = len(q0) - 1
    w.part = "snake"
    for i in range(n):
        c, f = (q0[i] + q0[i + 1]) / 2, W.unit(q0[i + 1] - q0[i])
        if W.unit(c) @ Z > 0.84:
            continue
        big = 27 + 17 * math.sin(math.pi * min(0.9, i / n + 0.06))
        w.ring(c, f, big, 42, 15, 9, (JADE, JADE, GOLD, JADE, JADE, RUBY)[i % 6])
    c, f = q0[-1], W.unit(q0[-1] - q0[-3])
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    w.part = "snakehead"
    limb(w, [c, c + f * 54, c + f * 112], 42, JADE, 27, taper=lambda t: 1.15 - 0.45 * t)
    for e in (-1, 1):
        w.ring(c + f * 56 + s * 38 * e + u * 26, W.unit(u + s * e), 16, 14, 13, 8, GOLD)
    w.rod([c + f * 118, c + f * 160 - u * 14, c + f * 190 - u * 40], 10, 7, 32, RUBY, normal=u)


def tongue(w, c, u, L, k, t):
    """You can blow one out, and it goes pop and comes back."""
    a, b = W.tangent_pair(u)
    w.part = "flame"
    for i in range(3):
        g = math.tau * i / 3 + L
        o = a * math.cos(g) + b * math.sin(g)
        w.rod([c + o * 20 * k, c + o * 36 * k + u * L * 0.3, c + o * 20 * k + u * L * 0.62, c + o * 4 * k + u * L * (0.92 + 0.12 * i)], 38 * k, 14 * k, L * 0.33, (t, GOLD, RUBY)[i], normal=o, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * min(0.95, t + 0.2)) - 0.5 * t)


def hill(w):
    r = np.random.default_rng(23)
    w.part = "crack"
    CR = []
    for i in range(58):
        d = at(-0.9 + 1.75 * ((i * 0.618) % 1), 2.39996 * i)
        if d @ Z > 0.80 or d[1] > 0.80:
            continue
        h = r.uniform(0, 6.28)
        pts = []
        for q in range(9):
            pts.append(d * 1066)
            a, b = W.tangent_pair(d)
            h += r.normal(0, 0.55)
            d = W.unit(d + (a * math.cos(h) + b * math.sin(h)) * 0.062)
        for x, y in zip(pts, pts[1:]):
            f = W.unit(y - x)
            m = (x + y) / 2
            s = np.cross(W.unit(m), f)
            for e in (-1, 1):
                w.plate(m + s * 21 * e, W.unit(W.unit(m) + s * 0.5 * e), f, (22, 40, 60), RUBY if e > 0 else GOLD)
        CR.append(pts)
    for i, pts in enumerate(CR):
        for q in range(1, 9, 2):
            c = pts[q] * 0.972
            u = W.unit(UP * 1.0 - W.unit(c) * 0.55)
            tongue(w, c, u, r.uniform(110, 230), 1.15, (GOLD, JADE, RUBY)[(i + q) % 3])


def visitors(w):
    w.part = "ledge"                                                 # with sausages
    for k in range(-5, 6):
        a = 0.60 + 0.052 * k
        w.plate(on_(a, 80 + 5 * math.sin(3.0 * k), 940), UP, on_(a, 0, 1), (46, 30, 170), W.BLUE)
    for q, t in enumerate((JADE, RUBY, GOLD)):
        c = on_(0.44 + 0.15 * q, 100, 930)
        f = W.unit(-c * np.array([1, 0, 1]) + Z * 500)
        person(w, c, UP, f, t, k=1.55, arms=((1.2, 0.9), (0.4, 0.2)))
        w.part = "sausage"
        w.rod([c + UP * 86 + f * 46, c + UP * 98 + f * 148], 6, 6, 50, GOLD, normal=UP)
        w.rod([c + UP * 100 + f * 146, c + UP * 104 + f * 196], 18, 18, 24, RUBY, normal=UP)
    c = on_(2.45, 40, 900)
    w.part = "teapot"
    tongue(w, c - UP * 150, UP, 110, 1.0, JADE)
    w.part = "teapot"
    ball(w, c, 44, UP, JADE, 27, 11, tall=0.85)
    w.ring(c + UP * 42, UP, 20, 13, 14, 8, GOLD)
    o = W.unit(np.array([0.9, 0, 0.5]))
    w.rod([c + o * 42 - UP * 8, c + o * 78 + UP * 8, c + o * 98 + UP * 42], 17, 17, 30, JADE, normal=Z)
    w.rod([c - o * 42 + UP * 22, c - o * 84 + UP * 24, c - o * 86 - UP * 14, c - o * 44 - UP * 22], 12, 12, 30, GOLD, normal=Z)


def build(w):
    lion(w)
    goat(w)
    snake(w)
    visitors(w)
    hill(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=104, wide=140)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lid", "nose", "cheek", "mane", "goat", "horn", "goateye", "beard", "tin", "snake", "snakehead", "crack", "flame", "sausage", "teapot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Fangs", "cytoplasm": ("Supper", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Fennec", "element": "Time", "count": 2},
    {"species": "Solifuge", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
