"""Under a bog, where nothing ever goes off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, line

KEY = "wherethebutteris"
SEED = 4253
NAME = "He Knows Where He Put It"
DESCRIPTION = "If you want to keep the butter, put it in a bog. Everybody knew that. You put it in a tub, and you dug a hole, and you came back for it in the winter. It is quite dark down here, and it is as sour as a pickle, and there is no air at all, so nothing goes off, and nothing ever gets any older. There is a road made of planks. It was laid in one spring and it had sunk by the next. There is a boat, and a sword that somebody gave to the bog on purpose, and a very good pair of antlers, and one shoe. They have dug up four hundred and thirty tubs of butter so far. A man ate some. The core came down here to get his. He had his hat on. It was a warm evening, and he shut his eyes, only for a minute, and that is two thousand four hundred years ago. He knows exactly where he put it. He is not going to say."
ORIGIN = {
    "maker": "some moss, some rain and a man who wanted his butter",
    "today": "if there is no air then there is no tomorrow either",
    "needs": "the inside of a peat bog cut into level brown bands, with a skin of moss and round pools and cotton grass overhead seen from below, an old road of split planks crossing right through, black oak stumps with their roots spread, a long boat hollowed out of a log, a bent sword, a gold twisted collar, a huge pair of elk antlers, round wooden tubs of butter tucked into the walls, one leather shoe, and in the middle the calm wrinkled face of a man asleep in a pointed cap",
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


def sleeper(w):
    """He knows exactly where he put it."""
    s = np.cross(UP, FACE)
    w.part = "lid"
    for e in (-1, 1):                                                # his eyes shut
        for q, (h, t) in enumerate(((0.0, RUBY), (0.055, GOLD), (0.11, GOLD))):
            arc(w, FACE, UP, [((0.10 + 0.05 * i) * e, 0.10 + h * (1 - 0.12 * i) - 0.075 * math.sin(math.pi * i / 5)) for i in range(6)], 21, 26 - 5 * q, t, lift=502)
        arc(w, FACE, UP, [((0.08 + 0.065 * i) * e, 0.30 - 0.02 * i + 0.05 * math.sin(math.pi * i / 5)) for i in range(6)], 27, 26, RUBY, lift=506)
    w.part = "nose"
    for q, (y, wide, lift) in enumerate(((0.20, 38, 508), (0.12, 42, 522), (0.04, 48, 538), (-0.04, 60, 550), (-0.11, 74, 540))):
        p, n = spot(FACE, 0, y, lift)
        w.plate(p, n, UP, (wide, 30, 40), GOLD)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.18, -0.27), (-0.10, -0.29), (0.0, -0.28), (0.10, -0.29), (0.20, -0.25)], 21, 24, RUBY, lift=502)
    arc(w, FACE, UP, [(-0.12, -0.345), (0.0, -0.36), (0.12, -0.345)], 19, 22, GOLD, lift=502)
    w.part = "wrinkle"
    for j, y in enumerate((0.42, 0.485, 0.55)):
        arc(w, FACE, UP, [(x, y + 0.022 * math.sin(8 * x + j)) for x in np.linspace(-0.36, 0.36, 9)], 13, 14, GOLD if j % 2 else JADE, lift=494)
    for e in (-1, 1):
        for q in range(3):
            arc(w, FACE, UP, [((0.40 + 0.055 * q) * e, 0.02 - 0.03 * q), ((0.41 + 0.06 * q) * e, -0.12), ((0.33 + 0.06 * q) * e, -0.28 - 0.03 * q)], 13, 14, JADE if q == 1 else GOLD, lift=494)
    w.part = "stubble"
    r = np.random.default_rng(2)
    for i in range(80):
        x, y = r.uniform(-0.5, 0.5), r.uniform(-0.72, -0.40)
        if x * x + y * y < 0.62:
            p, n = spot(FACE, x, y, 494)
            w.plate(p, n, UP, (7, 14, 20), RUBY)
    w.part = "cap"                                                   # he had his hat on
    for j in range(9):
        la = 0.68 + 0.09 * j
        lift = 500 + 2.2 * j * j
        n = max(7, int(math.tau * lift * math.cos(la) / 70))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (j % 2)) / n)
            w.plate(d * lift, d, np.cross(UP, d), (54, 22, math.tau * lift * math.cos(la) / n * 0.93), RUBY if j % 3 else JADE)
    for q in range(5):
        w.ring(UP * (672 + 34 * q) + X * 5 * q * q, W.unit(UP + X * 0.1 * q), 58 - 11 * q, 32, 18, 10 - q, RUBY if q % 2 else JADE)
    for e in (-1, 1):
        pts = [W.unit(s * e * math.cos(g) + UP * math.sin(g) + FACE * 0.28) * 500 for g in np.linspace(0.62, -1.30, 13)]
        w.rod(pts, 25, 18, 62, GOLD, normal=lambda q: W.unit(q))


def road(w):
    """A road made of planks, laid in one spring."""
    w.part = "plank"
    y0 = -505
    for k in range(-15, 16):
        x = 64.0 * k
        c = np.array([x, y0 + 16 * math.sin(0.9 * k) - 0.00006 * x * x, 610 + 0.00020 * x * x * -1])
        for z in (-1, 1):
            q = c + Z * 62 * z
            if np.linalg.norm(q + Z * 60 * z) < 1090:
                w.plate(q, W.unit(UP + X * 0.16 * math.sin(2.1 * k)), W.unit(Z + X * 0.10 * math.sin(3.7 * k)), (55, 20, 118), GOLD if k % 4 else JADE)
    w.part = "peg"
    for k in range(-13, 14, 2):
        x = 64.0 * k
        for z in (-1, 1):
            q = np.array([x + 32, y0 - 6, 610 - 0.0002 * x * x + 128 * z])
            if np.linalg.norm(q) < 1060:
                w.rod([q - UP * 80, q + UP * 60], 15, 15, 66, RUBY, normal=X)
    w.part = "peatfloor"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 90.0 + 45 * (iz % 2), y0 - 72, iz * 90.0])
            if np.linalg.norm(q) < 1095:
                w.plate(q, UP, X, (84, 20, 84), W.BLUE)


def things(w):
    w.part = "stump"                                                 # black oaks
    r = np.random.default_rng(15)
    for a, m, big in ((0.35, 800, 1.1), (2.85, 780, 1.25), (4.1, 760, 1.2), (5.2, 800, 1.1)):
        c = on_(a, -560, m)
        for q in range(4):
            w.ring(c + UP * (40 + 52 * q) * big, UP, (92 - 13 * q) * big, 50 * big, 30, 13, RUBY)
        for x, t in ((58, GOLD), (36, JADE), (15, GOLD)):
            w.ring(c + UP * 236 * big, UP, x * big * 0.8, 12, 20 * big, max(6, int(x / 4)), t)
        for k in range(7):
            o = on_(math.tau * k / 7 + a, 0, 1)
            pts = [c + o * 78 * big + UP * 56, c + o * 150 * big + UP * 44, c + o * 214 * big + UP * (2 + 26 * (k % 2))]
            if np.linalg.norm(pts[-1]) < 1080:
                w.rod(pts, 42, 40, 58, RUBY, normal=UP, taper=lambda t: 1.2 - 0.75 * t)
    w.part = "boat"
    c = np.array([610.0, -50.0, 560.0])
    f = W.unit(np.array([0.62, 0.10, -0.72]))
    n = W.unit(np.cross(f, np.cross(UP, f)))
    s = np.cross(n, f)
    for q in range(15):
        t = (q - 7) / 7
        big = 74 * (1 - 0.72 * abs(t) ** 3)
        for g in np.linspace(math.pi * 1.06, math.pi * 1.94, 6):
            d = s * math.cos(g) + n * math.sin(g)
            w.plate(c + f * 300 * t + d * big + n * 30 * abs(t) ** 3, d, f, (0.50 * big + 5, 17, 40), GOLD if q % 5 else RUBY)
    w.part = "antler"
    c = np.array([-600.0, 20.0, 590.0])
    f = W.unit(-c + Z * 700)
    s = np.cross(UP, f)
    ball(w, c - UP * 24, 40, UP, W.BLUE, 27, 11)
    limb(w, [c - UP * 34 + f * 30, c - UP * 52 + f * 98, c - UP * 60 + f * 142], 27, W.BLUE, 28)
    for e in (-1, 1):
        pts = [c + s * 34 * e + UP * 8, c + s * 100 * e + UP * 34, c + s * 176 * e + UP * 62, c + s * 246 * e + UP * 116, c + s * 286 * e + UP * 196]
        w.rod(pts, 60, 22, 44, GOLD, normal=f, taper=lambda t: 0.5 + 1.1 * math.sin(math.pi * min(0.9, 0.15 + 0.7 * t)))
        for q in range(6):
            b = pts[1] + (pts[4] - pts[1]) * (q + 0.4) / 6
            o = W.unit(UP * (0.9 - 0.06 * q) - s * e * 0.28 + s * e * 0.20 * q)
            w.rod([b + o * 26, b + o * 86, b + o * 136 + f * 26], 19, 15, 46, GOLD, normal=f, taper=lambda t: 1.15 - 0.75 * t)
    w.part = "sword"                                                 # given to the bog on purpose
    c = on_(2.42, 330, 850)
    d = W.unit(np.array([0.5, -1.0, 0.25]))
    n = W.unit(on_(2.42, 0, -1))
    pts = [c + d * 60 * q + X * (0 if q < 5 else 14 * (q - 4) ** 2) for q in range(8)]
    w.rod(pts, 40, 11, 56, W.BLUE, normal=n, taper=lambda t: 1.0 - 0.55 * t ** 3)
    w.rod([c - d * 14 - np.cross(n, d) * 60, c - d * 14 + np.cross(n, d) * 60], 20, 20, 38, RUBY, normal=n)
    w.rod([c - d * 26, c - d * 98], 20, 20, 34, GOLD, normal=n)
    w.ring(c - d * 116, n, 15, 18, 16, 8, RUBY)
    w.part = "collar"
    c = on_(0.62, 330, 860)
    n = W.unit(-c)
    t1 = W.unit(np.cross(UP, n))
    v = np.cross(n, t1)
    for strand in range(3):
        pts = []
        for i in range(44):
            g = 1.95 + (math.tau - 0.75) * i / 43
            h = 1.35 * i + math.tau * strand / 3
            o = t1 * math.cos(g) + v * math.sin(g)
            pts.append(c + o * (104 + 13 * math.cos(h)) + n * 13 * math.sin(h))
        w.rod(pts, 15, 15, 24, (GOLD, GOLD, JADE)[strand], normal=n)
    w.part = "shoe"
    c = np.array([110.0, -462.0, 700.0])
    for q, (big, h) in enumerate(((26, 24), (29, 26), (31, 20), (28, 14), (18, 10))):
        for g in np.linspace(math.pi, math.tau, 5):
            w.plate(c + X * (34 * q - 60) + Z * big * math.cos(g) + UP * (h + 0.8 * big * math.sin(g)), W.unit(Z * math.cos(g) + UP * math.sin(g)), X, (22, 8, 32), RUBY)


def butter(w):
    """Four hundred and thirty tubs of butter so far."""
    for i in range(34):
        y = 0.52 - 1.0 * (i + 0.5) / 34
        a = 2.39996 * i + 0.3
        d = W.unit(np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)]))
        if d @ Z > 0.80:
            continue
        c = d * 1050
        n = W.unit(-d + UP * 0.75)
        w.part = "tub"
        for q, big in enumerate((40, 46, 52)):
            w.ring(c + n * (-44 + 36 * q), n, big, 33, 13, 12, RUBY if q == 1 else JADE)
        w.part = "butter"
        for big, h in ((34, 42), (17, 56)):
            w.ring(c + n * h, n, big * 0.62, 18, big * 0.95, 7, GOLD)


def top(w):
    """A skin of moss, seen from below."""
    r = np.random.default_rng(8)
    pools = [at(1.10, 1.9), at(0.98, 4.4), at(0.80, 0.1), at(0.84, 3.0), at(1.38, 5.4)]
    w.part = "moss"
    m = 330
    for i in range(m):
        y = 0.60 + 0.40 * (i + 0.5) / m
        a = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        if d @ Z > 0.72 or max(d @ p for p in pools) > 0.982:
            continue
        t = JADE if r.uniform() < 0.72 else RUBY if r.uniform() < 0.5 else GOLD
        c = d * r.uniform(1015, 1070)
        w.rod([c, c - d * 44, c - d * 84], 40, 34, 40, t, normal=W.tangent_pair(d)[0], taper=lambda t: 1.15 - 0.7 * t)
    w.part = "pool"
    for p in pools:
        for big, t in ((178, JADE), (134, W.BLUE), (90, GOLD), (46, GOLD)):
            w.ring(p * (1052 + 0.12 * (178 - big)), p, big, 11, 36, max(8, int(big / 6)), t)
    w.part = "root"
    for i in range(46):
        d = at(r.uniform(0.66, 1.3), 2.39996 * i + 0.7)
        if d @ Z < 0.66 and max(d @ p for p in pools) < 0.975:
            L = r.uniform(120, 300)
            p = d * 960
            if np.linalg.norm(p - UP * L) > 700:
                w.rod([p, p - UP * L * 0.5 + X * 14, p - UP * L], 9, 9, 58, W.BLUE if i % 3 else GOLD, normal=Z)


def build(w):
    sleeper(w)
    road(w)
    things(w)
    butter(w)
    top(w)
    w.part = "peat"                                                  # one band to a hundred years
    courses(w, lambda d, i, k: (W.BLUE, W.BLUE, W.BLUE, RUBY, W.BLUE, W.BLUE, GOLD)[i % 7], base=1152, tall=62, wide=130)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lid", "nose", "mouth", "wrinkle", "cap", "stubble", "plank", "peg", "stump", "boat", "antler", "sword", "collar", "shoe", "tub", "butter", "moss", "pool", "root")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Strata", "cytoplasm": ("Breakfast", "layers"), "sky": "Croakers"}
FLORA = [
    {"species": "Sundew", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Clubmoss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Backswimmer", "element": "Time", "count": 4},
    {"species": "Waterscorpion", "element": "Charge", "count": 3},
    {"species": "Heron", "element": "Space", "count": 4},
]
HIVES = []
