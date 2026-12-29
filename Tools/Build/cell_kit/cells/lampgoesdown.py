"""The inside of a volcano that emptied itself out, with some people being let down into it in a window cleaner's basket."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lampgoesdown"
SEED = 3307
NAME = "It Forgot to Go Off"
DESCRIPTION = "It is the only one. They usually fill themselves in, or fall in, or go off. This one had its fire, and the fire went, out of the bottom, like a bath, and it left the bath. You go in at the top. There is a hole about as big as a kitchen, and there is a basket that was made for cleaning windows, and it goes down on a wire for six minutes. They tell you not to put your elbow out. It gets wider, and then it gets ever so much wider, and there are colours. It is red where it was burnt, and yellow, and there is a green, and there is a purple that they have not got a name for. It has been painted by something four thousand years ago that did not have a brush and was in a terrible temper. A lady in the basket said it was pretty. It has never been called that. You could see it thinking."
ORIGIN = {
    "maker": "a very angry hill, and a wire",
    "today": "a place can be quite different once it has stopped shouting",
    "needs": "a great bottle shape with a narrow neck of light at the top and streaked walls, broad flames of colour running up them, a basket of people on three long wires, and a heap of boulders at the bottom",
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

rng = np.random.default_rng(19)


def wide(y):
    """How wide the bottle is at a height."""
    t = (y + 900) / 2000
    r = 1080 * max(0.0, math.sin(math.pi * min(1, t * 0.86 + 0.18))) ** 0.8
    return min(max(150, r), math.sqrt(max(1, 1135 ** 2 - y * y)))


def bottle(w):
    """It was in a terrible temper."""
    w.part = "burnt"
    for j in range(31):
        y = -880 + 63 * j
        r = wide(y)
        n = max(9, int(math.tau * r / 62))
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * y
            if W.unit(p) @ Z > 0.80 or np.linalg.norm(p) < 480:
                continue
            lick = 0.55 * math.sin(5 * f + 0.9 * math.sin(y / 190)) + 0.35 * math.sin(11 * f + y / 240) + 0.25 * math.sin(3 * f + 2) - (y + 100) / 900
            team = GOLD if 0.52 < lick < 0.86 else RUBY if 0.12 < lick <= 0.52 else JADE if -0.36 < lick < -0.20 else W.BLUE
            slope = (wide(y + 40) - wide(y - 40)) / 80
            nrm = W.unit(-o + UP * slope)
            w.plate(p + o * (14 if team == W.BLUE else 0) * min(1, r / 900), W.unit(nrm + 0.10 * rng.normal(0, 1, 3)), UP - o * -slope, (math.tau * r / n * 0.94, 17, 60), team)


def basket(w):
    """Made for cleaning windows."""
    c = np.array([-560.0, 190.0, 430.0])
    w.part = "basket"
    for a in range(-5, 6):
        for b in (-1, 0, 1):
            w.plate(c + X * 30 * a + Z * 32 * b, UP, X, (30, 10, 28), GOLD)
    for e in (-1, 1):
        for y in (28, 62):
            for a in range(-5, 6):
                w.plate(c + X * 30 * a + Z * 50 * e + UP * y, Z, X, (9 if y > 40 else 22, 8, 28), RUBY if y > 40 else GOLD)
        for b in (-1, 0, 1):
            w.plate(c + X * 168 * e + Z * 32 * b + UP * 44, X, UP, (28, 8, 48), RUBY)
    w.part = "wire"
    for e in (-1, 1):
        a, b = c + X * 160 * e + UP * 70, np.array([30.0 * e, 1090.0, 40.0])
        w.rod([a + (b - a) * t for t in np.linspace(0, 1, 20)], 8, 8, 44, GOLD, normal=Z)
    w.part = "visitor"
    for i, (x, coat, k) in enumerate(((-105, JADE, 1.35), (-35, RUBY, 1.25), (45, JADE, 1.4), (112, GOLD, 1.3))):
        person(w, c + X * x + UP * 6, UP, W.unit(Z + X * 0.3 * (-1) ** i), coat, W.BLUE, k, arms=((0.8, 0.9 if i == 1 else -0.3), (0.7, -0.3)))
    w.part = "day"
    for j in range(5):
        w.ring(UP * (1112 - 30 * j), UP, 128 + 7 * j, 24, 10, 20, JADE if j % 2 else GOLD, fill=0.92)
    for k in range(11):
        f = math.tau * k / 11
        o = X * math.cos(f) + Z * math.sin(f)
        for j in range(6):
            w.plate(UP * (960 - 78 * j) + o * (62 + 8 * j), o, UP, (9, 6, 66), JADE)


def heap(w):
    w.part = "boulder"
    for i in range(150):
        f, r = rng.uniform(0, math.tau), 930 * math.sqrt(rng.uniform(0.12, 1))
        o = X * math.cos(f) + Z * math.sin(f)
        y = -850 + 300 * (1 - r / 930) + 40 * rng.random()
        size = rng.uniform(34, 78)
        p = o * r + UP * y
        if not 560 < np.linalg.norm(p) < 1080 or W.unit(p) @ Z > 0.76:
            continue
        for q in W.fibonacci(16):
            w.plate(p + q * size * np.array([1, 0.8, 1]), q, line(q, i), (size * 0.72, 12, size * 0.72), (W.BLUE, W.BLUE, RUBY, W.BLUE, JADE)[i % 5])


def build(w):
    basket(w)
    bottle(w)
    heap(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if 0.10 < 0.5 * math.sin(5 * math.atan2(d[2], d[0])) + 0.3 * math.sin(11 * math.atan2(d[2], d[0])) - d[1] < 0.42 else RUBY if 0.42 <= 0.5 * math.sin(5 * math.atan2(d[2], d[0])) + 0.3 * math.sin(11 * math.atan2(d[2], d[0])) - d[1] < 0.95 else JADE if d[1] > 0.88 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        y = (-330.0, 160.0)[k % 2]
        if o @ Z < 0.72:
            w.sow(o * (wide(y) - 40) + UP * y, -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "visitor", "basket", "wire", "day")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Fangs", "cytoplasm": ("Kindling", "streams"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Cinder", "element": "Mass", "count": 3},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Gecko", "element": "Mass", "count": 3},
]
HIVES = []
