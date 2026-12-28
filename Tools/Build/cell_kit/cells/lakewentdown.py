"""A lake that goes down a hole in the ground every summer, seen on the afternoon that it goes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, hull, line

KEY = "lakewentdown"
SEED = 3529
NAME = "The Lake Was Here Yesterday"
DESCRIPTION = "There is a lake there on the map. The map is quite right. It was there on Monday, with a boat on it, and two swans, and a man selling teas. On Tuesday there was a noise like somebody finishing a drink. Now there is grass. It is a bit wet, and there are some surprised fish, and the boat is sitting in the middle on its bottom looking as if it had meant to. It goes down there, between those stones. It goes round and round and then it goes. There is another lake underneath, exactly the same size, that it lives in for the summer. In October you will hear it coming up the stairs. The core is a swan. She has not moved, on principle. She had been in the middle of the lake, and she is still in the middle of the lake. The man has already changed the sign, and he is selling teas on the grass."
ORIGIN = {
    "maker": "rain, limestone, and a hill that is full of holes",
    "today": "a thing can go away for a while and still be exactly the same thing",
    "needs": "rings of old waterlines going down all round a green bowl, a wide bright whirl of water turning into a hole between stones, a boat sitting on the grass, some fish, and a second dark lake below",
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


def bowl(w):
    w.part = "bank"
    rows = 36
    for i in range(rows):
        la = -0.40 + 1.60 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1110 / 84))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.80 or la > 0.72:
                continue
            step = i % 4 == 0
            w.part = "waterline" if step else "bank"
            w.plate(d * (1118 - (30 if step else 0)), W.unit(d + UP * (0.55 if step else 0.0)), np.cross(UP, d), (46, 16, 79), (GOLD if i % 8 else JADE) if step else W.BLUE)


def whirl(w):
    # It goes round and round and then it goes.
    w.part = "whirl"
    for arm in range(5):
        for j in range(30):
            t = j / 30
            r = 620 * (1 - t) ** 1.2 + 52
            f = math.tau * arm / 5 + 5.2 * t
            y = -430 - 34 * (1 - r / 670) - 70000 / (r * r + 300)
            for b in range(2):
                q = f - 0.10 - 0.42 * b * 0.5
                rr = r + 30 * b
                c = np.array([rr * math.cos(q), y - 5 * b, rr * math.sin(q)])
                if np.linalg.norm(c) < 470 or np.linalg.norm(c) > 1080 or W.unit(c) @ Z > 0.82:
                    continue
                go = W.unit(np.array([-math.sin(q), -0.12, math.cos(q)]))
                w.plate(c, W.unit(UP + 0.3 * W.unit(np.array([-c[0], 0, -c[2]]))), go, (27, 11, 64), JADE if arm % 2 == 0 else W.BLUE if b else JADE)
    w.part = "spout"
    for j in range(7):
        y = -560 - 66 * j
        w.ring(np.array([0.0, y, 0.0]), UP, 92 - 5 * j, 58, 12, 13, W.BLUE if j % 2 else JADE, fill=0.8)


def grass(w):
    w.part = "grass"
    for ix in range(-13, 14):
        for iz in range(-13, 14):
            x, z = ix * 80.0, iz * 80.0 + 40 * (ix % 2)
            r = math.hypot(x, z)
            if r < 700 or r > 1040:
                continue
            p = np.array([x, -405 + (r - 700) * 0.10, z])
            if np.linalg.norm(p) > 1110 or W.unit(p) @ Z > 0.82:
                continue
            w.plate(p, UP, Z, (75, 16, 75), GOLD if (ix * 5 + iz * 3) % 13 == 0 else W.BLUE)
    w.part = "stones"
    for k in range(14):
        f = math.tau * k / 14
        c = np.array([680 * math.cos(f), -420.0, 680 * math.sin(f)])
        if W.unit(c) @ Z < 0.78:
            ball(w, c, 40 + 12 * (k % 3), W.unit(UP + X * 0.4 * (-1) ** k), RUBY if k % 3 == 0 else W.BLUE, 32, 12, tall=0.8)


def left(w):
    # The boat is sitting on its bottom looking as if it had meant to.
    c = np.array([-640.0, -330, 420])
    go = W.unit(np.array([0.75, 0.10, 0.55]))
    up = W.unit(UP + X * 0.28)
    p, f, u, s = loose(c, up, go)
    w.part = "boat"
    hull(w, c, f, u, [(-170, 20, 26, 14), (-90, 40, 62, 0), (40, 44, 66, 0), (130, 34, 40, 10), (186, 8, 8, 30)], RUBY, 40, 13, skip=lambda q: (q - c) @ u > 12)
    for a in (-70, 40):
        w.plate(p(a, 6), u, s, (30, 12, 104), GOLD)
    for e in (-1, 1):
        w.rod([p(0, 20, 50 * e), p(-30, -10, 180 * e)], 11, 11, 44, GOLD, normal=u)
        w.plate(p(-36, -16, 210 * e), u, s, (26, 9, 56), GOLD)
    w.part = "tea"
    t = np.array([660.0, -390, 400])
    for a in range(-1, 2):
        for b in range(3):
            w.plate(t + X * 56 * a + UP * (24 + 44 * b), W.unit(Z - X * 0.6), UP, (52, 14, 40), GOLD if b == 2 else JADE)
    for a in range(-2, 3):
        w.plate(t + X * 50 * a + UP * 262 + Z * 30, W.unit(UP + Z * 0.5), Z, (46, 11, 110), RUBY if a % 2 else GOLD)
    for e in (-1, 1):
        w.rod([t + X * 104 * e + UP * 10, t + X * 104 * e + UP * 250], 12, 12, 48, W.BLUE, normal=Z)
    w.part = "man"
    person(w, t - Z * 70 + UP * 6 + X * 10, UP, Z, RUBY, W.BLUE, 2.0, arms=((0.9, 0.8), (0.7, 0.0)))
    w.part = "fish"
    for x, z in ((-760, 40), (-700, -230), (760, 90), (700, -290), (-300, -740), (260, -770), (420, 640)):
        q = np.array([x, -340.0, z + 0.0])
        p, f, u, s = loose(q, W.unit(UP * 0.8 + X * 0.5), W.unit(Z * 0.4 + X))
        hull(w, q, f, u, [(-56, 6, 5, 0), (0, 24, 15, 0), (50, 8, 7, 0)], JADE, 24, 9)
        for e in (-1, 1):
            w.plate(p(-74, 14 * e), s, W.unit(-f + u * e), (16, 8, 36), JADE)


def under(w):
    w.part = "below"
    for i in range(12):
        r = 130 + 72 * i
        y = -760.0
        n = int(math.tau * r / 80)
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            c = np.array([r * math.cos(f), y, r * math.sin(f)])
            if np.linalg.norm(c) < 1130 and W.unit(c) @ Z < 0.80:
                w.plate(c, UP, W.unit(np.array([math.cos(f), 0, math.sin(f)])), (75, 12, 66), RUBY if i % 3 == 0 else W.BLUE)


def build(w):
    left(w)
    w.part = "neck"                                             # she has not moved, on principle
    limb(w, [np.array(p, float) for p in ((0, 400, 250), (0, 480, 400), (0, 590, 440), (0, 690, 390), (0, 770, 330), (0, 810, 390))], 60, lambda k, n: RUBY if k % 3 == 1 else W.BLUE, 38, lambda t: 1.25 - 0.5 * t)
    ball(w, np.array([0, 806.0, 450]), 66, UP, W.BLUE, 32, 12)
    for j in range(3):
        w.plate(np.array([0, 786.0 - 14 * j, 530 + 34 * j]), UP, Z, (66 - 18 * j, 26, 32), GOLD)
    for e in (-1, 1):
        ball(w, np.array([50.0 * e, 826, 490]), 15, UP, JADE, 14, 8)
    w.part = "wing"
    for e in (-1, 1):
        for i in range(6):
            for j in range(5):
                d = W.unit(X * e * math.cos(0.22 * i - 0.35) + UP * math.sin(0.22 * i - 0.35) + Z * (0.42 - 0.26 * j))
                w.plate(d * (470 + 16 * j), W.unit(d + Z * 0.25), W.unit(-Z + UP * 0.35 - d * (d @ (-Z + UP * 0.35))), (84, 14, 118), RUBY if j == 4 else W.BLUE)
    whirl(w)
    bowl(w)
    grass(w)
    under(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < -0.40 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boat", "man", "tea", "neck", "fish", "wing", "whirl")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Bulrushes", "cytoplasm": ("Grain", "funnel"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Crane", "element": "Mass", "count": 4},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Koi", "element": "Charge", "count": 2},
    {"species": "Otter", "element": "Space", "count": 3},
    {"species": "Dragonfly", "element": "Mass", "count": 3},
]
HIVES = []
