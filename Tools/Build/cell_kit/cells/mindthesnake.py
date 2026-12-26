"""A long hole in the sand, and there is a fire going over the top of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "mindthesnake"
SEED = 3823
NAME = "Mind the Snake on Your Way In"
DESCRIPTION = "She dug it for herself. She is a tortoise, and it took her most of a summer, with her elbows, and it goes down thirty feet. It was meant to be for one. Then a frog asked, and he was only small. The owl said that she would stay by the door. There is a rabbit, and there is a mouse who is no trouble, and there is a very big snake who said that she would lie at the side. And today there is a fire. It is going over the top now. You can hear it. Everybody has come in, everybody for miles, and they are all sitting quite close together in the dark, and nobody is eating anybody. It is just not the day for it. The core is the tortoise. She says, wipe your feet. She says, there is room if we all breathe in."
ORIGIN = {
    "maker": "a tortoise with strong elbows",
    "today": "if you dig a hole deep enough then you will find out how many friends you have",
    "needs": "a round room at the bottom of a sloping hole with flames all round the opening overhead, ledges with a big owl, a rabbit, a frog, an armadillo and a coiled snake sitting politely together, grass roots hanging down, and a core with a patterned shell and a patient face",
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


GROUND = -430.0


def fire(w):
    """You can hear it."""
    w.part = "flame"
    r = np.random.default_rng(5)
    for j, la in enumerate((0.98, 1.14, 1.30)):
        n = (30, 22, 12)[j]
        for k in range(n):
            lo = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(la, lo)
            side = np.cross(UP, d)
            side = W.unit(side)
            a = d * 1080 - UP * 30
            long = r.uniform(150, 270)
            pts = [a + UP * long * (t - 0.75) + side * 26 * math.sin(4.2 * t + k) for t in np.linspace(0, 1, 6)]
            w.rod(pts, 58, 14, 50, (GOLD, RUBY, GOLD)[(k + j) % 3], normal=-d, taper=lambda t: 0.5 + 1.0 * math.sin(math.pi * min(1.0, 0.25 + t * 0.72)))


def roots(w):
    w.part = "grassroot"
    r = np.random.default_rng(6)
    for k in range(64):
        lo = math.tau * k / 64
        d = at(0.80 + 0.07 * (k % 3), lo)
        if d @ Z > 0.74:
            continue
        a = d * 1070
        long = r.uniform(180, 520)
        w.rod([a + W.unit(d - UP * d[1]) * long * 0.34 * t - UP * long * t + X * 22 * math.sin(3 * t + k) for t in np.linspace(0, 1, 5)], 13, 11, 54, JADE if k % 3 else W.BLUE, normal=-d)


def place(lo, R=800.0):
    o = X * math.cos(lo) + Z * math.sin(lo)
    return o * R + UP * GROUND, o


def owl(w, lo, k):
    """She said that she would stay by the door."""
    c, o = place(lo)
    p0, f, u, s = loose(c, UP, -o * 0.75 + Z * 0.65)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    w.part = "owl"
    for y, r in ((30, 44), (62, 56), (96, 60), (130, 54)):
        w.ring(p(0, y), u, r * k, 32 * k, 14, 12, JADE)
    ball(w, p(4, 184), 52 * k, u, JADE, 27 * k, 13)
    for e in (-1, 1):
        w.ring(p(50, 192, 23 * e), W.unit(f + s * 0.25 * e), 19 * k, 15 * k, 13, 9, GOLD)
        w.plate(p(54, 192, 23 * e), W.unit(f + s * 0.25 * e), u, (15 * k, 12, 15 * k), RUBY)
        w.rod([p(30, 218, 12 * e), p(28, 240, 40 * e)], 14 * k, 12, 32 * k, W.BLUE, normal=f)
        limb(w, [p(8, 0, 22 * e), p(4, 30, 22 * e)], 9 * k, GOLD, 24 * k)
        w.rod([p(0, 134, 58 * e), p(-6, 84, 68 * e), p(-20, 40, 50 * e)], 44 * k, 14, 36 * k, GOLD, normal=s * e)
    w.rod([p(56, 180), p(64, 162)], 13 * k, 13, 19 * k, GOLD, normal=s)
    for r in range(3):
        for e in (-1, 0, 1):
            w.plate(p(64, 60 + 27 * r, 24 * e), f, u, (15 * k, 11, 13 * k), W.BLUE)


def rabbit(w, lo, k):
    c, o = place(lo)
    p0, f, u, s = loose(c, UP, -o * 0.75 + Z * 0.65)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    w.part = "rabbit"
    ball(w, p(-18, 52), 54 * k, u, GOLD, 28 * k, 13)
    ball(w, p(28, 108), 34 * k, u, GOLD, 23 * k, 12)
    ball(w, p(-72, 44), 18 * k, u, W.BLUE, 17 * k, 10)
    for e in (-1, 1):
        w.rod([p(18, 136, 14 * e), p(6, 178, 20 * e), p(-8, 222, 18 * e)], 22 * k, 13, 32 * k, GOLD, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t))
        w.rod([p(28, 146, 14 * e), p(16, 182, 20 * e)], 10 * k, 10, 36 * k, RUBY, normal=f)
        w.plate(p(56, 116, 16 * e), W.unit(f + s * e * 0.6), u, (11 * k, 11, 13 * k), RUBY)
        limb(w, [p(18, 60, 18 * e), p(34, 6, 16 * e)], 11 * k, GOLD, 26 * k)
        w.plate(p(10, 7, 42 * e), u, f, (21 * k, 13, 66 * k), GOLD)
    w.plate(p(63, 103), f, s, (11 * k, 12, 12 * k), RUBY)


def frog(w, lo, k):
    """He was only small."""
    c, o = place(lo, 790)
    p0, f, u, s = loose(c, UP, -o * 0.75 + Z * 0.65)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    w.part = "frog"
    ball(w, p(0, 44), 52 * k, u, JADE, 27 * k, 13, tall=0.75)
    for e in (-1, 1):
        ball(w, p(24, 82, 27 * e), 18 * k, u, RUBY, 16 * k, 10)
        limb(w, [p(-20, 34, 48 * e), p(16, 46, 76 * e), p(-22, 8, 70 * e), p(26, 5, 82 * e)], 12 * k, JADE, 28 * k)
        limb(w, [p(30, 30, 34 * e), p(50, 4, 44 * e)], 9 * k, JADE, 22 * k)
    w.rod([p(38, 42, -34), p(56, 36, 0), p(38, 42, 34)], 9 * k, 10, 21 * k, GOLD, normal=u)


def armadillo(w, lo, k):
    c, o = place(lo)
    p0, f, u, s = loose(c, UP, W.unit(np.cross(UP, o)) * (1 if lo < 1 else -1) - o * 0.3)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    w.part = "armadillo"
    for q, (x, r) in enumerate(((-70, 34), (-46, 48), (-22, 55), (2, 56), (26, 50), (48, 38))):
        for i in range(9):
            a = math.pi * (i + 0.5) / 9
            n = s * math.cos(a) + u * math.sin(a)
            w.plate(p(x, 24) + n * r * k, n, f, (math.pi * r / 9 * k * 0.95, 13, 22 * k), RUBY if q % 2 else W.BLUE)
    limb(w, [p(62, 34), p(100, 24)], 19 * k, RUBY, 20 * k, lambda t: 1.2 - 0.6 * t)
    limb(w, [p(-86, 28), p(-124, 14), p(-160, 10)], 13 * k, W.BLUE, 26 * k, lambda t: 1.1 - 0.7 * t)
    for e in (-1, 1):
        w.rod([p(66, 50, 9 * e), p(60, 78, 13 * e)], 13 * k, 11, 28 * k, GOLD, normal=f)
        for x in (-44, 34):
            limb(w, [p(x, 20, 34 * e), p(x + 4, 0, 36 * e)], 10 * k, GOLD, 20 * k)


def snake(w, lo, k):
    """She said that she would lie at the side."""
    c, o = place(lo, 770)
    w.part = "snake"
    pts = []
    for t in np.linspace(0, 1, 60):
        a = 3 * math.tau * t
        r = (130 - 26 * 3 * t) * k
        pts.append(c + X * r * math.cos(a) + Z * r * math.sin(a) + UP * (24 + 105 * t) * k)
    limb(w, pts, 24 * k, RUBY, 31 * k, lambda t: 0.6 + 0.5 * min(1.0, 3 * t))
    h = pts[-1]
    f = W.unit(-o * 0.4 + Z)
    limb(w, [h, h + UP * 44 * k + f * 10 * k, h + UP * 84 * k + f * 44 * k], 21 * k, RUBY, 24 * k)
    g = h + UP * 90 * k + f * 66 * k
    ball(w, g, 32 * k, UP, GOLD, 21 * k, 12, tall=0.8)
    for e in (-1, 1):
        w.plate(g + W.unit(np.cross(UP, f)) * 20 * k * e + f * 20 * k + UP * 17 * k, W.unit(f + UP * 0.6), UP, (11 * k, 11, 11 * k), W.BLUE)


def shell(w):
    """Wipe your feet."""
    w.part = "scute"
    s = np.cross(UP, FACE)
    dirs = [UP] + [W.unit(UP * math.cos(0.72) + (FACE * math.cos(a) + s * math.sin(a)) * math.sin(0.72)) for a in (0.52 + math.tau * q / 6 for q in range(6))]
    for d in dirs:
        a, b = W.tangent_pair(d)
        for R, team in ((0.27, RUBY), (0.17, GOLD)):
            cs = [W.unit(d + (a * math.cos(math.tau * i / 6) + b * math.sin(math.tau * i / 6)) * R) * 482 for i in range(7)]
            for q0, q1 in zip(cs, cs[1:]):
                w.rod([q0 + (q1 - q0) * 0.06, q0 + (q1 - q0) * 0.94], 25, 18, 60, team, normal=lambda q: W.unit(q))
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.17 * e, -0.02, ((14, W.BLUE, 21), (34, JADE, 21)), lift=486)
    arc(w, FACE, UP, [(-0.20, -0.22), (-0.09, -0.28), (0.09, -0.28), (0.20, -0.22)], 24, 18, JADE, lift=486)


def build(w):
    shell(w)
    owl(w, 0.24, 1.65)
    rabbit(w, math.pi - 0.24, 1.75)
    snake(w, -0.36, 1.5)
    armadillo(w, math.pi + 0.36, 1.9)
    frog(w, 0.78, 1.3)
    owl(w, math.pi + 1.05, 1.1)
    rabbit(w, -math.pi / 2, 1.3)
    frog(w, math.pi - 0.76, 1.0)
    fire(w)
    roots(w)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            c = np.array([ix * 88.0, GROUND - 14 - 16 * abs(math.sin(ix * 1.3 + iz)), iz * 88.0])
            if 520 < np.linalg.norm(c) < 1110:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "sand"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.45, hi=1.02, base=1138, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "scute", "owl", "rabbit", "snake", "armadillo", "frog", "flame", "grassroot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Cinders", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Trapdoor", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Grasshopper", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
]
HIVES = []
