"""The inside of a pelican's beak, at half past eight in the morning, with everybody in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, hull, limb, loose, stare, turned

KEY = "alwaysroom"
SEED = 1787
NAME = "There Is Always Room for One More"
DESCRIPTION = "It is not a good time to travel. They were all in the bay a minute ago, going to work, and then the roof came down. The core is a haddock. He has been standing next to the same herring for some time now, and neither of them has said a word, because you do not. Everybody is holding on to something. Somebody has a hat on. Somebody's elbow is in somebody. There is a crab by the doors, and he has not moved down inside, although he can see perfectly well that there is space. Every so often it opens, and there is a great deal of light, and they all think that this must be it. But it is only some more people getting on. The haddock is looking at the ceiling. He is fairly sure that this one does not stop at the harbour."
ORIGIN = {
    "maker": "a big appetite, a small bay, and good manners",
    "today": "a stretchy skin can hold more than the one who owns it",
    "needs": "fish of every size packed in a round ribbed bag, all facing the doors, under two long bars of a beak",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


def pouch(w):
    """It stretches."""
    w.part = "pouch"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + 0.62 * math.pi * (a + 0.5) / rows * 1.16
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 118)))
        for b in range(n):
            g = math.tau * b / n
            fold = math.cos(17 * g)
            d = at(la, g)
            if d @ W.unit(Z + UP * 0.1) > 0.93:
                continue
            w.plate(d * (WALL + 4 - 26 * max(0, fold) * math.cos(la)), W.unit(d + W.unit(np.cross(UP, d)) * 0.34 * math.sin(17 * g)), W.unit(np.cross(d, np.cross(UP, d))), (math.tau * math.cos(la) * WALL / n * 0.90, 20, math.pi * WALL * 0.72 / rows * 0.90), W.BLUE)


def beak(w):
    """Two long bars, and a lid."""
    w.part = "beak"
    for e in (-1, 1):                                           # the bottom half is only an edge
        P = [X * e * 720 * math.sin(math.pi * (0.06 + 0.90 * t)) ** 0.7 + Z * (900 - 1880 * t) + UP * 500 for t in np.linspace(0, 1, 12)]
        limb(w, P, 50, GOLD, 74, lambda t: 1.15 - 0.45 * t)
    for i in range(16):                                         # the top half is a roof, with a ridge
        t = (i + 0.5) / 16
        z = 860 - 1720 * t
        half = 620 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7
        for j in range(-4, 5):
            x = half * j / 4.4
            y = 800 + 150 * (1 - (j / 4.4) ** 2) - 90 * t
            q = X * x + UP * y + Z * z
            if np.linalg.norm(q) > 1150:
                q = W.unit(q) * 1150
            w.plate(q, W.unit(UP + X * 0.10 * j), Z, (half / 4.4 * 0.90, 24, 96), GOLD if j in (-4, 0, 4) else W.BLUE)
    limb(w, [-Z * 900 + UP * 700, -Z * 1010 + UP * 560, -Z * 980 + UP * 440], 44, GOLD, 48, lambda t: 1.1 - 0.7 * t)


def fish(w, c, look, up, team, size, k, tall=1.0):
    """Travelling."""
    p, f, u, s = loose(c, up, look)
    size *= 1.28
    b = Big(w, c, size)
    other = GOLD if team == JADE else JADE if team == RUBY else RUBY
    hull(b, p(0, 0), f, u, [(-104, 14 * tall, 7, 0), (-60, 34 * tall, 17, 0), (0, 56 * tall, 28, 0), (52, 50 * tall, 28, 0), (88, 28 * tall, 18, 0), (104, 12, 9, 0)], team, pane=26, thick=10)
    for e in (-1, 1):
        b.plate(p(-128, 26 * tall * e), s, W.unit(-f + u * 0.9 * e), (32, 9, 54), team)
        b.ring(p(66, 14, 27 * e), s * e, 11, 8, 9, 7, W.BLUE, fill=0.9)
        b.plate(p(66, 14, 31 * e), s * e, u, (9, 9, 9), other)
        b.plate(p(18, -10, 36 * e), W.unit(s * e - f * 0.4), W.unit(-f - u * 0.4), (24, 7, 36), other)
        b.plate(p(94, -8, 13 * e), W.unit(s * e + f * 0.3), W.unit(f - u * 0.3), (5, 8, 22), other)     # not enjoying it
    for j in range(4):
        b.plate(p(-30 + 24 * j, 62 * tall - 3 * (j - 1.4) ** 2), s, W.unit(u - f * 0.5), (20, 8, 28), team)


CROWD = [  # where, how high, size, team, how tall a fish
    (0.40, 0.06, 1.55, JADE, 1.0), (0.78, -0.42, 1.45, RUBY, 1.25), (0.22, -0.46, 1.50, GOLD, 0.8), (0.66, 0.40, 1.30, GOLD, 1.0), (0.10, 0.38, 1.35, RUBY, 0.9),
    (2.74, 0.04, 1.55, GOLD, 1.2), (2.36, -0.42, 1.45, JADE, 0.9), (2.94, -0.46, 1.50, RUBY, 1.0), (2.48, 0.40, 1.30, RUBY, 1.1), (3.06, 0.38, 1.35, JADE, 1.0),
    (3.42, -0.04, 1.6, RUBY, 1.0), (3.88, 0.24, 1.5, GOLD, 1.2), (4.30, -0.12, 1.7, JADE, 1.1), (4.74, 0.26, 1.5, RUBY, 0.9), (5.16, -0.10, 1.65, GOLD, 1.0), (5.62, 0.24, 1.5, JADE, 1.2), (6.02, -0.04, 1.55, RUBY, 0.9),
    (3.70, -0.52, 1.5, JADE, 0.9), (4.40, -0.58, 1.5, GOLD, 1.0), (5.02, -0.56, 1.5, RUBY, 1.2), (5.70, -0.52, 1.5, GOLD, 0.9), (1.05, -0.90, 1.4, JADE, 1.0), (2.05, -0.92, 1.4, GOLD, 1.0), (3.30, -0.98, 1.4, RUBY, 1.0), (4.70, -1.02, 1.4, JADE, 1.1), (5.95, -0.98, 1.4, JADE, 1.0)]


def straps(w):
    """Everybody is holding on to something."""
    w.part = "strap"
    for i, (x, z) in enumerate(((-330, 420), (330, 420), (-480, 60), (480, 60), (-450, -330), (450, -330), (-160, -640), (160, -640), (-300, -560), (300, -560))):
        top = X * x + UP * 830 + Z * z
        limb(w, [top, top - UP * 170], 9, W.BLUE, 34)
        w.ring(top - UP * 226, Z, 52, 18, 16, 12, (JADE, RUBY)[i % 2], fill=0.93)


def crab(w):
    """There is space."""
    w.part = "crab"
    c = at(-0.52, 1.50) * 850
    p, f, u, s = loose(c, UP, Z)
    hull(w, p(0, 0), s, u, [(-86, 10, 14, 0), (-50, 36, 44, 0), (0, 46, 56, 0), (50, 36, 44, 0), (86, 10, 14, 0)], RUBY, pane=27, thick=12)
    for e in (-1, 1):
        for j in range(3):
            limb(w, [p(-24 + 24 * j, -8, 74 * e), p(-30 + 30 * j, 16, 126 * e), p(-34 + 34 * j, -62, 156 * e)], 9, RUBY, 24)
        limb(w, [p(30, 8, 70 * e), p(66, 42, 116 * e), p(70, 96, 104 * e)], 13, RUBY, 24)
        for j in (-1, 1):
            w.plate(p(70, 132, (104 + 17 * j) * e), f, W.unit(u + s * 0.30 * j * e), (22, 24, 52), GOLD)
        limb(w, [p(40, 40, 20 * e), p(44, 78, 22 * e)], 6, RUBY, 16)
        ball(w, p(46, 90, 22 * e), 14, u, W.BLUE, 12, 8)


def haddock(w):
    """He is looking at the ceiling."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.30, ((26, RUBY, 50), (72, W.BLUE, 34), (106, GOLD, 28)))
    arc(w, FACE, UP, [(-0.34, -0.36), (-0.18, -0.27), (0, -0.24), (0.18, -0.27), (0.34, -0.36)], 40, 24, RUBY)
    arc(w, FACE, UP, [(-0.22, -0.46), (0, -0.40), (0.22, -0.46)], 26, 20, RUBY)
    w.part = "fin"
    for e in (-1, 1):
        for i in range(5):
            d = dirn(1.42 * e, 0.24 - 0.15 * i)
            for j in range(3):
                w.plate(d * (490 + 54 * j) - Z * 20 * j, W.unit(Z + UP * 0.1), W.unit(d + UP * (0.25 - 0.14 * i)), (46, 16, 52), GOLD if j == 2 else JADE)
    for i in range(9):                                          # it has gone flat, in the crush
        d = W.unit(UP * math.cos(0.17 * i - 0.55) - Z * math.sin(0.17 * i - 0.55))
        for j in range(2 + (2 < i < 7)):
            w.plate(d * (490 + 52 * j) - Z * 18 * j, X, W.unit(d - Z * 0.3), (60, 16, 50), GOLD if j else JADE)
    w.part = "tie"                                              # it is a weekday
    d = dirn(0, -0.62)
    w.plate(d * 500, d, W.unit(np.cross(d, X)), (76, 30, 54), GOLD)
    for j in range(4):
        d = dirn(0, -0.76 - 0.13 * j)
        w.plate(d * 494, d, W.unit(np.cross(d, X)), (54 + 14 * j, 26, 56), GOLD if j % 2 else RUBY)


def build(w):
    haddock(w)
    beak(w)
    w.part = "fish"
    for k, (lo, la, size, team, tall) in enumerate(CROWD):
        d = at(la, lo)
        side = np.cross(UP, W.unit(d - UP * d[1]))
        side = side if side[2] > 0 else -side                   # all facing the doors
        look = W.unit(side * 1.0 + Z * 0.25 + UP * 0.16 * math.sin(k * 2.1)) if abs(d[2]) < 0.86 else W.unit(X * (-1) ** k + Z * 0.3 + UP * 0.12 * math.sin(k * 2.1))
        fish(w, d * 890, look, UP + side * 0.12 * math.sin(k * 1.3), team, size, k, tall)
        if k in (0, 11, 15):                                    # somebody has a hat on
            turned(w, d * 890 + look * 38 * size + UP * 78 * tall * size, UP, [(0, 50), (8, 48), (10, 31), (58, 28), (62, 6)], lambda t, f: RUBY if team != RUBY else GOLD, course=17, pane=22, thick=9)
    straps(w)
    crab(w)
    pouch(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > -0.35 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.12, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tie", "crab", "fish", "fin", "beak", "strap", "pouch")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 60, UP, 118),
    "side": eye(at(0.10, 1.10) * 700, at(0.0, 0.40) * 960, UP, 98),
    "back": eye(X * 600 - Z * 200 + UP * 100, -Z * 900 + UP * 60, UP, 112),
    "crab": eye(at(-0.10, 1.75) * 1000, at(-0.52, 1.50) * 800, UP, 84),
}
PARTS = {"nucleus": "Bakes", "membrane": "Bottles", "cytoplasm": ("Goodcatch", "clumps"), "sky": "Waders"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Minnow", "element": "Mass", "count": 4},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Krill", "element": "Charge", "count": 4},
    {"species": "Pike", "element": "Space", "count": 4},
    {"species": "Crab", "element": "Mass", "count": 3},
]
HIVES = []
