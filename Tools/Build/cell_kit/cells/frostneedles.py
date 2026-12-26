"""A cave full of frostwork, stone needles finer than hair, grown on every wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb

KEY = "frostneedles"
SEED = 1751
NAME = "Please Do Not Breathe"
DESCRIPTION = "Nobody has touched anything in here, and that is why it is still here. It is stone, and it grows like a thorn bush, a needle on a needle on a needle, and no one is quite sure how it does it. It does not drip. It goes sideways. It goes up. It takes about as long as a kingdom to grow as long as a thumb. A warm breath would do for that one over there. The people who found it took their boots off, and then their coats, and then they whispered, and then they went out backwards. They have never told anybody where it is. The core is a drop of water. It has been up to something for nine thousand years."
ORIGIN = {
    "maker": "a drop of water, and nobody at all",
    "today": "a thing can be built by what is left when the water goes, a needle on a needle",
    "needs": "bushes of stone needles at every size, from twigs on the floor to great trees that lean in from the wall",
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


def needle(w, a, b, wide, team):
    """One needle, thick where it starts."""
    go = b - a
    long = float(np.linalg.norm(go))
    go = go / long
    n = W.tangent_pair(go)[0]
    w.plate((a + b) / 2, n, go, (wide, wide, long * 0.94), team)


def spray(w, c, up, size, team, k, deep):
    """A needle on a needle on a needle."""
    u, v = W.tangent_pair(up)
    many = 7 if deep else 5
    tip = c + up * size
    needle(w, c, tip, max(13, size * 0.12), team)
    for i in range(many):
        g = math.tau * (i + 0.37 * k) / many
        o = W.unit(up * (0.55 + 0.35 * math.sin(i * 2.1 + k)) + u * math.cos(g) + v * math.sin(g))
        at_ = c + up * size * (0.42 + 0.50 * i / many)
        long = size * (0.62 + 0.16 * math.sin(i * 1.7 + k * 2.3))
        if deep:
            spray(w, at_, o, long, team, k + i, deep - 1)
        else:
            needle(w, at_, at_ + o * long, max(11, size * 0.10), team)


def tree(w, foot, up, tall, team, k):
    """The oldest ones. They lean in as if they were listening."""
    u, v = W.tangent_pair(up)
    bend = u * math.cos(k * 2.4) + v * math.sin(k * 2.4)
    P = [foot + up * tall * t + bend * tall * 0.20 * math.sin(math.pi * 0.8 * t) for t in np.linspace(0, 1, 7)]
    limb(w, P[:6], tall * 0.045, team, 44, lambda t: 1.3 - 0.85 * t)
    for i in range(1, 7):
        go = W.unit(P[i] - P[i - 1])
        x, y = W.tangent_pair(go)
        n = (0, 4, 5, 4, 4, 3, 4)[i]
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n + k
            o = W.unit(go * (0.55 if i < 6 else 1.2) + x * math.cos(g) + y * math.sin(g))
            long = tall * (0.52 - 0.055 * i) * (1 + 0.16 * math.sin(j * 2.7 + i + k))
            tip = P[i] + o * long
            needle(w, P[i], tip, max(15, long * 0.085), team)
            for m in range(3):                                  # a needle on it, and a needle on that
                q = P[i] + o * long * (0.40 + 0.27 * m)
                e, f = W.tangent_pair(o)
                for z in range(4 if m else 3):
                    h = math.tau * (z + 0.33 * m) / (4 if m else 3) + j
                    d = W.unit(o * 0.8 + e * math.cos(h) + f * math.sin(h))
                    needle(w, q, q + d * long * (0.44 - 0.09 * m), max(9, long * 0.050), team)


TREES = [(0.46, 0.52, 480, JADE), (0.40, 2.68, 480, RUBY), (-0.34, 0.12, 470, GOLD), (-0.38, 3.04, 480, JADE), (0.30, 3.75, 520, GOLD), (-0.20, 4.42, 480, RUBY), (0.38, 5.15, 520, JADE), (-0.36, 5.75, 470, RUBY),
         (1.22, 1.50, 400, GOLD), (1.02, 4.30, 430, RUBY), (-1.20, 1.45, 400, RUBY), (-1.02, 4.60, 430, GOLD)]


def drop(w):
    """It has been up to something for nine thousand years."""
    w.part = "drop"
    for t in range(5):                                          # the point of it
        r = 150 * (1 - t / 5) ** 1.3 + 12
        w.ring(UP * (486 + 44 * t), UP, r, 42, 16, max(5, int(r / 9)), JADE, fill=0.93)
    for a in (0.30, 0.42):                                      # a light in it, like a window
        for i in range(5):
            d = at(0.25 + a * 0.9 - 0.02 * i, 1.95 + 0.10 * i + a * 0.4)
            w.plate(d * 474, d, UP, (44, 14, 52), W.BLUE)


def build(w):
    w.part = "tree"
    for k, (la, lo, tall, team) in enumerate(TREES):
        d = at(la, lo)
        up = W.unit(-d + np.cross(UP, d) * 0.45 * (-1) ** k + UP * 0.12 * (-1) ** (k // 2))
        tree(w, d * 1100, up, tall, team, k)
    w.part = "bush"                                             # the ones that have only just started
    for n, d in enumerate(W.fibonacci(190)):
        near = min(math.acos(float(np.clip(d @ at(la, lo), -1, 1))) for la, lo, _, _ in TREES)
        if near < 0.14 or d[2] > 0.80:
            continue
        team = TREES[int(np.argmin([math.acos(float(np.clip(d @ at(la, lo), -1, 1))) for la, lo, _, _ in TREES]))][3]
        size = 84 + 95 * abs(math.sin(n * 1.9)) ** 2
        spray(w, d * 1096, W.unit(-d + at(0.4 * math.sin(n), n * 1.3) * 0.35), size, team, n, int(size > 120))
    drop(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if abs(d[1]) < 0.17 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.12, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tree", "drop", "bush", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 20, UP, 118),
    "in": eye(at(0.10, 0.95) * 760, at(0.40, 0.45) * 960, UP, 96),
    "back": eye(X * 760 - Z * 260 + UP * 40, -Z * 900 + UP * 60, UP, 110),
    "up": eye(Z * 700 - UP * 300, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Splinter", "even"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Scutiger", "element": "Mass", "count": 2},
    {"species": "Trapdoor", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "WhipSpider", "element": "Space", "count": 4},
    {"species": "Draco", "element": "Mass", "count": 2},
]
HIVES = []
