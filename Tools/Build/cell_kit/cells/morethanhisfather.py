"""A very dark cave with birds in it, and a pale wood that they planted by accident."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, stare, line

KEY = "morethanhisfather"
SEED = 4181
NAME = "He Weighs More Than His Father"
DESCRIPTION = "Oilbirds sleep in here all day and go out all night, and they find their way about in the dark by clicking. Click, says the bird, and the cave says it back, and that is a wall. They go forty miles for a fig. They swallow it whole, and carry it home, and later on they drop the stone. So there is a wood in here. It came up out of the floor, a thousand little trees, all quite white, with two leaves each. They have never seen the sun. They have been told that it is up, so they are going up, and when the seed is used up they will stop. More are coming. The core is a chick. He has had nothing but figs, from two people, for ten weeks, and he weighs more than his father. He is not going to fly for some time. He clicked, once, to see what would happen, and the cave told him that there was something very large in the middle of it."
ORIGIN = {
    "maker": "a very dark cave, a fig tree forty miles off and a lot of birds",
    "today": "if you bring it home and drop the stone then there will be a wood",
    "needs": "the inside of a dark tall cave with curtains of stone hanging from its roof, ledges all round with nests like fat cones and brown birds sitting in them, more birds flying round with their wings wide open and rings of sound going out from their beaks, the whole floor grown over with thin white seedlings each with two leaves, a hole high up with the moon in it, and in the middle an enormously fat fluffy chick with a hooked beak",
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


G = -520.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def chick(w):
    """He weighs more than his father."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.17, [(13, W.BLUE, 30), (42, JADE, 27), (70, GOLD, 24)])
    w.part = "beak"
    for q, (y, wide, lift) in enumerate(((0.10, 128, 506), (0.0, 116, 540), (-0.10, 90, 562), (-0.19, 60, 558), (-0.26, 30, 540))):
        p, n = spot(FACE, 0, y, lift)
        for x in range(3):
            w.plate(p + s * (x - 1) * wide / 3, n, s, (54, 30, wide / 3 * 0.94), GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for k in range(5):
            p, n = spot(FACE, 0.16 * e, 0.09 - 0.05 * k, 508)
            w.rod([p, p + s * e * (56 + 8 * k) + n * 40 - UP * (10 + 14 * k)], 8, 8, 44, JADE, normal=n)
    w.part = "fluff"
    n = 190
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        a = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        if d @ FACE > 0.80 and abs(d @ UP) < 0.56:
            continue
        t = W.unit(np.cross(d, np.cross(UP, d) + 1e-6) * -1)
        lean = W.unit(d * 0.55 - UP * 0.8)
        w.rod([d * 478, d * 508 + lean * 34, d * 512 + lean * 86], 38, 10, 44, RUBY if i % 4 else GOLD, normal=d, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "wing"
    for e in (-1, 1):                                                # not going to fly for some time
        for k in range(4):
            p = W.unit(s * e - UP * (0.02 + 0.17 * k) + FACE * 0.36) * 512
            w.rod([p, p + s * e * (88 - 14 * k) - UP * 34], 34, 14, 48, JADE, normal=UP)


def bird(w, c, f, k, spread, sit=False):
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    w.part = "bird"
    for q, big in ((-1.5, 19), (-0.5, 32), (0.5, 33), (1.5, 25)):
        w.ring(c + f * 34 * q * k, f, big * k, 33 * k, 16 * k, 9, RUBY)
    h = c + f * 84 * k + u * 12 * k
    ball(w, h, 25 * k, u, RUBY, 20 * k, 9)
    for e in (-1, 1):
        w.plate(h + s * 24 * k * e + f * 8 * k + u * 6 * k, s * e, f, (13 * k, 7, 13 * k), JADE)
    w.rod([h + f * 22 * k, h + f * 40 * k, h + f * 46 * k - u * 15 * k], 13 * k, 13 * k, 19 * k, GOLD, normal=u)
    for q in range(3):
        d = W.unit(-f + s * 0.28 * (q - 1))
        w.rod([c - f * 60 * k, c - f * 60 * k + d * 104 * k], 30 * k, 7, 52 * k, GOLD if q == 1 else RUBY, normal=u)
    w.part = "birdwing"
    if sit:
        for e in (-1, 1):
            w.rod([c + f * 30 * k + s * 36 * k * e, c - f * 78 * k + s * 24 * k * e + u * 10 * k], 12 * k, 40 * k, 54 * k, GOLD, normal=u)
        return
    for e in (-1, 1):
        for q in range(5):                                           # five long feathers to a wing
            root = c + f * (26 - 17 * q) * k + s * 32 * k * e
            tip = c + f * (18 - 46 * q) * k + s * e * (252 - 26 * q) * k + u * spread * 100 * k
            w.rod([root, (root + tip) / 2 + u * 16 * k, tip], 30 * k, 7, 54 * k, RUBY if q % 2 else GOLD, normal=u)


def flock(w):
    """Click, says the bird, and the cave says it back."""
    for i, (la, lo, r, k) in enumerate(((0.42, 2.45, 760, 1.05), (0.24, 0.55, 790, 1.0), (0.80, 1.05, 800, 0.9), (0.62, 3.6, 800, 1.0), (0.05, 3.05, 820, 0.95), (0.35, 5.0, 800, 1.0), (0.95, 5.6, 790, 0.9), (0.02, 6.1, 800, 1.0), (0.78, 2.1, 830, 0.8))):
        c = at(la, lo) * r
        f = W.unit(np.cross(UP, c) * (1 if i % 2 else -1) + UP * 0.12 * (i % 3 - 1) + Z * 0.2)
        bird(w, c, f, k, (0.5, -0.2, 0.9)[i % 3])
        if i % 2 == 0 or i == 1:
            w.part = "click"
            for q in range(4):
                p = c + f * (165 + 52 * q) * k
                if np.linalg.norm(p) < 1040:
                    w.ring(p, f, 26 + 19 * q, 9, 9, 10 + 4 * q, JADE)


def ledges(w):
    """Nests like fat cones."""
    r = np.random.default_rng(8)
    for j, (y, m) in enumerate(((-220.0, 11), (90.0, 12), (400.0, 9))):
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m + 0.1
            R = math.sqrt(1075 ** 2 - y * y) - 95
            c = on_(a, y, R)
            if W.unit(c) @ Z > 0.74:
                continue
            o = on_(a, 0, 1)
            w.part = "nest"
            for q in range(3):
                w.ring(c + UP * (-46 + 32 * q), UP, 44 + 14 * q, 30, 22, 9 + 2 * q, GOLD if (q + k) % 2 else JADE)
            w.part = "ledge"
            for q in range(-2, 3):
                w.plate(c + o * 40 - UP * 76 + np.cross(UP, o) * 58 * q, UP, o, (54, 26, 170 - 24 * abs(q)), W.BLUE)
            if k % 4 != 3:
                bird(w, c + UP * 62, W.unit(-o + np.cross(UP, o) * r.uniform(-0.7, 0.7)), 0.86, 0, sit=True)


def wood(w):
    """A thousand little trees, all quite white, with two leaves each."""
    r = np.random.default_rng(3)
    w.part = "mound"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 90.0 + 45 * (iz % 2), 0, iz * 90.0])
            m = np.linalg.norm(q)
            y = G + 26 * math.sin(0.006 * q[0]) * math.cos(0.007 * q[2])
            if math.hypot(m, y) < 1110:
                w.plate(q + UP * y, UP, X, (86, 20, 86), W.BLUE)
    n = 330
    for i in range(n):
        a = 2.39996 * i
        m = 90 + 890 * math.sqrt((i + 0.5) / n)
        q = on_(a, 0, m)
        y = G + 26 * math.sin(0.006 * q[0]) * math.cos(0.007 * q[2]) + 10
        room = 1020 if m > 520 else -math.sqrt(max(0, 600 ** 2 - m * m)) - y
        tall = min(room - 30, r.uniform(120, 250) * (0.8 + 0.5 * math.sin(3 * a) ** 2))
        if tall < 40 or W.unit(q + UP * (y + tall)) @ Z > 0.86:
            continue
        g = r.uniform(0, 6.28)
        d = on_(g, 0, 1)
        top = q + UP * (y + tall) + d * 16
        w.part = "stalk"
        w.rod([q + UP * y, q + UP * (y + tall * 0.55) - d * 8, top], 10, 10, tall / 2.02, W.BLUE, normal=d)
        w.part = "seedleaf"
        for e in (-1, 1):
            w.plate(top + d * 31 * e + UP * 11, W.unit(UP - d * 0.42 * e), W.unit(d * e + UP * 0.42), (31, 6, 60), JADE)
        if i % 5 == 0:
            w.part = "stoneseed"
            ball(w, q + on_(g + 1.5, y + 14, 26), 15, UP, GOLD, 13, 6)


def roof(w):
    w.part = "curtain"
    for k in range(17):
        a = math.tau * k / 17 + 0.2
        for q in range(9):
            la = 0.52 + 0.095 * q
            d = at(la, a + 0.20 * math.sin(3.1 * la * 2 + k))
            L = 150 + 90 * math.sin(math.pi * q / 8) + 30 * (k % 3)
            p = d * 1096
            if np.linalg.norm(p - UP * L) > 690 and d @ Z < 0.78:
                w.rod([p, p - UP * L], 74, 17, L / 2.02, JADE if q % 4 == 1 else W.BLUE, normal=np.cross(UP, W.unit(np.cross(UP, d))), taper=lambda t: 1.05 - 0.4 * t)
    c = at(1.02, 4.45) * 1080                                        # a hole high up with the moon in it
    n = -W.unit(c)
    w.part = "moon"
    for R, m, t in ((26, 6, GOLD), (74, 13, GOLD), (122, 22, GOLD), (178, 24, JADE)):
        w.ring(c + n * 8, n, R, 30, 44, m, t)


def build(w):
    chick(w)
    ledges(w)
    flock(w)
    wood(w)
    roof(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=90, wide=126)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "whisker", "fluff", "wing", "bird", "birdwing", "click", "nest", "stalk", "seedleaf", "stoneseed", "moon", "curtain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Bats", "cytoplasm": ("Roost", "clumps"), "sky": "Stalagmites"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Scutiger", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
