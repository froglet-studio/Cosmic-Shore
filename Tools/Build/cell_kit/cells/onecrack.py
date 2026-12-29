"""A crack in a desert with some warm water in it, and that is the only place that they live."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "onecrack"
SEED = 3727
NAME = "This Is All of Them"
DESCRIPTION = "There is a lot of desert. There is hill after hill of it, and nothing on it. And in one place there is a slit in the rock with a fence round it, and in the slit there is a pool, and in the pool there is a shelf, about as big as a kitchen floor. That is where they live. It is the only place. They are blue, and they are as long as the top of your thumb, and there are a hundred and seventy-five of them. That is not how many there are in this pool. That is how many there are. Twice a year two people get in with a slate, very quietly, and count them. The core is number ninety-one. It is always number ninety-one who will not keep still. It has been told that it is important. It thinks that it is important too, and that is why it likes to be counted twice."
ORIGIN = {
    "maker": "a lake that dried up all but a puddle",
    "today": "you do not need a lot of room to be the only ones",
    "needs": "a deep slot of blue water with a bright crack of sky along the top, one sunny shelf of rock with green on it, a great many very small round blue fish, two people floating with a slate and a pencil, a man on a folding chair by a fence, and one large fish looking straight at you",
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


def fish(w, c, fwd, k, team, fin, up=UP):
    """As long as the top of your thumb."""
    p0, f, u, s = loose(c, up, fwd)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    for x, h, d in ((26, 19, 15), (6, 28, 20), (-14, 23, 16)):
        for e in (-1, 1):
            w.plate(p(x, 0, d * 0.5 * e), W.unit(s * e + f * 0.018 * x), u, (18.5 * k, 8 * k, h * 1.7 * k), team)
    w.plate(p(-40, 0), s, f, (18 * k, 8 * k, 17 * k), team)
    for e in (-1, 1):
        w.plate(p(-60, 11 * e), s, W.unit(-f + u * 0.45 * e), (18 * k, 7 * k, 27 * k), fin)
        w.plate(p(33, 6, 11 * e), W.unit(s * e + f * 0.3), u, (7 * k, 5 * k, 7 * k), fin)
    w.plate(p(-6, 32), s, W.unit(-f + u * 0.5), (14 * k, 6 * k, 26 * k), fin)


def slot(la, lo):
    return at(la, lo)


def shoal(w):
    """That is how many there are."""
    w.part = "fish"
    r = np.random.default_rng(175)
    n = 0
    tries = 0
    put = []
    while n < 175 and tries < 9000:
        tries += 1
        d = W.unit(r.normal(0, 1, 3) * np.array([1, 0.8, 1]))
        R = r.uniform(640, 1010)
        c = d * R
        if c[1] > 520 or c[1] < -640 or c[2] > 760 or any(np.linalg.norm(c - q) < 112 for q in put) or math.hypot(c[0], c[1]) < 520 and c[2] > 200:
            continue
        put.append(c)
        go = W.unit(np.cross(UP, d) * (1 if r.random() < 0.8 else -1) + UP * r.uniform(-0.3, 0.3) + d * r.uniform(-0.3, 0.3))
        fish(w, c, go, r.uniform(0.85, 1.25), (JADE, JADE, RUBY)[n % 3], (GOLD, RUBY, GOLD)[n % 3])
        n += 1


def shelf(w):
    """About as big as a kitchen floor."""
    r = np.random.default_rng(4)
    for ix in range(-10, 11):
        for iz in range(-9, 8):
            c = np.array([ix * 92.0, -640.0 - 6 * abs(ix) - 24 * (iz % 3 == 0), iz * 92.0])
            if not 520 < np.linalg.norm(c) < 1100:
                continue
            w.part = "shelf"
            w.plate(c, W.unit(UP + X * 0.05 * math.sin(ix * 2.0)), X, (87, 18, 87), W.BLUE)
            if (ix * 7 + iz * 3) % 4 == 0:
                w.part = "weed"
                for q in range(5):
                    a = c + np.array([r.uniform(-34, 34), 10, r.uniform(-34, 34)])
                    w.rod([a, a + UP * 40 + X * 12 * math.sin(q), a + UP * 80 + X * 26 * math.sin(q + 1)], 10, 8, 40, JADE if q % 2 else GOLD, normal=Z)


def rock(w):
    """A slit in the rock with a fence round it."""
    slit = lambda d: d[1] > 0.55 and abs(d[0] + 0.10 * math.sin(6 * d[2])) < 0.17
    w.part = "rock"
    courses(w, lambda d, i, k: GOLD if d[1] > 0.55 and abs(d[0] + 0.10 * math.sin(6 * d[2])) < 0.30 else (RUBY if (i // 2) % 5 == 0 and d[1] > -0.5 else W.BLUE), base=1130, tall=78, wide=96, hole=slit, bump=lambda d: 26 * (math.sin(9 * d[1] + 2 * d[0]) > 0.2))
    w.part = "light"                                             # the light comes down in blades
    for k in range(7):
        z = -560 + 170.0 * k
        a = np.array([-100 * math.sin(6 * z / 1130), math.sqrt(1090.0 ** 2 - z * z), z])
        for e in (-1, 0, 1):
            b = a - UP * (380 + 60 * math.sin(k)) + X * (250 * e + 60)
            for t in np.linspace(0.12, 1, 7):
                c = a + (b - a) * t
                if np.linalg.norm(c) > 590:
                    w.plate(c, W.unit(Z + X * 0.4), W.unit(b - a), (9 + 13 * t, 6, 36), GOLD)


def counters(w):
    """Two people get in with a slate, very quietly."""
    w.part = "people"
    for x, z, coat, e in ((-560.0, 520.0, RUBY, 1), (580.0, 500.0, GOLD, -1)):
        c = np.array([x, 150.0 - 60 * e, z])
        ahead = W.unit(X * e * 0.8 - Z * 0.2 - UP * 0.25)
        up = W.unit(UP - ahead * (UP @ ahead))
        p, f, u, s = loose(c, up, ahead)
        limb(w, [p(-60, 0), p(48, 0)], 32, coat, 34)
        ball(w, p(82, 12), 27, u, JADE if coat != JADE else GOLD, 20, 10)
        w.plate(p(107, 13), f, u, (44, 12, 25), W.BLUE)
        limb(w, [p(-14, 42), p(-84, 40)], 19, W.BLUE, 28)        # the tank on the back
        for g in (-1, 1):
            limb(w, [p(-66, -4, 16 * g), p(-130, -16 * g, 20 * g), p(-190, 6 * g, 22 * g)], 15, coat, 32)
            for q in range(3):
                w.plate(p(-212 - 25 * q, 8 * g, 24 * g), u, f, (34 + 11 * q, 9, 23), JADE)
        limb(w, [p(40, -20, 20), p(88, -52, 14), p(120, -44, 0)], 10, coat, 25)
        w.plate(p(142, -40, 0), W.unit(f * -0.6 + u * 0.8), s, (80, 10, 66), W.BLUE)
        for q in range(3):
            w.plate(p(136 + 9 * (q - 1), -28 + 7 * (q - 1), 0), W.unit(f * -0.6 + u * 0.8), s, (8, 6, 48), RUBY if coat != RUBY else JADE)
        for q in range(6):
            b = p(70 + 5 * math.sin(3 * q), 60 + 48 * q, 10 * math.cos(2 * q))
            w.ring(b, Z, 9 + 2.2 * q, 8, 7, 7, W.BLUE, face="axis")


def ninety_one(w):
    """It likes to be counted twice."""
    s = np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.62 * e, 0.22, ((28, W.BLUE, 32), (68, GOLD, 32), (98, RUBY, 22)), lift=492)
    c, n = spot(FACE, 0, -0.20, 486)
    w.ring(c, n, 40, 34, 26, 11, RUBY, face="axis")
    w.ring(c, n, 76, 28, 18, 16, GOLD, face="axis")
    w.part = "fin"
    for q in range(9):                                           # the one along the top
        d = W.unit(FACE * (0.55 - 0.15 * q) + UP)
        h = 60 + 95 * math.sin(math.pi * (q + 1) / 11)
        w.rod([d * 462, d * 462 + W.unit(d - FACE * 0.55) * h], 38, 18, 52, RUBY if q % 2 else GOLD, normal=X)
    for e in (-1, 1):
        for q in range(7):
            a = W.unit(s * e + UP * (0.42 - 0.17 * q) - FACE * 0.25)
            b = W.unit(s * e * math.cos(0.5 - 0.20 * q) + UP * math.sin(0.5 - 0.20 * q) - FACE * 0.2)
            w.rod([a * 462, a * 462 + b * (190 - 9 * abs(q - 3) ** 1.5)], 46, 14, 48, GOLD if q % 2 else RUBY, normal=FACE, taper=lambda t: 0.7 + 0.5 * t)
    w.part = "tail"
    for q in range(-4, 5):
        a = W.unit(-FACE + UP * 0.22 * q)
        w.rod([a * 462, a * (700 - 8 * q * q)], 60, 16, 56, RUBY if q % 2 else GOLD, normal=X, taper=lambda t: 0.7 + 0.6 * t)


def scales(d):
    if d @ FACE > 0.72:
        return None
    r = int(math.acos(max(-1.0, min(1.0, d @ FACE))) / 0.155)
    return JADE if r % 2 else None


def warden(w):
    """There is a fence round it."""
    w.part = "warden"
    for e in (-1, 1):
        for k in range(8):
            z = -620 + 165.0 * k
            c = W.unit(np.array([e * 350.0 - 90 * math.sin(6 * z / 1130), 1000.0, z])) * 1080
            u = -W.unit(c)
            w.rod([c, c + u * 74], 14, 14, 37, RUBY, normal=X)


def build(w):
    ninety_one(w)
    counters(w)
    shoal(w)
    shelf(w)
    warden(w)
    rock(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, scales)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "fin", "tail", "people", "fish", "weed", "warden", "light")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waterhole", "membrane": "Cactusrow", "cytoplasm": ("Saltroad", "streams"), "sky": "Sentries"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Seahorse", "element": "Mass", "count": 2},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Starfish", "element": "Space", "count": 3},
]
HIVES = []
