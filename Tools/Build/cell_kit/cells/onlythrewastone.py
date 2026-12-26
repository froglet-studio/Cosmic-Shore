"""A dry cave in a cliff with some old jars in it, and a boy who was looking for a goat."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlythrewastone"
SEED = 4381
NAME = "He Only Threw a Stone"
DESCRIPTION = "He had lost a goat. It was a hot day, and there was a hole in the cliff, and the goat might be in it, or it might not, and it was a long way up. So he threw a stone in to see. And the hole went smash. That was not the noise that a goat makes. He ran away, because that is the sensible thing to do. The next day he came back with his cousin. There were jars in there, as tall as he was, with lids on, standing in rows in the dark, and in the jars there were rolled up skins with writing on, and they had been there for two thousand years. Somebody had put them there to be safe, and had been going to come back for them on the Thursday. The core is the jar that he hit. It would like to say that it had not got a scratch on it until then. The goat was asleep on the roof the whole time."
ORIGIN = {
    "maker": "some very careful people and one stone",
    "today": "if you want to keep a thing for two thousand years then put a lid on it and tell nobody",
    "needs": "a dry cave with tall lidded clay jars standing on shelves in the rock all the way round, one enormous banded jar in the middle with a jagged hole in the front and cracks running out from it and the ends of rolled up scrolls looking out, one long scroll come loose and winding right round the cave with its lines of small writing, a bright round hole high up with a boy looking in and a stone still in the air, broken bits, and a goat asleep on a ledge at the very top",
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


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def jar(w):
    """It had not got a scratch on it until then."""
    s = np.cross(UP, FACE)
    w.part = "clay"
    rows = 27
    edge = lambda x, y: math.hypot(x, y * 1.1) < 0.40 + 0.075 * math.sin(7 * math.atan2(y, x) + 0.6) + 0.05 * math.sin(13 * math.atan2(y, x))
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.cos(la) * 497 / 60))
        for k in range(n):
            a = math.pi / 2 + math.tau * (k + 0.5 * (i % 2)) / n
            d = at(la, a)
            if d @ FACE > 0 and edge(d @ s, d @ UP):
                continue
            t = GOLD
            if i in (6, 20):
                t = RUBY
            if i in (18, 19, 21, 22):
                t = JADE if (k // 2 + i) % 3 == 0 else GOLD
            w.plate(d * 498, d, W.unit(np.cross(UP, d)), (55, 17, 55), t)
    w.part = "lid"
    for q, (R, h) in enumerate(((330, 440), (290, 480), (215, 520), (140, 556), (60, 600))):
        w.ring(UP * (h + 26), UP, R, 34, 36, max(9, int(R / 8)), RUBY if q % 2 == 0 else JADE)
    w.part = "crack"
    for k in range(7):
        g = math.tau * k / 7 + 0.4
        pts, h = [], g
        x, y = 0.47 * math.cos(g), 0.43 * math.sin(g)
        for q in range(7):
            pts.append(spot(FACE, x, y, 514)[0])
            h = g + 0.55 * (-1) ** q
            x, y = x + 0.085 * math.cos(h), y + 0.085 * math.sin(h)
        w.rod(pts, 19, 12, 42, RUBY, normal=lambda c: W.unit(c), taper=lambda t: 1.2 - 0.85 * t)
    w.part = "scroll"                                                # looking out
    for q, (x, y, R) in enumerate(((-0.16, 0.14, 66), (0.15, 0.17, 60), (0.02, -0.06, 70), (-0.23, -0.15, 52), (0.25, -0.12, 56), (0.03, -0.29, 46))):
        p, n = spot(FACE, x, y, 520)
        for j, k in enumerate((1.0, 0.64, 0.30)):
            w.ring(p + n * (6 - 9 * j), n, R * k, 44, 14, max(6, int(R * k / 4.6)), W.BLUE if j % 2 == 0 else GOLD)


def pot(w, c, k, t, t2, r, broken=False):
    w.part = "jar"
    for q, (R, h) in enumerate(((30, 18), (42, 52), (46, 88), (44, 124), (34, 158))):
        w.ring(c + UP * h * k, UP, R * k, 33 * k, 10, max(8, int(R * k / 5)), t2 if q == 3 else t)
    w.part = "cap"
    if not broken:
        w.ring(c + UP * 180 * k, UP, 36 * k, 10 * k, 17, 12, t2)
        w.ring(c + UP * 192 * k, UP, 15 * k, 16 * k, 12, 7, t2)
    else:
        for e in range(3):
            g = math.tau * e / 3
            o = on_(g, 0, 1)
            w.rod([c + UP * 150 * k + o * 10, c + UP * 222 * k + o * 26 * k], 24 * k, 24 * k, 36, W.BLUE, normal=o)


def shelves(w):
    r = np.random.default_rng(8)
    i = 0
    for row, y in enumerate((-600, -330, -50, 235, 500)):
        R = math.sqrt(1092 ** 2 - y * y) - 90
        w.part = "shelf"
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.90 and abs(y) < 400:
                continue
            w.plate(on_(a, y - 14, R + 14), UP, on_(a, 0, 1), (89, 26, 116), W.BLUE)
        m = int(math.tau * R / 192)
        for k in range(m):
            a = math.tau * (k + 0.5 * (row % 2)) / m
            if math.sin(a) > 0.88 and abs(y) < 400 or r.uniform() < 0.10:
                continue
            i += 1
            pot(w, on_(a, y, R), r.uniform(0.92, 1.14), (RUBY, GOLD, RUBY, JADE)[i % 4], (GOLD, RUBY, JADE, GOLD)[i % 4], r, broken=i % 9 == 0)


def loose_one(w):
    """With its lines of small writing."""
    r = np.random.default_rng(4)
    pts = []
    for t in np.linspace(0, 1, 90):
        a = 1.15 - 6.5 * t
        y = -250 + 470 * t + 95 * math.sin(9 * t)
        pts.append(on_(a, y, 690 + 50 * math.sin(7 * t)))
    q = W.resample(pts, 44)
    for i in range(len(q) - 1):
        c, f = (q[i] + q[i + 1]) / 2, W.unit(q[i + 1] - q[i])
        o = W.unit(np.array([c[0], 0, c[2]]))
        n = W.unit(o + UP * 0.30 * math.sin(0.35 * i))
        n = W.unit(n - f * (n @ f))
        v = np.cross(n, f)
        w.part = "skin"
        for e in (-1, 1):
            w.plate(c + v * 33 * e, n, f, (62, 8, 42), W.BLUE)
        w.part = "writing"
        if i % 7 < 6:
            for j in range(4):
                if r.uniform() < 0.82:
                    w.plate(c + v * (j - 1.5) * 29 - n * 11, n, f, (9, 6, 28 * r.uniform(0.5, 1.2)), JADE if i % 7 or j else RUBY)
    for P, D in ((q[0], q[0] - q[1]), (q[-1], q[-1] - q[-2])):
        w.part = "scroll"
        for j, R in enumerate((40, 24)):
            w.ring(P + W.unit(D) * 40, UP, R, 124, 12, max(7, int(R / 4)), GOLD if j else W.BLUE)


def boy(w):
    """The hole went smash."""
    d = at(0.80, 1.05)
    c = d * 1085
    a, b = W.tangent_pair(d)
    w.part = "way"
    for k in range(20):
        g = math.tau * k / 20
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * (178 + 16 * (k % 2)), W.unit(d + o * 0.5), np.cross(d, o), (46, 34, 52), GOLD)
    for k in range(9):
        g = math.tau * k / 9
        o = a * math.cos(g) + b * math.sin(g)
        for q in range(3):
            w.plate(c + o * (130 + 10 * q) - d * (70 + 88 * q), o, d, (12, 6, 54), GOLD)
    person(w, c - d * 30 - UP * 60 + X * 20, UP, -d * np.array([1, 0, 1]), JADE, k=1.6, arms=((1.2, 1.4), (0.7, -0.2)))
    w.part = "stone"
    p = c - d * 330 - UP * 40
    ball(w, p, 26, UP, RUBY, 19, 10)
    for q in range(4):
        w.plate(p + d * (64 + 44 * q) + UP * (14 + 9 * q), UP, d, (8, 6, 26), RUBY)
    w.part = "goat"                                                  # asleep the whole time
    g = on_(2.35, 700, 700)
    p, f, u, s = loose(g, UP, W.unit(np.array([0.9, 0, 0.5])))
    w.part = "shelf"
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(p(64 * i, -16, 64 * j), u, f, (60, 24, 60), W.BLUE)
    w.part = "goat"
    limb(w, [p(-80, 40), p(-20, 48), p(50, 44)], 48, W.BLUE, 32, taper=lambda t: 0.9 + 0.2 * t)
    ball(w, p(104, 40), 33, u, RUBY, 24, 10)
    w.rod([p(124, 30), p(168, 18)], 34, 28, 40, RUBY, normal=u)
    for e in (-1, 1):
        w.rod([p(96, 72, 14 * e), p(76, 112, 22 * e), p(34, 120, 30 * e), p(10, 98, 34 * e)], 17, 15, 28, GOLD, normal=s, taper=lambda t: 1.1 - 0.6 * t)
        w.rod([p(96, 56, 28 * e), p(84, 44, 74 * e)], 24, 9, 40, RUBY, normal=u)
        w.rod([p(40, 10, 46 * e), p(96, 4, 52 * e)], 17, 17, 40, RUBY, normal=u)


def bits(w):
    w.part = "shard"
    r = np.random.default_rng(20)
    for i in range(150):
        a, R = r.uniform(0, math.tau), 700 * math.sqrt(r.uniform(0.05, 1))
        c = on_(a, -math.sqrt(1088 ** 2 - R * R) + 34, R)
        w.plate(c, W.unit(UP + r.normal(0, 0.5, 3)), on_(r.uniform(0, 6), 0, 1), (r.uniform(24, 50), 9, r.uniform(28, 60)), (GOLD, RUBY, GOLD, JADE)[i % 4])


def build(w):
    jar(w)
    loose_one(w)
    boy(w)
    shelves(w)
    bits(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "clay", "lid", "crack", "scroll", "jar", "cap", "writing", "way", "stone", "goat", "shard")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Masonry", "cytoplasm": ("Tomb", "layers"), "sky": "Stillwater"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Deathstalker", "element": "Charge", "count": 4},
    {"species": "Hopper", "element": "Space", "count": 4},
]
HIVES = []
