"""The place underneath, where somebody has been holding everything up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "domynose"
SEED = 1571
NAME = "Could Somebody Do My Nose"
DESCRIPTION = "The place underneath. The core is Atlas. He has been holding everything up since before there were any calendars, and he has never once put it down, and he has never complained. It is only that his nose itches. It started on a Tuesday. He has tried wrinkling it. He has tried thinking about something else, and he has thought about most things. Nobody ever comes down here. Then this morning a small man came, about the damp. He has a ladder with him. He has a feather duster on a long stick, for the corners. He has been told that on no account is he to touch anything. Atlas has just said excuse me. It is the first thing that he has said in four thousand years, and all the lamps upstairs swung."
ORIGIN = {
    "maker": "stone, patience, and one itch",
    "today": "a cell that holds up its neighbours cannot let go for a moment, and somebody else has to see to the rest",
    "needs": "a low cave with two enormous arms going up to the roof, and a very small man on a ladder",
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

MAN = at(-0.02, 2.16) * 800


def atlas(w):
    """It started on a Tuesday."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # both looking at the end of his nose
        stare(w, FACE, UP, 0.34 * e, 0.24, [(58, W.BLUE, 34), (92, RUBY, 32)])
        q, m = spot(FACE, 0.34 * e - 0.055 * e, 0.20, 500)
        for i in (-1, 1):
            for j in (-1, 1):
                w.plate(q + side * 14 * i + UP * 14 * j, m, UP, (26, 30, 26), RUBY)
        arc(w, FACE, UP, [(e * 0.12, 0.62), (e * 0.32, 0.56), (e * 0.54, 0.42)], 44, 40, JADE, lift=506)
    w.part = "nose"
    limb(w, [FACE * 470 + UP * 90, FACE * 540 + UP * 10, FACE * 570 - UP * 50], 52, GOLD, 34, lambda t: 0.8 + 0.5 * t)
    ball(w, FACE * 592 - UP * 70, 74, UP, RUBY, 28, 16)
    w.part = "beard"
    for k in range(-6, 7):
        x = 0.135 * k
        for j in range(3):
            y = -0.44 - 0.16 * j + 0.52 * x * x
            if j == 0 and abs(k) < 3:
                continue
            q, m = spot(FACE, x * (1 - 0.06 * j), y, 502 + 14 * j)
            w.plate(q, m, W.unit(UP + side * 0.3 * x), (60, 36, 74), JADE)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.18, -0.38), (0, -0.43), (0.18, -0.38)], 28, 32, RUBY, lift=508)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.93 + UP * 0.10) * 490
        elbow = side * e * 800 + UP * 170 + FACE * 60
        hand = side * e * 560 + UP * 800 + FACE * 40
        limb(w, [s, side * e * 660 + UP * 40, elbow], 112, GOLD, 52, lambda t: 1.0 - 0.1 * t)
        ball(w, elbow, 104, UP, GOLD, 44, 22)
        limb(w, [elbow, side * e * 730 + UP * 480, hand], 96, GOLD, 52, lambda t: 1.0 - 0.3 * t)
        w.part = "hand"
        for i in range(-2, 3):
            for j in range(-2, 3):
                w.plate(hand + UP * 56 + side * 46 * i + FACE * 46 * j, UP, FACE, (44, 40, 44), GOLD)
        for i in range(-2, 3):
            limb(w, [hand + UP * 56 + side * 46 * i + FACE * 110, hand + UP * 60 + side * 50 * i + FACE * 210], 21, GOLD, 32)
        w.part = "arm"
        for j in range(2):
            q = elbow + (hand - elbow) * (0.62 + 0.13 * j)
            t = W.unit(hand - elbow)
            x, y = W.tangent_pair(t)
            for k in range(11):
                g = math.tau * k / 11
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * 98, o, t, (52, 22, 40), RUBY)


def above(w):
    """Everything."""
    w.part = "slab"
    for i in range(-9, 10):
        for j in range(-9, 10):
            q = X * 76 * i + Z * 76 * j + UP * 900
            if math.hypot(q[0], q[2]) < 690:
                w.plate(q, UP, X, (72, 40, 72), W.BLUE if (i * i + j * j) % 7 else JADE)
    w.part = "root"                                             # you can see the bottoms of things
    for k in range(9):
        g = 2.39996 * k + 0.9
        r = 170 + 52 * k
        a = X * r * math.cos(g) + Z * r * math.sin(g) + UP * 880
        if abs(a[2]) < 160 and abs(a[0]) > 400:
            continue
        for m in range(3):
            h = g + 2.1 * m
            o = X * math.cos(h) + Z * math.sin(h)
            limb(w, [a, a - UP * 60 + o * 26, a - UP * (120 + 24 * m) + o * 34], 15, GOLD if k % 2 else RUBY, 28, lambda t: 1.3 - 0.9 * t)


def man(w):
    """About the damp."""
    d = at(0, 2.16)
    look = W.unit(FACE * 430 - MAN)
    look = W.unit(look - UP * (look @ UP))
    w.part = "man"
    somebody(w, MAN, look, JADE, 1.75, (0.9, 0.55), RUBY)
    p, f, u, s = loose(MAN, UP, look)
    w.part = "duster"
    a = MAN + (p(34, 92, -52) - MAN) * 1.75
    tip = FACE * 690 - UP * 40 - np.cross(UP, FACE) * 70
    b = a + (tip - a) * 0.86
    limb(w, [a - (tip - a) * 0.25, b], 8, GOLD, 34)
    for k in range(16):
        g = math.tau * k / 16
        t = W.unit(tip - a)
        x, y = W.tangent_pair(t)
        o = x * math.cos(g) + y * math.sin(g)
        limb(w, [b, b + t * 34 + o * 34, b + t * 60 + o * (46 + 10 * (k % 2))], 9, JADE if k % 2 else RUBY, 20)
    w.part = "steps"
    c = MAN - UP * 164
    for e in (-1, 1):
        for h in (-1, 1):
            limb(w, [c + s * 52 * e + f * 10 * h, c - UP * 330 + s * 74 * e + f * 120 * h], 11, RUBY, 36)
    for j in range(6):
        q = c - UP * (14 + 52 * j)
        for h in (-1, 1):
            limb(w, [q - s * (50 + 3 * j) + f * h * (16 + 17 * j), q + s * (50 + 3 * j) + f * h * (16 + 17 * j)], 9, RUBY, 30)
    for i in (-1, 0, 1):
        w.plate(c + UP * 8 + s * 40 * i, UP, f, (38, 14, 62), GOLD)
    ledge(w, c - UP * 330, d, 14, None, 2, (-1, 1))


def build(w):
    atlas(w)
    man(w)
    above(w)
    rock(w, lambda d: d[1] > 0.80 or d @ at(0.28, -0.9) > math.cos(0.20) or d @ at(-0.30, 3.7) > math.cos(0.17), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.1 else JADE if d[1] > 0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.40, -0.84)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "beard", "duster", "man", "hand", "arm", "steps", "root", "slab", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - UP * 40, UP * 130, UP, 124),
    "atlas": eye(FACE * 1020 - UP * 20, UP * 80, UP, 112),
    "man": eye(X * 180 + Z * 970 + UP * 40, MAN - UP * 40, UP, 100),
    "above": eye(Z * 900 - UP * 160 + X * 200, UP * 760, UP, 112),
    "round": eye(X * 520 - Z * 700 - UP * 120, X * 100 + Z * 300 + UP * 560, UP, 112),
    "back": eye(-Z * 900 - X * 200 - UP * 60, UP * 160, UP, 122),
}
PARTS = {"nucleus": "Basalt", "membrane": "Ammonites", "cytoplasm": ("Playroom", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Ant", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
    {"species": "Ram", "element": "Mass", "count": 3},
]
HIVES = []
