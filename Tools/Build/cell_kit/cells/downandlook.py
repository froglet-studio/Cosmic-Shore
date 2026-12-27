"""A tunnel for water under a desert, dug by hand, with a well every few steps for forty miles."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, angle, line

KEY = "downandlook"
SEED = 3167
NAME = "Somebody Has to Go Down and Look"
DESCRIPTION = "There is a mountain, and it has got the water. There is a town, and it has not. It is forty miles. If you put the water in a ditch then the sun will drink it before lunch. So they dug under. They dug a hole, and a man went down it on a rope with a lamp, and dug along to where the next hole was going to be. He had to come out in the right place. He had two lamps and a bit of string, and he always did. It goes down ever so slightly the whole way, about the height of a cup in a street. It is three thousand years old, and there is water in it now, and they take turns with it, by a clock. Once a year somebody has to go down and look. He wears white. That is so that he is dressed for it, if the roof comes in. He says that it is lovely and cool, and that you can hear the next man singing."
ORIGIN = {
    "maker": "a thirsty town, some rope, and a man with two lamps",
    "today": "a thing that you cannot see is there because somebody goes and looks",
    "needs": "a round roof full of wells, each one a deep brick chimney with a bright top and a rope and a bucket coming down it, and a stream running right round the core with men and lamps beside it",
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

WELLS = [at(la, math.tau * (k + off) / n) for la, n, off in ((0.10, 13, 0.27), (0.56, 9, 0.5), (1.02, 5, 0.1), (1.5, 1, 0)) for k in range(n)]
WELLS = [d for d in WELLS if d @ Z < 0.72]
WIDE = 118.0


def well(w, i, d):
    """A well every few steps."""
    u, v = W.tangent_pair(d)
    w.part = "well"
    for j in range(5):
        r = 1140 - 58 * j
        n = 14
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(d * r + o * (WIDE - 5 * (4 - j)), -o, d, (47, 15, 52), (GOLD if j in (0, 4) else RUBY if (k + i) % 5 == 0 else W.BLUE))
    w.part = "sky"
    for a in range(-2, 3):
        for b in range(-2, 3):
            if a * a + b * b < 6:
                w.plate(d * 1158 + u * 38 * a + v * 38 * b, -d, u, (35, 8, 35), JADE)
    if i % 2 == 0:
        w.part = "rope"
        end = d * (690 + 60 * (i % 3))
        for r in np.arange(np.linalg.norm(end) + 40, 1130, 44):
            w.plate(d * r, u, d, (7, 7, 38), GOLD)
        w.part = "bucket"
        turned(w, end, d, [(0, 23), (42, 32)], lambda t, f: RUBY if t < 0.5 else GOLD, 22, 24, 8)


def stream(w):
    """About the height of a cup in a street."""
    w.part = "stream"
    for r in (640, 690, 740):
        n = int(math.tau * r / 84)
        for k in range(n):
            f = math.tau * (k + 0.33 * (r // 50 % 3)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            w.plate(o * r + UP * (-505 + 7 * math.sin(6 * f)), UP, np.cross(UP, o), (43, 9, 78), JADE if (k + r // 50) % 4 else W.BLUE)
    w.part = "bank"
    for r, y in ((588, -486), (794, -486), (842, -478), (890, -468), (938, -456)):
        n = int(math.tau * r / 90)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 48 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            w.plate(o * r + UP * y, UP - o * 0.1, np.cross(UP, o), (44, 24, 82), GOLD if r == 794 and k % 2 else W.BLUE)


def men(w):
    """You can hear the next man singing."""
    for i, f in enumerate((0.55, 1.15, 2.15, 2.85, 3.9, 5.2)):
        o = X * math.cos(f) + Z * math.sin(f)
        foot = o * 850 - UP * 462
        look = np.cross(UP, o) * (1 if i % 2 else -1)
        look = W.unit(look + Z * 0.4)
        w.part = "man"
        person(w, foot, UP, look, (RUBY, W.BLUE, GOLD)[i % 3], k=1.5, arms=((1.3, 0.5), (0.8, -0.5)))
        w.part = "lamp"
        c = foot + look * 72 + UP * 112 - np.cross(UP, look) * 18
        ball(w, c, 17, UP, JADE, 15, 8)


def build(w):
    men(w)
    for i, d in enumerate(WELLS):
        well(w, i, d)
    stream(w)

    def hole(d):
        return d @ Z > 0.80 or max(d @ q for q in WELLS) > math.cos(0.128)
    skin(w, lambda d: GOLD if d[1] > -0.35 and 0.128 < min(angle(d, q) for q in WELLS) < 0.165 else RUBY if math.sin(16 * d[1] + 2 * math.sin(3 * d[0])) > 0.80 else W.BLUE, lambda d: 14 * math.sin(9 * d[0]) * math.sin(8 * d[2]), 2300, (72, 15, 78), hole, base=950 + 170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if abs(d[1] + 0.42) < 0.09 else GOLD if max(d @ q for q in WELLS) > 0.985 else RUBY if abs(d[1] - 0.30) < 0.03 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        f = math.tau * (k + 0.5) / 24
        o = X * math.cos(f) + Z * math.sin(f)
        w.sow(o * 900 - UP * 452, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp", "man", "bucket", "rope", "sky", "well", "stream")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Lampions", "cytoplasm": ("Splinter", "streams"), "sky": "Culvert"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Crab", "element": "Mass", "count": 3},
]
HIVES = []
