"""A cave in a sea cliff with a great many birds in it, all shouting."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "rollsinacircle"
SEED = 4327
NAME = "It Only Rolls in a Circle"
DESCRIPTION = "Nobody here has got a nest. There is a shelf, and it is as wide as a book, and there are nine hundred of them on it, standing up, side by side, facing the wall. They all shout. They shout from March until August. It is not about anything. If one of them sits down then they all have to shuffle along. They have only the one egg each, and they have just put it down on the rock, on their feet, with a drop of three hundred feet at the back of it, and the sea. You would think that they had not thought about it. But it is not the same shape as other eggs. It is sharp at one end. If you push it, it does not go over the edge, it goes round. The core is an egg. It has got scribble on it. No two of them have got the same scribble, so that you know which is yours. Somebody pushed it. It went all the way round and it came back, and it feels that it has seen a good deal of the world."
ORIGIN = {
    "maker": "a cliff, some shouting and one egg each",
    "today": "if you have not got a nest then you will need a cleverer egg",
    "needs": "the inside of a tall sea cave with narrow shelves running all round it one over another, every shelf packed with upright black and white birds shoulder to shoulder, green swelling water far down with rings of foam, a big arch with daylight in it, puffins with bright beaks at holes near the top, birds dropping off with their feet out, and in the middle one enormous pointed egg with scribbles all over it",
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


ARCH = at(-0.12, 4.45)


def egg(w):
    """It has got scribble on it, and it is sharp at one end."""
    r = np.random.default_rng(31)
    w.part = "point"
    for q in range(9):
        t = (q + 1) / 9.6
        big = 335 * (1 - t) ** 0.62
        w.ring(X * 330 * 0 + UP * (400 + 44 * q), UP, big, 42, 20, int(math.tau * big / 58) + 4, JADE if q % 3 else GOLD)
    w.part = "shell"
    for i in range(230):
        y = 1 - 2 * (i + 0.5) / 230
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if y < 0.72 and math.sin(5 * d[0] + 3 * d[1]) + math.sin(4 * d[2] - 3 * d[1]) > 0.5:
            w.plate(d * 493, d, W.tangent_pair(d)[0], (58, 13, 58), JADE)
    w.part = "scribble"
    for i in range(38):
        p = at(r.uniform(-1.1, 0.75), 2.39996 * i)
        h = r.uniform(0, 6.28)
        pts = []
        for q in range(15):
            pts.append(p * 506)
            a, b = W.tangent_pair(p)
            h += 0.75 * math.sin(1.1 * q + i) + r.normal(0, 0.35)
            p = W.unit(p + (a * math.cos(h) + b * math.sin(h)) * 0.075)
            if p[1] > 0.80:
                break
        if len(pts) > 3:
            w.rod(pts, 21, 15, 34, RUBY if i % 4 else GOLD, normal=lambda q: W.unit(q), taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * min(0.96, t + 0.05)))


def bird(w, c, f, k, seed):
    """Standing up, side by side, facing the wall."""
    s = np.cross(UP, f)
    lean = W.unit(UP + f * 0.10 * math.sin(seed))
    turn = W.unit(f + s * 0.8 * math.sin(2.7 * seed))
    w.part = "bird"
    w.plate(c + lean * 26 * k, f, UP, (32 * k, 25 * k, 50 * k), RUBY)
    w.plate(c + lean * 27 * k - f * 16 * k, f, UP, (23 * k, 6, 42 * k), W.BLUE)
    w.plate(c + lean * 64 * k, turn, UP, (18 * k, 20 * k, 25 * k), RUBY)
    w.plate(c + lean * 69 * k + turn * 21 * k + UP * 5 * k, W.unit(UP - turn * 0.5), turn, (7 * k, 7 * k, 23 * k), GOLD)


SHELVES = (-250.0, -95.0, 60.0, 215.0, 370.0, 520.0)


def cliff(w):
    n = 0
    for j, y in enumerate(SHELVES):
        R = math.sqrt(1072 ** 2 - y * y)
        def out(a):
            return 74 + 26 * math.sin(3 * a + 2.1 * j) + 14 * math.sin(8 * a + j)
        m = int(math.tau * R / 88)
        w.part = "shelf"
        for k in range(m):
            a = math.tau * k / m
            q = on_(a, y, R)
            if W.unit(q) @ Z > 0.88 or W.unit(q) @ ARCH > 0.86:
                continue
            w.plate(on_(a, y - 14, R - out(a) / 2 + 8), UP, on_(a, 0, 1), (84, 26, out(a) + 10), W.BLUE if (k + j) % 5 else (GOLD, RUBY)[j % 2])
            w.plate(on_(a, y - 44, R - out(a) * 0.2), UP, on_(a, 0, 1), (84, 24, out(a) * 0.6), (JADE, GOLD, RUBY)[j % 3])
        m = int(math.tau * R / 47)
        for k in range(m):
            a = math.tau * (k + 0.2 * math.sin(3.0 * k)) / m
            q = on_(a, y, R - out(a) + 34)
            if W.unit(q) @ Z > 0.84 or W.unit(q) @ ARCH > 0.84 or (7 * k + 3 * j) % 11 in (0, 5) or math.sin(2.2 * a + 1.9 * j) < -0.55:
                continue
            bird(w, q, on_(a, 0, 1), 1.12, 3.1 * k + j)
            n += 1
            if k % 9 == 4:                                           # the one egg each
                w.part = "littleegg"
                p = on_(a, y + 14, R - out(a) - 2)
                w.ring(p, UP, 11, 22, 12, 7, JADE)
                w.plate(p + UP * 17, UP, X, (12, 12, 12), JADE)


def flying(w):
    r = np.random.default_rng(4)
    for i in range(15):                                              # dropping off with their feet out
        a = 2.39996 * i + 0.4
        c = on_(a, 420 - 60 * i + r.uniform(-40, 40), 780)
        if W.unit(c) @ Z > 0.78:
            continue
        f = W.unit(np.cross(UP, on_(a, 0, 1)) * (1 if i % 2 else -1) - UP * 0.25)
        u = W.unit(UP - f * (UP @ f))
        s = np.cross(u, f)
        w.part = "flyer"
        for q, big in enumerate((14, 24, 25, 16)):
            w.ring(c + f * (24 * q - 36), f, big, 23, 13, 8, RUBY if q else W.BLUE)
        w.rod([c + f * 52, c + f * 92], 9, 9, 38, GOLD, normal=u)
        for e in (-1, 1):
            w.rod([c + s * 22 * e, c + s * 70 * e + u * 26, c + s * 124 * e + u * 8 - f * 24], 27, 7, 50, RUBY, normal=u, taper=lambda t: 1.2 - 0.6 * t)
            w.plate(c - f * 60 + s * 12 * e, u, f, (13, 5, 26), GOLD)
    for i in range(11):                                              # puffins near the top
        a = math.tau * i / 11 + 0.3
        d = at(0.70 + 0.10 * (i % 2), a)
        if d @ Z > 0.66:
            continue
        c, n = d * 1070, -d
        s = W.unit(np.cross(UP, d))
        v = np.cross(n, s)
        v = v if v @ UP > 0 else -v
        w.part = "burrow"
        w.ring(c, n, 66, 34, 24, 14, JADE)
        w.part = "puffin"
        h = c + n * 20 - v * 10
        ball(w, h, 33, v, RUBY, 24, 11)
        for e in (-1, 1):
            w.plate(h + n * 26 + s * 15 * e + v * 6, W.unit(n + s * 0.5 * e), v, (22, 9, 28), W.BLUE)
            w.plate(h + n * 33 + s * 15 * e + v * 8, W.unit(n + s * 0.5 * e), v, (7, 8, 9), RUBY)
        for q, t in enumerate((GOLD, RUBY, GOLD)):
            w.plate(h + n * (42 + 13 * q) - v * 4 * q, n, v, (14, 12, 37 - 9 * q), t)


def sea(w):
    """And the sea."""
    w.part = "sea"
    r_ = 40
    while r_ < 960:
        m = max(6, int(math.tau * r_ / 88))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((r_ // 58) % 2)) / m
            y = -600 + 26 * math.sin(0.021 * r_ + 1.4 * math.sin(2 * a))
            p = on_(a, y, r_)
            if np.linalg.norm(p) < 1085 and np.linalg.norm(p) > 575:
                slope = 26 * 0.021 * math.cos(0.021 * r_ + 1.4 * math.sin(2 * a))
                w.plate(p, W.unit(UP - on_(a, 0, 1) * slope), np.cross(UP, on_(a, 0, 1)), (54, 15, 82), JADE if math.sin(0.021 * r_ + 1.4 * math.sin(2 * a)) > -0.2 else W.BLUE)
        r_ += 58
    w.part = "foam"
    for k in range(80):
        a = math.tau * k / 80
        p = on_(a, -574 + 14 * math.sin(7 * a), 895 + 22 * math.sin(5 * a))
        if W.unit(p) @ Z < 0.9:
            w.ring(p, W.unit(UP - on_(a, 0, 0.4)), 17, 13, 15, 6, W.BLUE if k % 3 else GOLD)
    w.part = "arch"                                                  # with daylight in it
    s = W.unit(np.cross(UP, ARCH))
    v = np.cross(ARCH, s)
    v = v if v @ UP > 0 else -v
    for j, (big, t) in enumerate(((360, RUBY), (318, GOLD), (276, JADE))):
        for q in range(23):
            g = math.pi * (1.10 * q / 22 - 0.05)
            p = ARCH * (1010 + 26 * j) + s * big * 0.92 * math.cos(g) + v * (big * 1.15 * math.sin(g) - 210)
            if np.linalg.norm(p) < 1140:
                w.plate(p, -ARCH, -s * math.sin(g) + v * math.cos(g), (36, 40, math.pi * big / 22), t)
    for q in range(7):
        for x in range(-4 + abs(q - 1) // 2, 5 - abs(q - 1) // 2):
            p = ARCH * 1096 + s * 54 * x + v * (-190 + 58 * q)
            if abs(54 * x) < 235 * math.sqrt(max(0, 1 - ((q - 0.5) / 6.6) ** 2)):
                w.plate(p, ARCH, s, (52, 9, 50), GOLD if (q + x) % 2 else W.BLUE)


def build(w):
    egg(w)
    cliff(w)
    flying(w)
    sea(w)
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
    Q.first(w, "shell", "scribble", "point", "shelf", "bird", "littleegg", "flyer", "burrow", "puffin", "sea", "foam", "arch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Plumage", "cytoplasm": ("Seafront", "streams"), "sky": "River"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Saxifrage", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.35},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Puffin", "element": "Time", "count": 4},
    {"species": "Tern", "element": "Charge", "count": 4},
    {"species": "Seal", "element": "Space", "count": 4},
]
HIVES = []
