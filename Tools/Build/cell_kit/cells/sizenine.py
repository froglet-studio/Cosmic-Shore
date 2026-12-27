"""The inside of a shoe on a cobbler's bench, at three in the morning, with the elves in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "sizenine"
SEED = 1663
NAME = "A Size Nine, by the Morning"
DESCRIPTION = "The inside of a shoe, on a cobbler's bench, at three in the morning. The core is the foreman. He is four inches high and he has a pencil behind his ear. They come in through the letter box every night, the nine of them, and they do two pairs and a slipper, and they are gone before it gets light. Nobody asked them to. The first time was only to see if they could. The cobbler has never seen them. He leaves out some milk. Last winter there was something else by the milk, all in a row, and it was nine very small pairs of shoes. The foreman said that there was something in his eye. The left one is a bit tight. He has not said so. Mind the needle, he says, there is somebody on the other end of that."
ORIGIN = {
    "maker": "leather, thread, and somebody else's good turn",
    "today": "a cell is mended every night by things that it never meets",
    "needs": "a long dark shoe with a round of daylight at the top, lace holes, and a needle going through the wall",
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


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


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


def foreman(w):
    """There was something in his eye."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.10, [(24, RUBY, 38), (62, W.BLUE, 34), (98, JADE, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.44), (e * 0.30, 0.52), (e * 0.50, 0.42)], 44, 36, RUBY, lift=508)
    w.part = "nose"
    limb(w, [FACE * 470 - UP * 60, FACE * 580 - UP * 60, FACE * 660 - UP * 20], 42, GOLD, 30, lambda t: 1.15 - 0.5 * t)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.30, -0.30), (-0.14, -0.42), (0.10, -0.42), (0.30, -0.28)], 28, 32, RUBY, lift=506)
    w.part = "ear"
    for e in (-1, 1):
        a = side * 470 * e + UP * 20
        limb(w, [a, a + side * 110 * e + UP * 60, a + side * 210 * e + UP * 190], 74, GOLD, 36, lambda t: 1.15 - 0.95 * t)
    w.part = "hat"
    turned(w, UP * 300, UP, [(0, 430), (70, 420), (170, 330), (300, 200), (390, 110)], lambda t, a: JADE if t > 0.18 else RUBY, course=46, pane=56, thick=18)
    limb(w, [UP * 680, UP * 760 + side * 60, UP * 760 + side * 190, UP * 660 + side * 280], 84, JADE, 40, lambda t: 1.15 - 0.85 * t)
    ball(w, UP * 610 + side * 300, 46, UP, RUBY, 26, 13)
    w.part = "pencil"
    a = -side * 500 + UP * 190 + FACE * 300
    b = -side * 560 + UP * 250 - FACE * 170
    limb(w, [a, b], 24, RUBY, 40)
    limb(w, [a + W.unit(a - b) * 64, a + W.unit(a - b) * 6], 20, GOLD, 26, lambda t: 0.35 + 0.8 * t)


def thread(w):
    """There is somebody on the other end of that."""
    P = []
    for k in range(97):
        t = k / 96
        lo = 0.40 - 4.3 * t
        P.append(at(-0.10 + 0.30 * math.sin(t * math.tau * 5.5), lo) * (1000 + 70 * math.cos(t * math.tau * 11)))
    w.part = "thread"
    limb(w, P, 11, RUBY, 46)
    w.part = "needle"
    d = at(-0.08, 0.60)
    t = np.cross(UP, d)
    a, b = d * 860 + t * 300 + UP * 190, d * 1000 - t * 200 - UP * 130
    limb(w, [a, b], 25, W.BLUE, 36, lambda q: min(1.0, 0.25 + 2.6 * q))
    g = W.unit(b - a)
    m = W.unit(Z - g * float(Z @ g))
    for k in range(10):                                         # its eye
        q = math.tau * k / 10
        o = g * math.cos(q) * 1.7 + np.cross(g, m) * math.sin(q)
        w.plate(b + g * 66 + o * 40, m, W.unit(o), (30, 20, 22), W.BLUE)


def elves(w):
    """The nine of them."""
    w.part = "elf"
    spots = ((0.98, 850, -250, 2.0, JADE, (0.2, 0.9)), (2.34, 840, -240, 2.1, RUBY, (0.9, 0.9)), (2.80, 890, 110, 1.7, JADE, (0.4, 0.0)), (0.02, 900, 190, 1.6, RUBY, (0.9, 0.2)),
             (3.45, 900, -200, 1.7, GOLD, (0.6, 0.6)), (4.15, 900, 60, 1.7, JADE, (0.9, 0.0)), (4.90, 900, -210, 1.7, RUBY, (0.2, 0.2)), (5.55, 900, 60, 1.7, GOLD, (0.0, 0.9)))
    for k, (lo, r, y, size, coat, up) in enumerate(spots):
        d = at(0, lo)
        c = d * r + UP * y
        look = W.unit(-d + Z * (0.9 if k < 2 else 0.2))
        w.part = "elf"
        somebody(w, c, look, coat, size, up, None)
        hat = RUBY if coat != RUBY else JADE
        turned(w, c + UP * 86 * size, W.unit(UP - look * 0.3), [(0, 27 * size), (26 * size, 18 * size), (66 * size, 4 * size)], lambda t, a, hat=hat: hat, course=17 * size, pane=16 * size, thick=11)
        ledge(w, c, d, 92 * size + 16, None, 1, (-1, 1))
    w.part = "hammer"
    d = at(0, 2.34)
    c = d * 840 - UP * 240
    s = np.cross(UP, W.unit(-d + Z * 0.9))
    limb(w, [c + UP * 110 - s * 170 + Z * 60, c + UP * 330 - s * 130 + Z * 70], 15, GOLD, 32)
    box(w, c + UP * 340 - s * 130 + Z * 70, s, UP, Z, (150, 74, 74), W.BLUE)


def shoe(w):
    """A size nine."""
    w.part = "eyelet"                                           # and the lace, not done up
    L = []
    for j in range(5):
        for e in (-1, 1):
            d = W.unit(at(0.98 - 0.16 * j, 4.712 + 0.0) + X * e * (0.20 + 0.05 * j))
            c = d * 1086
            w.part = "eyelet"
            w.ring(c, d, 46, 26, 22, 9, GOLD, fill=0.9)
            L.append(d * 1030)
    w.part = "lace"
    limb(w, L, 14, JADE, 44)
    w.part = "stitch"
    for la, team in ((-0.62, GOLD), (-0.70, GOLD)):
        for k in range(52):
            d = at(la, math.tau * (k + 0.5 * (la < -0.65)) / 52)
            w.plate(d * 1094, d, np.cross(UP, d), (22, 18, 72), team)


def build(w):
    foreman(w)
    thread(w)
    elves(w)
    shoe(w)
    rock(w, lambda d: d @ W.unit(UP * 0.94 + Z * 0.30) > 0.90, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.45 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.50, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "ear", "hat", "pencil", "elf", "hammer", "needle", "eyelet", "lace", "thread", "stitch", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 0, UP * 70, UP, 124),
    "foreman": eye(FACE * 1010 + UP * 40, UP * 90, UP, 106),
    "needle": eye(-X * 200 + Z * 940 + UP * 0, at(-0.10, 0.74) * 860, UP, 94),
    "hammer": eye(X * 200 + Z * 940 + UP * 0, at(-0.10, 2.36) * 840, UP, 94),
    "back": eye(X * 800 - Z * 300 - UP * 60, X * 200 - Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Bud", "membrane": "Canopy", "cytoplasm": ("Workbench", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Manis", "element": "Charge", "count": 2},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
