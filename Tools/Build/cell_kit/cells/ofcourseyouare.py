"""A rabbit warren at supper time, with somebody new at the table."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "ofcourseyouare"
SEED = 1931
NAME = "Of Course You Are, Dear"
DESCRIPTION = "He has come about the room. He says that he is a rabbit. He is rather a big rabbit, and he is orange, and he has made the ears himself, out of a cereal box, and one of them has come unstuck. The core is the fox. He has practised the nose. He has said twice that he likes lettuce. Forty rabbits have stopped eating and are looking at him over the edges of their bowls. They knew the minute he got stuck in the door. It is only that it is a very cold night, and he did wipe his feet, and he has not got a coat. So grandmother has moved everybody up, and somebody has found him a chair, and he has been asked if he would like the leaf with the holes in or the leaf without. Nobody is going to say anything. The smallest one is. It has just taken a breath."
ORIGIN = {
    "maker": "a cold night, a cereal box, and some glue",
    "today": "a kindness can be a whole room of people not saying something",
    "needs": "round doors at every height with rabbits looking out of them, and a fox in cardboard ears in the middle",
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


def fox(w):
    """He has practised the nose."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.18, ((24, RUBY, 44), (62, W.BLUE, 30), (84, JADE, 18)))
        limb(w, [dirn(0.14 * e, 0.54) * 488, dirn(0.32 * e, 0.58) * 494, dirn(0.52 * e, 0.44) * 488], 14, RUBY, 38)
        for a in range(4):                                      # a white cheek
            for i in range(3):
                d = dirn((0.34 + 0.15 * i) * e, -0.12 - 0.14 * a + 0.05 * i)
                w.plate(d * 476, d, UP, (68, 18, 62), W.BLUE)
        for i in (-1, 0, 1):
            limb(w, [dirn(0.20 * e, -0.12 + 0.05 * i) * 560, dirn(0.44 * e, -0.06 + 0.13 * i) * 640], 5, W.BLUE, 44)
    turned(w, dirn(0, -0.10) * 440, dirn(0, -0.10), [(0, 128), (70, 98), (130, 60), (170, 34)], lambda t, q: GOLD, course=38, pane=44, thick=14)
    ball(w, dirn(0, -0.08) * 626, 36, UP, RUBY, 22, 11)
    arc(w, FACE, UP, [(-0.22, -0.40), (-0.10, -0.47), (0, -0.44), (0.10, -0.47), (0.22, -0.40)], 30, 22, RUBY, lift=496)
    w.part = "ears"                                             # made them himself
    for e in (-1, 1):
        a = dirn(0.34 * e, 1.02) * 462
        up = W.unit(UP + s * (0.10 if e < 0 else 0.62) * e)
        x = W.unit(np.cross(up, f))
        for i in range(8):
            t = (i + 0.5) / 8
            wide = 62 + 34 * math.sin(math.pi * min(t * 1.15, 1))
            kink = -s * 0 if e < 0 or i < 5 else s * 34 * (i - 4) - up * 26 * (i - 4)
            c = a + up * (24 + 42 * i) + kink
            for j in (-1, 0, 1):
                w.plate(c + x * wide * 0.62 * j, f, up, (wide * 0.58, 14, 39), JADE if j else RUBY)
        for i in range(2):                                      # and that is the tape
            w.plate(a + up * (6 + 26 * i) + f * 16, f, x, (18, 10, 96), W.BLUE)
        o = dirn(0.72 * e, 0.62)                                # his own are just behind
        turned(w, o * 440, W.unit(o + UP * 0.35), [(0, 92), (60, 60), (120, 10)], lambda t, q: GOLD if t < 0.6 else RUBY, course=36, pane=42, thick=13)
    w.part = "brush"
    P = [-Z * 470 - UP * 180, -Z * 600 - UP * 260, -Z * 730 - UP * 200 + X * 60, -Z * 800 - UP * 40 + X * 120, -Z * 800 + UP * 110 + X * 120]
    limb(w, P, 92, lambda k, n: W.BLUE if k > n * 0.72 else GOLD, 46, lambda t: 0.45 + 0.85 * math.sin(math.pi * min(t * 0.92 + 0.06, 1)))


def rabbit(w, c, look, k, team, r=46, bowl=True):
    """Forty of them have stopped eating."""
    w.part = "rabbit"
    p, f, u, s = loose(c, UP, look)
    ball(w, p(0, -r * 1.75), r * 1.12, UP, team, r * 0.52, 10)
    ball(w, c, r, UP, team, r * 0.50, 10)
    other = RUBY if team != RUBY else GOLD
    for e in (-1, 1):
        lean = 0.10 + 0.14 * abs(math.sin(k * 1.7 + e))
        go = W.unit(UP + s * e * lean - f * 0.10)
        a = c + UP * r * 0.86 + s * r * 0.42 * e
        for i in range(4):
            wide = r * (0.40, 0.50, 0.46, 0.30)[i]
            w.plate(a + go * r * (0.30 + 0.52 * i), W.unit(f + s * 0.12 * e), go, (wide, 13, r * 0.49), team)
            if 0 < i < 3:
                w.plate(a + go * r * (0.30 + 0.52 * i) + f * 10, W.unit(f + s * 0.12 * e), go, (wide * 0.42, 8, r * 0.44), other)
        m = W.unit(f + s * 0.46 * e + UP * 0.18)
        w.ring(c + m * (r + 3), m, r * 0.17, r * 0.20, 9, 7, W.BLUE, fill=0.93)
        w.plate(c + m * (r + 8), m, UP, (r * 0.15, 9, r * 0.19), RUBY if team != RUBY else GOLD)
        w.plate(c + f * r * 1.0 - UP * r * 0.42 + s * r * 0.09 * e, f, UP, (r * 0.15, 11, r * 0.26), W.BLUE)
    w.plate(c + f * r * 1.03 - UP * r * 0.10, f, s, (r * 0.18, 12, r * 0.24), other)
    if bowl:
        w.part = "bowl"
        turned(w, p(r * 1.30, -r * 1.75), UP, [(0, r * 0.32), (r * 0.48, r * 0.80)], lambda t, q: other, course=r * 0.30, pane=r * 0.44, thick=8)
        for i in range(3):
            g = i * 2.1 + k
            w.plate(p(r * (1.30 + 0.24 * math.cos(g)), -r * 1.12, r * 0.24 * math.sin(g)), W.unit(UP + f * math.cos(g) * 0.7 + s * math.sin(g) * 0.7), f, (r * 0.48, 7, r * 0.62), JADE if team != JADE else GOLD)


def holes(w):
    """They knew the minute that he got stuck in the door."""
    got, k = [], 0
    for size, tries in ((186, 260), (140, 700), (100, 1500)):
        for i, d in enumerate(W.fibonacci(tries)):
            r = size * 1.22 / 1080
            if abs(d[1]) > 0.80 or d @ W.unit(Z) > math.cos(0.40 + r) or any(math.acos(float(np.clip(d @ q, -1, 1))) < r + b + 0.02 for q, b in got):
                continue
            got.append((d, r))
            n = W.unit(-d + Z * 0.25)
            n = W.unit(n - UP * n[1] * 0.5)
            u, v = W.tangent_pair(-d)
            w.part = "hole"
            team = (JADE, RUBY, GOLD)[k % 3]
            for q, lift, t in ((size, 44, team), (size * 1.14, 14, W.BLUE)):
                many = max(10, int(math.tau * q / 58))
                for j in range(many):
                    g = math.tau * j / many
                    o = u * math.cos(g) + v * math.sin(g)
                    w.plate(d * (1105 - lift) + o * q, W.unit(-d + o * 0.3), np.cross(d, o), (30, 34, math.tau * q / many * 0.93), t)
            rabbit(w, d * 1030 - UP * size * 0.02, n, k, (RUBY, JADE, JADE, GOLD, JADE, RUBY)[k % 6], size * 0.36)
            k += 1
            if k > 39:
                return


def smallest(w):
    """It has just taken a breath."""
    w.part = "smallest"
    c = at(-0.50, 1.18) * 800
    rabbit(w, c, W.unit(-c + UP * c[1] + Z * 500), 3, RUBY, 40, False)
    w.part = "table"
    for i in range(30):                                         # the long table, bent round him
        lo = math.pi / 2 + math.tau * (i + 0.5) / 30
        o = at(0, lo)
        for j in range(2):
            w.plate(o * (640 + 74 * j) - UP * 545, UP, np.cross(UP, o), (70, 22, math.tau * 640 / 30 * 0.94), W.BLUE)
        if i % 3 == 0:
            turned(w, o * 676 - UP * 530, UP, [(0, 20), (26, 46)], lambda t, q, i=i: (JADE, GOLD, RUBY)[(i // 3) % 3], course=18, pane=24, thick=7)
            limb(w, [o * 676 - UP * 558, o * 676 - UP * 700], 14, W.BLUE, 40)


def earth(w):
    w.part = "earth"
    for i, d in enumerate(W.fibonacci(620)):
        u, v = W.tangent_pair(d)
        g = i * 1.3
        w.plate(d * (WALL + 8), W.unit(d + u * 0.10 * math.sin(i) + v * 0.10 * math.cos(i * 1.7)), u * math.cos(g) + v * math.sin(g), (126, 22, 138), W.BLUE)


def build(w):
    fox(w)
    holes(w)
    smallest(w)
    earth(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "ears", "smallest", "rabbit", "bowl", "hole", "brush", "table", "earth")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "table": eye(at(0.10, 1.15) * 880, at(-0.10, 0.35) * 1000, UP, 96),
    "small": eye(at(-0.20, 1.45) * 1040, at(-0.50, 1.18) * 800, UP, 84),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Meander", "membrane": "Thisisyourcard", "cytoplasm": ("Kitchengarden", "clumps"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Rootvole", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
