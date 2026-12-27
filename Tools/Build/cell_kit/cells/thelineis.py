"""The dark place under a stage, with a small woman in it who has the whole play on her knee."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "thelineis"
SEED = 1789
NAME = "The Line Is Yes"
DESCRIPTION = "Up there it is Denmark, or somewhere like it. Down here it is a box with a stool in it. The core is the prompter. She has the book, and a very small lamp, and a flask, and she has known every word of this since before he was born. He has stopped. He has his arm out, and he is looking at the moon, and nobody in the house has breathed for eleven seconds. They think that it is acting. She has told him once. She has told him twice. The line is yes. It is the only word in the whole scene. Behind her there is a ghost waiting to go up on the lift, with a sandwich, and there is a sheet of tin that is the thunder. If he does not say it soon she is going to do the thunder."
ORIGIN = {
    "maker": "six hundred people, all holding their breath",
    "today": "one small voice from below can hold up everything on top",
    "needs": "boards overhead with a lit hole in them and boots on the edge, ropes and winches below, and a great open book",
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


def prompter(w):
    """Since before he was born."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.34 * e, 0.12, ((22, RUBY, 42), (62, W.BLUE, 32)))
        c = dirn(0.34 * e, 0.12) * 500 + f * 34
        w.ring(c, W.unit(f + dirn(0.34 * e, 0.12)), 104, 22, 22, 18, GOLD, fill=0.93)               # half of what she does is glasses
    limb(w, [dirn(-0.13, 0.14) * 545, dirn(0.13, 0.14) * 545], 11, GOLD, 26)
    w.ring(dirn(0, -0.30) * 482, dirn(0, -0.30), 46, 30, 24, 10, RUBY, fill=0.93)                 # YES
    w.part = "hair"
    for k, d in enumerate(W.fibonacci(420)):
        if d[1] > 0.52 and d @ f < 0.74 or d @ f < -0.05 and d[1] > -0.35:
            t = W.unit(np.cross(UP, d) + 1e-6)
            w.plate(d * 472, d, W.unit(np.cross(d, t)), (58, 24, 72), RUBY)
    ball(w, UP * 560 - Z * 60, 108, UP, RUBY, 40, 16)
    limb(w, [UP * 560 - Z * 60 - X * 190 + UP * 60, UP * 560 - Z * 60 + X * 190 - UP * 50], 11, GOLD, 40)   # a pencil, for later


def book(w):
    """Every word of it."""
    w.part = "book"
    c = -UP * 560 + Z * 470
    n = W.unit(UP * 0.72 + Z * 0.62)
    y = W.unit(np.cross(X, n)) * (1 if np.cross(X, n)[1] > 0 else -1)
    for e in (-1, 1):
        for i in range(6):
            for j in range(6):
                lift = 44 * math.sin(math.pi * (i + 0.5) / 6 * 0.9) - 6 * i
                w.plate(c + X * e * (30 + 54 * i) + y * (54 * j - 135) + n * lift, W.unit(n - X * e * 0.5 * math.cos(math.pi * (i + 0.5) / 6)), y, (50, 14, 50), W.BLUE)
        for j in range(7):
            for i in range(4):
                if j == 3 and e == 1 and i != 1:                # one short line
                    continue
                w.plate(c + X * e * (62 + 60 * i) + y * (42 * j - 128) + n * (44 * math.sin(math.pi * (i + 1.0) / 6 * 0.9) + 20), n, X, (13, 8, 42), GOLD if j == 3 and e == 1 else JADE)
        for j in range(6):
            w.plate(c + X * e * 352 + y * (54 * j - 135) - n * 26, X * e, y, (30, 24, 50), RUBY)


def stage(w):
    """Up there it is Denmark."""
    w.part = "board"
    for i in range(-10, 11):
        for j in range(-9, 10):
            q = X * 92 * i + Z * (100 * j + 50 * (i % 2)) + UP * 690
            if np.linalg.norm(q) > 1130 or (abs(q[0]) < 250 and q[2] > 230):
                continue
            w.plate(q, UP, Z, (84, 26, 94), GOLD if (i % 5 == 0) else W.BLUE)
    w.part = "beam"
    for j in (-700, -350, 0):
        long = math.sqrt(1080 ** 2 - 640 ** 2 - j ** 2)
        box(w, UP * 640 + Z * j, X, UP, Z, (2 * long, 46, 56), JADE)
    w.part = "hood"                                             # so that the house can not see her
    for i in range(13):
        g = math.pi * (i + 0.5) / 13
        for j in range(3):
            w.plate(X * 262 * math.cos(g) + UP * (700 + 200 * math.sin(g)) + Z * (640 + 62 * j), X * math.cos(g) + UP * math.sin(g), Z, (62, 20, 56), RUBY)


def actor(w):
    """They think that it is acting."""
    w.part = "actor"
    c = UP * 712 - X * 40 + Z * 330
    for e in (-1, 1):                                           # what she mostly sees of him
        limb(w, [c + X * 66 * e + UP * 16 + Z * 60, c + X * 66 * e + UP * 20 - Z * 20], 26, RUBY, 26)
        limb(w, [c + X * 66 * e + UP * 20 - Z * 20, c + X * 60 * e + UP * 130 - Z * 20, c + X * 26 * e + UP * 250 - Z * 20], 27, JADE, 32)
        for i in range(3):
            w.plate(c + X * 66 * e + UP * (66 + 0 * i) + Z * 14, W.unit(Z + UP * 0.2), X, (24, 12, 24), GOLD)
    turned(w, c + UP * 236 - Z * 20, UP, [(0, 62), (90, 74), (120, 40)], lambda t, f: JADE, course=36, pane=36, thick=12)


def ghost(w):
    """Waiting to go up, with a sandwich."""
    w.part = "ghost"
    c = at(-0.10, 0.52) * 860
    look = W.unit(-c + Z * 700)
    p, f, u, s = loose(c, UP, look)
    wave = lambda g: 14 * math.sin(7 * g)                       # noqa: E731
    for j in range(9):
        t = j / 8
        r = 118 - 62 * t ** 1.6 if t < 0.86 else 48
        n = max(8, int(math.tau * r / 42))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(c + UP * (44 * j - 150) + o * (r + wave(g) * (1 - t)), W.unit(o + UP * 0.25 * t), UP, (math.tau * r / n * 0.92, 13, 40), JADE)
    ball(w, p(0, 262), 62, UP, JADE, 32, 13)
    for e in (-1, 1):
        w.ring(p(56, 270, 24 * e), W.unit(f + s * 0.3 * e), 13, 18, 14, 7, RUBY, fill=0.93)
        limb(w, [p(20, 170, 60 * e), p(96, 130, 70 * e), p(134, 176, 26 * e)], 19, JADE, 28, lambda t: 1.1 - 0.35 * t)
    for y, team in ((-12, GOLD), (0, RUBY), (12, GOLD)):
        w.plate(p(150, 196 + y), W.unit(UP + f * 0.2), s, (64, 10, 74), team)
    box(w, c - UP * 200, s, UP, f, (320, 34, 300), GOLD)        # the lift
    for e in (-1, 1):
        for g in (-1, 1):
            limb(w, [p(136 * g, -180, 146 * e), p(136 * g, 420, 146 * e)], 11, W.BLUE, 48)


def winch(w, lo, la, team, k):
    """It takes four men, or one who is late."""
    w.part = "winch"
    c = at(la, lo) * 900
    o = W.unit(-c + UP * c[1])
    s = np.cross(UP, o)
    for e in (-1, 1):
        w.ring(c + s * 96 * e, s, 122, 22, 24, 18, team, fill=0.93)
        for i in range(6):
            g = math.tau * i / 6 + 0.2 * k
            v = UP * math.cos(g) + o * math.sin(g)
            w.plate(c + s * 96 * e + v * 64, s, v, (16, 16, 100), team)
        for g in (-1, 1):
            limb(w, [c + s * 122 * e, c + s * 132 * e - UP * 190 + o * 90 * g], 14, W.BLUE, 40)
    turned(w, c - s * 84, s, [(0, 48), (168, 48)], lambda t, f: GOLD if team != GOLD else RUBY, course=19, pane=34, thick=16)
    top = c + o * 52 + UP * 60
    end = np.array([top[0], 660.0, top[2]])
    if np.linalg.norm(end) > 1150:
        end = end * (1150 / np.linalg.norm(end))
    limb(w, [top, end], 8, GOLD if team != GOLD else RUBY, 40)


def thunder(w):
    """She is going to do it."""
    w.part = "thunder"
    c = at(0.06, 2.62) * 880
    n = W.unit(-c + Z * 600)
    s = np.cross(UP, n)
    for i in range(-3, 4):
        for j in range(7):
            b = 26 * math.sin(j * 1.25 + 0.4)
            w.plate(c + s * 58 * i + UP * (64 * j - 230) + n * b, W.unit(n - UP * 0.42 * math.cos(j * 1.25 + 0.4)), UP, (54, 11, 60), RUBY if j else GOLD)
    for e in (-1, 1):
        limb(w, [c + s * 150 * e + UP * 180, c + s * 150 * e + UP * 420], 9, W.BLUE, 40)
        w.ring(c + s * 130 * e - UP * 280, n, 26, 12, 12, 8, GOLD, fill=0.93)


def props(w):
    """What they have needed, one time and another."""
    w.part = "prop"
    for k, (lo, la, what) in enumerate(((3.55, -0.50, "crown"), (4.25, -0.55, "skull"), (4.98, -0.50, "tree"), (5.75, -0.52, "crown"), (0.80, -0.66, "skull"), (2.35, -0.66, "crown"), (3.95, 0.16, "moon"), (5.30, 0.16, "tree"))):
        c = at(la, lo) * 910
        o = W.unit(-c + UP * c[1])
        s = np.cross(UP, o)
        if what == "crown":
            turned(w, c, UP, [(0, 92), (52, 100)], lambda t, f: GOLD, course=26, pane=36, thick=16)
            for i in range(8):
                v = o * math.cos(math.tau * i / 8) + s * math.sin(math.tau * i / 8)
                w.plate(c + v * 104 + UP * 80, v, UP, (20, 14, 62), GOLD)
                ball(w, c + v * 104 + UP * 122, 13, UP, RUBY, 12, 8)
        elif what == "skull":
            ball(w, c + UP * 60, 92, UP, JADE, 38, 14)
            for e in (-1, 1):
                w.ring(c + UP * 62 + o * 84 + s * 36 * e, W.unit(o + s * 0.3 * e), 22, 22, 18, 9, RUBY, fill=0.93)
            for i in range(-2, 3):
                w.plate(c - UP * 46 + o * 66 + s * 22 * i, o, UP, (18, 16, 40), JADE)
        elif what == "moon":
            for i in range(11):
                g = -1.9 + 3.8 * i / 10
                w.plate(c + UP * 150 * math.sin(g) + s * 150 * math.cos(g), o, W.unit(UP * math.cos(g) - s * math.sin(g)), (24 + 70 * math.cos(g / 1.25) ** 2, 20, 56), GOLD)
        else:                                                   # flat, and painted on one side
            for j in range(4):
                for i in range(-(3 - j), 4 - j):
                    w.plate(c + s * 54 * i + UP * (62 * j - 40), o, UP, (50, 12, 58), JADE)
            limb(w, [c - UP * 72, c - UP * 170], 18, RUBY, 34)


def build(w):
    prompter(w)
    book(w)
    actor(w)
    stage(w)
    ghost(w)
    thunder(w)
    for k, (lo, la, team) in enumerate(((3.42, -0.02, JADE), (4.60, -0.02, RUBY), (6.05, -0.02, JADE))):
        winch(w, lo, la, team, k)
    props(w)
    rock(w, lambda d: d[1] > 0.60, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > -0.45 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.22, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "book", "actor", "ghost", "thunder", "hood", "winch", "prop", "beam", "board", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 60, UP, 118),
    "ghost": eye(at(0.10, 1.25) * 720, at(0.02, 0.52) * 860, UP, 96),
    "back": eye(X * 600 - Z * 200 + UP * 100, -Z * 900 - UP * 60, UP, 112),
    "thunder": eye(at(0.10, 1.9) * 720, at(0.02, 2.62) * 880, UP, 96),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Columns", "cytoplasm": ("Reading", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Mantid", "element": "Time", "count": 2},
    {"species": "PeacockSpider", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Weaver", "element": "Mass", "count": 3},
]
HIVES = []
