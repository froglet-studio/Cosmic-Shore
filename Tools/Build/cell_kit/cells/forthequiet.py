"""The cave of a very wise man, with everybody who has come to ask him about it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "forthequiet"
SEED = 1597
NAME = "He Came Up Here for the Quiet"
DESCRIPTION = "A cave at the top of a mountain. The core is a hermit. He came up here for the quiet, eleven years ago, and he had it for a week. Then somebody walked up to ask him what the secret was. He said that it was peace and quiet. They thought that this was wonderful. They went down and told everybody. There is a queue now. There is a man at the door who sells mugs. There is a brass band, which has come up as a surprise, to say thank you. He has a finger in each ear, and he has his eyes shut, and he is saying to himself that he is a small stone at the bottom of a lake. They have all gone quiet to hear what he is saying. A small stone, they whisper. Somebody writes it down."
ORIGIN = {
    "maker": "thin air, a brass band, and good advice",
    "today": "a cell that goes away to be on its own is soon found by everything that was looking for one like it",
    "needs": "a high cave with a hood in the middle, a brass band on one side and a queue on the other",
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


def hermit(w):
    """A small stone at the bottom of a lake."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        for h in (-1, 0, 1):
            arc(w, FACE, UP, [(e * 0.20, 0.13), (e * 0.48, 0.13 + 0.10 * h)], 22, 34, RUBY, lift=506)
        arc(w, FACE, UP, [(e * 0.10, 0.34), (e * 0.30, 0.44), (e * 0.50, 0.42)], 38, 38, W.BLUE, lift=508)
    w.part = "nose"
    ball(w, FACE * 518 - UP * 20, 68, UP, GOLD, 28, 16)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.12, -0.27), (0, -0.25), (0.12, -0.27)], 26, 30, RUBY, lift=506)
    w.part = "beard"
    for k in range(-5, 6):
        a = FACE * (440 - 5 * k * k) - UP * (230 - 7 * k * k) + side * 62 * k
        a = W.unit(a) * 498
        limb(w, [a, a - UP * 130 + FACE * 40, a - UP * (290 - 6 * k * k) + FACE * 30 + side * 6 * k], 32, W.BLUE, 36, lambda t: 1.1 - 0.7 * t)
    w.part = "hood"
    for j in range(3):
        n = 40 - 2 * j
        for k in range(n):
            g = math.pi * (-0.30 + 1.60 * k / (n - 1))
            r = 0.80 + 0.10 * j
            d = W.unit(FACE * (0.62 - 0.22 * j) + side * r * math.cos(g) + UP * r * math.sin(g))
            w.plate(d * (520 + 8 * (j == 0)), W.unit(d + FACE * 0.3 * (j == 0)), W.unit(np.cross(d, side * -math.sin(g) + UP * math.cos(g))), (56, 34, 56), JADE)
    w.part = "arm"
    for e in (-1, 1):                                           # a finger in each ear
        s = W.unit(side * e * 0.74 - UP * 0.66 + FACE * 0.1) * 490
        hand = side * e * 640 + UP * 60 + FACE * 160
        limb(w, [s, side * e * 740 - UP * 330 + FACE * 120, hand], 62, JADE, 42, lambda t: 1.15 - 0.3 * t)
        ball(w, hand + UP * 20, 52, UP, GOLD, 26, 13)
        limb(w, [hand + UP * 30 - side * 40 * e, hand + UP * 34 - side * 104 * e - FACE * 30], 16, GOLD, 24)


def band(w):
    """It has come up as a surprise."""
    for k, (lo, r, y) in enumerate(((2.34, 820, -90), (2.86, 890, -30), (3.36, 890, -90))):
        d = at(0, lo)
        c = d * r + UP * y
        look = W.unit(-d + Z * (0.8 if k == 0 else 0.35))
        w.part = "band"
        size = (2.1, 1.8, 1.8)[k]
        somebody(w, c, look, RUBY, size, (0.5, 0.5))
        p, f, u, s = loose(c, UP, look)
        turned(w, c + UP * 92 * size, UP, [(0, 27 * size), (18 * size, 28 * size), (21 * size, 6)], lambda t, q: JADE, course=9 * size, pane=11 * size, thick=6 * size)
        w.part = "brass"
        a = c + f * 34 * size + u * 66 * size
        if k == 0:                                              # a trombone
            limb(w, [a, a + f * 260 - UP * 20], 9, GOLD, 34)
            limb(w, [a + f * 40 - UP * 44, a + f * 260 - UP * 60], 9, GOLD, 34)
            turned(w, a + f * 20 + s * 40, W.unit(f + UP * 0.25 + s * 0.5), [(0, 14), (110, 30), (150, 84)], lambda t, q: GOLD, course=28, pane=30, thick=11)
        elif k == 1:                                            # a tuba
            turned(w, c + f * 90 + s * 30 - UP * 60, W.unit(UP + s * 0.3), [(0, 50), (70, 74), (150, 44), (230, 60), (300, 132)], lambda t, q: GOLD, course=32, pane=36, thick=13)
        else:                                                   # and the big drum
            n = W.unit(f + s * 0.8)
            turned(w, c + f * 80 - UP * 20 - n * 45, n, [(0, 116), (45, 118), (90, 116)], lambda t, q: JADE, course=44, pane=42, thick=13)
            x, y_ = W.tangent_pair(n)
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if math.hypot(i, j) < 3.2:
                        w.plate(c + f * 80 - UP * 20 + n * 48 + x * 32 * i + y_ * 32 * j, n, x, (30, 12, 30), GOLD if (i + j) % 2 else W.BLUE)
        ledge(w, c, d, 95 * size, None, 2, (-1, 2))
    w.part = "tune"
    for k in range(5):
        d = at(0.34 + 0.05 * math.sin(2.0 * k), 2.20 + 0.32 * k)
        q = d * 850
        t = W.unit(np.cross(UP, -d))
        limb(w, [q, q + UP * 96], 8, (JADE, RUBY)[k % 2], 24)
        ball(w, q - t * 18, 26, UP, (JADE, RUBY)[k % 2], 17, 10)
        w.plate(q + UP * 92 + t * 28, d, t, (24, 12, 46), (JADE, RUBY)[k % 2])


def queue(w):
    w.part = "queue"
    for k in range(9):                                          # somebody writes it down
        lo = 0.74 - 0.38 * k
        d = at(0, lo)
        c = d * (880 - 20 * (k == 0)) - UP * (140 - 16 * k)
        w.part = "queue"
        somebody(w, c, W.unit(-d * 0.7 + np.cross(UP, d) * 0.5 + Z * 0.5 * (k < 2)), (GOLD, JADE, RUBY)[k % 3], 1.9 if k < 2 else 1.55, ((0.2, 0.7), (0.9, 0), (0, 0.4))[k % 3], (RUBY, GOLD, JADE)[k % 3] if k % 2 == 0 else None)
        ledge(w, c, d, 178 if k < 2 else 148, None, 1, (-1, 1))
    w.part = "mug"                                              # a man at the door
    d = at(0, -2.75)
    c = d * 880 - UP * 60
    t = np.cross(UP, d)
    for i in range(-3, 4):
        w.plate(c + t * 62 * i, UP, t, (60, 20, 130), RUBY)
        w.plate(c + t * 62 * i + UP * 230, W.unit(UP - d * 0.4), t, (60, 14, 170), GOLD if i % 2 else JADE)
    for e in (-1, 1):
        limb(w, [c + t * 200 * e - UP * 110, c + t * 200 * e + UP * 215], 10, GOLD, 36)
    for i in range(-2, 3):
        q = c + t * 76 * i - d * 20 + UP * 14
        turned(w, q, UP, [(0, 24), (54, 25)], lambda a, g, i=i: (GOLD, JADE)[i % 2], course=26, pane=22, thick=9)
        limb(w, [q + t * 30 + UP * 12, q + t * 46 + UP * 28, q + t * 30 + UP * 44], 5, (GOLD, JADE)[i % 2], 14)


def build(w):
    hermit(w)
    band(w)
    queue(w)
    rock(w, lambda d: d @ at(0.30, -2.30) > math.cos(0.20) or d @ at(0.62, 1.2) > math.cos(0.20), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.42 else JADE if d[1] > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hood", "beard", "arm", "band", "brass", "queue", "mug", "tune", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 70, UP * 10, UP, 122),
    "hermit": eye(FACE * 1020 + UP * 40, UP * 0, UP, 102),
    "band": eye(X * 180 + Z * 970 + UP * 40, at(-0.04, 2.36) * 840, UP, 92),
    "queue": eye(-X * 180 + Z * 970 + UP * 40, at(-0.10, 0.60) * 870, UP, 92),
    "round": eye(X * 640 + Z * 40 + UP * 100, X * 260 - Z * 900 - UP * 40, UP, 112),
    "mugs": eye(-X * 620 - Z * 100 + UP * 60, X * 60 - Z * 980, UP, 104),
}
PARTS = {"nucleus": "Basalt", "membrane": "Strata", "cytoplasm": ("Snowflake", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
    {"species": "Sloth", "element": "Mass", "count": 3},
]
HIVES = []
