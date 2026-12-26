"""A room made of very large stones, with one small hole over the door, on the shortest day of the year."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, stare, turned

KEY = "elevenminutes"
SEED = 2473
NAME = "Only for Eleven Minutes"
DESCRIPTION = "It took them thirty years. They had no wheels. They dragged the stones up from the river, and the white ones from forty miles off, and they stood them in a ring and leaned them in until they met at the top, and there has not been a drip since. Then they put a hole over the door. It is about the size of a loaf. All year round it does nothing at all. But on one morning, in the very middle of the winter, the sun comes up over the hill at ten to nine, and it looks in. It comes along the passage. It is as thick as your arm, and it goes over the floor very slowly, like somebody who has dropped something. It gets as far as the core. It stays for eleven minutes. Then it is dark again for a year. The core does not say much about it. It has been awake since four, and it has combed its hair."
ORIGIN = {
    "maker": "the river, thirty years, and no wheels",
    "today": "if you know exactly when, then you only need a small hole",
    "needs": "a round room of huge leaning stones with spirals cut in them, and one beam of gold light that comes in over the door and lands on the core",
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



def swirl(w, spot, look, right, up, size, team, turns=3.2, hand=1, lift=0.0):
    """Somebody cut this with another stone."""
    n = int(turns * 15)
    for i in range(n):
        g0, g1 = (math.tau * turns * k / n for k in (i, i + 1))
        r0, r1 = (size * (0.10 + 0.90 * k / n) for k in (i, i + 1))
        a = right * math.cos(g0) * r0 * hand + up * math.sin(g0) * r0
        b = right * math.cos(g1) * r1 * hand + up * math.sin(g1) * r1
        w.plate(spot + look * lift + (a + b) / 2, look, W.unit(b - a), (size / turns * 0.46, 13, np.linalg.norm(b - a) * 0.92), team)


def stones(w):
    """They leaned them in until they met at the top."""
    w.part = "stone"
    for n in range(8):                                          # the tall ones, standing up
        lo = -math.pi / 2 + (n - 3.5) * 0.60
        d = at(0.0, lo)
        s = W.unit(np.cross(UP, d))
        if d @ Z > 0.62:
            continue
        for i in range(-3, 4):
            for j in range(-6, 6):
                x, y = i * 74, j * 74 + 30
                if abs(i) == 3 and (j in (-6, 5) or (n + j) % 5 == 0):
                    continue
                w.plate(d * 1010 + s * x + UP * y - d * (y + 100) * 0.10, W.unit(d + UP * 0.10), UP, (69, 26, 69), W.BLUE)
    r, la, n = 960.0, 0.52, 0                                   # and then the roof, each ring a bit further in than the last
    while la < 1.36:
        many = max(7, int(math.tau * r * math.cos(la) / 150))
        for i in range(many):
            lo = math.tau * (i + 0.5 * (n % 2)) / many
            d = at(la, lo)
            if d @ Z > 0.80:
                continue
            k = 0.86 + 0.12 * math.sin(5.1 * i + 2.3 * n)
            w.plate(d * r, UP * 0.8 + d * 0.6, W.unit(np.cross(UP, d)), (120, 40, 142 * k), (W.BLUE, W.BLUE, JADE)[(i * 5 + n) % 3])
        la += 0.105
        n += 1
    w.ring(UP * 965, UP, 60, 9, 100, 30, RUBY, fill=0.95)


def carving(w):
    """Spirals, which is what you draw if you have all winter."""
    w.part = "cut"
    for n in range(8):
        lo = -math.pi / 2 + (n - 3.5) * 0.60
        d = at(0.0, lo)
        if d @ Z > 0.62:
            continue
        s = W.unit(np.cross(d, UP))
        up = W.unit(UP - d * 0.10)
        c = d * 975
        look = -W.unit(d + UP * 0.10)
        team = (GOLD, JADE, RUBY)[n % 3]
        if n % 2 == 0:                                          # three of them, running into one another
            for k in range(3):
                g = math.pi / 2 + math.tau * k / 3
                swirl(w, c + (s * math.cos(g) + up * math.sin(g)) * 92 + up * 40, look, s, up, 84, (GOLD, JADE, RUBY)[(k + n // 2) % 3], 3.0, 1)
        else:
            swirl(w, c + up * 130, look, s, up, 118, team, 3.6, -1)
            for j in range(4):                                  # and lozenges, for a change
                for i in range(-2, 3):
                    for e in (-1, 1):
                        p = c - up * (60 + 58 * j) + s * (i * 62 + e * 15)
                        w.plate(p, look, W.unit(up + s * e * 1.05), (13, 13, 40), (RUBY, GOLD)[(i + j) % 2])
                        w.plate(p - up * 29, look, W.unit(up - s * e * 1.05), (13, 13, 40), (RUBY, GOLD)[(i + j) % 2])


def beam(w):
    """It is as thick as your arm, and it goes very slowly."""
    w.part = "beam"
    a, b = Z * 1090 + UP * 520, Z * 420 + UP * 235
    go = W.unit(b - a)
    s = -X
    n = np.cross(go, s)
    rng = np.random.default_rng(SEED)
    for k in range(13):
        c = a + (b - a) * (k + 0.5) / 13
        r = 44 + 34 * k / 13
        for i in range(8):                                      # the edges of it
            g = math.tau * (i + 0.5) / 8
            o = s * math.cos(g) + n * math.sin(g)
            w.plate(c + o * r, o, go, (9, 5, 50), GOLD)
        for _ in range(3):                                      # and dust, having its one day out
            o = s * rng.uniform(-0.6, 0.6) + n * rng.uniform(-0.6, 0.6)
            w.plate(c + o * r, W.unit(o + go), W.unit(np.cross(o, go)), (9, 5, 9), GOLD)


def awake(w):
    """It has been awake since four, and it has combed its hair."""
    w.part = "core"
    f, s = Z, -X
    c = W.unit(Z * 420 + UP * 235)
    for r in (0.08, 0.19, 0.30):
        many = max(6, int(math.tau * 474 * math.sin(r) / 52))
        t1, t2 = W.tangent_pair(c)
        for i in range(many):
            g = math.tau * i / many
            d = c * math.cos(r) + (t1 * math.cos(g) + t2 * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(c, d)), (52, 14, math.tau * 474 * math.sin(r) / many * 0.94), GOLD)
    for e in (-1, 1):
        stare(w, f, UP, 0.42 * e, -0.05, ((22, RUBY, 42), (62, W.BLUE, 34), (88, RUBY, 18)))
        arc(w, f, UP, [(0.24 * e, 0.24), (0.42 * e, 0.30), (0.60 * e, 0.22)], 24, 18, RUBY)
    arc(w, f, UP, [(-0.22, -0.40), (0.0, -0.47), (0.22, -0.40)], 26, 18, RUBY)
    for k in range(9):                                          # combed
        x = 0.13 * (k - 4)
        arc(w, f, UP, [(x * 0.7 - 0.03, 0.62), (x * 0.95, 0.86), (x * 1.3 + 0.05, 1.10)], 40, 22, JADE if k % 2 else RUBY)


def kerb(w):
    """The white ones came from forty miles off."""
    w.part = "bowl"
    for k in range(7):
        d = at(-0.62, -math.pi / 2 + 0.62 * (k - 3))
        turned(w, d * 900, UP, [(0, 30), (20, 66), (44, 82), (50, 70)], lambda t, f: (JADE, RUBY)[k % 2] if t < 0.7 else GOLD, 26, 34, 10)


def build(w):
    awake(w)
    beam(w)
    kerb(w)
    carving(w)
    stones(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0.25 else GOLD if d[1] > 0.0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "core", "beam", "bowl", "cut", "stone")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Strata", "cytoplasm": ("Ash", "layers"), "sky": "Shafts"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Badger", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
