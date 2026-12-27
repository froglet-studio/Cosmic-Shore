"""The cave in the mountain, a minute after the door shut, with a piper and a hundred and thirty children."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "onlydorats"
SEED = 1567
NAME = "He Had Only Ever Done Rats"
DESCRIPTION = "A cave inside a mountain. There was a town that did not pay its bill, and there was some music, and the side of the hill opened. The core is the piper. He was very cross, and it was a very good tune, and it has only now come to him that he had not planned any further than this. A hundred and thirty children are looking at him. One of them has asked what happens next. One of them has asked if there is a toilet. He had only ever done rats before. The rats are here too. They have been here since Tuesday week. They have done the place up a bit. They have moved along, to make room, and the oldest one has got up on a box and told everybody where the biscuits are."
ORIGIN = {
    "maker": "a good tune, a cross afternoon, and rats",
    "today": "one signal can call a whole crowd of cells to a place, and it does not say what they are to do there",
    "needs": "a cave with a tall feathered hat in the middle and a line of children winding all the way round",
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

DOOR = at(-0.05, 0.30)


def piper(w):
    """He had not planned any further than this."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.14, [(20, RUBY, 36), (56, W.BLUE, 34), (92, JADE, 32)])
        arc(w, FACE, UP, [(e * 0.12, 0.50), (e * 0.32, 0.44), (e * 0.52, 0.30)], 30, 34, RUBY, lift=506)
    w.part = "nose"
    limb(w, [FACE * 478 + UP * 30, FACE * 540 - UP * 20, FACE * 590 - UP * 44], 40, GOLD, 30, lambda t: 1.15 - 0.5 * t)
    w.part = "mouth"
    stare(w, FACE, UP, 0.0, -0.36, [(20, W.BLUE, 32), (50, RUBY, 28)], lift=500)
    w.part = "hat"                                              # a long point at the front, and a feather
    turned(w, UP * 336, UP, [(0, 312), (8, 420), (40, 410), (46, 300), (150, 250), (250, 150), (290, 60)], lambda t, q: RUBY if t > 0.14 else GOLD, course=46, pane=60, thick=20)
    limb(w, [UP * 420 + side * 290, UP * 600 + side * 380 - FACE * 60, UP * 760 + side * 330 - FACE * 200, UP * 830 + side * 160 - FACE * 340], 46, JADE, 38, lambda t: 0.35 + 1.1 * math.sin(math.pi * (0.08 + 0.80 * t)))
    w.part = "pipe"                                             # he has put it behind his back, nearly
    a, b = side * 640 - UP * 420 + FACE * 330, side * 520 + UP * 120 + FACE * 560
    limb(w, [a, b], 30, JADE, 34, lambda t: 1.25 - 0.35 * t)
    for k in range(5):
        q = a + (b - a) * (0.18 + 0.15 * k)
        n = W.unit(FACE - side * 0.1)
        w.plate(q + n * 42, n, W.unit(b - a), (26, 16, 26), RUBY)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(side * e * 0.84 - UP * 0.46 + FACE * 0.14) * 486
        hand = (a + b) / 2 - side * 10 - FACE * 40 if e > 0 else -side * 620 - UP * 230 + FACE * 400
        limb(w, [s, side * e * 700 - UP * 330 + FACE * 110, hand], 46, lambda k, n, e=e: (RUBY, GOLD)[(k + (e > 0)) % 2], 40)
        if e < 0:
            ball(w, hand, 48, UP, GOLD, 26, 12)
    for j in range(4):
        h = -side * 620 - UP * 230 + FACE * 400
        limb(w, [h, h + UP * (70 - 20 * j) - side * (30 - 34 * j) + FACE * 20], 13, GOLD, 24)


def rat(w, c, look, size, coat, scarf):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(-6, -40), p(0, -10), p(4, 20)], 27, coat, 13, lambda t: 1.2 - 0.4 * t)
    limb(b, [p(-6, 46), p(20, 46), p(52, 36)], 23, coat, 12, lambda t: 1.15 - 0.75 * t)
    b.plate(p(66, 35), f, u, (9, 7, 9), scarf)
    for e in (-1, 1):
        for g in range(6):
            o = u * math.sin(g * math.tau / 6) + s * math.cos(g * math.tau / 6)
            b.plate(p(-4, 74, 21 * e) + o * 10, f, o, (9, 6, 12), GOLD if coat != GOLD else RUBY)
        b.plate(p(30, 60, 10 * e), W.unit(f + s * e * 0.5 + u * 0.4), u, (7, 6, 8), RUBY if coat != RUBY else GOLD)
        limb(b, [p(8, 8, 24 * e), p(28, -4, 28 * e), p(40, 10, 18 * e)], 6, coat, 11)
        limb(b, [p(0, -54, 16 * e), p(26, -58, 18 * e)], 8, coat, 11)
    limb(b, [p(-30, -44), p(-62, -52), p(-84, -34, 16), p(-108, -40, 0)], 5, scarf, 13)
    for i in range(-2, 3):
        b.plate(p(24 - 3 * abs(i), 22, 11 * i), W.unit(f + u * 0.5), s, (12, 8, 10), scarf)


def crowd(w):
    n = 17
    for k in range(n):                                          # one of them has asked what happens next
        t = k / (n - 1)
        lo = 0.62 - 4.05 * t
        d = at(0, lo)
        y = -210 + 70 * math.sin(2.2 * math.pi * t)
        q = d * (880 - 30 * (k % 2)) + UP * y
        w.part = "child"
        coat = (JADE, RUBY, GOLD)[k % 3]
        look = W.unit(-d + Z * 0.35 + np.cross(UP, d) * 0.2)
        somebody(w, q, look, coat, 1.3 + 0.14 * math.sin(k * 2.4), ((0, 0), (0, 1), (0.4, 0.4), (0, 0.1))[k % 4], (RUBY, GOLD, JADE)[k % 3] if k % 2 else None)
    w.part = "path"
    for k in range(66):
        t = k / 65
        lo = 0.70 - 4.22 * t
        d = at(0, lo)
        y = -210 + 70 * math.sin(2.2 * math.pi * (0.62 - lo) / 4.05) - 150
        for j in (-1, 0, 1):
            w.plate(d * (866 + 70 * j) + UP * y, UP, d, (58, 22, 66), W.BLUE)
    w.part = "rat"                                              # they have done the place up a bit
    d = at(0, 2.32)
    c = d * 830 - UP * 60
    look = W.unit(-d + Z * 0.9)
    rat(w, c, look, 2.0, JADE, RUBY)
    p, f, u, s = loose(c, UP, look)
    box(w, c - UP * 176, f, u, s, (150, 96, 170), GOLD)
    for m, (a, o, y) in enumerate(((70, 200, -130), (30, -200, -130))):
        rat(w, p(a, y, o), W.unit(look + s * (-0.4 if o > 0 else 0.4)), 1.35, (GOLD, RUBY)[m], JADE)
    ledge(w, c, d, 246, None, 3, (-1, 2))
    w.part = "bunting"
    for k in range(40):
        g = math.tau * k / 40
        o = X * math.cos(g) + Z * math.sin(g)
        a = o * 900 + UP * (500 - 60 * abs(math.sin(5 * g)))
        for j in range(2):
            w.plate(a - UP * 30 * j, o, np.cross(UP, o), (28, 9, 76 - 38 * j), (JADE, RUBY, GOLD)[k % 3])


def shut(w):
    """A minute after the door shut."""
    w.part = "door"
    t = np.cross(UP, DOOR)
    v = np.cross(DOOR, t)
    for i in range(-3, 4):
        for j in range(-4, 5):
            if abs(i) > 3.4 * math.sqrt(max(0, 1 - max(0, j - 0.5) ** 2 / 16)):
                continue
            w.plate(DOOR * 1040 + t * 62 * i + v * 62 * j, DOOR, v, (59, 34, 59), W.BLUE)
    for e in (-1, 1):
        for j in range(-4, 5):
            w.plate(DOOR * 1010 + t * 9 * e + v * 62 * j + t * 8 * math.sin(j * 2.0), DOOR, v, (12, 18, 58), GOLD)


def build(w):
    piper(w)
    crowd(w)
    shut(w)
    rock(w, lambda d: d @ DOOR > math.cos(0.20) or d @ at(0.72, -2.2) > math.cos(0.24), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else RUBY if d[1] > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hat", "pipe", "arm", "rat", "child", "door", "bunting", "path", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 70, UP * 20, UP, 122),
    "piper": eye(FACE * 1020 + UP * 40, UP * 60, UP, 104),
    "rats": eye(X * 180 + Z * 970 + UP * 40, at(-0.12, 2.32) * 840, UP, 96),
    "children": eye(-X * 180 + Z * 970 + UP * 20, at(-0.14, 0.40) * 880, UP, 96),
    "round": eye(X * 640 + Z * 40 + UP * 100, X * 260 - Z * 900 - UP * 60, UP, 112),
    "back": eye(-X * 560 - Z * 420 + UP * 60, X * 500 - Z * 860 - UP * 100, UP, 112),
}
PARTS = {"nucleus": "Knot", "membrane": "Paperdolls", "cytoplasm": ("Tenpastten", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Swallow", "element": "Mass", "count": 3},
]
HIVES = []
