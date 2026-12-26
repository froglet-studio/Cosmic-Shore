"""A candle works, in a cellar, a week before Christmas."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "elevenseconds"
SEED = 4177
NAME = "It Is Only for Eleven Seconds"
DESCRIPTION = "A candle is a piece of string that has been in and out of a hot pot forty times. It comes out, and it drips, and it goes round on the wheel and gets cold, and by the time it has been right round it is ready to go in again. You cannot hurry it. There are church ones, as tall as a man, that will go for a week. There are ones for ships, and ones for reading in bed, and one that has been ordered by a duke, in the shape of the duke. They all hang there going round and round and telling one another what they are going to be for. The core is a cake candle. It is the smallest one that they do. It has stripes. It is only for eleven seconds, and then somebody blows, and that is it. It was a bit quiet about that. Then one of the big church ones leaned over, and told it that it is the only one that anybody ever makes a wish on."
ORIGIN = {
    "maker": "some string, a hot pot and no hurry",
    "today": "if you go in and out forty times then you will be able to see",
    "needs": "the inside of a round brick cellar with great wheels turning overhead and below, each hung all round with rows of candles in every size, copper vats with a hot shine on them, wax dripping down in curtains, tall thick candles standing round the walls with flames on, a rack of coloured ones, bees, a woman pulling a rope to let a wheel down, and a round striped candle in the middle with one small flame",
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


G = -500.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def flame(w, c, k, a=GOLD, b=RUBY):
    w.part = "flame"
    for q, big in enumerate((15, 26, 24, 13)):
        w.ring(c + UP * (18 + 30 * q) * k, UP, big * k, 28 * k, 13 * k, 7, b if q == 0 else a)


def cake(w):
    """It has stripes."""
    s = np.cross(UP, FACE)
    w.part = "stripe"
    for k in range(4):
        pts = []
        for t in np.linspace(-1.32, 1.32, 46):
            a = math.tau * k / 4 + 1.55 * t + 0.42
            d = at(t, a)
            pts.append(d * 500)
        run = []
        for q in pts + [None]:                                       # the stripes go round behind the face
            if q is not None and (abs(W.unit(q) @ s) > 0.50 or abs(W.unit(q)[1] - 0.02) > 0.46 or W.unit(q) @ FACE < 0):
                run.append(q)
                continue
            if len(run) > 2:
                w.rod(run, 104, 22, 56, (RUBY, JADE)[k % 2], normal=lambda q: W.unit(q), taper=lambda t: 0.5 + 0.6 * math.sin(math.pi * min(0.97, t + 0.03)))
            run = []
    for e in (-1, 1):
        stare(w, FACE, UP, 0.23 * e, 0.08, [(14, W.BLUE, 28), (42, JADE, 25), (70, GOLD, 24)])
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.17, -0.21), (-0.08, -0.27), (0.0, -0.28), (0.08, -0.27), (0.17, -0.21)], 25, 20, RUBY, lift=490)
    w.part = "wick"
    w.rod([UP * 486, UP * 560, UP * 612 + X * 10], 30, 30, 48, W.BLUE, normal=Z)
    w.part = "flame"
    for q, (R, m) in enumerate(((40, 8), (74, 12), (84, 14), (72, 12), (46, 9), (20, 6))):
        w.ring(UP * (606 + 50 * q) + X * 6 * q, UP, R, 46, 20, m, GOLD if q > 1 else RUBY)


def wheels(w):
    """It goes round on the wheel and gets cold."""
    for j, (y, R, long, tm, m) in enumerate(((470.0, 800, 230, W.BLUE, 44), (800.0, 540, 150, RUBY, 34), (60.0, 890, 190, JADE, 52))):
        w.part = "rim"
        n = int(math.tau * R / 74)
        for k in range(n):
            a = math.tau * k / n
            q = on_(a, y, R)
            if W.unit(q) @ Z < 0.74:
                w.plate(q, UP, np.cross(UP, on_(a, 0, 1)), (42, 26, 70), GOLD)
        for k in range(8):
            a = math.tau * k / 8 + 0.3 * j + 0.2
            p, q = on_(a, y + 10, R - 30), on_(a, y + 10, R - 190)
            if np.linalg.norm(q) > 585 and W.unit(q) @ Z < 0.7:
                w.rod([p, q], 26, 22, 60, GOLD, normal=UP)
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            for i in range(2):
                q = on_(a + 0.5 * i * math.tau / m, y - 22, R - 30 + 62 * i)
                if W.unit(q) @ Z > 0.70 or np.linalg.norm(q - UP * long) < 590 or np.linalg.norm(q) > 1080:
                    continue
                L = long * (0.72 + 0.28 * ((3 * k + i) % 4) / 3)
                w.part = "wickstring"
                w.plate(q, on_(a, 0, 1), UP, (6, 6, 34), W.BLUE)
                w.part = "candle"
                w.rod([q - UP * 18, q - UP * L], 23, 23, 47, tm if (k // 4) % 3 else (JADE, GOLD, RUBY)[j], normal=on_(a, 0, 1), taper=lambda t: 0.62 + 0.50 * t)


def standing(w):
    """As tall as a man, that will go for a week."""
    r = np.random.default_rng(4)
    for i in range(24):
        a = math.tau * i / 24 + 0.13
        high = (330, 210, 270, 160)[i % 4]
        R = 940 if i % 2 else 850
        q = on_(a, G + 10, R)
        if W.unit(q + UP * 120) @ Z > 0.82 or np.linalg.norm(q) > 1100:
            continue
        big = (40, 32, 48, 30)[i % 4]
        t = (JADE, RUBY, W.BLUE, JADE)[i % 4]
        w.part = "church"
        for j in range(int(high / 52)):
            w.ring(q + UP * (28 + 52 * j), UP, big, 48, 17, max(8, int(big / 4)), t)
        w.part = "drip"
        for g in range(3):
            d = on_(2.1 * g + i, 0, 1)
            top = q + UP * (52 * int(high / 52)) + d * (big + 14)
            w.rod([top, top - UP * r.uniform(50, 120)], 18, 13, 38, t, normal=d, taper=lambda t: 0.7 + 0.5 * t)
        flame(w, q + UP * (52 * int(high / 52) + 8), 0.95)
    w.part = "vat"
    for a in (1.02, 2.12, 3.75, 5.3):
        c = on_(a, G + 20, 700)
        for j, big in enumerate((84, 104, 112, 112)):
            w.ring(c + UP * (18 + 40 * j), UP, big, 37, 20, 18, RUBY if j == 2 else GOLD)
        for k in range(7):
            g = math.tau * k / 7
            w.plate(c + UP * 142 + on_(g, 0, 62), UP, on_(g, 0, 1), (54, 12, 50), JADE)
    person(w, np.array([-330.0, G, 800.0]), UP, W.unit(np.array([0.5, 0, -0.6])), RUBY, k=2.5, arms=((0.8, 1.3), (0.9, 1.1)))
    w.part = "rope"
    w.rod([np.array([-290.0, G + 250, 770.0]), np.array([-300.0, 220.0, 760.0]), np.array([-400.0, 640.0, 560.0])], 11, 11, 58, GOLD, normal=Z)
    w.part = "bee"
    for i in range(15):
        c = at(r.uniform(-0.25, 0.75), math.tau * i / 15 + 0.1) * r.uniform(700, 960)
        if W.unit(c) @ Z > 0.78:
            continue
        f = W.unit(np.cross(UP, c) + UP * r.normal(0, 0.3))
        s = np.cross(UP, f)
        for q in range(3):
            w.ring(c + f * (q - 1) * 20, f, 15 if q != 1 else 19, 18, 10, 7, GOLD if q != 1 else RUBY)
        for e in (-1, 1):
            w.plate(c + UP * 26 + s * 26 * e, W.unit(UP - s * 0.4 * e), W.unit(s * e - f * 0.4), (24, 5, 46), W.BLUE)
    w.part = "flag"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0 + (iz % 2) * 44, G - 16, iz * 88.0])
            if np.linalg.norm(q) < 1106:
                w.plate(q, UP, X, (82, 18, 82), W.BLUE)


def build(w):
    cake(w)
    standing(w)
    wheels(w)
    w.part = "brick"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=76, wide=118)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "stripe", "wick", "flame", "candle", "rim", "church", "drip", "vat", "rope", "bee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Honeycomb", "cytoplasm": ("Needles", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
