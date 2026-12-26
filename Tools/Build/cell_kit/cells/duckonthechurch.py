"""A dark round room at the top of a tower, with a hole in the shutter as big as a pea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "duckonthechurch"
SEED = 5093
NAME = "There Is a Duck on the Church"
DESCRIPTION = "There is no machine. People always look for the machine. There is a room with the light kept out, and there is one little hole, and the whole town comes in through it and stands on the wall on its head. There is the church, hanging down. There is the baker, and there is his dog. The pond is at the top with the ducks on, and nothing falls out. There goes a man on a bicycle, along the ceiling, and he has no idea. You can put out your hand and he will ride over it. It is not a picture. It is now. It works like this in the back of your eye as well, all day, upside down, and somebody in there turns it round for you and does not even mention it. The core is Miss Abernathy, who has shown people round since she was nineteen. She has spent so long in here, looking at the town, that one day it seemed to her to be the right way up and all of the visitors were not. She did not want to be rude. She has hung herself up by the feet, and she says that it is very much better."
ORIGIN = {
    "maker": "a hole as big as a pea and a sunny day",
    "today": "if everything is upside down then so are you",
    "needs": "a dark round room with no lamp in it, thin rays of light that come in at one small hole and cross over and spread out, and all round the wall a whole town hanging upside down from the ceiling, with rows of houses with their roofs pointing at the floor and doors at the top, a church with a long steeple, trees like brushes, a pond with ducks, lamp posts, a man on a bicycle, clouds down by the skirting board, three visitors on a bench the right way up with their heads on one side, and in the middle an old lady's face with spectacles and a bun, upside down and very pleased",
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


def abernathy(w):
    """She says that it is very much better."""
    w.part = "miss abernathy"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y + 0.12) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.60 * e, y - 0.22) < 0.13 for e in (-1, 1)):
                return RUBY
        if d[1] < -0.52 - 0.10 * abs(x) or (d @ FACE < 0.25 and d[1] < 0.35):
            return JADE if int((math.atan2(d[2], d[0]) + 4) * 7) % 3 else W.BLUE       # her hair
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "bun"
    ball(w, -UP * 640, 150, UP, JADE, 40, 22)
    for e in (-1, 1):
        w.rod([-UP * 640 + X * 210 * e - UP * 40 * e, -UP * 640 - X * 10], 14, 14, 60, GOLD, normal=FACE)
    w.part = "spectacles"
    for e in (-1, 1):
        round_eye(w, 0.34 * e, -0.12, [(66, 22, JADE), (42, 24, W.BLUE), (20, 24, JADE)], 512)
        p, m = spot(FACE, 0.34 * e, -0.12, 545)
        w.ring(p, m, 128, 31, 20, 24, GOLD)
    w.rod([spot(FACE, x, -0.14, 560)[0] for x in (-0.10, 0, 0.10)], 24, 22, 34, GOLD, normal=FACE)
    for e in (-1, 1):
        w.rod([spot(FACE, 0.60 * e, -0.10, 545)[0], spot(FACE, 0.80 * e, -0.08, 540)[0], spot(FACE, 0.96 * e, -0.05, 530)[0]], 24, 20, 60, GOLD, normal=FACE)
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.34, -0.46 - 0.06 * math.sin(math.pi * t), 520)[0] for t in np.linspace(0, 1, 5)], 28, 26, 36, JADE, normal=FACE)
    w.part = "nose"
    w.rod([spot(FACE, 0, -0.02, 520)[0], spot(FACE, 0, 0.12, 545)[0], spot(FACE, 0, 0.20, 540)[0]], 62, 44, 38, W.BLUE, normal=FACE, taper=lambda t: 0.6 + 0.6 * t)
    w.part = "smile"
    w.rod([spot(FACE, 0.80 * (t - 0.5), 0.34 + 0.20 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 13)], 38, 30, 34, RUBY, normal=FACE)
    w.part = "hanging up"
    for e in (-1, 1):                                                # by the feet, and quite comfortable
        w.rod([UP * 505 + X * 110 * e, UP * 640 + X * 116 * e, UP * 800 + X * 110 * e], 66, 60, 50, RUBY, normal=FACE); w.rod([UP * 830 + X * 110 * e - Z * 30, UP * 830 + X * 118 * e + Z * 90], 70, 44, 44, JADE, normal=UP)
    w.rod([UP * 880 - X * 330, UP * 880 + X * 330], 40, 40, 80, GOLD, normal=UP)


B0, R0 = 430, 880


def fr(a, r=R0):
    return on_(a, 0, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)


def house(w, a, wd, H, t, i):
    c, o, v = fr(a)
    D = -UP
    w.part = "house"
    n, m = max(2, int(wd / 62)), max(2, int(H / 66))
    for q in range(m):
        for k in range(n):
            win = q > 0 and (k + i) % 2 == 0 or (q == 0 and k == n // 2)
            x = (k - (n - 1) / 2) * wd / n
            p = c + UP * B0 + D * (q + 0.5) * H / m + v * x
            w.plate(p, o, UP, (wd / n * 0.92, 20, H / m * 0.92), t)
            if win:
                w.plate(p + o * 18, o, UP, (wd / n * 0.46, 10, H / m * 0.56), GOLD if t != GOLD else JADE)
    w.part = "roof"
    for e in (-1, 1):
        for q in range(3):
            s = (q + 0.5) / 3
            d = W.unit(v * -e * wd * 0.56 + D * wd * 0.50)
            L = math.hypot(wd * 0.56, wd * 0.50)
            w.plate(c + UP * B0 + D * H + v * e * wd * 0.56 + d * L * s + o * 10, W.unit(np.cross(d, o)), d, (74, 18, L / 3 * 0.92), RUBY if t != RUBY else JADE)
    w.part = "chimney"
    x = wd * 0.27 * (-1) ** i
    w.rod([c + UP * B0 + D * (H + wd * 0.20) + v * x, c + UP * B0 + D * (H + wd * 0.20 + 96) + v * x], 34, 30, 45, W.BLUE, normal=o)
    for q in range(4):
        w.plate(c + UP * B0 + D * (H + wd * 0.20 + 136 + 44 * q) + v * (x + 13 * q * math.sin(1.3 * q)) + o * 8, o, UP, (30 + 9 * q, 12, 30 + 7 * q), W.BLUE)


def town(w):
    """It is not a picture. It is now."""
    H = [(2.26, 160, 260, RUBY), (2.56, 150, 200, JADE), (2.84, 160, 270, GOLD), (3.12, 150, 210, W.BLUE), (3.40, 160, 280, RUBY),
         (4.30, 160, 230, JADE), (4.60, 170, 300, GOLD), (4.90, 160, 230, RUBY), (5.18, 150, 270, W.BLUE), (6.28, 160, 240, JADE), (6.56, 150, 290, RUBY), (6.84, 160, 210, GOLD), (7.12, 160, 270, JADE)]
    for i, (a, wd, h, t) in enumerate(H):
        house(w, a, wd * 1.42, h * 1.32, t, i)
    c, o, v = fr(3.86); D = -UP                                      # the church
    w.part = "church"
    for q in range(6):
        for k in range(3):
            w.plate(c + UP * B0 + D * (40 + 76 * q) + v * (k - 1) * 64, o, UP, (58, 24, 70), W.BLUE if (q, k) not in ((0, 1), (3, 1)) else GOLD)
    for q in range(7):
        R = 100 * (1 - q / 7.4)
        w.ring(c + UP * B0 + D * (480 + 58 * q), UP, R, 56, 17, max(4, int(9 - q)), RUBY)
    w.rod([c + UP * B0 + D * 890, c + UP * B0 + D * 960], 15, 15, 34, GOLD, normal=o); w.rod([c + UP * B0 + D * 920 - v * 32, c + UP * B0 + D * 920 + v * 32], 15, 15, 32, GOLD, normal=o)
    w.part = "tree"
    for i, a in enumerate((2.70, 3.62, 4.10, 5.38, 6.10, 6.70)):
        c, o, v = fr(a, 850)
        w.rod([c + UP * B0, c + UP * B0 + D * 130], 26, 26, 64, GOLD, normal=o)
        ball(w, c + UP * B0 + D * 210, 78 + 12 * (i % 3), UP, JADE, 32, 18, tall=1.25)
    w.part = "pond"
    for q in range(3):
        R = 60 + 56 * q
        c, o, v = fr(5.80, 850)
        w.ring(c + UP * (B0 - 2 * q), UP, R, 18, 48, 7 + 6 * q, JADE if q % 2 == 0 else W.BLUE)
    w.part = "duck"
    for i, (a, r, k) in enumerate(((5.72, 800, 1.0), (5.88, 860, 0.8), (5.96, 780, 0.7), (3.86, 760, 0.9))):
        c, o, v = fr(a, r)
        c = c + (UP * (B0 - 40) if i < 3 else UP * (B0 - 440))
        f = v * (-1) ** i
        w.rod([c - f * 66 * k - UP * 16 * k, c, c + f * 44 * k], 56 * k, 48 * k, 40 * k, GOLD, normal=UP, taper=lambda t: 0.55 + 0.7 * math.sin(math.pi * (0.15 + 0.7 * t)))
        w.rod([c + f * 44 * k, c + f * 56 * k - UP * 50 * k], 24 * k, 24 * k, 32 * k, GOLD, normal=o)
        ball(w, c + f * 60 * k - UP * 72 * k, 25 * k, UP, JADE, 17 * k, 10); w.plate(c + f * 98 * k - UP * 70 * k, UP, f, (17 * k, 10, 34 * k), RUBY)
    w.part = "bicycle"                                               # and he has no idea
    c, o, v = fr(2.99, 760); c = c + UP * (B0 - 74)
    for e in (-1, 1):
        w.ring(c + v * 74 * e, o, 50, 20, 14, 15, JADE)
        for g in (0.3, 1.35, 2.4):
            d = v * math.cos(g) + UP * math.sin(g); w.rod([c + v * 74 * e - d * 42, c + v * 74 * e + d * 42], 8, 8, 40, W.BLUE, normal=o)
    w.rod([c - v * 74, c - v * 20 - UP * 62, c + v * 54 - UP * 62, c + v * 74], 14, 13, 44, RUBY, normal=o); w.rod([c - v * 20 - UP * 62, c, c + v * 54 - UP * 62], 14, 13, 44, RUBY, normal=o)
    person(w, c - v * 18 - UP * 40, -UP, v, GOLD, legs=W.BLUE, k=1.05, arms=((0.8, 0.3), (0.8, 0.3)))
    w.part = "street"
    for k in range(46):
        a = math.pi / 2 + 0.60 + (math.tau - 1.20) * (k + 0.5) / 46
        for j in range(2):
            w.plate(on_(a, B0 + 16, 850 - 96 * j), UP, on_(a, 0, 1), ((math.tau - 1.2) * 860 / 46 * 0.88, 20, 88), W.BLUE if j == 0 or k % 2 else GOLD)
    w.part = "cloud"
    for i, a in enumerate((2.55, 3.40, 4.35, 5.15, 6.05, 6.75)):
        c, o, v = fr(a, 850)
        for j in range(4):
            ball(w, c - UP * (500 + 22 * math.sin(2 * j + i)) + v * (j - 1.5) * 66, 40 + 14 * math.sin(math.pi * (j + 0.5) / 4), UP, W.BLUE, 30, 14)


def dark(w):
    A0, A1 = math.pi / 2 + 0.58, math.pi / 2 + math.tau - 0.58
    w.part = "wall"
    for q in range(10):
        y = -470 + 108 * q
        R = min(985, math.sqrt(1115 ** 2 - (abs(y) + 54) ** 2))
        n = 30
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.93, 18, 100), W.BLUE)
    w.part = "ray"                                                   # one hole, as big as a pea
    h = np.array([0.0, 700.0, 640.0])
    w.ring(h, W.unit(np.array([0, 0.7, 0.7])), 46, 34, 22, 10, GOLD); w.ring(h, W.unit(np.array([0, 0.7, 0.7])), 100, 60, 20, 12, W.BLUE)
    for i, (a, y) in enumerate(((2.55, 300), (2.95, -60), (3.40, 330), (3.86, 100), (4.25, 420), (5.02, 420), (5.42, 330), (5.95, 100), (6.35, 330), (6.75, -60))):
        e = on_(a, y, 810)
        for t in np.linspace(0.10, 0.97, 13):
            p = h + (e - h) * t
            if np.linalg.norm(p) > 560:
                d = W.unit(e - h)
                w.plate(p, W.unit(np.cross(d, UP)), d, (9 + 12 * t, 9 + 8 * t, 44), GOLD if i % 2 else W.BLUE)
    w.part = "visitor"
    for i, (a, t) in enumerate(((2.62, RUBY), (3.62, GOLD), (5.60, JADE), (6.62, RUBY))):
        c = on_(a, -700, 730)
        w.rod([c + on_(a + math.pi / 2, 0, 90) + UP * 20, c - on_(a + math.pi / 2, 0, 90) + UP * 20], 60, 24, 58, W.BLUE, normal=UP)
        person(w, c + UP * 36, W.unit(UP + on_(a + math.pi / 2, 0, 0.35)), -on_(a, 0, 1), t, k=1.55, arms=((0.5, 0.4), (0.5, 0.4)))


def build(w):
    abernathy(w)
    town(w)
    dark(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "miss abernathy", "bun", "spectacles", "nose", "smile", "hanging up", "house", "roof", "chimney", "church", "tree", "pond", "duck", "bicycle", "street", "cloud", "wall", "ray", "visitor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ducks", "membrane": "Constellation", "cytoplasm": ("Coin", "layers"), "sky": "Cloister"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
