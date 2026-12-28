"""A cave in a jungle, in the pitch dark, with a dreadful noise in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "onlythebirds"
SEED = 3631
NAME = "It Is Only the Birds"
DESCRIPTION = "People used to run. There was a scream, and then there was a cough, and then there was a sort of a tearing sound, and it came from everywhere, and nobody ever stayed to find out. It is only the birds. They are perfectly nice. They live in the dark because it is quiet, or it was before they moved in, and they find their way about by clicking. You can hear them doing it. Click, and that is a wall. Click click, that is Maureen. They go out at night for fruit, and they give it all to the baby. The core is the baby. It does not do anything but eat. It is nearly twice as heavy as its father, and it is too fat to fly, and he goes on bringing it things, and he looks a bit thinner every day, and he has never been so proud."
ORIGIN = {
    "maker": "a dark cave, a lot of fruit, and a father",
    "today": "the worst noise in the world is somebody else's family having tea",
    "needs": "a very round baby bird with its beak wide open, big birds on spread wings coming in through rings of sound, round nests on every ledge with more open beaks in them, and piles of fruit stones",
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


def bird(w, c, fwd, k, team, beat, up=UP):
    """They are perfectly nice."""
    p, f, u, s = loose(c, up, fwd)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)
    limb(w, [q(-60, 0), q(0, 4), q(46, 10)], 22 * k, team, 22 * k, lambda t: 0.6 + 0.5 * math.sin(math.pi * (0.2 + 0.6 * t)))
    ball(w, q(68, 16), 20 * k, u, team, 17 * k, 9)
    w.plate(q(94, 10), W.unit(u + f * 0.4), f, (15 * k, 11, 30 * k), GOLD if team != GOLD else RUBY)
    for e in (-1, 1):
        w.plate(q(78, 24, 17 * e), W.unit(s * e + f * 0.4), u, (11 * k, 8, 11 * k), GOLD if team != GOLD else JADE)
        for j in range(8):                                       # the long feathers
            t = (j + 0.5) / 8
            lift = beat * math.sin(1.7 * t)
            a = q(24 - 26 * t * t, 8 + 96 * lift, (24 + 150 * t) * e)
            o = W.unit(s * e * (1 - 0.35 * t) + u * beat * 0.7 * math.cos(1.7 * t))
            n = W.unit(np.cross(f, o)) * e
            w.plate(a - f * (16 + 26 * t) * k, n, W.unit(f - s * e * 0.5 * t), (19 * k, 9, (92 - 34 * abs(t - 0.35)) * k), team if j % 4 != 2 else W.BLUE)
    for j in range(-2, 3):
        w.plate(q(-104, 0, 12 * j), u, W.unit(-f + s * 0.16 * j), (14 * k, 8, 66 * k), team)


def nest(w, c, inn, k, seed):
    """They give it all to the baby."""
    w.part = "nest"
    for j, r in ((0, 62), (1, 74), (2, 80)):
        w.ring(c + UP * (26 * j) * k, UP, r * k, 24 * k, 13, 14, W.BLUE if j != 2 else JADE, fill=0.92)
    w.part = "chick"
    s = np.cross(UP, inn)
    for e in (-1, 1):
        b = c + UP * 74 * k + s * 31 * e * k
        ball(w, b, 27 * k, UP, W.BLUE, 22 * k, 9, tall=1.1)
        for m in (-1, 1):
            w.plate(b + inn * 26 * k + UP * (18 + 15 * m) * k, W.unit(UP * m - inn * 0.5), inn, (24 * k, 9, 38 * k), GOLD if m > 0 else RUBY)


def baby(w):
    """It does not do anything but eat."""
    w.part = "beak"
    s = np.cross(UP, FACE)
    for m, open_, team in ((1, 0.62, GOLD), (-1, -0.66, GOLD)):
        for j in range(5):
            t = (j + 0.5) / 5
            wide = 330 * (1 - 0.62 * t)
            go = W.unit(FACE * math.cos(open_) + UP * math.sin(open_))
            n = W.unit(np.cross(s, go)) * -m
            c = FACE * 440 - UP * 30 + UP * 42 * m + go * (30 + 190 * t)
            many = max(2, int(wide / 62))
            for k in range(many):
                x = ((k + 0.5) / many - 0.5) * wide
                w.plate(c + s * x + n * -26 * (2 * abs(x) / wide) ** 2, W.unit(n + s * -0.5 * (2 * x / wide)), go, (wide / many * 0.92, 15, 35), team)
    w.part = "throat"
    for r, team in ((52, RUBY), (104, RUBY)):
        w.ring(FACE * 474 - UP * 30, FACE, r, 40, 16, int(r / 6), team, face="axis")
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.66 * e, 0.42, ((18, W.BLUE, 26), (50, JADE, 26)))
    w.part = "down"                                             # a few hairs, standing up
    for k in range(15):
        d = at(1.02 + 0.22 * (k % 3), math.tau * k / 15)
        w.rod([d * 472, d * 540 + UP * 10, d * 590 + UP * 34 + X * 14 * (k % 3 - 1)], 16, 13, 36, JADE, normal=Z)


def build(w):
    baby(w)
    w.part = "bird"
    for x, y, z, k, beat, team in ((-600, 330, 430, 1.9, 0.7, RUBY), (610, 380, 380, 1.8, -0.35, RUBY), (0, 740, 330, 1.7, 0.5, RUBY), (-740, 150, -260, 1.5, -0.3, RUBY), (740, 60, -330, 1.5, 0.7, RUBY), (120, 480, -740, 1.6, 0.4, RUBY)):
        c = np.array([x, y, z], float)
        t = W.unit(np.cross(UP, c) * (1 if x > 0 else -1) - c * 0.6 + Z * 260)
        bird(w, c, t, k, team, beat)
    for k in range(26):
        la = (-0.46, -0.12, 0.24)[k % 3]
        lo = math.tau * (k + 0.3) / 26
        d = at(la, lo)
        if d @ Z > 0.66:
            continue
        inn = W.unit(-np.array([d[0], 0, d[2]]))
        nest(w, d * 985, inn, 0.98, k)
        w.part = "ledge"
        for j in (-1, 0, 1):
            w.plate(d * 1010 - UP * 22 + np.cross(UP, inn) * 74 * j, UP, inn, (68, 15, 150), W.BLUE)
    w.part = "click"                                            # click, and that is a wall
    for c, a, team in ((np.array([-560.0, 300, 560]), W.unit(np.array([0.5, -0.4, 0.8])), JADE), (np.array([600.0, 330, 520]), W.unit(np.array([-0.5, -0.5, 0.8])), JADE)):
        for j in range(4):
            q = c + a * (120 + 66 * j)
            R = 40 + 27 * j
            u, v = W.tangent_pair(a)
            if np.linalg.norm(q) < 1100:
                for k in range(int(R / 5.0)):
                    g = math.tau * k / int(R / 5.0)
                    o = u * math.cos(g) + v * math.sin(g)
                    e = q + o * R
                    if 500 < np.linalg.norm(e) < 1150:
                        w.plate(e, a, np.cross(a, o), (11, 9, 24), team)
    w.part = "stone"
    r = np.random.default_rng(4)
    for k in range(110):
        d = at(-0.86 + 0.28 * r.random(), math.tau * r.random())
        if d @ Z < 0.7:
            w.ring(d * 1040, W.unit(-d + W.unit(r.normal(0, 1, 3)) * 0.6), 13, 26, 10, 6, (GOLD, RUBY, JADE)[k % 3], fill=0.9)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1130, tall=86, wide=94, bump=lambda d: 24 * (math.sin(6 * d[1] + 2 * math.sin(4 * d[0])) > 0))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beak", "throat", "eye", "down", "bird", "chick", "click", "nest", "stone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Batroost", "membrane": "Plumage", "cytoplasm": ("Sprig", "streams"), "sky": "Stalagmites"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "WhipSpider", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
