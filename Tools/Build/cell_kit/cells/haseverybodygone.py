"""The inside of a box that should not have been opened, a minute after it was."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "haseverybodygone"
SEED = 1399
NAME = "Has Everybody Gone"
DESCRIPTION = "The inside of a box that nobody was supposed to open, about a minute after somebody did. All the troubles in the world were kept in here, on pegs, with their names up. You can see which way they went. They went up the wall, and over the edge, in a hurry. The lid is still open a crack. Somebody is looking in at the keyhole, and has gone rather pale. The core is Hope. She is small and has feathers, and she was at the bottom, under Rheumatism, for a very long time. She has taken one hand off one eye. She thinks that she might go out as well, in a minute, and see if anybody needs anything. Hiccups is still here. He slept through it."
ORIGIN = {
    "maker": "a box, a curious girl, and what was left",
    "today": "when a cell is opened, everything in it gets out, and mostly it is the last thing that is wanted",
    "needs": "a square box with the pegs all empty, footprints going up the side, and light at the lid",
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
HOLE = 370                                                       # how far along the wall the keyhole is
LID = -X                                                        # the side it opens on


def hope(w):
    """She has taken one hand off one eye."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    stare(w, FACE, UP, 0.33, 0.14, [(24, RUBY, 38), (66, W.BLUE, 36), (106, JADE, 32)])
    arc(w, FACE, UP, [(0.14, 0.52), (0.33, 0.60), (0.52, 0.52)], 26, 28, RUBY, lift=502)
    w.part = "beak"
    limb(w, [FACE * 450 - UP * 60, FACE * 540 - UP * 80, FACE * 610 - UP * 120], 62, RUBY, 32, lambda t: 1.05 - 0.85 * t)
    w.part = "arm"                                              # and one still on
    s = W.unit(-side * 0.86 - UP * 0.42 + FACE * 0.15) * 490
    h, m = spot(FACE, -0.40, 0.02, 540)
    limb(w, [s, -side * 540 - UP * 330 + FACE * 320, -side * 330 - UP * 160 + FACE * 560, h], 40, JADE, 38, lambda t: 1.1 - 0.25 * t)
    for j in range(5):
        a = -0.62 + 0.13 * j
        limb(w, [spot(FACE, a, 0.02, 530)[0], spot(FACE, a + 0.02 * (j - 2), 0.22, 520)[0], spot(FACE, a + 0.03 * (j - 2), 0.42 - 0.03 * abs(j - 2), 512)[0]], 25, JADE, 32, lambda t: 1.05 - 0.3 * t)
    w.part = "wing"
    for e in (-1, 1):
        c = W.unit(side * e * 0.98 - UP * 0.10 - FACE * 0.25) * 480
        for k in range(6):
            g = -0.75 + 0.32 * k
            go = W.unit(side * e * math.cos(g) + UP * math.sin(g) - FACE * 0.25)
            limb(w, [c + go * 20, c + go * 150 + UP * 20, c + go * (240 - 12 * k)], 34, JADE if k % 2 else RUBY, 38, lambda t: 0.9 + 0.7 * t if t < 0.6 else 1.32 - 2.2 * (t - 0.6))
    w.part = "tuft"
    for k in range(5):
        x = 0.16 * (k - 2)
        a = W.unit(UP * math.cos(x) + side * math.sin(x)) * 474
        limb(w, [a, a * 1.12 + side * 30 * x, a * 1.2 + side * 170 * x + FACE * 40], 22, RUBY, 30, lambda t: 0.9 + 0.7 * t if t < 0.6 else 1.32 - 2.0 * (t - 0.6))
    w.part = "foot"
    for e in (-1, 1):
        a = side * e * 150 - UP * 440 + FACE * 60
        limb(w, [a, a - UP * 110 + FACE * 20], 20, RUBY, 32)
        for j in (-1, 0, 1):
            limb(w, [a - UP * 118 + FACE * 20, a - UP * 126 + FACE * 110 + side * 56 * j], 15, RUBY, 30, lambda t: 1.1 - 0.5 * t)


def sides(w):
    w.part = "wood"
    for n, u in ((X, UP), (-X, UP), (Z, UP), (-Z, UP), (-UP, Z), (UP, Z)):
        v = np.cross(n, u)
        cols, rows = 10, 13
        for i in range(cols):
            for j in range(rows):
                a = (i + 0.5) / cols * 2 - 1
                b = (j + 0.5 + 0.35 * (i % 2)) / (rows + 0.35) * 2 - 1
                q = n * (H + 14) + u * H * a + v * H * b
                if n[1] > 0.5 and q @ LID > -40:                # open a crack
                    continue
                if n[2] < -0.5 and (math.hypot(q[1] - 60, q[0] - HOLE) < 170 or (abs(q[0] - HOLE) < 90 and -300 < q[1] < 60)):
                    continue                                    # the keyhole
                w.plate(q, n, v, (2 * H / cols * 0.95, 18, 2 * H / rows * 0.95), W.BLUE)
    w.part = "band"                                             # brass, on every corner
    for a in (-1, 1):
        for b in (-1, 1):
            for lo, hi, p, q in ((X, UP, Z, None), (Z, UP, X, None), (X, Z, UP, None)):
                e = W.unit(lo * a + hi * b)
                for j in range(12):
                    t = (j + 0.5) / 12 * 2 - 1
                    if p is not UP and b > 0 and (lo * a) @ LID > 0.5:
                        continue
                    w.plate((lo * a + hi * b) * (H - 34) + p * t * (H - 60), e, p, (76, 18, (H - 60) / 6 * 0.95), GOLD if j % 3 else RUBY)
    w.part = "lid"                                              # it goes on up from here
    hinge = UP * (H + 20) - LID * 40
    go = W.unit(LID * 0.80 + UP * 0.60)
    n = np.cross(Z, go)
    for i in range(5):
        for j in range(11):
            t = (j + 0.5) / 11 * 2 - 1
            q = hinge + go * (60 + 100 * i) + Z * t * (H - 120)
            if np.linalg.norm(q) < 1090:
                w.plate(q, n, go, ((H - 120) / 5.5 * 0.94, 22, 94), GOLD if i == 4 or j in (0, 10) else JADE)


def keyhole(w):
    """Gone rather pale."""
    w.part = "peep"
    c = -Z * 760 + X * HOLE + UP * 60
    for r, team, wide in ((26, RUBY, 44), (74, JADE, 44), (122, W.BLUE, 44), (170, W.BLUE, 44)):
        many = max(6, int(math.tau * r / 48))
        for k in range(many):
            g = math.tau * k / many
            o = X * math.cos(g) + UP * math.sin(g)
            w.plate(c + o * r - Z * 0.12 * r, Z, o, (math.tau * r / many * 0.9, 18, wide), team)
    w.part = "plate"
    c = -Z * 628 + X * HOLE + UP * 60
    for k in range(20):
        g = math.tau * k / 20
        if -2.05 < math.remainder(g, math.tau) < -1.1:
            continue
        o = X * math.cos(g) + UP * math.sin(g)
        w.plate(c + o * 188, Z, o, (56, 18, 56), GOLD)
    for e in (-1, 1):
        for j in range(5):
            w.plate(c - UP * (182 + 50 * j) + X * e * (100 + 8 * j), Z, UP, (54, 18, 47), GOLD)


def pegs(w):
    """With their names up."""
    w.part = "peg"
    for n, v in ((-Z, X), (-X, Z), (Z, X), (X, Z)):
        for row, y in enumerate((230, -170)):
            for i in range(5):
                x = -460 + 230 * i
                if n[2] < -0.5 and x > 60 or n[0] < -0.5 and x > -300 or n[0] + n[2] > 0.5 and x > 200:
                    continue
                q = n * 634 + UP * y + v * x
                w.plate(q, n, v, (62, 14, 130), (GOLD, JADE)[(i + row) % 2])
                for j in range(3 + (i + row) % 2):
                    w.plate(q - n * 17 + v * (-39 + 26 * j), n, UP, (14, 9, 34), RUBY)
                limb(w, [q - UP * 70 + n * 4, q - UP * 74 - n * 50, q - UP * 48 - n * 74], 13, RUBY, 24)
    w.part = "coat"                                             # Greed forgot his
    q = -Z * 560 + UP * 60 - X * 230
    limb(w, [q + UP * 76, q + UP * 20, q - UP * 110, q - UP * 190], 58, RUBY, 36, lambda t: 0.35 + 0.95 * t)


def steps(w):
    """They went up the wall."""
    w.part = "print"
    for path in range(4):
        for j in range(13):
            e = 1 if j % 2 else -1
            t = 60 * j
            z = (-140 + 210 * path) + 26 * math.sin(j * 0.8 + path) + 30 * e
            if j < 4:
                q, n, u = UP * -(H - 16) + LID * (330 + t), UP, LID
                if q @ LID > H - 40:
                    continue
            else:
                q, n, u = LID * (H - 16) + UP * (-560 + 1.55 * (t - 200)), -LID, UP
                if q[1] > H - 30:
                    continue
            q = q + Z * z
            team = (RUBY, GOLD, JADE, RUBY)[path]
            w.plate(q, n, u, (50, 14, 74), team)
            for k in (-1, 0, 1):
                w.plate(q + u * 54 + Z * 18 * k, n, u, (15, 13, 24), team)


def hiccups(w):
    """He slept through it."""
    c = -Z * 420 - UP * 540 + X * 470
    look = W.unit(X * 0.35 + Z * 0.95 + UP * 0.15)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 1.7)
    w.part = "hiccups"
    ball(b, p(0, 10), 50, u, JADE, 18, 13)
    for e in (-1, 1):
        for j in (-1, 0, 1):
            b.plate(p(50, 20 - 4 * abs(j), 19 * e + 7 * j), W.unit(f + s * 0.3 * e), s, (4, 6, 4.5), RUBY)
        limb(b, [p(8, -10, 46 * e), p(36, -24, 40 * e), p(50, -20, 16 * e)], 9, JADE, 13)
        limb(b, [p(10, -36, 22 * e), p(52, -40, 26 * e)], 12, JADE, 14)
    ball(b, p(54, 0), 8, u, RUBY, 7, 6)
    limb(b, [p(-4, 48), p(-10, 84), p(-34, 96), p(-54, 70)], 32, lambda j, n: GOLD if j % 2 else RUBY, 13, lambda t: 1.15 - 0.85 * t)
    ball(b, p(-56, 62), 12, u, GOLD, 9, 7)


def build(w):
    hope(w)
    keyhole(w)
    sides(w)
    pegs(w)
    steps(w)
    hiccups(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.15, -0.55)[k % 2], math.tau * (k + 0.25) / 18)
        n = max((X, -X, Z, -Z), key=lambda q: float(q @ d))
        w.sow(d * (H - 20) / float(d @ n), -n, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "arm", "foot", "tuft", "wing", "peep", "plate", "hiccups", "coat", "peg", "print", "band", "lid", "wood")
    room.open_starts(w)


SHOTS = {
    "whole": eye(FACE * 850 + UP * 190, -UP * 10, UP, 126),
    "hope": eye(FACE * 860 - UP * 20, UP * 0, UP, 96),
    "prints": eye(Z * 600 + X * 60 + UP * 80, -X * 640 + UP * 60 + Z * 160, UP, 106),
    "keyhole": eye(X * 600 + Z * 200 + UP * 120, -Z * 640 + X * 330 - UP * 60, UP, 96),
    "pegs": eye(-X * 560 - Z * 560 + UP * 420, X * 300 + Z * 300 - UP * 60, UP, 116),
    "lid": eye(Z * 600 + X * 560 - UP * 500, UP * 660 - X * 420, UP, 116),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Wicker", "cytoplasm": ("Ash", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "StickInsect", "element": "Time", "count": 2},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
