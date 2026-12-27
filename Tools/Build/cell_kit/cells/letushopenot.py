"""A long way inside a mountain, on an island where there are no trees."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, line

KEY = "letushopenot"
SEED = 4007
NAME = "Let Us Hope Not"
DESCRIPTION = "It is all in here. There are beans, and barley, and a hundred and fifty thousand kinds of rice, and there is a sort of apple that only one man ever liked. They are in little silver packets, and the packets are in boxes, and the boxes are on a shelf, and it is very cold on purpose. Every country has got a shelf. Some of the countries are not talking to each other, and their boxes are next to each other, and there has not been any trouble. Nobody is meant to need it. That is the idea. Somebody comes three times a year and opens the door, and puts something in, and says well, let us hope not, and shuts it. There is a bear outside. The core is a bean. Nobody has told it about in case. It has got one eye open already."
ORIGIN = {
    "maker": "a mountain full of beans, and somebody who thinks ahead",
    "today": "if you put one by then there will be one",
    "needs": "a store inside a frozen mountain, with rings of shelves full of coloured boxes going all the way round, every country with its own colours, a long tunnel at the back with lamps in it and a tall bright door, frost hanging from the roof, a ladder on wheels, somebody in a very big coat with a box, a bear looking in, seeds in the air, and one bean that has begun to come up",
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


GROUND = -520.0


def shelves(w):
    """Every country has got a shelf."""
    r = np.random.default_rng(16)
    for j in range(8):
        y = -430 + 142 * j
        R = math.sqrt(1050.0 ** 2 - y * y)
        n = int(math.tau * R / 74)
        for k in range(n):
            a = math.tau * k / n
            o = X * math.cos(a) + Z * math.sin(a)
            if o @ Z > 0.76 or (o @ -Z > 0.945 and y < 330):
                continue
            c = o * R + UP * y
            s = np.cross(UP, o)
            if k % 2 == 0:
                w.part = "shelf"
                w.plate(c - UP * 62 + s * 37, UP, o, (143, 12, 92), W.BLUE)
            if k % 12 == 0:
                w.part = "upright"
                w.plate(c - s * 37 - o * 26 + UP * 2, s, UP, (30, 14, 104), GOLD)
                continue
            land_ = (k // 12 + 3 * j) % 7
            a1, a2 = ((RUBY, W.BLUE), (GOLD, JADE), (JADE, JADE), (RUBY, GOLD), (W.BLUE, JADE), (GOLD, GOLD), (JADE, RUBY))[land_]
            if r.random() < 0.13:
                continue
            w.part = "box"
            high = 58 + 34 * (r.random() < 0.6)
            w.plate(c + UP * (high / 2 - 54), o, UP, (62, 62, high), a1)
            w.part = "tag"
            w.plate(c + UP * (high / 2 - 54) - o * 37, o, UP, (28, 9, 24), a2 if a2 != a1 else W.BLUE)


def tunnel(w):
    """Somebody comes three times a year and opens the door."""
    w.part = "tunnel"
    for j in range(5):
        z = -780.0 - 70 * j
        big = 270 - 16 * j
        for k in range(15):
            b = -0.35 + (math.pi + 0.70) * k / 14
            c = np.array([big * math.cos(b), -190 + big * 1.12 * math.sin(b), z])
            if np.linalg.norm(c) < 1118:
                w.plate(c, W.unit(np.array([math.cos(b), math.sin(b), 0])), Z, (58, 24, 60), RUBY if j % 2 == 0 else W.BLUE)
    w.part = "door"
    for x in (-1, 1):
        for q in range(5):
            w.plate(np.array([x * 47.0, -385 + 88 * q, -1085.0]), Z, UP, (84, 20, 82), GOLD)
    w.part = "lampline"
    for j in range(4):
        w.plate(np.array([0, 78.0 - 14 * j, -815.0 - 70 * j]), UP, Z, (70, 16, 30), GOLD)


def bear(w):
    """There is a bear outside."""
    k = 2.1
    p0, f, u, s = loose(np.array([255.0, GROUND + 6, -760.0]), UP, W.unit(np.array([0.25, 0, 1.0])))
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "bear"
    limb(w, [p(-50, 56), p(-18, 60), p(22, 58)], 33 * k, W.BLUE, 24 * k)
    ball(w, p(56, 78), 22 * k, u, W.BLUE, 15 * k, 11)
    w.rod([p(74, 72), p(90, 68)], 22 * k, 17 * k, 16 * k, W.BLUE, normal=u)
    for e in (-1, 1):
        w.ring(p(50, 98, 17 * e), f, 7 * k, 8 * k, 7 * k, 6, JADE)
        w.plate(p(75, 86, 10 * e), f, u, (6 * k, 8 * k, 6 * k), RUBY)
        for a in (-42, 26):
            limb(w, [p(a, 34, 19 * e), p(a + 3, 5, 20 * e)], 12 * k, W.BLUE, 16 * k)
    w.plate(p(99, 70), f, u, (10 * k, 8 * k, 9 * k), RUBY)


def keeper(w):
    """And says well, let us hope not."""
    foot = np.array([-560.0, GROUND, 420.0])
    k = 2.2
    fwd = W.unit(np.array([0.7, 0, 0.55]))
    person(w, foot, UP, fwd, RUBY, legs=JADE, k=k, arms=((0.95, -0.2), (0.95, -0.2)))
    p0, f, u, s = loose(foot, UP, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "hood"
    w.ring(p(0, 85), W.unit(f + u * 0.2), 19 * k, 14 * k, 7 * k, 12, GOLD)
    w.part = "held"
    w.plate(p(52, 56), u, f, (40 * k, 26 * k, 28 * k), GOLD)
    w.plate(p(52, 71), u, f, (12 * k, 5 * k, 29 * k), JADE)
    w.part = "ladder"                                                # on wheels
    a, b = np.array([700.0, GROUND + 20, 330.0]), np.array([880.0, 300.0, 200.0])
    t = W.unit(np.cross(b - a, UP))
    n = W.unit(np.cross(t, b - a))
    for e in (-1, 1):
        w.rod([a + t * 52 * e, b + t * 52 * e], 20, 16, 82, GOLD, normal=n)
        w.ring(a + t * 52 * e - UP * 6, t, 20, 14, 13, 8, RUBY)
    for q in np.linspace(0.08, 0.95, 11):
        w.plate(a + (b - a) * q, n, t, (17, 14, 82), GOLD)


def frost(w):
    """It is very cold on purpose."""
    w.part = "frost"
    r = np.random.default_rng(5)
    for d in W.fibonacci(420):
        if d[1] < 0.72 or d @ Z > 0.8:
            continue
        long = r.uniform(60, 220)
        c = d * 1100
        w.rod([c, c - UP * long], 24, 20, 58, JADE if r.random() < 0.4 else W.BLUE, normal=X, taper=lambda t: 1.15 - 0.85 * t)
    w.part = "seed"
    for q in range(24):
        a = 0.35 + 0.55 * q
        c = np.array([math.cos(a) * 690, 330 * math.sin(1.9 * q), math.sin(a) * 690])
        if c[2] > 400 or abs(c[0]) < 300 and c[2] < 0:
            continue
        d = W.unit(np.array([math.sin(3 * q), math.cos(2 * q), 0.4]))
        if q % 3 == 0:                                               # one with wings
            for e in (-1, 1):
                w.rod([c, c + W.unit(d + np.cross(d, Z) * 0.8 * e) * 80], 30, 9, 40, GOLD, normal=Z, taper=lambda t: 0.6 + 0.6 * t)
            ball(w, c, 17, d, RUBY, 15, 7)
        else:
            w.rod([c - d * 30, c, c + d * 30], 30, 22, 22, (JADE, RUBY)[q % 2], normal=np.cross(d, Z), taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * min(0.95, t + 0.1)))


def bean(w):
    """It has got one eye open already."""
    s = np.cross(UP, FACE)
    w.part = "coat"
    r = np.random.default_rng(3)
    for d in W.fibonacci(1150):
        x, y = float(d @ s), float(d @ UP)
        if d @ FACE < -0.1 or y > 0.60:
            continue
        v = math.sin(4.2 * x + 2.0 * math.sin(3 * y)) + math.sin(5.1 * y - 1.7 * x + 0.6)
        if v > 0.75 and math.hypot(x - 0.25, y - 0.12) > 0.27:
            w.plate(d * 482, d, UP, (39, 18, 39), RUBY)
    stare(w, FACE, UP, 0.25, 0.12, [(18, RUBY, 34), (50, GOLD, 26)])
    w.part = "shut"
    arc(w, FACE, UP, [(-0.36, 0.13), (-0.30, 0.09), (-0.20, 0.09), (-0.14, 0.13)], 20, 18, RUBY, lift=488)
    arc(w, FACE, UP, [(-0.10, -0.14), (0.0, -0.18), (0.10, -0.16)], 18, 18, RUBY, lift=488)
    w.part = "shoot"
    a = UP * 470 + s * 60
    pts = [a, a + UP * 90 + s * 20, a + UP * 170 - s * 30, a + UP * 230 - s * 110]
    limb(w, pts, 26, JADE, 34)
    for e, g in ((-1, UP * 0.5 - s), (1, UP + s * 0.7)):
        t = pts[-1]
        d = W.unit(g)
        n = W.unit(np.cross(d, X) + FACE)
        w.rod([t + d * 14, t + d * 80, t + d * 150, t + d * 205], 92, 15, 36, JADE, normal=n, taper=lambda t: 0.35 + 0.95 * math.sin(math.pi * min(0.93, t + 0.10)))
    w.part = "root"
    for q, (x, z) in enumerate(((0, 0.5), (0.45, -0.1), (-0.4, 0.1))):
        d = -UP + X * x + Z * z
        p = W.unit(d) * 485
        w.rod([p, p + W.unit(d) * 60 + X * 20 * (1 if q % 2 else -1), p + W.unit(d) * 130 - X * 10], 24, 22, 40, GOLD, normal=Z, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    bean(w)
    keeper(w)
    bear(w)
    tunnel(w)
    shelves(w)
    frost(w)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            c = np.array([ix * 86.0, GROUND - 14, iz * 86.0])
            if 560 < np.linalg.norm(c) < 1108:
                w.plate(c, UP, X, (80, 16, 80), W.BLUE if (ix + iz) % 9 else JADE)
    w.part = "ice"
    skin(w, lambda d: W.BLUE, count=2300, size=(86, 18, 90), hole=lambda d: d @ Z > 0.80 or (d @ -Z > 0.955), rough=0.12, base=1148)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "shut", "shoot", "root", "coat", "held", "hood", "bear", "door", "lampline", "ladder", "seed", "box", "tag", "upright", "tunnel", "frost")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Honeycomb", "cytoplasm": ("Notgoneyet", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
