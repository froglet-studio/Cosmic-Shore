"""The end of a rainbow, and the person whose job it is to say that there is no such place."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "notrainbows"
SEED = 1483
NAME = "That Is Not How Rainbows Work"
DESCRIPTION = "The end of a rainbow. The core is a leprechaun, and he would like to make one thing clear. A rainbow is a circle. It has not got an end. It is a trick of the light, and it is a different one for everybody, and you can walk after it until your boots wear out. He has said this to people for eleven hundred years and it has always worked. This lady has brought a tape measure. She is standing in it. It has come in at the roof and gone round the room, and it stops in a pot, just by his elbow. What is in the pot, she says. What pot, he says. There is a ladder, and a brush, and three tins of paint. He would like to make one thing clear about those as well."
ORIGIN = {
    "maker": "wet light, old gold, and a good story kept up for a long time",
    "today": "what a cell shows on the outside is not always what it has put away in the store at the back",
    "needs": "a stone room with a striped arch coming down through the roof into a pot, and a tall hat",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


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

POT = at(-0.34, 2.30) * 880


def leprechaun(w):
    """He would like to make one thing clear."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.16, [(24, RUBY, 38), (62, W.BLUE, 34), (96, JADE, 30)])
        arc(w, FACE, UP, [(e * 0.14, 0.42), (e * 0.34, 0.52), (e * 0.54, 0.40)], 40, 40, RUBY, lift=506)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 50, 74, UP, GOLD, 28, 16)
    w.part = "beard"
    for k in range(-7, 8):                                      # from ear to ear
        x = 0.125 * k
        for j in range(4):
            y = -0.34 - 0.155 * j + 0.42 * x * x
            q, m = spot(FACE, x * (1 - 0.07 * j), y, 502 + 14 * j)
            if j == 0 and abs(k) < 3:
                continue
            w.plate(q, m, W.unit(UP + side * 0.25 * x), (56, 34, 70), RUBY)
    for k in range(-3, 4):
        a = FACE * 470 - UP * 390 + side * 70 * k
        limb(w, [a, a - UP * 80 + FACE * 50, a - UP * (190 - 16 * abs(k)) + FACE * 30], 30, RUBY, 34, lambda t: 1.2 - 0.9 * t)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.20, -0.32), (0, -0.37), (0.20, -0.32)], 28, 30, W.BLUE, lift=506)
    w.part = "hat"
    turned(w, UP * 352, UP, [(0, 306), (6, 430), (30, 424), (36, 300), (130, 282), (330, 306), (338, 40)], lambda t, q: JADE if not 0.40 < t < 0.54 else GOLD, course=48, pane=62, thick=20)
    c = UP * 432 + FACE * 316                                   # the buckle
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j:
                w.plate(c + side * 44 * i + UP * 40 * j, FACE, UP, (42, 22, 38), RUBY)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.88 - UP * 0.34 + FACE * 0.16) * 486
        hand = side * e * 690 + UP * (170 if e > 0 else -250) + FACE * 330
        limb(w, [s, side * e * 730 - UP * 230 + FACE * 120, hand], 48, JADE, 40, lambda t: 1.1 - 0.2 * t)
        ball(w, hand, 50, UP, GOLD, 26, 12)
        if e > 0:                                               # one thing
            limb(w, [hand + UP * 36, hand + UP * 140], 18, GOLD, 28)


def rainbow(w):
    """What pot?"""
    w.part = "bow"
    ends = [UP * 1080 - Z * 300 + X * 60, at(0.72, 0.10) * 1010, at(0.52, -0.80) * 1000, at(0.44, -1.75) * 1000, at(0.46, -2.75) * 1000, at(0.42, 2.75) * 960, POT + UP * 330, POT + UP * 40]
    pts = [np.array(p, float) for p in ends]
    path = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(24):
            t = j / 24
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    step, last, side = 50, path[0], UP
    for q in path[1:]:
        if np.linalg.norm(q - last) < step:
            continue
        t = W.unit(q - last)
        o = W.unit(q - Z * 600)                                 # flat on to whoever has just come in
        n = W.unit(o - t * (o @ t))
        v = np.cross(n, t)
        if v @ side < 0:
            v = -v
        side = v
        for i, team in enumerate((JADE, W.BLUE, GOLD, W.BLUE, RUBY)):
            p = (q + last) / 2 + v * 40 * (i - 2)
            r = np.linalg.norm(p)
            if 480 < r < 1110:
                w.plate(p, n, t, (38, 14, 47), team)
        last = q
    w.part = "pot"
    turned(w, POT - UP * 150, UP, [(0, 60), (20, 104), (80, 138), (140, 124), (156, 146), (176, 146)], lambda t, q: RUBY, course=34, pane=40, thick=16)
    for k in range(26):                                         # what is in it
        g = k * 2.39996
        r = 24 * math.sqrt(k)
        w.plate(POT + UP * (46 - 0.22 * r) + X * r * math.cos(g) + Z * r * math.sin(g), W.unit(UP + X * 0.3 * math.cos(g)), X, (34, 10, 34), GOLD)
    ledge(w, POT, W.unit(np.array([POT[0], 0, POT[2]])), 176, None, 2, (-1, 2))


def lady(w):
    """She has brought a tape measure."""
    o = at(0, 0.72)
    c = at(-0.10, 0.72) * 830
    look = W.unit(-o + Z * 0.7)
    w.part = "lady"
    somebody(w, c, look, JADE, 2.2, (0.65, 0.2), RUBY)
    p, f, u, s = loose(c, UP, look)
    w.part = "tape"
    a = c + (p(40, 60, -52) - c) * 2.2
    a = c + f * 90 + u * 146 - s * 114
    for k in range(15):
        w.plate(a + u * (30 * k - 260), f, u, (24, 9, 28), GOLD if k % 2 else RUBY)
    ledge(w, c, o, 196, None, 2, (-1, 2))
    w.part = "paint"                                            # and three tins of paint
    d = at(0, -0.30)
    b = d * 900 - UP * 260
    t = np.cross(UP, d)
    for k, team in enumerate((JADE, GOLD, RUBY)):
        turned(w, b + t * 130 * (k - 1), UP, [(0, 44), (84, 44), (88, 10)], lambda q, g, team=team: team if q > 0.42 else W.BLUE, course=28, pane=30, thick=12)
        for j in range(3):
            w.plate(b + t * (130 * (k - 1) + 14 * j) - d * 50 + UP * (62 - 24 * j), -d, UP, (13, 9, 40), team)
    ledge(w, b, d, 24, None, 2, (-1, 1))
    w.part = "ladder"
    d2 = at(0, -0.92)
    t2 = np.cross(UP, d2)
    a = d2 * 850 - UP * 470
    top = d2 * 930 + UP * 330
    for e in (-1, 1):
        limb(w, [a + t2 * 62 * e, top + t2 * 62 * e], 12, GOLD, 44)
    for k in range(1, 12):
        limb(w, [a + (top - a) * k / 12 - t2 * 50, a + (top - a) * k / 12 + t2 * 50], 9, JADE, 34)


def build(w):
    leprechaun(w)
    rainbow(w)
    lady(w)
    rock(w, lambda d: d @ W.unit(UP - Z * 0.28) > math.cos(0.30))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 else JADE if d[1] > 0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.72)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "beard", "hat", "arm", "lady", "tape", "pot", "bow", "paint", "ladder", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 20, UP, 122),
    "leprechaun": eye(FACE * 1020 + UP * 40, UP * 50, UP, 100),
    "pot": eye(X * 180 + Z * 960 + UP * 60, POT + UP * 60, UP, 92),
    "lady": eye(-X * 180 + Z * 980 + UP * 40, at(-0.08, 0.72) * 830, UP, 88),
    "paint": eye(X * 640 + Z * 40 + UP * 120, X * 560 - Z * 900 - UP * 60, UP, 112),
    "round": eye(-X * 560 - Z * 300 + UP * 60, X * 200 - Z * 960 + UP * 160, UP, 112),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Strata", "cytoplasm": ("Rain", "even"), "sky": "River"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Butterfly", "element": "Space", "count": 4},
    {"species": "Hobby", "element": "Mass", "count": 3},
]
HIVES = []
