"""The first yard of a very long tapestry, with a king in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, stare, turned

KEY = "howitends"
SEED = 2797
NAME = "Nobody Has Told Him How It Ends"
DESCRIPTION = "It is seventy yards long. It is wool, on linen. There are six hundred people in it, and two hundred horses, and five dogs. The core is the king, and he is in the first yard, on a cushion, having his dinner. It is a very good dinner. Everybody is being nice to him. There is a star with a tail that has come up over the roof, and they are all pointing, and he has said that it is probably a good sign. He has noticed that people from further along do not quite like to look at him. There are some boats being built. He can see them, a little way down. There is somebody at yard thirty with a great many arrows. He asked the horse, and the horse said, how are you enjoying your dinner. The ladies who made it have been very kind. They have not cut the thread. They left the needle in, just there, at the end. So nobody can say for certain that it is finished."
ORIGIN = {
    "maker": "some ladies with eight colours of wool",
    "today": "in a picture it is always still the good part somewhere",
    "needs": "rows of little stitched riders, ships and archers marching round and round the wall between borders of beasts, a star with a tail, a needle as long as a bus, and a king with a goblet who has not been told",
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

RIDER = """
......rr.........
.....rggr....r...
......gg.....r...
.....rrrr....r...
....rrrrrrrrrr...
....rrrr.....r.jj
...jjrrjjjjj.rjjj
.jjjjrrjjjjjjjj.j
j.jjjgrjjjjjjj...
j.jjjgjjjjjjj....
..jj.g...jj.jj...
..j......j...jj..
.jj.....jj.....j.
"""
SHIP = """
.........r.........
.........r.........
.....ggjjrjjgg.....
....ggjjgrgjjgg....
...ggjjggrggjjgg...
...ggjjggrggjjgg...
g........r........g
gg...o.o.r.o.o...gg
.gg..j.j.r.j.j..gg.
.rrrrrrrrrrrrrrrrr.
..ggggggggggggggg..
...rrrrrrrrrrrrr...
"""
ARCHER = """
...gg.......
...gg..j....
..rrrr..j...
.rrrrrrr.j..
.r.rr.ggggggg
...rr....j..
...rr...j...
..jjjj.j....
..j..j......
..j..j......
.gg.gg......
"""
STAR = """
......g....................
...g..g..g.....rrr.....rrr.
....ggggg...rrr...rrrrr....
..ggggggggrrr..rrr.........
....ggggg.rrrrr...rrrrrr...
...g..g..g...rrrr..........
......g.........rrrr..rrr..
"""
BEAST = """
jj.......j.
jjj.....jj.
..jjjjjjj..
..jjjjjj...
..j.j..j...
.jj.jj.jj..
"""
CELLS = {"r": RUBY, "g": GOLD, "j": JADE, "o": GOLD}


def stitch(w, part, art, la, lo, size, swap=None, r=1075):
    """It is wool, on linen."""
    rows = art.strip("\n").split("\n")
    wide = max(len(k) for k in rows)
    w.part = part
    for j, row in enumerate(rows):
        y = la + ((len(rows) - 1) / 2 - j) * size / r
        for i, c in enumerate(row):
            if c == ".":
                continue
            d = at(y, lo + (i - wide / 2) * size / (r * math.cos(la)))
            if d @ Z > 0.80:
                continue
            team = CELLS[c]
            if swap:
                team = swap.get(c, team)
            east = W.unit(np.cross(UP, d))
            lean = 0.5 if (i + j) % 2 else -0.5                 # every stitch lies on the slant
            w.plate(d * r, d, W.unit(np.cross(d, east) + east * lean), (size * 0.80, 13, size * 0.93), team)


def linen(w):
    w.part = "linen"
    rows = 24
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 190)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z < 0.80:
                w.plate(d * (WALL + 10), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.94, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)


def story(w):
    """There are six hundred people in it."""
    other = {"r": JADE, "j": RUBY}
    third = {"j": GOLD, "g": JADE}
    for k in range(9):
        stitch(w, "rider", RIDER, 0.02, math.tau * (k + 0.5) / 9, 31, (None, other, third)[k % 3])
    for k in range(5):
        stitch(w, "ship", SHIP, -0.58, math.tau * (k + 0.25) / 5 + 0.3, 32, (None, third)[k % 2])
    for k in range(8):
        if k % 4 != 3:
            stitch(w, "archer", ARCHER, 0.54, math.tau * k / 8 - 0.4, 30, (None, other)[k % 2])
    stitch(w, "star", STAR, 0.60, -math.pi / 2 - 0.68, 30)
    for la, m in ((0.29, 0), (-0.29, 1)):                       # a border of beasts, top and bottom
        for k in range(15):
            stitch(w, "beast", BEAST, la, math.tau * (k + 0.5 * m) / 15, 19, (None, {"j": RUBY}, {"j": GOLD})[k % 3])
        w.part = "border"
        for e in (-1, 1):
            n = 74
            for i in range(n):
                d = at(la + 0.066 * e, math.tau * i / n)
                if d @ Z < 0.80:
                    w.plate(d * 1078, d, W.unit(np.cross(UP, d) + UP * (0.30 if i % 2 else -0.30)), (12, 12, 86), RUBY)


def needle(w):
    """They left the needle in, just there."""
    w.part = "needle"
    a, b = np.array([-900.0, -260.0, 380.0]), np.array([-480.0, -560.0, 640.0])
    limb(w, [a, (a + b) / 2, b], 17, JADE, 36, lambda t: 1.2 - 0.9 * t)
    d = W.unit(b - a)
    w.ring(a - d * 40, W.unit(np.cross(d, UP)), 38, 12, 16, 12, JADE, fill=0.95)
    w.part = "thread"
    pts = [a - d * 40, a - d * 90 + UP * 120, a + np.array([80.0, 300, -60]), a + np.array([30.0, 470, -180]), a + np.array([-10.0, 560, -330])]
    limb(w, pts, 9, RUBY, 28)


def king(w):
    """It is a very good dinner."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.32 * e, 0.10, ((20, RUBY, 34), (52, W.BLUE, 32), (72, RUBY, 14)))
        arc(w, Z, UP, [(0.16 * e, 0.38), (0.32 * e, 0.43), (0.48 * e, 0.38)], 22, 18, RUBY)
        limb(w, [spot(Z, 0.04 * e, -0.20, 500)[0], spot(Z, 0.22 * e, -0.26, 505)[0], spot(Z, 0.44 * e, -0.20, 505)[0], spot(Z, 0.56 * e, -0.08, 505)[0]], 20, RUBY, 28, lambda t: 1.2 - 0.7 * t)
    arc(w, Z, UP, [(-0.20, -0.36), (0.0, -0.44), (0.20, -0.36)], 24, 18, RUBY)
    w.part = "crown"
    for i in range(26):
        g = math.tau * i / 26
        o = X * math.cos(g) + Z * math.sin(g)
        c = UP * 425 + o * 235
        w.plate(c, o, UP, (54, 15, 46), JADE)
        if i % 2 == 0:
            for k in range(3):
                w.plate(c + UP * (38 + 25 * k), o, UP, (46 - 15 * k, 14, 24), JADE)
            ball(w, c + UP * 122, 15, UP, RUBY, 12, 8)
    w.part = "goblet"
    c = np.array([390.0, -360.0, 470.0])
    turned(w, c, UP, [(-70, 48), (-62, 46), (-50, 12), (0, 12), (14, 42), (80, 56)], lambda t, a: JADE if t < 0.85 else RUBY, 21, 22, 9)
    limb(w, [np.array([430.0, -440.0, 220.0]), np.array([470.0, -430.0, 350.0]), c + X * 60 - UP * 14], 36, RUBY, 30)
    ball(w, c + X * 44 - UP * 12 + Z * 14, 34, UP, GOLD, 21, 9)


def build(w):
    king(w)
    needle(w)
    story(w)
    linen(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crown", "goblet", "needle", "thread", "star", "rider", "ship", "archer", "beast", "border")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Tapestry", "cytoplasm": ("Spice", "layers"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Fritillary", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Crane", "element": "Time", "count": 4},
    {"species": "Swan", "element": "Charge", "count": 4},
    {"species": "Stag", "element": "Space", "count": 4},
    {"species": "Badger", "element": "Mass", "count": 3},
]
HIVES = []
