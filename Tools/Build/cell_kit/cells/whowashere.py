"""A cave with nine thousand years of hands on the walls."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "whowashere"
SEED = 1699
NAME = "Everybody Who Was Here"
DESCRIPTION = "There was a trick to it. You put your hand on the wall, and somebody blew paint at it through a bone. When you took it away, you were still there. They came every winter for nine thousand years, and everybody did one. That is a grandmother. That is a man with a finger gone, who did it twice, to be sure. The big one and the little one, up there by the roof, were done together, and somebody must have had somebody else on their shoulders. The core is the lamp that they saw by, which was fat in a shell, and a bit of moss. The last one is low down, near the way in. It has a wristwatch. She was seven, and it was a school trip, and she has not told anybody. It fits in very well."
ORIGIN = {
    "maker": "paint, breath, and somebody to hold you up",
    "today": "a cell carries a mark from every cell that it came from, and leaves one",
    "needs": "hands in three colours all over a dark wall, big and small, round one small lamp",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

HAND = ["..x.x....", "x.x.x.x..", "x.x.x.x..", "x.x.x.x.x", "xxxxxxx.x", "xxxxxxxxx", "xxxxxxxx.", ".xxxxxx..", "..xxxx..."]
SHORT = ["..x......", "x.x...x..", "x.x...x..", "x.x.x.x.x", "xxxxxxx.x", "xxxxxxxxx", "xxxxxxxx.", ".xxxxxx..", "..xxxx..."]


def hand(w, d, px, team, tilt=0.0, left=False, rows=HAND, r=1076):
    """And when you took it away, you were still there."""
    d = W.unit(d)
    v = W.unit(UP - d * float(UP @ d)) if abs(d[1]) < 0.97 else Z
    s = np.cross(v, d)
    up = v * math.cos(tilt) + s * math.sin(tilt)
    mosaic(w, on_wall(d, r, up), [q[::-1] for q in rows] if left else rows, px, {"x": team}, 16, 0.94)


def hands(w):
    w.part = "hand"
    big = ((0.50, 0.10, 50, RUBY, 0.10, False, HAND), (2.62, 0.08, 50, JADE, -0.12, True, HAND), (3.42, 0.02, 46, GOLD, 0.05, False, SHORT), (4.20, 0.16, 50, RUBY, -0.10, True, HAND),
           (5.02, 0.00, 46, JADE, 0.12, False, HAND), (5.80, 0.14, 46, GOLD, -0.06, True, SHORT))
    used = []
    for lo, la, px, team, tilt, left, rows in big:
        hand(w, at(la, lo), px, team, tilt, left, rows)
        used.append((at(la, lo), px * 6.4))
    a = W.unit(UP * 0.80 + Z * 0.50 - X * 0.34)                 # on somebody's shoulders
    hand(w, a, 44, GOLD, 0.0, False)
    b = W.unit(a + X * 0.42 + UP * 0.05)
    hand(w, b, 21, RUBY, 0.1, True)
    used += [(a, 290), (b, 150)]
    c = at(-0.52, 1.98)                                         # she was seven
    hand(w, c, 25, JADE, 0.05, False)
    used.append((c, 210))
    v = W.unit(UP - c * float(UP @ c))
    s = np.cross(v, c)
    w.part = "watch"
    for i in range(-2, 3):
        w.plate(c * 1070 + s * 24 * i - v * 152, -c, v, (22, 18, 24 if i else 46), GOLD)
    w.plate(c * 1052 - v * 152, -c, v, (34, 14, 34), RUBY)
    w.part = "hand"
    k = 0
    for n, d in enumerate(W.fibonacci(170)):
        px = (30, 22, 34, 26, 18)[n * 7 % 5]
        if d[1] < -0.80 or any(float(np.linalg.norm(d - q)) * 1076 < reach + px * 5.4 for q, reach in used):
            continue
        used.append((d, px * 5.2))
        hand(w, d, px, (JADE, RUBY, GOLD, W.BLUE)[k % 4], 0.5 * math.sin(n * 1.9), n % 2 == 0, SHORT if n % 11 == 0 else HAND)
        k += 1


def lamp(w):
    """Fat in a shell, and a bit of moss."""
    w.part = "shell"
    n = 20
    for k in range(n):                                          # a scallop, lying open under the light
        g = math.tau * k / n
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(5):
            t = j / 4
            q = o * (300 + 330 * t) - UP * (418 - 210 * t * t)
            w.plate(q, W.unit(UP - o * 0.9 * t + np.cross(UP, o) * (0.18 if k % 2 else -0.18)), o, (math.tau * (300 + 330 * t) / n * 0.90, 20, 80), GOLD if k % 2 else W.BLUE)
    w.part = "flame"
    for ring, (many, la, high) in enumerate(((7, 1.24, 330), (12, 0.92, 240), (17, 0.60, 160))):
        for k in range(many):
            g = math.tau * (k + 0.5 * (ring % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            a = (UP * math.sin(la) + o * math.cos(la)) * 474
            t = np.cross(UP, o)
            limb(w, [a, a + UP * high * 0.45 + o * 30 + t * 20, a + UP * high - o * 40 - t * 10], 34 - 5 * ring, (RUBY, GOLD, RUBY)[ring], 32, lambda q: 1.25 - 1.0 * q)


def paints(w):
    """Red earth, yellow earth, and something out of the river."""
    for lo, team in ((0.95, RUBY), (3.05, GOLD), (4.65, JADE)):
        d = at(0, lo)
        c = d * 850 - UP * 420
        w.part = "bowl"
        turned(w, c, UP, [(0, 40), (24, 92), (74, 124)], lambda t, f: W.BLUE, course=34, pane=38, thick=13)
        for j, r in enumerate((26, 70)):
            m = max(4, int(math.tau * r / 40))
            for i in range(m):
                g = math.tau * i / m
                o = X * math.cos(g) + Z * math.sin(g)
                w.plate(c + UP * 56 + o * r, UP, o, (38, 16, 40), team)
        w.part = "bone"
        t = np.cross(UP, d)
        limb(w, [c + t * 60 + UP * 80, c + t * 190 + UP * 190], 13, W.BLUE, 28)
        ledge(w, c, d, 26, None, 1, (-1, 1))


def build(w):
    lamp(w)
    hands(w)
    paints(w)
    rock(w, lambda d: d @ W.unit(-X * 0.35 - Z * 0.15 + UP * 0.92) > 0.965, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.30 else RUBY if d[1] > -0.25 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.30, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flame", "shell", "watch", "hand", "bowl", "bone", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1010 + UP * 60, UP * 40, UP, 124),
    "hands": eye(X * 600 + Z * 420 + UP * 40, -X * 300 - Z * 900 + UP * 100, UP, 110),
    "shoulders": eye(Z * 300 - UP * 60 - X * 640, UP * 900 + Z * 500 - X * 200, UP, 100),
    "watch": eye(X * 60 + Z * 640 + UP * 120, at(-0.50, 1.98) * 1060, UP, 84),
    "lamp": eye(Z * 940 + UP * 300, UP * 60, UP, 100),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Strata", "cytoplasm": ("Highfive", "layers"), "sky": "Drifters"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Bear", "element": "Charge", "count": 4},
    {"species": "Scutiger", "element": "Space", "count": 2},
    {"species": "Trapdoor", "element": "Mass", "count": 3},
]
HIVES = []
