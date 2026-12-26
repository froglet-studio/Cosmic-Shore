"""A whole town that was built in one long hole in a cliff, out of the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor

KEY = "leftthebeans"
SEED = 2927
NAME = "Somebody Has Left the Beans On"
DESCRIPTION = "They have only just gone out. That is how it looks. There is a pot, and there are beans in the pot. There is a sandal, and a ladder up to a door, and a small turkey pen, and somebody has left three corn cobs in a row on a wall. It was seven hundred years ago. There are a hundred and fifty rooms. There is a round tower that nobody can account for, and there are round rooms down in the ground for keeping warm and being told things in. Every door is the shape of a T, so that you can come in with your arms full. It never rained on any of it, because of the cliff. They went south, all of them, in about one summer. Nobody has ever found out why. The core is the pot. It is very well painted, and it is still waiting, and it does not think that they can have gone far."
ORIGIN = {
    "maker": "a hundred and fifty people who went out",
    "today": "a place can go on expecting you",
    "needs": "towers square and round packed along a shelf right round the wall under a great stone roof in layers, with doors like a T and ladders everywhere, and the core for a pot with a black and white pattern",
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

SHELF = -330.0
rng = np.random.default_rng(11)


def round_about(f):
    """f is how far round from the door."""
    return Z * math.cos(f) + X * math.sin(f)


def house(w, f, r, wide, tall, round_, team, base):
    """You can come in with your arms full."""
    out = round_about(f)
    side = np.cross(UP, out)
    c = out * r + UP * base
    w.part = "tower" if round_ else "house"
    rows = max(2, int(round(tall / 46)))
    high = tall / rows
    door = rng.integers(0, max(1, rows - 2))
    if round_:
        n = max(8, int(math.tau * wide / 2 / 48))
        for j in range(rows):
            rr = wide / 2 * (1 - 0.16 * j / rows)
            for k in range(n):
                q = math.tau * (k + 0.5 * (j % 2)) / n
                o = -out * math.cos(q) + side * math.sin(q)
                if j == door + 1 and abs(math.remainder(q, math.tau)) < 0.35:
                    continue
                w.plate(c + o * rr + UP * high * (j + 0.5), o, UP, (math.tau * rr / n * 0.94, 16, high * 0.93), W.BLUE if j == rows - 2 else team)
    else:
        n = max(2, int(round(wide / 50)))
        px = wide / n
        for j in range(rows):
            y = c + UP * high * (j + 0.5)
            for k in range(n):
                s = (k - (n - 1) / 2) * px
                if j in (door, door + 1) and k == n // 2:
                    continue
                w.plate(y - out * wide / 2 + side * s, -out, UP, (px * 0.94, 16, high * 0.93), team)
                for e in (-1, 1):
                    w.plate(y + side * e * (wide / 2 + 4) + out * s, side * e, UP, (px * 0.90, 16, high * 0.93), team)
        w.part = "beam"                                         # the ends of the roof poles
        for k in range(n + 1):
            p = c + UP * (tall - 26) - out * (wide / 2 + 26) + side * ((k - n / 2) * px * 0.9)
            w.plate(p, UP, out, (13, 13, 34), RUBY)
    w.part = "lintel"
    p = c + UP * high * (door + 2.05) - out * (wide / 2 + 16)
    w.plate(p, -out, side, (13, 14, 74), RUBY if team != RUBY else GOLD)


def ladder(w, foot, head, away):
    w.part = "ladder"
    go = head - foot
    side = W.unit(np.cross(go, away))
    for e in (-1, 1):
        w.rod([foot + side * e * 21, head + side * e * 21], 9, 9, 48, JADE, normal=away, fill=0.94)
    n = int(np.linalg.norm(go) / 30)
    for k in range(1, n):
        w.plate(foot + go * k / n, away, side, (8, 8, 30), JADE)


def town(w):
    """A hundred and fifty rooms."""
    f, k = 0.62, 0
    while f < math.tau - 0.62:
        back_wide = rng.uniform(120, 170)
        tall = rng.uniform(190, 420)
        r = 965
        house(w, f, r, back_wide, tall, k % 4 == 2, (GOLD, GOLD, RUBY, GOLD, JADE)[k % 5], SHELF)
        if k % 2 == 0:
            house(w, f + 0.05, 780, rng.uniform(104, 130), rng.uniform(90, 175), k % 6 == 4, (RUBY, GOLD, GOLD)[k % 3], SHELF - 6)
            o = round_about(f + 0.05)
            s = np.cross(UP, o)
            ladder(w, o * 655 + s * 34 + UP * SHELF, o * 735 + s * 14 + UP * (SHELF + 190), -o)
        else:                                                   # for keeping warm, and being told things in
            w.part = "kiva"
            c = round_about(f) * 760 + UP * (SHELF - 40)
            for j in range(3):
                w.ring(c + UP * 24 * j, UP, 72 - 4 * j, 20, 14, 14, RUBY if j == 2 else W.BLUE, fill=0.93)
            ladder(w, c + UP * 0, c + UP * 170 + round_about(f) * 40, -round_about(f))
        f += (back_wide + 34) / r
        k += 1


def cliff(w):
    """It never rained on any of it."""
    w.part = "shelf"
    for r in range(640, 1090, 74):
        n = int(math.tau * r / 92)
        for k in range(n):
            f = math.tau * (k + 0.5 * ((r // 74) % 2)) / n
            o = round_about(f)
            w.plate(o * r + UP * (SHELF - 22 - 26 * (r < 700)), UP, np.cross(UP, o), (70, 18, 87), W.BLUE)
    w.part = "roof"                                             # in layers, every one further out than the last
    for j in range(13):
        y = 250 + 64 * j
        big = math.sqrt(max(0, 1140 ** 2 - y * y))
        r = big - (46 if j % 3 == 0 else 0) - 14
        n = max(4, int(math.tau * r / 98))
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = round_about(f)
            if o @ Z > 0.80 and y < 420:
                continue
            q = W.unit(o * r + UP * y)
            bump = 26 * math.sin(5 * f + j) * (j % 3 == 0)
            w.plate(o * (r - bump) + UP * y, q, np.cross(UP, o), (60, 26 if j % 3 == 0 else 16, math.tau * r / n * 0.94), RUBY if j % 6 == 3 else W.BLUE)
    w.part = "wall"
    for j in range(8):
        y = SHELF + 40 + 68 * j
        r = math.sqrt(1140 ** 2 - y * y)
        n = int(math.tau * r / 104)
        for k in range(n):
            o = round_about(math.tau * (k + 0.5 * (j % 2)) / n)
            if o @ Z < 0.80:
                w.plate(o * r + UP * y, o, UP, (98, 14, 64), W.BLUE)
    w.part = "slope"                                            # a long way down
    for j in range(8):
        y = SHELF - 90 - 76 * j
        r = math.sqrt(1140 ** 2 - y * y) - 10 * (j % 2)
        n = int(math.tau * r / 104)
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = round_about(f)
            if (k * 7 + j * 5) % 6:
                w.plate(o * r + UP * y, W.unit(o * r + UP * y), np.cross(UP, o), (70, 16, 98), JADE if (k + 3 * j) % 11 == 0 else W.BLUE)


def zigzag(d):
    """It is very well painted."""
    la, lo = math.asin(np.clip(d[1], -1, 1)), math.atan2(d[0], d[2])
    if la > 1.02:
        return JADE
    if abs(la) < 0.52:
        step = 0.30 * abs(((lo / math.tau * 12) % 1) * 2 - 1) - 0.15
        return RUBY if (la - step) * 6.2 % 2 < 1 else W.BLUE
    if abs(la) < 0.62:
        return GOLD
    return (RUBY if int((lo / math.tau * 24) % 24) % 2 else W.BLUE) if la > 0 else GOLD


def build(w):
    town(w)
    cliff(w)
    w.part = "floor"
    floor(w, UP, FLOOR, zigzag)
    w.part = "rim"
    w.ring(UP * 418, UP, 226, 44, 60, 26, GOLD, fill=0.95)
    w.part = "bean"
    for k in range(13):
        a = 2.4 * k
        r = 34 * math.sqrt(k)
        ball(w, UP * (462 + 10 * (k % 2)) + (X * math.cos(a) + Z * math.sin(a)) * r * 1.25, 27, UP, RUBY, 26, 12, tall=0.7)
    for n, d in enumerate(W.fibonacci(60)):
        if d[1] < 0.3 and d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        o = round_about(math.tau * (k + 0.5) / 18)
        w.sow(o * 690 + UP * (SHELF - 20), UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bean", "rim", "ladder", "lintel", "tower", "house", "beam")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Strata", "cytoplasm": ("Ash", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Maize", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "PricklyPear", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Cholla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Toucan", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Sidewinder", "element": "Charge", "count": 3},
    {"species": "Swift", "element": "Space", "count": 4},
    {"species": "Hummingbird", "element": "Mass", "count": 3},
    {"species": "Hare", "element": "Time", "count": 3},
]
HIVES = []
