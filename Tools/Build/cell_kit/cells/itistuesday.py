"""A salad, a hundred feet under a busy street."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "itistuesday"
SEED = 3853
NAME = "They Think That It Is Tuesday"
DESCRIPTION = "They dug it in the war, for people to sleep in. There were eight thousand bunks. Afterwards nobody knew what to do with it, and it had some boxes in it, and then it had nothing. Then two men came down in a lift with some seeds. There is no weather down here. There is no mud and there are no slugs. The sun is pink, and it comes on when they say so, and it goes off when they say so, and it is always sixty-eight degrees. The lettuces are doing very well. There are forty thousand of them, all in rows, on shelves, where the beds were. They have never been outside, and they talk about it. One of them has heard that the sun moves. The core is the oldest. It has been here since the opening. It says that it is Tuesday. It has always said that, and once a week it is right."
ORIGIN = {
    "maker": "a shelter with nobody in it",
    "today": "if you are small and green then somebody else can do the sun for you",
    "needs": "a long round tunnel ribbed with iron, with shelves in five tiers down both sides, and on the shelves hundreds of lettuces in rosettes and rows of herbs, bars of pink light over every shelf, pipes along the roof, and two gardeners in white with a trolley",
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


def lettuce(w, c, up, k, team, heart, seed=0):
    """They are doing very well."""
    a, b = W.tangent_pair(up)
    for n, R, lean, h, tm in ((7, 40, 0.55, 14, team), (5, 21, 1.25, 26, heart)):
        for q in range(n):
            f = math.tau * q / n + seed + 0.4 * (n == 5)
            o = a * math.cos(f) + b * math.sin(f)
            v = W.unit(o + up * lean)
            w.plate(c + (o * R + up * h) * k, W.unit(up - o * lean), v, (34 * k, 8, 45 * k), tm)
    w.plate(c + up * 40 * k, up, a, (17 * k, 14, 17 * k), heart)


TIERS = (-430.0, -215.0, 0.0, 215.0, 430.0)


def shelves(w):
    """Where the beds were."""
    n = 0
    for j, y in enumerate(TIERS):
        for e in (-1, 1):
            for iz in range(-8, 8):
                z = iz * 118.0 + 59
                x = e * (745.0 - 0.00022 * y * y)
                c = np.array([x, y, z])
                if np.linalg.norm(c) > 1062 or np.linalg.norm(c) < 600:
                    continue
                w.part = "shelf"
                w.plate(c - UP * 16, UP, Z, (150, 15, 112), W.BLUE)
                w.part = "lamp"
                w.plate(c + UP * 150 - X * e * 26, UP, Z, (28, 13, 108), RUBY)
                w.part = "salad"
                kind = (j + iz // 3) % 3
                if kind == 2:                                    # herbs, in a row
                    for q in range(3):
                        g = c + Z * 36 * (q - 1) - X * e * 24
                        w.rod([g, g + UP * 40 + X * 6 * (q - 1), g + UP * 82 + X * 16 * (q - 1)], 11, 10, 40, JADE, normal=Z)
                        for h in (34, 62, 90):
                            w.plate(g + UP * h, W.unit(UP * 0.5 - X * e), Z, (22, 9, 40), GOLD)
                else:
                    lettuce(w, c - X * e * 20, UP, 1.05, JADE if kind == 0 else GOLD, GOLD if kind == 0 else JADE, 0.7 * n)
                n += 1


def tunnel(w):
    """They dug it in the war."""
    for iz in range(-6, 7):
        z = iz * 158.0
        R = math.sqrt(max(0.0, 1100.0 ** 2 - z * z))
        R = min(R, 960)
        if R < 520:
            continue
        w.part = "rib"
        n = 46
        for k in range(n):
            a = math.tau * k / n
            o = X * math.cos(a) + UP * math.sin(a)
            w.plate(o * (R - 6) + Z * z, -o, np.cross(Z, o), (32, 32, math.tau * R / n * 0.94), GOLD if iz % 2 else W.BLUE)
    w.part = "pipe"
    for x, team in ((-210, JADE), (-110, RUBY), (110, RUBY), (210, JADE)):
        pts = [np.array([float(x), 800.0, z]) for z in np.linspace(-640, 640, 17)]
        w.rod(pts, 40, 34, 74, team, normal=UP)


def oldest(w):
    """It says that it is Tuesday."""
    w.part = "leaf"
    for j, (la, n, long, team) in enumerate(((0.52, 13, 150, JADE), (0.82, 10, 165, JADE), (1.12, 7, 150, GOLD))):
        for k in range(n):
            lo = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(la, lo)
            up = W.unit(UP - d * d[1])
            s = np.cross(up, d)
            for q, (h, wd, lift) in enumerate(((0.0, 118, 474), (62.0, 142, 492), (120.0, 104, 520))):
                w.plate(d * lift + up * h, W.unit(d - up * 0.28 * q), s, (wd * 0.92 * math.cos(la) ** 0.35, 14, 56), W.BLUE if q == 0 else team)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.19 * e, 0.03, ((15, W.BLUE, 22), (38, GOLD, 23)), lift=486)
    arc(w, FACE, UP, [(-0.12, -0.20), (0.0, -0.25), (0.12, -0.20)], 22, 18, GOLD, lift=486)


def build(w):
    oldest(w)
    w.part = "gardener"
    for x, z, coat in ((-330, 480, W.BLUE), (350, 430, W.BLUE), (-380, -480, W.BLUE)):
        person(w, np.array([float(x), -642.0, float(z)]), UP, W.unit(np.array([x, 0, 60.0])), RUBY if x > 0 else JADE, GOLD, 2.0, ((0.9, 0.6), (0.9, 0.2)))
    w.part = "trolley"
    for x, z in ((-120, 700), (420, -500)):
        c = np.array([float(x), -600.0, float(z)])
        for y in (0, 90):
            w.plate(c + UP * y, UP, X, (108, 13, 160), RUBY)
            for q in (-1, 1):
                lettuce(w, c + UP * (y + 10) + X * 42 * q, UP, 0.72, JADE, GOLD, q)
        for q in (-1, 1):
            for g in (-1, 1):
                w.rod([c + X * 74 * q + Z * 46 * g - UP * 34, c + X * 74 * q + Z * 46 * g + UP * 120], 11, 11, 50, GOLD, normal=Z)
    shelves(w)
    tunnel(w)
    w.part = "ground"
    for ix in range(-9, 10):
        for iz in range(-10, 11):
            c = np.array([ix * 88.0, -655.0, iz * 88.0])
            if np.linalg.norm(c) < 1105:
                w.plate(c, UP, X, (83, 15, 83), JADE if abs(ix) == 2 else W.BLUE)
    w.part = "wall_"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "leaf", "gardener", "salad", "trolley", "lamp", "pipe", "rib", "shelf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Canopy", "cytoplasm": ("Teatime", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
]
HIVES = []
