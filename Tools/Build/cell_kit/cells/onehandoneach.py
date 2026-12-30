"""A crack full of clear cold water, with one half of the world on the left and the other half on the right."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "onehandoneach"
SEED = 3581
NAME = "An Inch Further Apart Every Year"
DESCRIPTION = "That is America, on that side. That is Europe, on this side. They used to be the same thing, and they were very close, and then something came up between them. Nobody was to blame. They go about an inch a year. It is not much. You would not notice it over dinner. But there is a crack now, and it goes right down, and it has filled up with the clearest water that there is, because it has come through thirty miles of stone and it took a hundred years over it. The core has got hold of both sides. It has one hand on each. It has had them there since it was quite a narrow crack, and it thinks that if it just holds on until they have had time to talk about it, then it will be all right. Its arms did not use to be this long."
ORIGIN = {
    "maker": "two halves of a world who have each got a point",
    "today": "you can love both of them and still not be able to stop it",
    "needs": "two cliffs of square blocks with a deep blue crack between them, one in cyan and one in orange, a round core with very long arms and a hand on each cliff, waving weed, light coming down, and divers",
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


def cliffs(w):
    """They used to be the same thing."""
    r = np.random.default_rng(21)
    for e, team in ((-1, GOLD), (1, JADE)):
        for iy in range(-11, 12):
            for iz in range(-11, 9):
                step = round(1.6 * math.sin(iy * 0.55 + 1.7 * math.sin(iz * 0.5 + e)) + 1.0 * math.sin(iz * 0.9 + iy * 0.3 * e))
                x = 760 + 54 * step + 3.0 * abs(iy)
                c = np.array([e * x, iy * 92.0, iz * 92.0 + 46 * (iy % 2)])
                far = np.linalg.norm(c)
                if far > 1120:
                    continue
                w.part = "cliff"
                w.plate(c, X * e, UP, (87, 18, 87), team if (iy + step) % 4 == 0 else W.BLUE)
                nxt = round(1.6 * math.sin((iy + 1) * 0.55 + 1.7 * math.sin(iz * 0.5 + e)) + 1.0 * math.sin(iz * 0.9 + (iy + 1) * 0.3 * e))
                if nxt > step and iy < 11:                          # the top of a block, where it steps back
                    w.part = "step"
                    wide = 54 * (nxt - step) - 14
                    w.plate(c + UP * 46 + X * e * (wide / 2 + 12), UP, Z, (wide, 14, 85), team)


def hold(w):
    """It has one hand on each."""
    for e, team in ((-1, RUBY), (1, RUBY)):
        w.part = "arm"
        a = np.array([e * 425.0, 90, 130])
        b = np.array([e * 705.0, 175, 200])
        limb(w, [a, (a + b) / 2 - UP * 34, b], 40, team, 38, lambda t: 1.15 - 0.35 * t)
        w.part = "hand"
        for j in range(4):
            g = -0.75 + 0.50 * j
            o = UP * math.cos(g) + Z * math.sin(g)
            w.rod([b + X * e * 20 + o * 30, b + X * e * 26 + o * 78, b + X * e * 40 + o * 118], 23, 19, 36, team, normal=X)
        w.rod([b + X * e * 14 - Z * 28 - UP * 6, b + X * e * 20 - Z * 84 + UP * 12], 25, 19, 34, team, normal=X)


def weed(w):
    """It goes right down."""
    w.part = "weed"
    r = np.random.default_rng(3)
    for k in range(56):
        e = 1 if k % 2 else -1
        z = -820 + 1420 * r.random()
        y = -640 + 760 * r.random()
        c = np.array([e * (640 + 30 * r.random()), y, z])
        if not 560 < np.linalg.norm(c) < 960:
            continue
        long = r.uniform(170, 300)
        pts = [c + UP * long * t + X * -e * 26 * math.sin(5 * t + k) + Z * 22 * math.sin(4 * t + 2 * k) for t in np.linspace(0, 1, 9)]
        w.rod(pts, 24, 9, 34, RUBY if k % 3 else JADE if e < 0 else GOLD, normal=Z, taper=lambda t: 1.1 - 0.75 * t)


def divers(w):
    w.part = "diver"
    for c, f, team in ((np.array([-330.0, 560, 420]), X * 0.8 - UP * 0.5 - Z * 0.3, GOLD), (np.array([360.0, 640, 60]), -X * 0.6 - UP * 0.6 + Z * 0.4, JADE), (np.array([240.0, -610, 460]), -X + UP * 0.3, GOLD)):
        f = W.unit(f)
        u = W.unit(UP - f * (f @ UP))
        s = np.cross(u, f)
        limb(w, [c - f * 60, c + f * 44], 27, team, 28)
        ball(w, c + f * 78, 24, u, RUBY, 20, 10)
        limb(w, [c + u * 42 - f * 40, c + u * 42 + f * 34], 15, W.BLUE, 28)
        for e in (-1, 1):
            w.rod([c - f * 66 + s * 15 * e, c - f * 150 + s * 22 * e + u * 16 * e], 17, 15, 32, team, normal=u)
            w.plate(c - f * 188 + s * 24 * e + u * 24 * e, W.unit(u - f * 0.3 * e), f, (40, 9, 62), RUBY)
            w.rod([c + f * 40 + s * 28 * e, c + f * 104 + s * 58 * e], 14, 13, 32, team, normal=u)
        for j in range(5):
            w.ring(c + f * 96 + UP * (60 + 52 * j) + X * 14 * math.sin(2 * j), Z, 9 + 3 * j, 9, 8, 7, W.BLUE, fill=0.8)


def light(w):
    """The clearest water that there is."""
    w.part = "light"
    for k in range(11):
        x = -470 + 94 * k
        z = -480 + 230 * (k % 4)
        a, b = np.array([x, 960.0, z]), np.array([x * 0.72 - 90, 560.0 - 60 * (k % 3), z + 60])
        if np.linalg.norm(a) < 1130:
            w.rod([a, b], 30, 10, 96, W.BLUE, normal=Z)


def build(w):
    hold(w)
    divers(w)
    weed(w)
    cliffs(w)
    light(w)
    w.part = "bed"
    for ix in range(-7, 8):
        for iz in range(-9, 9):
            c = np.array([ix * 96.0, -900.0 + 36 * ((ix * 5 + iz * 3) % 4), iz * 96.0])
            if np.linalg.norm(c) < 1130:
                w.plate(c, UP, X, (89, 18, 89), W.BLUE)
    w.part = "mouth"
    stare(w, FACE, UP, -0.24, 0.16, ((17, W.BLUE, 24), (50, JADE, 26)))
    stare(w, FACE, UP, 0.24, 0.16, ((17, W.BLUE, 24), (50, GOLD, 26)))
    arc(w, FACE, UP, [(-0.20, -0.26), (-0.10, -0.20), (0.0, -0.23), (0.10, -0.20), (0.20, -0.26)], 24, 20, RUBY)
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.12 * e, 0.40), (0.24 * e, 0.36), (0.36 * e, 0.28)], 20, 18, RUBY)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "arm", "mouth", "diver", "weed", "step", "cliff")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Bigtank", "cytoplasm": ("Halfandhalf", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Eel", "element": "Mass", "count": 3},
    {"species": "Koi", "element": "Time", "count": 2},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
