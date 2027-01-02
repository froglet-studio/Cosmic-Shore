"""The sandman, asleep at work, and a long queue of sheep with nobody to count them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "inhisowneye"
SEED = 1493
NAME = "He Got Some in His Own Eye"
DESCRIPTION = "The cave where the sand comes from. It is ten past eight in the evening, and all over the world people are lying in bed with their eyes open. The core is the sandman. He was filling the sack, and there was a draught. He went down in the middle of a word. He is having a lovely time. The sheep are all here. They come in at the back and go round by the wall, and jump the gate, and somebody a long way off is supposed to be counting. The first one has jumped. Nobody said one. It has gone back to the gate to ask. The one behind it has jumped as well, because it had got itself ready. That one is still in the air. It has been in the air for a while."
ORIGIN = {
    "maker": "fine sand, warm wool, and an early night",
    "today": "a cell that carries the sleeping draught has to be very careful with its own door",
    "needs": "a soft cave with a nightcap in the middle, a gate, and a queue of sheep all round the wall",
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

def sheep(w, c, look, size, passenger, k):
    """Heavy, this morning."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "sheep"
    ball(b, p(74, 26), 24, u, RUBY, 13, 10)
    limb(b, [p(88, 20), p(108, 10)], 15, RUBY, 12, lambda t: 1.05 - 0.3 * t)
    for e in (-1, 1):
        b.plate(p(94, 34, 14 * e), W.unit(f + s * 0.7 * e), u, (7, 7, 9), W.BLUE)
        limb(b, [p(70, 40, 20 * e), p(64, 34, 40 * e)], 8, RUBY, 12)
        for x in (-44, 40):
            limb(b, [p(x, -46, 24 * e), p(x + 6 * e, -96, 24 * e)], 9, RUBY, 14)
    n = 90
    for j in range(n):                                          # a fleece, in lumps
        y = 1 - 2 * (j + 0.5) / n
        g = j * 2.39996
        q = math.sqrt(1 - y * y)
        d = f * q * math.cos(g) * 1.0 + s * q * math.sin(g) + u * y
        if d @ f > 0.86:
            continue
        b.plate(p(-4, 6) + f * (d @ f) * 76 + s * (d @ s) * 50 + u * y * 50, W.unit(f * (d @ f) / 76 + s * (d @ s) / 50 + u * y / 50), W.unit(np.cross(d, u) + f * 0.01), (14, 13, 14), GOLD)
    if passenger:                                               # underneath
        w.part = "passenger"
        coat = JADE
        limb(b, [p(-52, -66), p(0, -72), p(34, -64)], 14, coat, 13)
        ball(b, p(56, -54), 15, u, GOLD, 10, 8)
        for e in (-1, 1):
            b.plate(p(66, -44, 6 * e), W.unit(f + u * 0.4), u, (3.5, 6, 5), RUBY)
            limb(b, [p(26, -62, 12 * e), p(24, -44, 50 * e), p(22, -8, 58 * e)], 7, coat, 12)
            limb(b, [p(-48, -64, 10 * e), p(-46, -44, 48 * e), p(-44, -12, 58 * e)], 7, coat, 12)



GATE = at(-0.20, 0.86)


def sandman(w):
    """In the middle of a word."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        arc(w, FACE, UP, [(e * 0.16, 0.10), (e * 0.24, 0.03), (e * 0.34, 0.00), (e * 0.44, 0.03), (e * 0.52, 0.10)], 32, 34, RUBY, step=28, lift=506)
        for k in range(4):
            q, m = spot(FACE, e * (0.20 + 0.09 * k), -0.07 - 0.02 * math.sin(k), 506)
            w.plate(q, m, W.unit(UP - side * e * 0.3 * (k - 1.5)), (13, 18, 44), RUBY)
        for k in range(12):                                     # and some went on his nose
            q, m = spot(FACE, e * (0.18 + 0.030 * k), 0.17 + 0.03 * math.sin(k * 2.4), 500)
            w.plate(q, m, UP, (15, 12, 15), GOLD)
    w.part = "nose"
    ball(w, FACE * 520 - UP * 40, 70, UP, JADE, 28, 16)
    w.part = "mouth"
    stare(w, FACE, UP, 0.0, -0.40, [(22, W.BLUE, 36), (56, RUBY, 32)], lift=500)
    w.part = "moustache"
    for e in (-1, 1):
        for j in range(3):
            a = FACE * 520 - UP * (118 + 14 * j) + side * 30 * e
            limb(w, [a, a + side * 120 * e - UP * 10 + FACE * 10, a + side * (230 - 26 * j) * e + UP * (50 - 40 * j) - FACE * 50], 20, GOLD, 30, lambda t: 1.2 - 0.8 * t)
    w.part = "cap"                                              # a nightcap
    turned(w, UP * 290, UP, [(0, 398), (70, 384)], lambda t, q: W.BLUE, course=40, pane=60, thick=30)
    turned(w, UP * 366, UP, [(0, 360), (90, 296), (180, 206), (250, 120)], lambda t, q: RUBY if int(t * 6) % 2 == 0 else GOLD, course=44, pane=56, thick=20)
    limb(w, [UP * 610, UP * 730 + side * 50, UP * 760 + side * 230, UP * 620 + side * 400, UP * 400 + side * 560], 96, lambda k, n: RUBY if k // 2 % 2 else GOLD, 40, lambda t: 1.1 - 0.75 * t)
    ball(w, UP * 340 + side * 580, 66, UP, W.BLUE, 28, 16)


def sack(w):
    """There was a draught."""
    d = at(0, 2.30)
    c = d * 830 - UP * 300
    w.part = "sack"
    turned(w, c, W.unit(UP + X * 0.25), [(0, 90), (30, 150), (120, 168), (210, 128), (246, 96), (280, 124)], lambda t, q: JADE, course=36, pane=44, thick=16)
    w.part = "sand"
    for k in range(170):
        r = 17 * math.sqrt(k)
        g = k * 2.39996
        q = c + X * 110 + Z * 60 + X * r * math.cos(g) + Z * r * math.sin(g)
        q = q + UP * (100 * math.exp(-(r / 110) ** 2) - 6)
        if 480 < np.linalg.norm(q) < 1080:
            w.plate(q, W.unit(UP + (X * math.cos(g) + Z * math.sin(g)) * 0.4), X, (26, 14, 26), GOLD)
    for k in range(44):                                         # still coming down
        t = k / 43
        q = c + UP * (270 + 330 * t) - X * (40 + 30 * math.sin(9 * t)) + d * 30
        w.plate(q + X * 26 * math.sin(k * 2.4) + Z * 26 * math.cos(k * 2.4), UP, X, (16, 14, 16), GOLD)
    ledge(w, c, d, 22, None, 3, (-2, 2))


def flock(w):
    t = np.cross(UP, at(0, 0.86))
    o = at(0, 0.86)
    g = GATE * 870
    w.part = "gate"
    for e in (-1, 1):
        a = g + o * 118 * e
        limb(w, [a - UP * 170, a + UP * 60], 17, JADE, 34)
        ball(w, a + UP * 80, 24, UP, RUBY, 16, 10)
    for j in range(4):
        limb(w, [g - o * 100 - UP * (140 - 50 * j), g + o * 100 - UP * (140 - 50 * j)], 11, JADE, 34)
    sheep(w, g + UP * 250 + t * 20, W.unit(t + UP * 0.0), 1.5, False, 0)       # it has been in the air for a while
    c = g + t * 280 - UP * 50
    sheep(w, c + Z * 0, W.unit(-t * 0.7 - o * 0.5 + Z * 0.3), 1.35, False, 1)
    ledge(w, g + t * 200 - UP * 20, o, 168, None, 3, (-1, 1))
    for k in range(7):                                          # round by the wall
        lo = 0.18 - 0.60 * k
        d = at(0, lo)
        q = d * 880 + UP * (-190 + 34 * k)
        sheep(w, q, W.unit(np.cross(UP, d) * 1.0 - d * 0.22 * (k % 2)), 1.3, False, k)
    w.part = "path"
    for k in range(64):
        lo = 0.40 - 4.2 * k / 63
        d = at(0, lo)
        y = -190 + 34 * (0.18 - lo) / 0.60 - 140
        for j in (-1, 0, 1):
            w.plate(d * (880 + 68 * j) + UP * y, UP, d, (56, 22, 64), W.BLUE)
    w.part = "zed"
    for k in range(4):
        d = at(0.40 + 0.13 * k, 1.98 + 0.20 * k)
        s = 40 + 13 * k
        q = d * 860
        a = W.unit(np.cross(UP, -d))
        for h in (-1, 1):
            w.plate(q + UP * s * h, d, a, (s * 0.42, 18, s * 2.0), (RUBY, JADE)[k % 2])
        w.plate(q, d, W.unit(a + UP), (s * 0.42, 18, s * 1.9), (RUBY, JADE)[k % 2])


def build(w):
    sandman(w)
    sack(w)
    flock(w)
    rock(w, lambda d: d @ at(0.55, -2.4) > math.cos(0.24) or d[1] > 0.93)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.35 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.76, -0.74)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "moustache", "cap", "zed", "gate", "sheep", "sack", "sand", "path", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 20, UP, 122),
    "sandman": eye(FACE * 1020 + UP * 40, UP * 50, UP, 100),
    "gate": eye(-X * 180 + Z * 960 + UP * 20, GATE * 880 + UP * 60, UP, 96),
    "sack": eye(X * 160 + Z * 980 + UP * 60, at(-0.12, 2.30) * 860, UP, 88),
    "queue": eye(X * 700 + Z * 60 - UP * 60, X * 200 - Z * 900 - UP * 60, UP, 112),
    "round": eye(-X * 560 - Z * 300 + UP * 100, X * 200 - Z * 960, UP, 112),
}
PARTS = {"nucleus": "Masks", "membrane": "Hourglasses", "cytoplasm": ("Bedtime", "streams"), "sky": "Bedroom"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Koala", "element": "Mass", "count": 3},
]
HIVES = []
