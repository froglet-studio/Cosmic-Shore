"""The inside of a volcano, and all the things that people have been kind enough to throw in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "neveraskedforit"
SEED = 1601
NAME = "He Never Asked for Any of It"
DESCRIPTION = "The inside of a volcano. The core lives here. Once, a long time ago, he had a cold, and he sneezed, and it went on for most of a week. The people up on the hill were very worried about it. They held a meeting. They have been throwing things in ever since. It is goats, mostly. He has got eleven goats. He has got a rocking chair, and a wedding cake, and a very good piano. He never asked for any of it. He has thought about shouting up to say so, but the last time that he cleared his throat they threw in the piano. The goats have eaten the curtains. There they all are again now, round the edge, looking down. They have brought another goat. It seems to know some of the others."
ORIGIN = {
    "maker": "heat, good manners, and goats",
    "today": "a cell gives off one small signal by accident, and is sent the same thing for ever",
    "needs": "a red-hot face in a deep cave, goats on every ledge, and a ring of small heads looking in at the top",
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


def lava(w):
    """He once had a cold."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.12, [(24, GOLD, 38), (62, W.BLUE, 34), (96, JADE, 30)])
        arc(w, FACE, UP, [(e * 0.12, 0.50), (e * 0.32, 0.46), (e * 0.52, 0.32)], 40, 38, GOLD, lift=506)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.26, -0.34), (-0.10, -0.28), (0.10, -0.28), (0.26, -0.34)], 34, 32, GOLD, lift=506)
    w.part = "flame"
    for k in range(26):
        g = math.tau * k / 26
        a = W.unit(UP * 0.88 + (X * math.cos(g) + Z * math.sin(g)) * (0.62 if k % 2 else 0.36)) * 480
        n = 150 + 90 * math.sin(k * 2.4) ** 2
        t = np.cross(UP, W.unit(a))
        limb(w, [a, a + UP * n * 0.5 + W.unit(a) * 30 + t * 26, a + UP * n + t * -14], 40, GOLD if k % 2 else RUBY, 34, lambda q: 1.15 - 0.95 * q)
    w.part = "drip"
    for k in range(11):
        g = math.tau * (k + 0.5) / 11
        a = W.unit(-UP * 0.80 + (X * math.cos(g) + Z * math.sin(g)) * 0.6) * 484
        limb(w, [a, a - UP * (70 + 60 * (k % 3))], 34, GOLD if k % 3 == 0 else RUBY, 32, lambda q: 0.7 + 0.5 * q)


def goat(w, c, look, size, coat, k):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    trim = RUBY if coat != RUBY else GOLD
    limb(b, [p(-42, 0), p(0, 4), p(36, 2)], 27, coat, 14, lambda t: 1.0 + 0.1 * math.sin(math.pi * t))
    limb(b, [p(40, 14), p(56, 44)], 15, coat, 12)
    limb(b, [p(52, 58), p(72, 54), p(92, 44)], 17, coat, 12, lambda t: 1.1 - 0.45 * t)
    limb(b, [p(80, 32), p(78, 8)], 7, trim, 11, lambda t: 1.2 - 0.8 * t)
    for e in (-1, 1):
        limb(b, [p(52, 76, 8 * e), p(40, 102, 13 * e), p(14, 110, 18 * e)], 6, trim, 13, lambda t: 1.2 - 0.6 * t)
        limb(b, [p(52, 64, 16 * e), p(46, 58, 38 * e)], 7, coat, 12)
        b.plate(p(74, 64, 15 * e), W.unit(s * e + f * 0.6), u, (8, 6, 9), W.BLUE)
        for x in (-34, 30):
            limb(b, [p(x, -26, 15 * e), p(x + 5 * e, -78, 16 * e)], 7, coat, 14)
    limb(b, [p(-54, 14), p(-66, 34)], 6, trim, 12)


def gifts(w):
    w.part = "goat"
    spots = ((2.34, 820, -110, 2.0), (0.40, 890, 60, 1.5), (-0.10, 900, -190, 1.6), (-0.75, 900, 110, 1.4), (-1.50, 900, -120, 1.6), (-2.05, 910, 170, 1.4), (3.62, 900, -170, 1.6), (3.05, 910, 130, 1.4))
    for k, (lo, r, y, size) in enumerate(spots):
        d = at(0, lo)
        c = d * r + UP * y
        t = np.cross(UP, d)
        w.part = "goat"
        goat(w, c, W.unit(t * (-1) ** k - d * 0.35 + Z * (0.6 if k == 0 else 0)), size, (JADE, GOLD, JADE, W.BLUE)[k % 4], k)
        ledge(w, c, d, 80 * size + 16, None, 2 if k == 0 else 1, (-1, 1))
    w.part = "piano"                                            # a very good piano
    d = at(0, 0.80)
    c = d * 860 - UP * 170
    f = W.unit(-d + Z * 0.7)
    s = np.cross(UP, f)
    box(w, c + UP * 40, f, UP, s, (90, 230, 330), JADE)
    for i in range(-6, 7):
        w.plate(c + f * 78 + s * 24 * i + UP * 34, W.unit(UP + f * 0.1), f, (22.5, 14, 62), GOLD)
        if i % 7 not in (2, 6):
            w.plate(c + f * 66 + s * (24 * i + 12) + UP * 48, UP, f, (11, 11, 36), RUBY)
    for e in (-1, 1):
        limb(w, [c + f * 94 + s * 146 * e + UP * 18, c + f * 94 + s * 146 * e - UP * 70], 11, JADE, 30)
    ledge(w, c, d, 94, None, 2, (-1, 2))
    w.part = "cake"                                             # and a wedding cake
    d = at(0, 2.86)
    c = d * 880 - UP * 190
    for j, r in enumerate((104, 74, 44)):
        turned(w, c + UP * 74 * j, UP, [(0, r), (58, r), (64, r * 0.4)], lambda t, q, j=j: GOLD if j % 2 else W.BLUE, course=28, pane=34, thick=14)
        for k in range(int(r / 9)):
            g = math.tau * k / int(r / 9)
            ball(w, c + UP * (74 * j + 76) + (X * math.cos(g) + Z * math.sin(g)) * r * 0.88, 11, UP, RUBY, 12, 8)
    ledge(w, c, d, 22, None, 1, (-1, 1))


def rim(w):
    """They have brought another one."""
    w.part = "crowd"
    for k in range(9):
        g = math.tau * (k + 0.5) / 9
        o = X * math.cos(g) + Z * math.sin(g)
        c = o * 330 + UP * 985
        look = -o
        ball(w, c, 44, UP, GOLD, 22, 11)
        for e in (-1, 1):
            m = W.unit(look * 0.8 + np.cross(UP, look) * 0.4 * e - UP * 0.35)
            w.plate(c + m * 53, m, UP, (11, 9, 15), RUBY)
        turned(w, c + UP * 24 - look * 8, W.unit(UP - look * 0.2), [(0, 58), (6, 60), (12, 34), (44, 26)], lambda t, q, k=k: (JADE, RUBY)[k % 2], course=20, pane=24, thick=9)
        for e in (-1, 1):
            limb(w, [c - UP * 50 + o * 30 + np.cross(UP, o) * 40 * e, c - UP * 74 - o * 20 + np.cross(UP, o) * 44 * e], 12, (JADE, RUBY)[k % 2], 22)
    w.part = "goat"
    c = UP * 850 + Z * 60
    goat(w, c, X, 1.25, JADE, 9)
    w.part = "rope"
    limb(w, [c + UP * 40, UP * 1130 + Z * 60], 7, RUBY, 34)


def build(w):
    lava(w)
    gifts(w)
    rim(w)
    rock(w, lambda d: d[1] > 0.915, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.4 else JADE if d[1] > 0.1 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "flame", "drip", "goat", "piano", "cake", "crowd", "rope", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 20, UP * 110, UP, 124),
    "lava": eye(FACE * 1020 + UP * 40, UP * 70, UP, 104),
    "crowd": eye(Z * 860 + X * 260 - UP * 60, UP * 900, UP, 104),
    "piano": eye(-X * 180 + Z * 970 + UP * 20, at(-0.10, 0.70) * 870, UP, 92),
    "goats": eye(X * 640 + Z * 40 + UP * 60, X * 260 - Z * 900, UP, 112),
    "cake": eye(-X * 300 + Z * 860 + UP * 60, at(-0.10, 2.90) * 880, UP, 96),
}
PARTS = {"nucleus": "Volcano", "membrane": "Fangs", "cytoplasm": ("Noongun", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Cobra", "element": "Time", "count": 2},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Armadillo", "element": "Space", "count": 3},
    {"species": "Flittermouse", "element": "Mass", "count": 3},
]
HIVES = []
