"""An old stone tomb that some Vikings got into, out of the snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "haldanwashere"
SEED = 4133
NAME = "Haldan Was Here"
DESCRIPTION = "It is very bad snow. There are a hundred of them, and there is a hump in a field, so they break the top in and climb down. It is dry. It is a bit small. It belongs to somebody, but he has been dead for three thousand years and he has not said anything. They are in here for three days. After that, people came for eight hundred years and looked at the writing on the walls, and took their hats off, and said that it must be a great saga, or a spell. Then somebody worked it out. It says Haldan was here. It says Ingrid is the best looking. It says that this one was done by the man who is best at runes in the whole of the west, and the next one says no it was not, and there is one right up by the roof, and it says this is very high up. The core is the king. It is his tomb. He has had to listen to the lot."
ORIGIN = {
    "maker": "some snow, some Vikings and nothing to do",
    "today": "if you want to be remembered then write it on somebody else's wall",
    "needs": "the inside of a square stone tomb with walls that step inwards up to a small hole, long rows of big scratched runes going round on every level, Vikings with axes scratching more, one standing on two others to reach the top, snow coming down through the broken roof and lying in a heap, a low stone passage with light in it, side rooms with shields hung on them, a little scratched dragon looking over its shoulder, a fire, and a dead king with his crown on who cannot get any peace",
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


G = -470.0


def king(w):
    """He has had to listen to the lot."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.25 * e, 0.10, [(15, JADE, 30), (45, W.BLUE, 27), (76, GOLD, 25)], lid=0.30, colour=GOLD)
        w.part = "brow"
        arc(w, FACE, UP, [(0.08 * e, 0.24), (0.24 * e, 0.36), (0.42 * e, 0.30)], 36, 24, W.BLUE, lift=496)
        w.part = "tash"
        for q in range(6):
            p, n = spot(FACE, (0.05 + 0.085 * q) * e, -0.16 - 0.055 * q, 498)
            w.plate(p, n, W.unit(s * e - UP * 0.55), (46 - 5 * q, 26, 52), JADE)
    w.part = "beard"
    for j in range(4):
        for k in range(7 - j):
            p, n = spot(FACE, 0.115 * (k - (6 - j) / 2), -0.40 - 0.13 * j, 494 + 6 * j)
            w.plate(p, n, UP, (50, 24, 60), JADE if (j + k) % 3 else GOLD)
    w.part = "crown"
    for y, r, tm in ((262, 448, GOLD), (304, 430, RUBY), (346, 420, GOLD)):
        w.ring(UP * y, UP, r, 38, 28, 40, tm)
    for k in range(12):
        a = math.tau * k / 12 + math.pi / 2
        o = np.array([math.cos(a), 0, math.sin(a)])
        w.rod([o * 420 + UP * 366, o * 432 + UP * 424, o * 446 + UP * (506 if k % 2 == 0 else 462)], 62, 24, 48, GOLD, normal=o, taper=lambda t: 1.2 - 0.85 * t)


RUNES = [[(0, 0, 0, 1), (0, .9, .45, 1.05), (0, .6, .45, .75)], [(0, 0, 0, 1), (0, 1, .5, .66), (.5, .66, .5, 0)], [(0, 0, 0, 1), (0, .8, .4, .6), (.4, .6, 0, .4)], [(0, 0, 0, 1), (0, .9, .45, .6), (0, .65, .45, .35)],
         [(0, 0, 0, 1), (0, 1, .42, .78), (.42, .78, 0, .52), (0, .52, .5, 0)], [(0, 0, 0, 1), (0, .45, .45, .95)], [(0.2, 0, 0.2, 1), (0, .38, .42, .62)], [(0.2, 0, 0.2, 1), (0, .62, .42, .38)], [(0.2, 0, 0.2, 1)],
         [(0.24, 0, 0.24, 1), (0, .72, .24, 1), (.24, 1, .48, .72)], [(0, 0, 0, 1), (0, 1, .36, .76), (.36, .76, 0, .5), (0, .5, .36, .26), (.36, .26, 0, 0)], [(0.24, 0, 0.24, 1), (0.24, .5, 0, 1), (0.24, .5, .48, 1)], [(0, 0, 0, 1), (0, 1, .4, .7)]]


def rune(w, la, a, k, i, tm):
    """This one was done by the man who is best at runes in the whole of the west."""
    d = at(la, a)
    if d @ Z > 0.76:
        return
    s = W.unit(np.cross(UP, d)) * -1
    v = W.unit(np.cross(d, s)) * -1
    if v @ UP < 0:
        v = -v
    p = d * 1062
    for x0, y0, x1, y1 in RUNES[i % len(RUNES)]:
        a_, b_ = p + (s * (x0 - 0.2) + v * (y0 - 0.5)) * k, p + (s * (x1 - 0.2) + v * (y1 - 0.5)) * k
        m = 1.0 if x0 == x1 else 0.86
        w.rod([a_ + (b_ - a_) * (0 if m == 1 else 0.12), b_], 0.125 * k * m, 22, 0.34 * k, tm, normal=-d)


def walls(w):
    r = np.random.default_rng(12)
    i = 0
    for la, m, k, tm in ((-0.05, 27, 168, GOLD), (0.21, 27, 150, JADE), (0.45, 25, 138, RUBY), (0.67, 21, 122, GOLD), (0.87, 17, 108, JADE), (1.06, 12, 94, RUBY)):
        w.part = "rune"
        for q in range(m):
            i += 1
            if r.random() > 0.13:                                    # a space between two words
                rune(w, la, math.tau * q / m + 0.4 * la, k, int(r.integers(13)), tm)
        w.part = "line"
        for q in range(int(math.tau * 1090 * math.cos(la - 0.12) / 96)):
            a = math.tau * q / int(math.tau * 1090 * math.cos(la - 0.12) / 96)
            d = at(la - 0.12, a)
            if d @ Z < 0.78:
                w.plate(d * 1080, d, np.cross(UP, d), (14, 40, 90), W.BLUE)


def vikings(w):
    """No it was not."""
    r = np.random.default_rng(3)
    def helmet(c, k):
        w.part = "helmet"
        w.ring(c + UP * 84 * k, UP, 17 * k, 14 * k, 9 * k, 8, GOLD)
        for e in (-1, 1):
            w.rod([c + UP * 86 * k + X * 20 * k * e, c + UP * 98 * k + X * 36 * k * e, c + UP * 118 * k + X * 38 * k * e], 9 * k, 8 * k, 17 * k, W.BLUE, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    for i in range(13):
        a = 0.52 + 0.462 * i
        o = np.array([math.cos(a), 0, math.sin(a)])
        q = o * 905 + UP * G
        if W.unit(q) @ Z > 0.82:
            continue
        k = 2.2
        person(w, q, UP, o, (JADE, RUBY, GOLD)[i % 3], k=k, arms=((0.8, 1.25), (0.9, 0.2)))
        w.part = "axe"
        b = q + np.cross(UP, o) * 44 * (1 if i % 2 else -1) + UP * 170
        w.rod([b, b + UP * 110 + o * 24], 12, 12, 40, GOLD, normal=o)
        w.plate(b + UP * 106 + o * 52, np.cross(UP, o), UP, (48, 11, 52), W.BLUE)
    c = np.array([-640.0, G, 600.0])                                 # and it says this is very high up
    o = W.unit(c * np.array([1, 0, 1]))
    s = np.cross(UP, o)
    person(w, c - s * 58, UP, o, RUBY, k=2.5, arms=((0.8, 1.2), (0.9, 1.2)))
    person(w, c + s * 58, UP, o, GOLD, k=2.5, arms=((0.8, 1.2), (0.9, 1.2)))
    person(w, c + UP * 262, UP, o, JADE, k=2.5, arms=((0.8, 1.4), (0.9, 0.3)))


def rest(w):
    r = np.random.default_rng(8)
    w.part = "snow"
    c = np.array([430.0, G, -640.0])
    for i in range(130):
        f = 330 * math.sqrt(i / 130)
        g = 2.4 * i
        q = c + (X * math.cos(g) + Z * math.sin(g)) * f + UP * 230 * (1 - f / 330) ** 0.8
        w.plate(q, W.unit(UP + (X * math.cos(g) + Z * math.sin(g)) * 0.5), X, (46, 26, 46), W.BLUE)
    for i in range(70):
        q = c * np.array([1, 0, 1]) * r.uniform(0.2, 1.0) + r.normal(0, 70, 3) + UP * r.uniform(-150, 850)
        if 590 < np.linalg.norm(q) < 1080:
            w.plate(q, W.unit(r.normal(0, 1, 3)), r.normal(0, 1, 3), (19, 6, 19), JADE if i % 3 == 0 else W.BLUE)
    w.part = "dragon"                                                # looking over its shoulder
    d = at(0.05, 2.36)
    p, n = d * 1010, -d
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    f = lambda x, y: p + s * x + v * y
    w.rod([f(-150, 30), f(-96, 40), f(-30, 6), f(40, 14), f(92, 60), f(74, 128), f(16, 142)], 46, 20, 40, RUBY, normal=n, taper=lambda t: 0.55 + 0.6 * math.sin(math.pi * min(0.9, 0.1 + t)))
    w.rod([f(-150, 30), f(-190, 74), f(-150, 112), f(-116, 78)], 20, 18, 36, RUBY, normal=n)
    w.plate(f(-14, 142) + n * 4, n, s, (40, 20, 48), GOLD)
    for x, b in ((-86, -120), (-44, -30), (40, 26), (82, 122)):
        w.rod([f(x, 0), f(b, -78)], 20, 18, 40, RUBY, normal=n)
    for i, a in enumerate((0.55, 3.55, 5.85, 4.71)):                 # with shields hung on them
        o = np.array([math.cos(a), 0, math.sin(a)])
        s = np.cross(UP, o)
        c = o * 985 + UP * (G + 250)
        w.part = "shield"
        for j, (R, tm) in enumerate(((66, GOLD), (40, RUBY if i % 2 else JADE))):
            w.ring(c - o * 14 * j, o, R, 25, 16, int(math.tau * R / 30), tm)
        w.ring(c - o * 34, o, 11, 20, 24, 6, GOLD)
    c = np.array([330.0, G + 14, 720.0])
    w.part = "fire"
    for q in range(7):
        g = math.tau * q / 7
        h = X * math.cos(g) + Z * math.sin(g)
        w.rod([c + h * 46, c + h * 34 + UP * 60, c + h * 8 + UP * (112 + 30 * (q % 3))], 32, 13, 40, GOLD if q % 2 else RUBY, normal=h, taper=lambda t: 1.15 - 0.95 * t)
    w.part = "flag"
    for ix in range(-10, 11):
        for iz in range(-10, 11):
            q = np.array([ix * 104.0 + (iz % 2) * 52, G - 20, iz * 104.0])
            if np.linalg.norm(q) < 1105:
                w.plate(q, UP, X, (98, 22, 98), W.BLUE if (ix * 3 + iz) % 11 else JADE)


def build(w):
    king(w)
    vikings(w)
    rest(w)
    walls(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=74, wide=176, hole=lambda d: d @ W.unit(UP + X * 0.10 - Z * 0.16) > 0.955)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "tash", "beard", "crown", "rune", "helmet", "axe", "dragon", "shield", "snow", "fire", "line")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Treasurechest", "membrane": "Skulls", "cytoplasm": ("Vespers", "streams"), "sky": "Wolves"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Heron", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "StarMole", "element": "Space", "count": 3},
]
HIVES = []
