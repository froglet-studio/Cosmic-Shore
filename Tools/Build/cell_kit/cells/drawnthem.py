"""A cave hung with long folded curtains, and all of them are stone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned

KEY = "drawnthem"
SEED = 1709
NAME = "Nobody Has Drawn Them Yet"
DESCRIPTION = "Water ran down the slope of the roof, and always by the same way, and it left a line of stone. The line got deeper. It hung down, and began to wave about, as a line does when nobody is holding the other end. That was a hundred thousand years ago. Now they are twelve curtains, as thin as a plate, in long soft folds, striped like bacon where the water was red that year. If you put a light behind one it glows. If you tap one it rings, and they ask you not to. The core is behind them. It has waited a very long time to come on. It has practised a bow. Fly up between any two, and along under the roof, and it is just like being late at the theatre."
ORIGIN = {
    "maker": "rain, a slope, and a hundred thousand years",
    "today": "a thin sheet that grows only along its edge will always end up in folds",
    "needs": "twelve folded sheets of stone hanging from the roof like curtains, each with its own stripes",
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


def curtain(w, lo, team, k):
    """In long soft folds, and striped where the water was red that year."""
    top, end = 1.36, -0.10 - 0.16 * (k % 3)
    n = 30
    for i in range(n):
        t = (i + 0.5) / n
        la = top + (end - top) * t
        deep = 470 * math.sin(math.pi * min(1.0, 0.16 + 0.92 * t)) ** 0.8 * (1.0 if k % 2 else 0.74)
        rows = max(1, int(round(deep / 58)))
        wave = lambda q: 0.13 * math.sin(q * 11 + k * 1.3)      # noqa: E731
        for j in range(rows):
            s = (j + 0.5) / rows
            swing = 0.35 + 0.95 * s                             # it waves most where nobody is holding it
            def spot_(tt):
                a = top + (end - top) * tt
                q = at(a, lo + wave(tt) * swing / max(0.30, math.cos(a)) * 0.72) * 1086
                return q
            q = spot_(t) - UP * (18 + deep * s)
            go = W.unit(spot_(t + 0.5 / n) - spot_(t - 0.5 / n))
            down = -UP
            m = W.unit(np.cross(go, down))
            size = float(np.linalg.norm(q))
            if size < 560 or size > 1150:
                continue
            trim = (RUBY, GOLD, JADE)[k % 3]
            w.part = "hem" if j == rows - 1 else "curtain"
            w.plate(q, m, W.unit(down - m * float(m @ down)), (float(np.linalg.norm(spot_(t + 0.5 / n) - spot_(t - 0.5 / n))) * 0.93, 15, deep / rows * 0.93), trim if j == rows - 2 else team)


def curtains(w):
    for k in range(12):
        lo = math.tau * (k + 0.5) / 12 + math.pi / 2
        curtain(w, lo, (JADE, RUBY, GOLD)[k % 3], k)


def below(w):
    """What dripped off the hems."""
    w.part = "stump"
    for k in range(23):
        g = 2.39996 * k
        la = -0.52 - 0.52 * (((k * 0.618) % 1))
        d = at(la, g)
        if d[2] > 0.80:
            continue
        foot = d * 1088
        up = W.unit(-d * 0.35 + UP)
        h = 150 + 190 * ((k * 0.754) % 1)
        team = (GOLD, W.BLUE, JADE, W.BLUE, RUBY)[k % 5]
        turned(w, foot, up, [(0, 92), (h * 0.3, 62), (h * 0.8, 44), (h, 8)], lambda t, f, team=team: team if int(t * 7) % 3 != 1 else W.BLUE, course=40, pane=42, thick=14)
    w.part = "pool"                                             # and a little water, with an edge to it
    for j, r in enumerate((560, 640, 720)):
        n = int(math.tau * r / 74)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            r2 = r + 26 * math.sin(5 * g + j)
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r2 - UP * (470 + 60 * j), W.unit(UP - o * 0.9), o, (math.tau * r / n * 0.9, 22, 44), JADE if j == 1 else W.BLUE)


def star(w):
    """It has practised a bow."""
    w.part = "ruff"                                             # a skirt, in pleats
    n = 40
    for k in range(n):
        g = math.tau * k / n
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(4):
            r = 480 + 62 * j
            w.plate(o * r - UP * (30 + 9 * j * j), W.unit(UP + o * 0.28 * j + np.cross(UP, o) * (0.42 if k % 2 else -0.42)), o, (math.tau * r / n * 0.90, 16, 57), JADE if j == 3 else GOLD)
    w.part = "crown"
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [UP * 440 + o * 175, UP * 520 + o * 215, UP * 610 + o * 235], 24, GOLD, 32, lambda t: 1.2 - 0.7 * t)
        ball(w, UP * 640 + o * 240, 26, UP, RUBY, 20, 11)


def build(w):
    star(w)
    curtains(w)
    below(w)
    rock(w, lambda d: d @ W.unit(X * 0.8 - Z * 0.55 - UP * 0.10) > 0.965, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] > -0.10 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.30, -0.66)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crown", "ruff", "hem", "curtain", "stump", "pool", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1020 - UP * 40, UP * 130, UP, 124),
    "up": eye(Z * 800 - UP * 260, UP * 900 - Z * 200, UP, 112),
    "between": eye(at(-0.05, 0.35) * 900, at(0.62, 0.05) * 900, UP, 110),
    "along": eye(X * 760 + Z * 60 + UP * 20, X * 100 - Z * 900 + UP * 320, UP, 112),
    "under": eye(-X * 560 - Z * 560 - UP * 160, UP * 600 + X * 100, UP, 112),
}
PARTS = {"nucleus": "Batroost", "membrane": "Ripples", "cytoplasm": ("Rain", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Scutiger", "element": "Mass", "count": 2},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "WhipSpider", "element": "Space", "count": 4},
    {"species": "CaveFish", "element": "Mass", "count": 3},
]
HIVES = []
