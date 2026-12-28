"""The bears' house, from the bears' side of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "canwekeepher"
SEED = 1523
NAME = "Can We Keep Her"
DESCRIPTION = "A cave in a wood, with three bears in it. They went out for ten minutes. They have come back and there is somebody in the little bed. The core is the father. He has said the thing about the porridge, and he has said the thing about the chair, and he is sorry now that he used the big voice for both. She did not wake up. Nobody has asked yet how the middle bowl was too cold, when it was all out of one pot, but the mother has been looking at it. It was not locked, he says. We never lock it. We are bears. The little one has not said anything about his porridge. He has not said anything about his chair. He has fetched her his other blanket. He has got one question."
ORIGIN = {
    "maker": "porridge, three of everything, and an unlocked door",
    "today": "a cell sometimes finds that somebody has let itself in, and has a think, and keeps it",
    "needs": "a cave with three chairs, three bowls and three beds, and somebody small in the smallest",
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


def father(w):
    """Sorry about the big voice."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.22, [(24, JADE, 38), (60, W.BLUE, 32), (90, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.54), (e * 0.30, 0.52), (e * 0.50, 0.38)], 40, 36, GOLD, lift=506)
    w.part = "snout"
    ball(w, FACE * 480 - UP * 110, 134, UP, GOLD, 42, 22)
    ball(w, FACE * 616 - UP * 66, 50, UP, JADE, 26, 13)
    q = FACE * 626 - UP * 176
    for k in range(-2, 3):
        w.plate(q + side * 30 * k - UP * 5 * k * k - FACE * 9 * k * k, W.unit(FACE + side * 0.25 * k - UP * 0.3), side, (17, 18, 30), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        c = W.unit(UP * 0.76 + side * 0.66 * e) * 520
        ball(w, c, 118, UP, RUBY, 42, 20)
        for a in range(3):
            many = (1, 6, 11)[a]
            for k in range(many):
                g = math.tau * k / many
                m = W.unit(FACE + (side * math.cos(g) + UP * math.sin(g)) * 0.26 * a)
                w.plate(c + m * 134, m, UP, (31, 12, 31), GOLD)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.80 - UP * 0.50 + FACE * 0.18) * 490
        hand = side * e * 560 - UP * 360 + FACE * 420
        limb(w, [s, side * e * 700 - UP * 400 + FACE * 180, hand], 66, RUBY, 44, lambda t: 1.1 - 0.15 * t)
        for j in (-1, 0, 1):
            limb(w, [hand + side * 34 * j + FACE * 30, hand + side * 38 * j + FACE * 86 - UP * 16], 14, GOLD, 26, lambda t: 1.2 - 0.5 * t)


def bear(w, c, look, size, coat, muzzle, point, up=0.0):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    ball(b, p(0, -30), 46, u, coat, 16, 11)
    ball(b, p(6, 44), 36, u, coat, 14, 10)
    ball(b, p(38, 34), 15, u, muzzle, 10, 8)
    b.plate(p(56, 39), f, s, (12, 6, 9), RUBY if coat != RUBY else JADE)
    for e in (-1, 1):
        ball(b, p(4, 78, 25 * e), 13, u, coat, 10, 7)
        b.plate(p(42, 58, 14 * e), W.unit(f + s * 0.3 * e), u, (8, 6, 13), W.BLUE)
        limb(b, [p(0, -70, 24 * e), p(6, -104, 26 * e)], 16, coat, 14)
        b.plate(p(14, -112, 27 * e), u, f, (24, 10, 34), muzzle)
        h = p(74, 4 + 50 * up, 30 * e) if e in point else p(30, -34, 52 * e)
        limb(b, [p(6, 0, 40 * e), p(34, -6 + 20 * up, 54 * e), h], 12, coat, 13)


def chair(w, c, look, size, team, broken=False):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            b.plate(p(24 * j, 0, 24 * i), W.unit(u + (s * 0.3 if broken else 0 * s)), f, (22.5, 9, 22.5), team)
    for i in (-1, 0, 1):
        limb(b, [p(-38, 6, 24 * i), p(-44, 90 - 5 * i * i, 24 * i)], 6, team, 14)
    for i in (-1, 0, 1):
        b.plate(p(-46, 104, 26 * i), f, s, (24, 9, 20), team)
    for x in (-1, 1):
        for y in (-1, 1):
            if broken and x == 1:
                continue
            limb(b, [p(28 * x, -8, 28 * y), p(32 * x, -56, 31 * y)], 6, team, 14)
    if broken:
        limb(b, [p(60, -46, -30), p(96, -50, 10)], 6, team, 14)
        limb(b, [p(56, -50, 34), p(84, -46, 60)], 6, team, 14)


def bed(w, c, look, size, team, k):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    for i in range(-2, 3):
        for j in range(-4, 5):
            if j == -4 and abs(i) < 2 or j == 4:
                continue
            b.plate(p(20 * i, 4 if j > -3 else 10, 20 * j), u, f, (19, 16, 19), (team if (i + j) % 2 else W.BLUE) if j > -2 else W.BLUE)
    for e, h in ((-1, 72), (1, 44)):
        for i in range(-2, 3):
            for y in range(int(h / 20)):
                b.plate(p(20 * i, -16 + 20 * y + 4, 92 * e), s, u, (19, 10, 19), RUBY)
        for i in (-1, 1):
            limb(b, [p(46 * i, -30, 92 * e), p(46 * i, h - 6, 92 * e)], 7, RUBY, 15)


def house(w):
    d = at(0, 2.32)                                             # somebody in the little bed
    c = d * 830 - UP * 250
    look = W.unit(Z + d * 0.15)
    size = 1.85
    p, f, u, s = loose(c, UP, look)
    w.part = "her"
    b = Big(w, c, size)
    ball(b, p(0, 40, -56), 25, u, GOLD, 12, 9)
    for n in range(12):                                         # hair all over the pillow
        g = math.pi * (0.15 + 1.7 * n / 11)
        o = -s * math.cos(g - math.pi) * -1.0 + f * math.sin(g - math.pi)
        limb(b, [p(0, 34, -58) + o * 26, p(0, 26, -58) + o * 46, p(0, 24, -58) + o * 60], 6, RUBY, 11)
    for e in (-1, 1):
        for j in (-1, 0, 1):
            b.plate(p(11 * e + 4 * j, 62 - abs(j), -50), W.unit(u + s * 0.2), f, (3.6, 5, 5), RUBY)
        limb(b, [p(20 * e, 40, -66), p(44 * e, 22, -62), p(54 * e, -10, -58)], 7, GOLD, 12)
    for j in range(4):
        b.plate(p(0, 40 + 6 * math.sin(1 + j), -22 + 22 * j), u, f, (50 - 6 * j, 18, 20), RUBY if j % 2 else JADE)
    w.part = "bed"
    bed(w, c, look, size, JADE, 0)
    ledge(w, c, d, 66, None, 3, (-1, 2))
    w.part = "bear"                                             # one question
    q = c - f * 175 + s * 30 + UP * 112
    bear(w, q, W.unit(Z - s * 0.25), 1.6, JADE, GOLD, (1, -1), 0.4)
    d2 = at(0, 0.74)                                            # looking at the middle bowl
    c2 = d2 * 850 - UP * 40
    look2 = W.unit(-d2 + Z * 0.9)
    bear(w, c2, look2, 2.15, GOLD, JADE, (-1,), 0.1)
    p, f, u, s = loose(c2, UP, look2)
    ledge(w, c2, d2, 262, None, 2, (-1, 2))
    w.part = "bowl"
    a = p(260, -90, -40)
    for k, (r, h) in enumerate(((78, 60), (60, 48), (42, 34))):
        o = at(0, 0.36 - 0.36 * k) if k else at(0, 0.30)
        q = o * (830 + 10 * k) - UP * (300 - 10 * k)
        turned(w, q, UP, [(0, r * 0.5), (h * 0.5, r * 0.9), (h, r * 1.06)], lambda t, g, k=k: (RUBY, GOLD, JADE)[k], course=22, pane=26, thick=11)
        for n in range(int(r * r / 260)):
            g, x = n * 2.39996, 15.5 * math.sqrt(n)
            if x < r * 0.80 and k < 2:                          # and the little one is all gone
                w.plate(q + UP * h * 0.74 + X * x * math.cos(g) + Z * x * math.sin(g), UP, X, (23, 9, 23), W.BLUE)
        for j in range(5 if k == 0 else 0):
            w.plate(q + UP * (h + 40 + 34 * j) + X * 16 * math.sin(j * 1.6), W.unit(Z + X * 0.4 * math.cos(j * 1.6)), UP, (22, 8, 30), W.BLUE)
    w.part = "table"
    for k in range(34):
        lo = 0.62 - 1.30 * k / 33
        for j in (-1, 0, 1):
            w.plate(at(0, lo) * (838 + 66 * j) - UP * 318, UP, at(0, lo), (34, 20, 64), GOLD if j else W.BLUE)
    w.part = "chair"
    for k, size in enumerate((2.5, 1.9, 1.35)):
        o = at(0, -0.75 - 0.50 * k)
        q = o * 860 - UP * (150 + 26 * k)
        chair(w, q, W.unit(-o), size, (RUBY, GOLD, JADE)[k], k == 2)
        ledge(w, q, o, 66 * size + 0 if k < 2 else 84, None, 1, (-1, 1))
    w.part = "bed"
    for k, size in enumerate((1.9, 2.3)):
        o = at(0, 3.50 + 0.52 * k)
        q = o * 860 - UP * (180 - 60 * k)
        w.part = "bed"
        bed(w, q, W.unit(-o), size, (GOLD, RUBY)[k], k)
        ledge(w, q, o, 34 * size + 8, None, 2, (-1, 1))


def build(w):
    father(w)
    house(w)
    rock(w, lambda d: d @ at(0.30, 1.05) > math.cos(0.20) or d @ at(0.72, -1.6) > math.cos(0.24), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.2 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "snout", "ear", "arm", "her", "bear", "bed", "bowl", "chair", "table", "ledge", "rock")
    room.open_starts(w)


CUT = ("snout",)

SHOTS = {
    "whole": eye(Z * 1040 + UP * 70, UP * 0, UP, 122),
    "father": eye(FACE * 1020 + UP * 40, UP * 10, UP, 100),
    "her": eye(X * 180 + Z * 970 + UP * 100, at(-0.22, 2.30) * 860, UP, 92),
    "mother": eye(-X * 180 + Z * 970 + UP * 40, at(-0.08, 0.68) * 850, UP, 92),
    "chairs": eye(X * 760 + Z * 60 + UP * 60, X * 300 - Z * 860 - UP * 100, UP, 108),
    "round": eye(X * 640 + Z * 60 + UP * 60, X * 260 - Z * 900 - UP * 60, UP, 112),
}
PARTS = {"nucleus": "Igloo", "membrane": "Hauntedhouse", "cytoplasm": ("Picnicthief", "clumps"), "sky": "Bears"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Monitor", "element": "Mass", "count": 3},
]
HIVES = []
