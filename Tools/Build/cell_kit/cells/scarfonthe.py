"""A sitting room dug into a chalk hill, and an invisible man, at home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "scarfonthe"
SEED = 1949
NAME = "I Will Be the One in the Scarf"
DESCRIPTION = "Do come in. Mind the cat. You will have to take his word for the cat. The core is a gentleman whom nobody can see. He was going to do it for an afternoon. That was in the spring, and he has not found the other half of the recipe. He has put on the bandages, and the dark glasses, and the good hat, so that you know which way to face. It is a nice room. There is a cup of tea going up and down by itself. There is a book, and somebody turns the pages. The slippers have just come in from the kitchen, one after the other, with a plate of toast. He is not lonely, he says. People drop in. It is only that they do tend to sit on him. He would just like, once, to come round a corner and have somebody say, oh, it is you."
ORIGIN = {
    "maker": "half of a recipe",
    "today": "a person can be in the room and only their things show",
    "needs": "a bandaged ball with a hat and dark glasses and nothing in the gaps, and a cup, a book, a pipe, slippers and toast all going about by themselves",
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


def nobody(w):
    """So that you know which way to face."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "glasses"
    for e in (-1, 1):
        c = dirn(0.33 * e, 0.16) * 492
        n = W.unit(dirn(0.33 * e, 0.16) + f * 0.8)
        x = W.unit(np.cross(UP, n))
        y = np.cross(n, x)
        for r, team, wide in ((26, RUBY, 50), (72, RUBY, 42), (106, GOLD, 24)):
            many = max(6, int(math.tau * r / 34))
            for i in range(many):
                g = math.tau * i / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(c + n * 26 + o * r, n, o, (math.tau * r / many * 0.92, 22, wide), team)
        limb(w, [dirn(0.62 * e, 0.17) * 500, dirn(1.0 * e, 0.16) * 494, dirn(1.42 * e, 0.10) * 488], 12, GOLD, 40)
    limb(w, [dirn(-0.09, 0.18) * 540, dirn(0, 0.22) * 548, dirn(0.09, 0.18) * 540], 13, GOLD, 26)
    w.part = "bandage"                                          # and nothing at all in the gaps
    for a, (la, tilt, ph) in enumerate(((0.62, 0.16, 0.0), (0.36, -0.13, 1.0), (-0.12, 0.12, 2.0), (-0.36, -0.15, 0.5), (-0.62, 0.12, 2.6), (-0.92, -0.10, 1.6))):
        n = int(math.tau * 476 * math.cos(la) / 62)
        for i in range(n):
            g = math.tau * i / n
            b = la + tilt * math.sin(g + ph)
            d = at(b, g)
            go = W.unit(np.cross(UP, d) + UP * tilt * math.cos(g + ph) * -1)
            w.plate(d * (474 + 3 * (a % 2)), d, go, (88, 18, math.tau * 476 * math.cos(la) / n * 0.97), W.BLUE if a % 3 == 2 else JADE)
    P = [at(-0.12, 0.10) * 480, at(-0.10, -0.16) * 560, at(-0.26, -0.28) * 640, at(-0.18, -0.44) * 700, at(-0.34, -0.56) * 740]   # one has come undone
    R = W.resample(P, 46)
    for a, b in zip(R, R[1:]):
        w.plate((a + b) / 2, W.unit(np.cross(UP, b - a)), W.unit(b - a), (72, 12, 44), JADE)
    w.part = "hat"
    turned(w, UP * 452 - Z * 30, W.unit(UP - Z * 0.08 + X * 0.10), [(0, 420), (16, 330), (30, 262), (90, 262), (190, 238), (232, 176), (238, 40)], lambda t, q: RUBY if 0.40 < t < 0.52 else GOLD, course=48, pane=62, thick=18)
    w.part = "scarf"
    for a in range(2):
        n = 30
        for i in range(n):
            g = math.tau * i / n
            d = at(-0.86 - 0.15 * a, g)
            w.plate(d * (520 + 10 * math.sin(5 * g)), W.unit(d - UP * 0.2), W.unit(np.cross(UP, d)), (76, 30, math.tau * 520 * math.cos(0.9) / n * 0.95), RUBY if (i // 2) % 2 else GOLD)
    for i in range(7):
        c = f * (450 + 10 * i) + s * 130 - UP * (430 + 48 * i)
        for j in (-1, 1):
            w.plate(c + s * 32 * j, f, UP, (60, 20, 46), RUBY if (i // 2) % 2 else GOLD)


def things(w):
    """Going up and down by itself."""
    def spot(la, lo, r, turn=0.0):
        c = at(la, lo) * r
        return loose(c, UP, W.unit(W.unit(-c + UP * c[1]) * 0.6 + Z * 0.8 + X * turn))
    w.part = "tea"
    p, f, u, s = spot(0.06, 0.62, 800)
    turned(w, p(0, 0), W.unit(UP + s * 0.30), [(0, 34), (14, 62), (70, 92), (116, 98)], lambda t, q: JADE if t < 0.75 else GOLD, course=30, pane=34, thick=11)
    limb(w, [p(0, 92, 96), p(0, 96, 140), p(0, 40, 146), p(0, 22, 84)], 11, JADE, 24)
    turned(w, p(0, -74), UP, [(0, 40), (12, 122)], lambda t, q: GOLD, course=34, pane=38, thick=10)
    for i in range(3):
        limb(w, [p(0, 150, -40 + 40 * i), p(0, 190, -24 + 40 * i), p(0, 232, -46 + 40 * i)], 7, W.BLUE, 26)
    w.part = "book"
    p, f, u, s = spot(0.10, 2.56, 820)
    for e in (-1, 1):
        for i in range(3):
            for j in range(4):
                w.plate(p(-16 * i + 8, 45 * j - 68, (30 + 50 * i) * e), W.unit(f + s * 0.34 * e), UP, (48, 16, 43), RUBY)
                w.plate(p(-16 * i + 26, 42 * j - 62, (28 + 46 * i) * e), W.unit(f + s * 0.34 * e), UP, (43, 9, 40), W.BLUE)
        for j in range(4):
            for i in range(2):
                w.plate(p(-14 * i + 36, 36 * j - 54, (42 + 50 * i) * e), W.unit(f + s * 0.34 * e), s, (8, 6, 38), GOLD)
    for i in range(3):                                          # somebody turns the pages
        w.plate(p(58 + 34 * i, 6, 14 + 20 * i), W.unit(s - f * 0.4), UP, (38, 7, 150), W.BLUE)
    w.part = "slippers"
    for k, (la, lo, r) in enumerate(((-0.62, 0.92, 830), (-0.70, 1.32, 850))):
        p, f, u, s = spot(la, lo, r, 0.9)
        limb(w, [p(-56, 0), p(0, -4), p(66, 0)], 32, RUBY, 28, lambda t: 0.85 + 0.35 * t)
        ball(w, p(74, 10), 40, UP, RUBY, 24, 10)
        ball(w, p(66, 58), 17, UP, GOLD, 13, 8)
        for i in range(4):
            w.plate(p(-56 + 40 * i, -40), UP, f, (66, 12, 37), GOLD)
    w.part = "toast"
    p, f, u, s = spot(-0.34, 0.95, 850)
    turned(w, p(0, -40), UP, [(0, 60), (14, 128)], lambda t, q: JADE, course=36, pane=40, thick=10)
    for k in range(4):
        c = p(-4, 26, -66 + 44 * k)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                w.plate(c + f * 34 * i + UP * 34 * j, W.unit(s + UP * 0.18), UP, (33, 17, 33), GOLD)
    w.part = "pipe"
    p, f, u, s = spot(0.36, 1.98, 880)
    limb(w, [p(0, 40, -120), p(0, 10, -40), p(0, -24, 20)], 10, RUBY, 26)
    turned(w, p(0, -50, 46), UP, [(0, 22), (20, 40), (84, 42)], lambda t, q: RUBY, course=26, pane=26, thick=11)
    for i in range(5):
        w.ring(p(0, 70 + 58 * i, 46 + 22 * math.sin(i * 1.9)), W.unit(UP + s * 0.4 * math.sin(i)), 26 + 9 * i, 15, 9, 10 + 2 * i, W.BLUE, fill=0.9)
    w.part = "chair"                                            # with a dent in it
    p, f, u, s = spot(-0.36, 3.10, 860)
    box(w, p(0, -40), s, UP, f, (230, 60, 170), JADE)
    box(w, p(-86, 96), s, UP, f, (230, 240, 44), JADE)
    for e in (-1, 1):
        box(w, p(10, 24, 126 * e), s, UP, f, (42, 84, 180), JADE)
    for i in range(3):
        for j in range(3):
            w.plate(p(-40 + 46 * i, 4 - 16 * (i == 1) * (j == 1), -56 + 56 * j), UP, f, (52, 14, 44), RUBY)
    w.part = "cat"                                              # you will have to take his word for it
    p, f, u, s = spot(-0.52, 2.10, 840)
    w.ring(p(0, 50), UP, 50, 20, 12, 12, RUBY, fill=0.93)
    ball(w, p(52, 34), 14, UP, GOLD, 12, 8)
    turned(w, p(110, -66), UP, [(0, 30), (30, 58)], lambda t, q: GOLD, course=22, pane=28, thick=9)
    limb(w, [p(60, 70), p(120, 0), p(170, 30), p(200, -30)], 6, JADE, 26)
    ball(w, p(214, -46), 25, UP, JADE, 16, 8)
    w.part = "frame"                                            # a picture of him
    for k, (la, lo) in enumerate(((0.34, 3.86), (0.10, 4.40), (0.38, 4.98), (0.06, 5.55))):
        d = at(la, lo)
        c = d * 1050
        o = -d
        s = W.unit(np.cross(UP, o))
        u = np.cross(o, s)
        for e in (-1, 1):
            for i in range(-2, 3):
                w.plate(c + s * 134 * e + u * 62 * i, o, u, (30, 28, 58), (GOLD, RUBY, JADE)[k % 3])
                w.plate(c + u * 156 * e + s * 50 * i, o, s, (30, 28, 47), (GOLD, RUBY, JADE)[k % 3])
        turned(w, c + u * 20 + o * 10, u, [(0, 62), (4, 40), (44, 34), (48, 4)], lambda t, q, k=k: (RUBY, JADE, GOLD)[k % 3], course=20, pane=26, thick=8)
        for e in (-1, 1):
            w.plate(c - u * 34 + o * 16 + s * 22 * e, o, UP, (30, 10, 24), (JADE, GOLD, RUBY)[k % 3])


def build(w):
    nobody(w)
    things(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -0.92)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glasses", "hat", "bandage", "scarf", "tea", "book", "slippers", "toast", "pipe", "chair", "cat", "frame", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "tea": eye(at(0.0, 1.25) * 940, at(-0.10, 0.70) * 820, UP, 92),
    "cat": eye(at(-0.10, 1.75) * 1020, at(-0.40, 2.30) * 850, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Steam", "cytoplasm": ("Ash", "clumps"), "sky": "Seaside"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Waxwing", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Glasscud", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
