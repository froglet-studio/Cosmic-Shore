"""A cave where eleven monks are copying out a book by hand, and one cat is not."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "sorryaboutthecat"
SEED = 1823
NAME = "Sorry About the Cat"
DESCRIPTION = "It is the only copy north of the sea, so they are making another one. It has taken nine years. They have one candle each, and one goose each, or what is left of one. Nobody is allowed to speak, so they write things very small in the margins. It says that the ink is thin. It says that it is cold. It says, thank goodness, it will soon be dark. The core is Brother Anselm. He has just finished the best page that he has ever done. It has a big gold letter on it, with a vine, and a snail having a fight with a knight. He put it down to dry, and he went to wash his brush. Then somebody walked across it, from one corner to the other, with wet feet. The cat is on the way out. The cat has not said anything, but it was never allowed to."
ORIGIN = {
    "maker": "one book, cold hands, and a cat",
    "today": "a thing is kept by being copied, and every copy has something in it that was not there before",
    "needs": "one enormous page with a gold letter and a line of paw prints, small monks at desks all round, and candles",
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


def brother(w):
    """The best page that he has ever done."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.10, ((22, RUBY, 42), (62, W.BLUE, 32), (90, JADE, 22)))
        limb(w, [dirn(0.16 * e, 0.46) * 500, dirn(0.36 * e, 0.54) * 506, dirn(0.56 * e, 0.40) * 496], 22, RUBY, 40)        # it has just gone in
    ball(w, dirn(0, -0.10) * 496, 54, UP, GOLD, 28, 13)
    w.ring(dirn(0, -0.42) * 482, dirn(0, -0.42), 62, 34, 26, 13, RUBY, fill=0.93)
    w.part = "hair"                                             # there is a ring of it
    for a in range(3):
        n = 30
        for i in range(n):
            g = math.tau * (i + 0.5 * (a % 2)) / n
            d = W.unit(at(0, g) * 1.0 + UP * (0.98 - 0.20 * a))
            if a and d @ f > 0.62:
                continue
            w.plate(d * (488 + 4 * a), W.unit(d + UP * 0.2), W.unit(UP - d * d[1]), (math.tau * 480 * math.sqrt(1 - d[1] ** 2) / n * 0.90, 34, 74), RUBY)
    w.part = "hood"
    for a in range(3):
        n = 30
        for i in range(n):
            g = math.tau * (i + 0.5 * (a % 2)) / n
            d = W.unit(at(0, g) - UP * (0.95 + 0.42 * a))
            w.plate(d * (520 - 10 * a), W.unit(d - UP * 0.4), W.unit(UP - d * d[1]), (math.tau * 520 * math.sqrt(1 - d[1] ** 2) / n * 0.92, 26, 76), JADE)


PAGE = -UP * 610 + Z * 420
TILT = W.unit(UP * 0.66 + Z * 0.70)
ALONG = W.unit(UP - TILT * TILT[1])


def on_page(x, y, lift=0.0):
    return PAGE + X * x + ALONG * y + TILT * lift


def page(w):
    """It was put down to dry."""
    w.part = "page"
    for i in range(-6, 7):
        for j in range(-4, 5):
            w.plate(on_page(60 * i, 58 * j), TILT, ALONG, (56, 16, 54), W.BLUE)
    w.part = "letter"                                           # a big gold one, with a vine
    limb(w, [on_page(300, 170, 24), on_page(300, 20, 24)], 21, GOLD, 34)
    P = [on_page(250 - 62 * math.cos(g), 60 + 86 * math.sin(g), 24) for g in np.linspace(-2.4, 2.4, 12)]
    limb(w, P, 17, GOLD, 32)
    P = [on_page(340 + 26 * math.sin(4.2 * t * math.pi), 210 - 420 * t, 22) for t in np.linspace(0, 1, 20)]
    limb(w, P, 8, JADE, 26)
    for k in range(3, 20, 3):
        w.plate(P[k] + X * 24 * (-1) ** k + TILT * 4, TILT, W.unit(X * (-1) ** k + ALONG), (20, 8, 32), JADE)
    w.part = "line"
    for j in range(7):
        y = 160 - 54 * j
        for i in range(9 if j > 3 else 7):
            if (i * 7 + j * 5) % 11 == 3:
                continue
            w.plate(on_page((110 if j <= 3 else 230) - 58 * i, y, 16), TILT, X, (17, 8, 42), JADE)
    w.part = "paw"                                              # from one corner to the other
    for k in range(8):
        t = k / 7
        x, y = 330 - 670 * t + 34 * (-1) ** k, -190 + 390 * t - 34 * (-1) ** k
        go = W.unit(-X * 670 + ALONG * 390)
        a = np.cross(TILT, go)
        w.plate(on_page(x, y, 32), TILT, a, (42, 14, 54), RUBY)
        for i in (-1.5, -0.5, 0.5, 1.5):
            w.plate(on_page(x, y, 32) + a * 20 * i + go * (46 - 5 * abs(i)), TILT, go, (17, 14, 24), RUBY)


def cat(w):
    """On the way out."""
    w.part = "cat"
    c = on_page(-470, 330, 40)
    p, f, u, s = loose(c, UP, W.unit(-X * 0.9 + Z * 0.45))
    limb(w, [p(-70, 40), p(-10, 48), p(60, 42)], 42, RUBY, 28, lambda t: 0.86 + 0.3 * math.sin(math.pi * t))
    ball(w, p(104, 84), 41, u, RUBY, 21, 11)
    for e in (-1, 1):
        w.plate(p(104, 128, 24 * e), W.unit(f + s * 0.3 * e), u, (28, 11, 36), RUBY)
        w.plate(p(142, 92, 16 * e), f, u, (15, 9, 12), GOLD)
        for x, sw in ((-54, 14), (58, -14)):
            limb(w, [p(x, 14, 22 * e), p(x + sw * e, -36, 24 * e), p(x + sw * e + 6, -66, 24 * e)], 11, RUBY, 22)
        for j in (-1, 1):
            w.plate(p(140, 74 + 7 * j, 44 * e), u, W.unit(s * e + u * 0.25 * j), (4, 4, 40), W.BLUE)
    limb(w, [p(-104, 50), p(-130, 96), p(-112, 156), p(-134, 206), p(-168, 214)], 12, RUBY, 26)                          # straight up


DESKS = [(0.50, 0.02, JADE), (2.64, 0.02, JADE), (0.28, -0.48, RUBY), (2.86, -0.48, GOLD), (3.38, 0.06, RUBY), (3.95, -0.20, JADE), (4.52, 0.10, GOLD), (5.10, -0.20, RUBY), (5.66, 0.06, JADE), (6.18, 0.04, GOLD)]


def desk(w, lo, la, coat, k):
    """One candle each, and one goose."""
    d = at(la, lo)
    c = d * 880
    o = W.unit(W.unit(-d + UP * d[1]) + Z * (0.75 if d[2] > -0.2 else 0.0) + 1e-9)
    w = Big(w, c, 1.55)
    s = np.cross(UP, o)
    p = lambda x, y, z=0.0: c + o * x + UP * y + s * z          # noqa: E731
    w.part = "monk"
    turned(w, p(-34, -78), UP, [(0, 48), (56, 40), (104, 25)], lambda t, q: coat, course=24, pane=26, thick=10)
    ball(w, p(-30, 54), 25, UP, GOLD if coat != GOLD else JADE, 16, 10)
    w.ring(p(-31, 66), UP, 25, 13, 12, 9, RUBY if coat != RUBY else JADE, fill=0.93)
    for e in (-1, 1):
        limb(w, [p(-26, 14, 24 * e), p(8, -8, 34 * e), p(34, 0, 14 * e)], 9, coat, 17)
    w.part = "desk"
    n = W.unit(UP - o * 0.45)
    a = W.unit(o + UP * 0.45)
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            w.plate(p(48, -14) + s * 34 * i + a * 30 * j, n, s, (28, 9, 32), W.BLUE)
    for i in range(-1, 2):
        w.plate(p(46, -4) + s * 22 * i, n, s, (52, 6, 20), GOLD if coat != GOLD else JADE)
    for e in (-1, 1):
        limb(w, [p(46, -24, 70 * e), p(46, -96, 74 * e)], 7, W.BLUE, 24)
    limb(w, [p(36, 6, 14), p(24, 60, 26)], 4, W.BLUE, 18)       # what is left of the goose
    limb(w, [p(24, 60, 26), p(18, 92, 34)], 10, W.BLUE, 11, lambda t: 1.2 - 0.8 * t)
    w.part = "candle"
    limb(w, [p(70, 14, -62), p(70, 52, -62)], 9, W.BLUE, 19)
    for t, r in ((0, 8), (13, 11), (26, 5)):
        w.plate(p(70, 62 + t, -62), o, UP, (2 * r, 2 * r, 13), GOLD)
    w.part = "desk"
    for i in range(-3, 4):
        for j in range(-2, 4):
            w.plate(p(36 * j, -104, 36 * i), UP, s, (33, 16, 33), W.BLUE)


def margin(w):
    """A snail having a fight with a knight."""
    w.part = "margin"
    c = at(0.62, 4.71) * 860
    p, f, u, s = loose(c, UP, X)
    limb(w, [p(-250, -100), p(-120, -112), p(20, -108), p(84, -70), p(104, -20)], 30, JADE, 34, lambda t: 0.6 + 0.5 * t)
    for e in (-1, 1):
        limb(w, [p(106, -6, 10 * e), p(130, 40, 26 * e)], 7, JADE, 22)
        ball(w, p(134, 54, 28 * e), 12, u, RUBY, 11, 8)
    P = [p(-90 + (26 + 15 * g) * math.cos(g), 10 + (26 + 15 * g) * math.sin(g)) for g in np.linspace(0, 2.6 * math.tau * 0.55, 26)]
    limb(w, P, 34, GOLD, 30, lambda t: 0.45 + 0.75 * t)
    somebody(w, p(300, 0), -X, RUBY, 1.7, (0.6, 0.5), GOLD)
    limb(w, [p(256, 40, 60), p(130, 6, 20)], 8, GOLD, 34)


def build(w):
    brother(w)
    page(w)
    cat(w)
    margin(w)
    for k, (lo, la, coat) in enumerate(DESKS):
        desk(w, lo, la, coat, k)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "drip"
    for k, d in enumerate(W.fibonacci(280)):
        if d[1] > 0.80 and k % 3:
            limb(w, [d * 1130, d * 1130 - UP * (70 + 120 * abs(math.sin(k * 2.9)))], 28, W.BLUE, 40, lambda t: 1.15 - 0.95 * t)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.4 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "hood", "paw", "letter", "line", "page", "cat", "monk", "candle", "margin", "desk", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * -40, UP, 118),
    "page": eye(at(-0.05, 1.57) * 980, PAGE, UP, 84),
    "desks": eye(at(0.15, 1.10) * 700, at(-0.05, 0.40) * 930, UP, 96),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 60, UP, 112),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Plumage", "cytoplasm": ("Reading", "layers"), "sky": "Library"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "DesertLocust", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
    {"species": "Swan", "element": "Mass", "count": 3},
]
HIVES = []
