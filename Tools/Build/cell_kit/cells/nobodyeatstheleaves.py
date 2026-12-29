"""The inside of an ants' nest, where eight million of them keep a garden."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodyeatstheleaves"
SEED = 4219
NAME = "Nobody Eats the Leaves"
DESCRIPTION = "Everybody thinks that they eat the leaves. They do not. They cannot stand leaves. They cut them up and carry them home, a mile, over their heads, like people with sails, and they chew them into a paste, and they spread it out, and on the paste they grow a sort of a cauliflower. That is what they eat. It is the same cauliflower that their mothers had, and it has been going for fifty million years. There are rooms and rooms of it down here, all round, each with one door. There are some who only weed. There are very small ones who ride home on top of the leaf, to look out for flies. There is a rubbish heap, and the old ones work there, and nobody asks them about it. The core is the garden. An ant has just come in with a bit that is not a leaf. It is a rose petal. She knows. She only thought that it would look nice."
ORIGIN = {
    "maker": "some leaves, some spit and fifty million years",
    "today": "if you do not like the leaves then you can grow something on them",
    "needs": "the inside of a hill of red earth cut open, full of round chambers like bubbles each with a pale puffy garden in it, joined by tunnels, long lines of red ants on the walls and across bridges carrying green pieces of leaf like sails, tiny ants riding on top of the leaves, big headed soldiers at the doors, a queen in a room of her own, a dark heap of rubbish, one ant carrying a gold petal, and a great pale knobbly garden in the middle",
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


def ant(w, c, f, u, k, t=RUBY, load=None, rider=False, soldier=False):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    c = c + u * 30 * k
    w.part = "ant"
    for x, big in ((-46, 25), (-27, 27)):
        w.ring(c + f * x * k + u * 3 * k, f, big * k, 20 * k, 13 * k, 8, t)
    w.rod([c - f * 14 * k, c + f * 22 * k], 21 * k, 21 * k, 19 * k, t, normal=u)
    h = 1.6 if soldier else 1.0
    w.ring(c + f * (40 + 6 * (h - 1)) * k + u * 4 * k, f, 21 * h * k, 26 * h * k, 14 * k, 8, t)
    w.plate(c + f * (56 + 16 * (h - 1)) * k + u * 4 * k, f, s, (26 * h * k, 10, 26 * h * k), t)
    w.part = "antleg"
    for e in (-1, 1):
        for q in (-1, 0, 1):
            p = c + f * (4 + 13 * q) * k + s * 10 * k * e
            w.rod([p, p + s * 34 * k * e + f * 16 * q * k + u * 16 * k, p + s * 58 * k * e + f * 30 * q * k - u * 28 * k], 6 * k, 6 * k, 30 * k, t, normal=f)
        w.rod([c + f * 58 * h * k + s * 10 * k * e + u * 12 * k, c + f * 86 * h * k + s * 28 * k * e + u * 30 * k], 5 * k, 5 * k, 20 * k, GOLD, normal=u)
        w.rod([c + f * 62 * h * k + s * 13 * h * k * e, c + f * 82 * h * k + s * 4 * k * e], 9 * h * k, 7 * k, 22 * k, GOLD, normal=u)
    if load is not None:                                             # over their heads, like people with sails
        w.part = "sail" if load != GOLD else "petal"
        b = c + u * 62 * k + f * 20 * k
        for x, y, a, b_ in ((-20, 0, 38, 44), (20, 4, 38, 50), (-22, 44, 34, 38), (16, 50, 40, 38), (0, 84, 40, 26)):
            w.plate(b + f * x * 1.15 * k + u * y * k, s, u, (a * 1.1 * k, 7, b_ * k), load)
        if rider:
            w.part = "rider"
            r = b + u * 108 * k
            w.ring(r, f, 11 * k, 16 * k, 8, 6, RUBY)
            w.plate(r + f * 17 * k, f, u, (15 * k, 12 * k, 15 * k), GOLD)


def garden(w, c, R, up, n, seed, a=W.BLUE, b=JADE, side=None):
    """A sort of a cauliflower."""
    r = np.random.default_rng(seed)
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        g = 2.39996 * i
        t1, t2 = W.tangent_pair(up)
        d = up * y + (t1 * math.cos(g) + t2 * math.sin(g)) * math.sqrt(1 - y * y)
        if y < -0.45 or (side is not None and d @ side > 0.94):
            continue
        big = R * r.uniform(0.36, 0.50)
        w.ring(c + d * R * r.uniform(0.86, 1.02), d, big * 0.62, big * 0.8, big * 0.5, 6, a if i % 5 else b)
        w.plate(c + d * (R + big * 0.50), d, W.tangent_pair(d)[0], (big * 0.66, big * 0.3, big * 0.66), a if i % 5 else GOLD)


def middle(w):
    """The core is the garden."""
    w.part = "garden"
    m = 128
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        big = 33 + 14 * math.sin(4.1 * i) ** 2
        t = (JADE, GOLD, W.BLUE, JADE, RUBY)[int(2.5 + 2.4 * math.sin(3 * g / 2.39996 * 0.21 + 3 * y))]
        w.ring(d * 494, d, big, 26, 24, 7, t)
        w.ring(d * 520, d, big * 0.62, 24, 18, 5, t)
        w.plate(d * 540, d, W.tangent_pair(d)[0], (big * 0.72, 14, big * 0.72), t if t != W.BLUE else GOLD)
    w.part = "paste"
    for i in range(300):
        y = 1 - 2 * (i + 0.5) / 300
        g = 2.39996 * i + 1.2
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        w.plate(d * 472, d, W.tangent_pair(d)[0], (44, 12, 44), JADE if i % 3 else W.BLUE)


ROOMS = []
for _i in range(40):
    _y = 1 - 2 * (_i + 0.5) / 40
    _g = 2.39996 * _i + 0.5
    _d = np.array([math.sqrt(1 - _y * _y) * math.cos(_g), _y, math.sqrt(1 - _y * _y) * math.sin(_g)])
    if _d @ Z < 0.86:
        ROOMS.append(_d)


def rooms(w):
    """Rooms and rooms of it, all round, each with one door."""
    for i, d in enumerate(ROOMS):
        c = d * 1062
        up = W.unit(UP - d * (UP @ d)) if abs(d[1]) < 0.96 else X
        w.part = "door"
        for q, (big, back, t) in enumerate(((150, -20, RUBY), (136, 14, GOLD), (128, 48, RUBY))):
            w.ring(c + d * back, d, big, 34, 26, 16, t)
        kind = i % 8
        if kind == 5:                                                # and nobody asks them about it
            w.part = "rubbish"
            for q in range(22):
                g, m = 2.39996 * q, 20 * math.sqrt(q)
                t1 = np.cross(up, d)
                w.plate(c + d * 40 + t1 * m * math.cos(g) + up * m * math.sin(g) - d * (70 - 0.6 * m), W.unit(-d + t1 * math.cos(2.0 * q)), up, (30, 14, 26), (GOLD, RUBY, W.BLUE)[q % 3])
        elif kind == 2:
            w.part = "egg"
            for q in range(9):
                g, m = 2.39996 * q, 31 * math.sqrt(q)
                t1 = np.cross(up, d)
                ball(w, c + d * 26 + t1 * m * math.cos(g) + up * m * math.sin(g), 24, up, GOLD if q % 4 else JADE, 24, 8, tall=1.35)
        else:
            w.part = "garden"
            garden(w, c + d * 44, 84, -d, 15, i, b=JADE if i % 2 else GOLD)
        if i % 4 == 1:
            t1 = np.cross(up, d)
            ant(w, c + t1 * 176 - d * 16, -d * 0.2 + up * (1 if i % 2 else -1), -d, 0.95, soldier=True)


def lines(w):
    """A mile, over their heads."""
    k = 0
    for j, (axis, tilt, a0, a1, n) in enumerate((((0.25, 1, 0.1), 0.05, 2.0, 7.6, 19), ((-0.5, 0.8, 0.3), 0.36, 2.3, 7.0, 13), ((0.6, 0.75, -0.1), -0.40, 2.1, 7.2, 13))):
        ax = W.unit(np.array(axis, float))
        e1 = W.unit(np.cross(ax, Z))
        e2 = np.cross(ax, e1)
        def path(t):
            g = a0 + (a1 - a0) * t
            d = W.unit(e1 * math.cos(g) + e2 * math.sin(g) + ax * (tilt + 0.10 * math.sin(5 * g)))
            return d * (870 + 26 * math.sin(3 * g + j))
        T = np.linspace(0, 1, 90)
        pts = [path(t) for t in T]
        w.part = "road"                                              # an earth bridge from room to room
        run = []
        for p in pts + [None]:
            if p is not None and W.unit(p) @ Z < 0.80:
                run.append(p)
                continue
            if len(run) > 3:
                w.rod(run, 74, 22, 66, GOLD if j == 1 else RUBY if j == 2 else JADE, normal=lambda q: -W.unit(q))
            run = []
        for i in range(n):
            t = (i + 0.5) / n
            p = path(t)
            if W.unit(p) @ Z > 0.76:
                continue
            u = -W.unit(p)
            f = W.unit(path(t + 0.005) - p)
            full = (i + j) % 4 != 3
            special = j == 0 and i == 2
            ant(w, p + u * 14, f if full else -f, u, 1.0, load=(GOLD if special else JADE) if full else None, rider=full and i % 3 == 0)
            k += 1


def queen(w):
    d = W.unit(np.array([0.83, 0.08, 0.10]))
    c, u = d * 985, -d
    f = W.unit(np.cross(UP, d))
    s = np.cross(u, f)
    w.part = "queen"
    for q in range(8):
        big = 62 * math.sin(math.pi * (q + 0.9) / 9.2) + 8
        w.ring(c - f * (20 + 30 * q), f, big, 27, 18, 13, GOLD if q % 2 else RUBY)
    ant(w, c + f * 58 - u * 24, f, u, 1.5)


def build(w):
    middle(w)
    queen(w)
    lines(w)
    rooms(w)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, base=1152, tall=84, wide=112, hole=lambda d: max(d @ q for q in ROOMS) > 0.989)
    w.part = "root"
    r = np.random.default_rng(6)
    for i in range(20):
        a = 2.39996 * i
        d = at(r.uniform(0.75, 1.35), a)
        if d @ Z > 0.7:
            continue
        p = d * 1100
        o = W.unit(np.cross(d, UP))
        w.rod([p, p * 0.93 + o * 40 - UP * 50, p * 0.88 - o * 20 - UP * 130, p * 0.84 + o * 50 - UP * 230], 24, 24, 58, GOLD if i % 3 else JADE, normal=o, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "garden", "paste", "door", "ant", "antleg", "sail", "petal", "rider", "road", "queen", "egg", "rubbish", "root")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Mudflat", "cytoplasm": ("Greenfingers", "clumps"), "sky": "Tissue"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Cockroach", "element": "Space", "count": 4},
]
HIVES = []
