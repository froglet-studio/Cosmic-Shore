"""A stone mine under a city, that has had mushrooms put in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "citycamefrom"
SEED = 3593
NAME = "That Is Where the City Went From"
DESCRIPTION = "Somebody wanted a cathedral. So they came down here with a saw and cut one out, one block at a time, and took it up the ladder. Then somebody wanted a bridge. They took out a palace, and an opera, and nine hundred houses with grey roofs, and they left just enough in between to hold it all up. They did not measure that. They had a feeling. And when they had finished there was a city on the top, and underneath there was a hole of the same size. It is dark and it is always the same, not cold and not warm. Mushrooms like that. A man comes down on his bicycle with a lamp and picks them for the restaurants that are standing on his roof. The core is the big one. He goes round it. He has not said anything to the restaurants."
ORIGIN = {
    "maker": "a city with good taste",
    "today": "for everything that has been put up there is a hole somewhere",
    "needs": "fat square pillars that hold up a flat roof, long humped beds with hundreds of white and coloured mushrooms on them, and a wall with the shape of a cathedral and a dome and a tower cut out of it",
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


def shroom(w, foot, k, team, stem=1.0):
    """Mushrooms like that."""
    w.part = "stem"
    w.ring(foot + UP * 17 * k * stem, UP, 9 * k, 34 * k * stem, 7, 5, W.BLUE, fill=0.9)
    w.part = "cap"
    top = foot + UP * 34 * k * stem
    w.ring(top + UP * 8 * k, UP, 25 * k, 20 * k, 9, 8, team, fill=0.92)
    w.plate(top + UP * 23 * k, UP, X, (33 * k, 9, 33 * k), team)


def beds(w):
    """He picks them for the restaurants."""
    r = np.random.default_rng(14)
    for ix, x in enumerate((-820, -590, -360, -130, 130, 360, 590, 820)):
        for iz in range(-10, 9):
            z = iz * 84.0
            c = np.array([x, -560.0, z])
            if np.linalg.norm(c) > 1080 or W.unit(c) @ Z > 0.80:
                continue
            if min(math.hypot(x - a, z - b) for a, b in PILLARS) < 150:
                continue
            w.part = "bed"
            for a in (-1.0, 0.0, 1.0):
                o = UP * math.cos(a) + X * math.sin(a)
                w.plate(c + o * 62 * (1.0 if a else 0.92), o, Z, (56, 14, 79), W.BLUE)
            for j in range(3):
                a = r.uniform(-0.75, 0.75)
                o = UP * math.cos(a) + X * math.sin(a)
                shroom(w, c + o * 68 + Z * (j - 1) * 28 + X * 14 * (j % 2), r.uniform(0.62, 1.05), (GOLD, RUBY, JADE)[(ix + (iz > 0)) % 3])


PILLARS = ((-700, -330), (700, -330), (-475, -720), (475, -720), (-740, 330), (740, 330), (0, -900))


def pillars(w):
    """Just enough in between to hold it all up."""
    for n, (x, z) in enumerate(PILLARS):
        for i in range(13):
            y = -500 + 82.0 * i
            half = 66 + 30 * abs((y + 40) / 520.0) ** 3
            if math.hypot(math.hypot(x, z) + 60, y) > 1120:
                continue
            for a, b in ((X, Z), (Z, X), (-X, Z), (-Z, X)):
                for e in (-1, 1):
                    w.part = "pillar"
                    w.plate(np.array([x, y, z]) + a * half + b * e * half * 0.49, a, b, (76, 16, half * 0.88), RUBY if i == 6 and e > 0 else W.BLUE)


def gone(w):
    """A hole of the same size."""
    w.part = "hole"
    line_ = [(-1.20, -0.16), (-1.20, 0.10), (-1.08, 0.10), (-1.02, 0.44), (-0.96, 0.10), (-0.86, 0.10), (-0.86, -0.02), (-0.66, -0.02), (-0.64, 0.12), (-0.58, 0.24), (-0.50, 0.12), (-0.48, 0.00), (0.46, 0.00), (0.48, 0.30), (0.56, 0.42), (0.64, 0.30), (0.66, 0.16), (0.76, 0.16), (0.78, 0.30), (0.86, 0.42), (0.94, 0.30), (0.96, -0.02), (1.20, -0.02), (1.20, -0.16)]
    pts = []
    for (x0, y0), (x1, y1) in zip(line_, line_[1:]):
        for t in np.linspace(0, 1, 5)[:-1]:
            d = W.unit(np.array([(x0 + (x1 - x0) * t) * -1.0, (y0 + (y1 - y0) * t) * 1.15 + 0.10, -0.72]))
            pts.append(d * 1080)
    w.rod(pts, 30, 34, 52, RUBY, normal=lambda q: W.unit(q))
    for x, y, rr, team in ((-0.94, -0.02, 58, JADE), (0.71, 0.04, 50, JADE)):
        d = W.unit(np.array([-x, y * 1.15 + 0.10, -0.72]))
        for j in (0.45, 1.0):
            w.ring(d * 1076, d, rr * j, 18, 22, 14, team, face="axis")


def man(w):
    """On his bicycle, with a lamp."""
    c = np.array([-300.0, -610, 640])
    f = W.unit(X * 0.95 + Z * 0.25)
    p, f, u, s = loose(c, UP, f)
    w.part = "bicycle"
    for a in (-86, 86):
        w.ring(p(a, 58), s, 52, 13, 12, 18, JADE, fill=0.90)
        w.ring(p(a, 58), s, 9, 13, 12, 5, JADE)
    for a, b in ((p(-78, 66), p(-30, 118)), (p(-20, 114), p(56, 118)), (p(60, 112), p(82, 72)), (p(-70, 54), p(-6, 48)), (p(4, 54), p(52, 108))):
        w.rod([a, b], 12, 12, 34, JADE, normal=s)
    w.part = "man"
    limb(w, [p(-34, 134), p(-22, 176), p(0, 214)], 23, RUBY, 24)
    ball(w, p(12, 250), 23, u, GOLD, 19, 9)
    w.plate(p(16, 277), u, f, (50, 9, 60), RUBY)
    for e in (-1, 1):
        limb(w, [p(-4, 204, 24 * e), p(34, 176, 28 * e), p(62, 146, 24 * e)], 9, RUBY, 24)
        limb(w, [p(-30, 132, 15 * e), p(14, 108 + 10 * e, 18 * e), p(0, 52 + 18 * e, 18 * e)], 11, W.BLUE, 26)
    w.part = "lamp"
    ball(w, p(92, 136), 17, u, GOLD, 14, 9)
    for j in range(-2, 3):
        w.rod([p(120, 134 + 7 * j, 5 * j), p(238, 118 + 24 * j, 16 * j)], 12, 9, 42, GOLD, normal=u)


def build(w):
    man(w)
    gone(w)
    w.part = "gill"                                             # the big one
    for k in range(52):
        f = math.tau * k / 52
        o = X * math.cos(f) + Z * math.sin(f)
        for t0, t1 in ((-0.62, -0.36), (-0.32, -0.08)):
            w.rod([(o * math.cos(t0) + UP * math.sin(t0)) * 478, (o * math.cos(t1) + UP * math.sin(t1)) * 484], 38, 14, 62, RUBY if k % 3 == 0 else W.BLUE, normal=np.cross(UP, o))
    w.part = "brim"
    w.ring(UP * 12, UP, 512, 44, 40, 58, GOLD)
    w.part = "spot"
    for x, y, g in ((-0.50, 0.42, 0.17), (0.42, 0.50, 0.20), (-0.02, 0.78, 0.13), (0.86, 0.30, 0.13), (-0.98, 0.52, 0.13), (0.02, 0.26, 0.09), (2.2, 0.5, 0.2), (3.4, 0.4, 0.17), (-2.1, 0.45, 0.2)):
        c, o = spot(FACE, x, y, 470)
        a, b = W.tangent_pair(o)
        for h, m in ((0.38, 6), (0.92, 13)):
            for k in range(m):
                q = a * math.cos(math.tau * k / m) + b * math.sin(math.tau * k / m)
                e = W.unit(o + q * g * h)
                w.plate(e * 472, e, q, (math.tau * g * h * 472 / m * 0.86, 16, g * 472 * 0.44), GOLD)
    pillars(w)
    beds(w)
    w.part = "roof"
    for ix in range(-12, 13):
        for iz in range(-12, 10):
            c = np.array([ix * 90.0, 590.0, iz * 90.0])
            if np.linalg.norm(c) < 1110 and W.unit(c) @ Z < 0.80:
                w.plate(c, UP, X, (85, 18, 85), W.BLUE)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 10):
            c = np.array([ix * 90.0, -640.0, iz * 90.0])
            if np.linalg.norm(c) < 1110 and W.unit(c) @ Z < 0.80:
                w.plate(c, UP, X, (85, 14, 85), W.BLUE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.60, hi=0.54, base=1128, tall=84, wide=128)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "bicycle", "lamp", "spot", "brim", "gill", "hole", "cap", "stem", "bed", "pillar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "CityLights", "cytoplasm": ("Understorey", "even"), "sky": "Murk"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
