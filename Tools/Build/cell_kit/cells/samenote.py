"""The inside of a jack-in-the-box, while somebody outside is turning the handle."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "samenote"
SEED = 1439
NAME = "It Is Always the Same Note"
DESCRIPTION = "The inside of a jack-in-the-box, on a carpet somewhere, on a wet afternoon. Somebody has begun to turn the handle. The core is Jack. He knows the tune. He knows how long it is, and he knows which note. It has been the same note since eighteen ninety-four. And every single time, he forgets that he knows. He has his fingers in his ears. He had only just got the kettle on, and there is a cup on the shelf that is going to go everywhere, again. He has asked for a warning. That is what the tune is, they said. Out there somebody small has stopped breathing. It is a very big face, and it is right up against the lid. He would like it to be known that he is much more frightened than they are."
ORIGIN = {
    "maker": "a spring, a handle, and a short tune",
    "today": "a cell is wound up tight for something that it knows is coming, and it is still a surprise",
    "needs": "a box papered in diamonds, a great spring under him, and a handle coming in through the wall",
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

FACE = W.unit(X + Z)
H = 660                                                         # half the box


def jack(w):
    """He knows which note."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.16, [(20, RUBY, 36), (60, W.BLUE, 36), (98, JADE, 32)])
        arc(w, FACE, UP, [(e * 0.14, 0.56), (e * 0.32, 0.56), (e * 0.50, 0.42)], 26, 28, RUBY, lift=502)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 40, 54, UP, RUBY, 28, 15)
    w.part = "mouth"                                            # not a smile
    arc(w, FACE, UP, [(x, -0.40 + 0.05 * (-1) ** k) for k, x in enumerate(np.linspace(-0.34, 0.34, 8))], 30, 30, RUBY, lift=498)
    w.part = "cheek"
    for e in (-1, 1):
        q, m = spot(FACE, 0.58 * e, -0.16, 486)
        for r in (18, 46):
            many = max(5, int(math.tau * r / 30))
            for k in range(many):
                g = math.tau * k / many
                w.plate(q + (W.unit(np.cross(UP, m)) * math.cos(g) + UP * math.sin(g)) * r, m, UP, (25, 16, 25), RUBY)
    w.part = "hat"                                              # three points, three bells
    for k, x in enumerate((-0.95, 0.0, 0.95)):
        a = W.unit(UP * math.cos(x * 0.7) + side * math.sin(x * 0.7)) * 452
        out = side * x
        pts = [a, a + UP * 90 + out * 60, a + UP * 120 + out * 190, a + UP * 20 + out * 270] if k != 1 else [a, a + UP * 90, a + UP * 130 - FACE * 80, a + UP * 60 - FACE * 170]
        limb(w, pts, 104, (JADE, RUBY, JADE)[k], 40, lambda t: 1.1 - 0.78 * t)
        ball(w, pts[-1] - UP * 34, 38, UP, GOLD, 24, 12)
    for a in range(2):
        for k in range(34):
            g = math.tau * (k + 0.5 * a) / 34
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (382 - 34 * a) + UP * (300 + 46 * a), W.unit(o + UP * 0.8), UP, (math.tau * 372 / 34 * 0.95, 24, 48), JADE if (k + a) % 2 else RUBY)
    w.part = "ruff"
    for a in range(2):
        for k in range(24):
            g = math.tau * (k + 0.5 * a) / 24
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (300 + 60 * a) - UP * (424 - 16 * (k % 2)), W.unit(UP + o * 0.5 * (1 if k % 2 else -0.4)), o, (72, 18, 96), W.BLUE if a else GOLD)
    w.part = "arm"                                              # fingers in his ears
    for e in (-1, 1):
        s = W.unit(side * e * 0.78 - UP * 0.60 + FACE * 0.15) * 490
        h = side * e * 540 + UP * 20 + FACE * 30
        limb(w, [s, side * e * 640 - UP * 330 + FACE * 90, h], 40, lambda k, n: (JADE if k % 2 else RUBY) if k < n - 3 else GOLD, 36, lambda t: 1.1 - 0.25 * t)
        limb(w, [h, h - side * e * 60 + UP * 10], 14, GOLD, 24)


def spring(w):
    """Wound up."""
    w.part = "spring"
    pts = []
    for t in np.linspace(0, 1, 90):
        g = math.tau * 3.0 * t
        pts.append((X * math.cos(g) + Z * math.sin(g)) * (300 - 70 * t) - UP * (630 - 150 * t))
    limb(w, pts, 22, GOLD, 40)


def sides(w):
    w.part = "paper"
    many = 11
    pane = 2 * H / many
    for n, u in ((X, UP), (-X, UP), (Z, UP), (-Z, UP), (-UP, Z), (UP, Z)):
        v = np.cross(n, u)
        for i in range(many):
            for j in range(many):
                a, b = (i + 0.5) * pane - H, (j + 0.5) * pane - H
                q = n * (H + 16) + u * a + v * b
                if n[0] < -0.5 and math.hypot(q[1] - 60, q[2] - 300) < 110:
                    continue                                    # where the handle comes in
                if n[1] > 0.5 and (i in (0,) or j in (0,)):
                    continue                                    # light round the lid
                x, y = (i % 4) - 1.5, (j % 4) - 1.5
                team = W.BLUE
                if abs(n[1]) < 0.5 and i % 4 != 3 and j % 4 != 3 and abs(i % 4 - 1) + abs(j % 4 - 1) <= 1:
                    team = (JADE, RUBY)[(i // 4 + j // 4) % 2]
                w.plate(q, n, u, (pane * 0.95, 18, pane * 0.95), team)
    w.part = "band"
    for a in (-1, 1):
        for b in (-1, 1):
            for lo, hi, p in ((X, UP, Z), (Z, UP, X), (X, Z, UP)):
                e = W.unit(lo * a + hi * b)
                for j in range(12):
                    t = (j + 0.5) / 12 * 2 - 1
                    w.plate((lo * a + hi * b) * (H - 34) + p * t * (H - 60), e, p, (76, 18, (H - 60) / 6 * 0.95), GOLD)


def handle(w):
    """It has been the same note since eighteen ninety-four."""
    w.part = "handle"
    c = UP * 60 + Z * 300
    limb(w, [-X * 730 + c, -X * 520 + c], 34, GOLD, 34)
    turned(w, -X * 640 + c, X, [(0, 60), (6, 96), (30, 96), (36, 60)], lambda t, f: JADE, course=22, pane=30, thick=12)
    n = 11
    for k in range(n):                                          # the works
        g = math.tau * k / n
        o = Z * math.cos(g) + UP * math.sin(g)
        w.plate(-X * 556 + c + o * 86, o, X, (30, 34, 40), RUBY)
    limb(w, [-X * 770 + c, -X * 780 + c - UP * 130 + Z * 60, -X * 780 + c - UP * 230 + Z * 100], 24, GOLD, 34)
    w.part = "note"
    for k in range(7):
        g = 2.55 - 0.42 * k
        o = X * math.cos(g) - Z * math.sin(g) * 1.0
        q = o * 560 + UP * (330 - 28 * k * (-1) ** k * 0.5 - 60 * (k % 2))
        if max(abs(q[0]), abs(q[2])) > 560:
            q = q * np.array([0.94, 1, 0.94])
        s = W.unit(np.cross(UP, o))
        team = RUBY if k == 6 else GOLD                         # that one
        ball(w, q, 34, UP, team, 20, 11)
        limb(w, [q + s * 28, q + s * 28 + UP * 128], 8, team, 26)
        limb(w, [q + s * 28 + UP * 128, q + s * 70 + UP * 100, q + s * 74 + UP * 50], 11, team, 24, lambda t: 1.2 - 0.5 * t)


def home(w):
    w.part = "cup"                                              # going to go everywhere, again
    c = X * 400 - UP * 210 - Z * 560
    for i in range(-3, 4):
        for j in range(-1, 1):
            w.plate(c - UP * 26 + X * 62 * i + Z * (62 * j + 10), UP, X, (59, 22, 59), GOLD)
    turned(w, c, UP, [(0, 34), (14, 40), (70, 60), (76, 62)], lambda t, f: RUBY if t > 0.8 else JADE, course=22, pane=26, thick=11)
    limb(w, [c + X * 58 + UP * 56, c + X * 98 + UP * 44, c + X * 90 + UP * 14, c + X * 48 + UP * 14], 10, JADE, 22)
    k = c - X * 140
    turned(w, k, UP, [(0, 62), (50, 60), (84, 34), (90, 10)], lambda t, f: RUBY, course=22, pane=28, thick=11)
    limb(w, [k - X * 50 + UP * 34, k - X * 96 + UP * 74], 14, RUBY, 24, lambda t: 1.2 - 0.5 * t)
    limb(w, [k - X * 40 + UP * 80, k + UP * 128, k + X * 40 + UP * 80], 8, GOLD, 24)


def build(w):
    jack(w)
    spring(w)
    handle(w)
    home(w)
    sides(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.05 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.15, -0.55)[k % 2], math.tau * (k + 0.25) / 18)
        n = max((X, -X, Z, -Z), key=lambda q: float(q @ d))
        w.sow(d * (H - 20) / float(d @ n), -n, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "cheek", "hat", "arm", "ruff", "spring", "handle", "cup", "note", "band", "paper")
    room.open_starts(w)


SHOTS = {
    "whole": eye(FACE * 850 + UP * 160, -UP * 10, UP, 126),
    "jack": eye(FACE * 860 - UP * 10, UP * 0, UP, 96),
    "handle": eye(Z * 600 + X * 60 + UP * 200, -X * 640 + UP * 40 + Z * 240, UP, 104),
    "cup": eye(X * 600 + Z * 160 + UP * 0, -Z * 640 + X * 330 - UP * 160, UP, 96),
    "spring": eye(X * 560 + Z * 560 - UP * 560, -UP * 480 - X * 60 - Z * 60, UP, 112),
    "back": eye(-X * 560 - Z * 560 + UP * 330, X * 300 + Z * 300 - UP * 60, UP, 116),
}
PARTS = {"nucleus": "Masks", "membrane": "Honeycomb", "cytoplasm": ("Ring", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "WeaverBird", "element": "Mass", "count": 4},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Kangaroo", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Cicada", "element": "Mass", "count": 3},
]
HIVES = []
