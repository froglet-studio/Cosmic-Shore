"""The cave where they keep the night in the daytime, at about half past four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, turned

KEY = "notonuntil"
SEED = 2087
NAME = "She Is Not On Until Nine"
DESCRIPTION = "The core is the moon. She is not on until nine. She has got her curlers in, and her feet up, and there is a cup of tea somewhere. All of the stars are on their pegs. They come in at dawn, one after another, a bit grubby, and they are washed, and dried, and hung up in the right order, because there is a right order, and people do notice. There is one in the tub now. It does not like having its points done. The very small ones go in a jar. The dark is over there, folded, and somebody has been round it for moths. In ten minutes there will be a bell, and everyone will run about, and it will be no use asking where anything is. She will take her curlers out. She will go up slowly, behind the hill, as if she had not hurried. They always say ah."
ORIGIN = {
    "maker": "a cave where the night is put away",
    "today": "it takes a great many people for something to look as if it just happened",
    "needs": "the moon with her curlers in, stars as tall as houses hung on pegs all round her, one in a tub of suds, and the dark folded up on a shelf",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def moon(w):
    """She has got her curlers in."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.06, ((22, JADE, 42), (60, W.BLUE, 32), (84, RUBY, 18)), lid=0.25, colour=JADE)
        limb(w, [dirn(0.13 * e, 0.36) * 490, dirn(0.31 * e, 0.44) * 496, dirn(0.48 * e, 0.36) * 488], 12, RUBY, 38)
        for i in (-1, 0, 1):
            limb(w, [dirn((0.42 + 0.07 * i) * e, 0.19 - 0.04 * abs(i)) * 494, dirn((0.50 + 0.10 * i) * e, 0.28 - 0.03 * i) * 520], 7, RUBY, 30)
    arc(w, FACE, UP, [(-0.18, -0.28), (0, -0.35), (0.18, -0.28)], 26, 24, RUBY)
    turned(w, dirn(0, -0.10) * 442, dirn(0, -0.10), [(0, 38), (34, 34), (62, 24), (70, 7)], lambda t, q: JADE, course=26, pane=28, thick=11)
    w.part = "crater"
    for x, y, r in ((0.62, -0.42, 34), (-0.58, -0.34, 26), (0.98, 0.10, 40), (-1.10, -0.10, 44), (-0.12, -0.66, 30), (2.2, 0.2, 50), (3.0, -0.4, 60), (-2.2, -0.3, 40)):
        d = dirn(x, y)
        w.ring(d * 473, d, r, 16, 18, 14, W.BLUE, fill=0.94)
    w.part = "curler"
    for row, (la, n) in enumerate(((0.92, 9), (1.22, 6))):
        for i in range(n):
            d = at(la, math.pi / 2 + (i - (n - 1) / 2) * (math.tau / n if row else 0.55))
            a = W.unit(np.cross(UP, d))
            for g in range(8):
                o = d * math.cos(math.tau * g / 8) + np.cross(a, d) * math.sin(math.tau * g / 8)
                for m in (-1, 0, 1):
                    w.plate(d * 526 + o * 42 + a * 44 * m, o, a, (30, 13, 40), JADE if m else RUBY)
            limb(w, [d * 526 - a * 90, d * 526 + a * 90], 7, W.BLUE, 30)
    ball(w, UP * 520, 50, UP, RUBY, 28, 10)


def star(w, c, n, up, r, team, edge, tilt=0.0):
    """A solid star with five points."""
    n = W.unit(n)
    u = W.unit(up - n * float(up @ n))
    s = np.cross(u, n)
    for k in range(5):
        g = math.tau * k / 5 + tilt
        o = u * math.cos(g) + s * math.sin(g)
        x = np.cross(n, o)
        for e in (-1, 1):                                       # a front and a back, leaning together at the edges
            for j in range(4):
                q = 0.16 + 0.215 * j
                half = 0.36 * (1 - q) * 1.0 * r + 0.02 * r if j else 0.27 * r
                lift = 0.17 * r * (1 - q) + 0.02 * r
                for h in (-1, 1):
                    w.plate(c + o * r * q + x * h * half * 0.5 + n * e * lift, W.unit(n * e + o * 0.17 + x * h * 0.42), o, (half * 0.97, max(7, r * 0.05), r * 0.205), team)


def pegs(w):
    """Because there is a right order, and people do notice."""
    n = 0
    for la, los, r, big in ((0.10, (0.36, 2.78, 3.75, 4.71, 5.67), 860, 196), (0.62, (0.80, 2.34, 3.30, 4.25, 5.18, 6.12), 890, 156), (-0.52, (0.42, 2.72, 3.75, 4.71, 5.67), 880, 128)):
        for lo in los:
            c = at(la, lo) * r
            look = W.unit(-c * np.array([1, 0.6, 1]) + Z * 640)
            w.part = "star"
            tm, ed = ((GOLD, RUBY), (JADE, GOLD), (GOLD, JADE), (RUBY, GOLD))[n % 4]
            star(w, c, look, UP, big, tm, ed, 0.10 * math.sin(n * 2.1))
            w.part = "peg"
            top = c + UP * big * 1.02
            limb(w, [top, top + UP * 46], 5, W.BLUE, 24)
            back = W.unit(c * np.array([1, 0, 1]))
            limb(w, [top + UP * 50 - back * 20, top + UP * 52 + back * 60], 9, GOLD, 26)
            n += 1


def washing(w):
    """It does not like having its points done."""
    c = at(-0.96, 1.57) * 830
    w.part = "tub"
    turned(w, c - UP * 70, UP, [(0, 128), (70, 158), (140, 172), (150, 186)], lambda t, q: RUBY if t < 0.88 else GOLD, course=42, pane=46, thick=14)
    for i in range(34):
        g = i * 2.39996
        r = 150 * math.sqrt((i + 0.5) / 34)
        ball(w, c + UP * (72 + 18 * math.sin(i * 1.3) + 18 * (1 - r / 150)) + X * r * math.cos(g) + Z * r * math.sin(g), 20 + 9 * abs(math.sin(i)), UP, W.BLUE, 19, 6)
    w.part = "star"
    star(w, c + UP * 190, W.unit(Z + UP * 0.25), UP, 130, GOLD, RUBY, 0.35)
    for e in (-1, 1):
        w.plate(c + UP * 200 + X * 24 * e + Z * 42, W.unit(Z + UP * 0.25), UP, (14, 9, 19), RUBY)
    limb(w, [c + UP * 160 - X * 26 + Z * 40, c + UP * 170 + Z * 44, c + UP * 160 + X * 26 + Z * 40], 6, RUBY, 24)      # not at all
    w.part = "helper"
    for e, team in ((-1, JADE), (1, RUBY)):
        a = c + X * 285 * e + UP * 20 + Z * 20
        q, f, u, s, h = person(w, a, W.unit(-X * e + Z * 0.5), team, GOLD, 0.95)
        for k in (-1, 1):
            limb(w, [q(4, 14, 28 * k), q(40, 24, 30 * k), q(82, 40, 16 * k)], 9, team, 24)
        if e > 0:
            box(w, q(96, 44), f, u, s, (30, 26, 60), W.BLUE)
            for i in range(4):
                w.plate(q(108, 32, -22 + 15 * i), f, u, (6, 8, 22), GOLD)
        turned(w, h + u * 20, UP, [(0, 40), (8, 34), (26, 30), (36, 8)], lambda t, x: W.BLUE, course=20, pane=24, thick=7)


def the_dark(w):
    """Folded, and somebody has been round it for moths."""
    w.part = "dark"
    c = at(-0.30, 3.60) * 870
    n = W.unit(-c * np.array([1, 0, 1]))
    s = np.cross(UP, n)
    for j in range(7):
        for i in range(-3, 4):
            for z in (-1, 1):
                w.plate(c + s * 62 * i + UP * (30 * j - 90) + n * 30 * z, W.unit(UP + n * 0.05 * (-1) ** j), s, (58, 22, 60), W.BLUE if j % 2 else JADE)
    w.part = "jar"                                              # the very small ones
    c = at(-0.30, 5.82) * 870
    turned(w, c - UP * 90, UP, [(0, 88), (150, 96), (180, 66), (200, 70)], lambda t, q: W.BLUE, course=62, pane=26, thick=7, skip=lambda q: int(q[1] / 9) % 2 == 0)
    for i, d in enumerate(W.fibonacci(16)):
        star(w, c + d * np.array([56, 74, 56]) - UP * 10, W.unit(d + Z * 0.2), UP, 25, GOLD, GOLD, i)


def build(w):
    moon(w)
    washing(w)
    pegs(w)
    the_dark(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z < -0.15 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -1.30)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "curler", "crater", "helper", "tub", "star", "peg", "dark", "jar", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "tub": eye(Z * 940 - UP * 330, at(-0.86, 1.57) * 830, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "pegs": eye(X * 260 + Z * 900 + UP * 60, X * 820 + Z * 200 + UP * 200, UP, 92),
}
PARTS = {"nucleus": "Armillary", "membrane": "Foam", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Draco", "element": "Space", "count": 2},
    {"species": "Firefly", "element": "Mass", "count": 3},
]
HIVES = []
