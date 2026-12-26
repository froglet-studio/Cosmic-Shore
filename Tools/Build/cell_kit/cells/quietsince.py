"""A deep round hole with a very thick lid, that was made to keep a rocket in, and has got a family in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, turned, line

KEY = "quietsince"
SEED = 3643
NAME = "It Has Been Nice and Quiet Since"
DESCRIPTION = "There was a rocket. It stood here for eleven years with its engine warm and two men beside it with a key each, and it was pointed at somebody. Then everybody thought better of it. They took it away on a long lorry and there was a sale. She got it for less than the price of a garage. It has very good thick walls. It is always the same, winter and summer. They have put a floor in at every level, and there is a swing in the middle, and the washing goes up on the hoist. The core is the big red button. It was in with the price. It does the doorbell now. Some people who come to the door have worked it out, and you can see them standing there with a finger out for quite a long time."
ORIGIN = {
    "maker": "a very bad idea that nobody used",
    "today": "you can keep rabbits in anything",
    "needs": "a round shaft going up to a great lid that is standing open, a ring of floor at every level with a bed and a kitchen and plants and a piano on it, a stair winding round the wall, washing on a line, and a red button as big as a house",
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


SHAFT = 1000.0
DECKS = (-560, -230, 100, 430)


def shaft(w):
    """It has very good thick walls."""
    for i in range(20):
        y = -760 + 82.0 * i
        n = 64
        R = min(SHAFT + 40, math.sqrt(max(1.0, 1140.0 ** 2 - y * y)))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            c = o * R + UP * y
            if o @ Z > 0.80:
                continue
            w.part = "band" if i % 4 == 1 else "wall_"
            w.plate(c, o, UP, (math.tau * R / n * 0.93, 18, 76), JADE if i % 4 == 1 and k % 2 else W.BLUE)


def decks(w):
    """They have put a floor in at every level."""
    for y in DECKS:
        for j, r in enumerate((770, 852, 934)):
            n = int(math.tau * r / 86)
            for k in range(n):
                f = math.tau * k / n
                o = X * math.cos(f) + Z * math.sin(f)
                c = o * r + UP * y
                if o @ Z > 0.78 or not 500 < np.linalg.norm(c) < 1125:
                    continue
                w.part = "deck"
                w.plate(c, UP, o, (math.tau * r / n * 0.92, 16, 75), W.BLUE)
                if j == 0 and k % 2 == 0:
                    w.part = "rail"
                    w.rod([c - o * 32 + UP * 14, c - o * 32 + UP * 62], 9, 9, 40, GOLD, normal=o)
                if j == 0:
                    w.part = "rail"
                    w.plate(c - o * 32 + UP * 70, UP, np.cross(UP, o), (13, 10, math.tau * 738 / n * 0.93), GOLD)


def on(deck, f, r=865, h=0.0):
    o = X * math.cos(f) + Z * math.sin(f)
    return o * r + UP * (DECKS[deck] + 12 + h), -o, np.cross(UP, -o)


def home(w):
    r = np.random.default_rng(2)
    w.part = "bed"                                               # a bed
    c, i, s = on(2, math.pi * 1.02, 865)
    box(w, c + UP * 30, s, i, UP, (170, 100, 44), RUBY)
    w.plate(c + UP * 62 - s * 64, UP, i, (44, 12, 74), GOLD)
    c, i, s = on(2, -0.08, 865)
    box(w, c + UP * 30, s, i, UP, (170, 100, 44), GOLD)
    w.plate(c + UP * 62 + s * 64, UP, i, (44, 12, 74), RUBY)
    w.part = "piano"
    c, i, s = on(1, math.pi * 0.94, 872)
    box(w, c + UP * 72, s, i, UP, (180, 60, 140), RUBY)
    for k in range(12):
        w.plate(c + UP * 76 + i * 52 + s * (-82 + 15 * k), UP, i, (12, 12, 44), W.BLUE if k % 3 else GOLD)
    w.part = "kitchen"
    c, i, s = on(1, 0.16, 872)
    for k, team in enumerate((JADE, GOLD, JADE)):
        box(w, c + UP * 48 + s * (-92 + 92 * k), s, i, UP, (84, 74, 92), team)
    turned(w, c + UP * 98, UP, [(0, 25), (34, 28), (44, 18)], lambda t, f: RUBY, 22, 20, 8)
    w.part = "bath"
    c, i, s = on(3, math.pi * 1.06, 865)
    for j, rr in ((0, 58), (1, 70)):
        for k in range(13):
            g = math.tau * k / 13
            o = s * math.cos(g) * 1.35 + i * math.sin(g) * 0.7
            w.plate(c + o * rr + UP * (18 + 34 * j), W.unit(s * math.cos(g) * 0.7 + i * math.sin(g) * 1.35), UP, (30, 11, 30), JADE)
    w.part = "pot"                                               # plants, wherever they will go
    for d, f in ((0, 2.7), (0, 0.4), (0, 4.0), (0, 5.4), (1, 3.6), (1, 5.0), (2, 3.9), (2, 5.6), (3, 4.4), (3, 5.9), (3, 0.3), (0, 4.7), (2, 4.75)):
        c, i, s = on(d, f, 815)
        turned(w, c, UP, [(0, 19), (36, 27)], lambda t, g: GOLD, 36, 26, 8)
        for k in range(8):
            g = math.tau * k / 8
            o = X * math.cos(g) + Z * math.sin(g)
            tall = r.uniform(70, 130)
            w.rod([c + UP * 40 + o * 6, c + UP * (40 + tall * 0.7) + o * 24, c + UP * (40 + tall * 0.8) + o * 62], 17, 8, 30, JADE, normal=W.unit(UP + o * 0.4), taper=lambda t: 1.1 - 0.7 * t)


def stair(w):
    """A stair winding round the wall."""
    w.part = "stair"
    for k in range(112):
        f = 2.35 + 0.046 * k
        o = X * math.cos(f) + Z * math.sin(f)
        y = DECKS[0] + 11.0 * k
        if o @ Z > 0.74 or y > 500:
            continue
        w.plate(o * 975 + UP * y, UP, o, (38, 11, 62), RUBY)


def line_out(w):
    """The washing goes up on the hoist."""
    w.part = "washing"
    a, b = np.array([-560.0, 640, 300]), np.array([570.0, 700, 260])
    pts = [a + (b - a) * t - UP * 90 * 4 * t * (1 - t) for t in np.linspace(0, 1, 24)]
    w.rod(pts, 8, 8, 52, W.BLUE, normal=Z)
    for k, team in enumerate((RUBY, JADE, GOLD, RUBY, GOLD, JADE, RUBY)):
        t = (k + 0.8) / 7.7
        c = a + (b - a) * t - UP * (90 * 4 * t * (1 - t) + 14)
        if k % 3 == 0:                                           # a shirt
            for x in (-24, 24):
                w.plate(c - UP * 48 + X * x, Z, UP, (44, 9, 88), team)
            for e in (-1, 1):
                w.plate(c - UP * 24 + X * 68 * e, Z, W.unit(UP - X * 0.5 * e), (34, 9, 54), team)
        elif k % 3 == 1:                                         # trousers
            for e in (-1, 1):
                w.plate(c - UP * 60 + X * 23 * e, Z, W.unit(UP - X * 0.10 * e), (34, 9, 112), team)
        else:
            for x in (-38, 0, 38):
                w.plate(c - UP * 46 + X * x, Z, UP, (34, 9, 84), team if x else W.BLUE)


def lid(w):
    """A very thick lid."""
    w.part = "lid"
    hinge = np.array([0.0, 660.0, -640.0])
    go = W.unit(UP * 0.80 + Z * 0.42)
    n = np.cross(X, go)
    c = hinge + go * 235
    for deep in (0, 1):
        for i in range(-4, 5):
            for j in range(-3, 4):
                q = c + X * 84 * i + go * 74 * j + n * 70 * deep
                if (i / 4.6) ** 2 + (j / 3.6) ** 2 < 1 and np.linalg.norm(q) < 1150:
                    w.plate(q, n, X, (69, 20, 79), GOLD if (i + j) % 2 and not deep else W.BLUE)


def button(w):
    """The core is the big red button."""
    w.part = "button"
    front = W.unit(Z * 0.93 + UP * 0.37)
    a, b = W.tangent_pair(front)
    for j, (r, high) in enumerate(((60, 556), (122, 554), (184, 550), (246, 538))):
        n = int(math.tau * r / 56)
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            w.plate(front * high + o * r, W.unit(front + o * 0.10 * j), o, (math.tau * r / n * 0.92, 22, 57), RUBY)
    w.ring(front * 508, front, 282, 66, 20, 34, RUBY)
    w.ring(front * 470, front, 330, 50, 24, 40, GOLD, face="axis")


def build(w):
    button(w)
    line_out(w)
    home(w)
    stair(w)
    lid(w)
    decks(w)
    shaft(w)
    w.part = "swing"
    c = np.array([-330.0, -240.0, 590.0])
    for e in (-1, 1):
        w.rod([c + X * 34 * e, c + X * 30 * e + UP * 470], 8, 8, 52, W.BLUE, normal=Z)
    w.plate(c, UP, X, (40, 13, 96), GOLD)
    w.part = "people"
    person(w, c + UP * 8 - Z * 4, UP, Z, JADE, RUBY, 1.25, ((0.3, 1.1), (0.3, 1.1)))
    q = np.array([330.0, -640, 640])
    person(w, q, UP, W.unit(-X * 0.6 - Z * 0.5), GOLD, JADE, 2.0, ((1.1, 0.9), (0.2, -0.8)))
    w.part = "ground"
    for ix in range(-10, 11):
        for iz in range(-10, 11):
            c = np.array([ix * 86.0, -790.0, iz * 86.0])
            if np.linalg.norm(c) < 1130:
                w.plate(c, UP, X, (81, 14, 81), JADE if ix % 4 == 0 and iz % 4 == 0 else W.BLUE)
    w.part = "floor"
    floor(w, W.unit(Z * 0.93 + UP * 0.37), FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button", "washing", "people", "swing", "bed", "piano", "kitchen", "bath", "pot", "stair", "rail", "lid")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Columns", "cytoplasm": ("Dust", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
