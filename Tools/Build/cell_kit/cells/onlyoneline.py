"""A cave with stars all over the wall, that were drawn by somebody who only drew straight lines."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll, turned

KEY = "onlyoneline"
SEED = 2341
NAME = "All You Need Is a Ruler"
DESCRIPTION = "He had a ruler, and he had a piece of string. That was all. He could not have told you how it worked, not in words. You draw some tiles, and there is nothing to it, they are only squares, and shapes with eight sides. Then you put your ruler on the middle of an edge, and tilt it, and draw until you meet another line. You do that to every edge there is. Then you rub out the tiles. That is the part that nobody tells you. When you have rubbed them out then there are stars, and the stars have got kites round them, and each of the lines goes on through the wall and out at the other side, over one and under the next, and nobody can find where he started. It took him a winter. His boy held the string. The core is what he hung in the middle, so that people would look up."
ORIGIN = {
    "maker": "a ruler, and a piece of string",
    "today": "you can take away what holds a thing up, if you wait until it is finished",
    "needs": "eight-pointed stars and the kites between them, made of straight bands that run over and under all round the cave",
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


ROUND = 8                                                       # eight stars to a turn
COLS, START = ROUND, -1.85
SLANT = math.radians(67.5)                                      # how far he tilted it


def tiles():
    """Squares, and shapes with eight sides. They will all be rubbed out."""
    side = 1 / (1 + math.sqrt(2))
    for j in range(6):
        for i in range(ROUND):
            r = side / 2 / math.sin(math.pi / 8)
            yield np.array([i + 0.5, j + 0.5]), [r * np.array([math.cos(math.pi / 8 + k * math.pi / 4), math.sin(math.pi / 8 + k * math.pi / 4)]) for k in range(8)]
            r = side / math.sqrt(2)
            yield np.array([i + 1.0, j + 1.0]), [r * np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)]) for k in range(4)]


def bands(w):
    """You do that to every edge there is."""
    for c, V in tiles():
        n = len(V)
        rays = []
        for k in range(n):
            a, b = V[k], V[(k + 1) % n]
            m = (a + b) / 2
            e = W.unit(b - a)
            inn = W.unit(-m)
            rays.append((m, e * math.cos(SLANT) + inn * math.sin(SLANT), -e * math.cos(SLANT) + inn * math.sin(SLANT)))
        for k in range(n):
            (m, right, _), (m2, _, left) = rays[k], rays[(k + (1 if n == 4 else 2)) % n]
            t = np.linalg.solve(np.array([right, -left]).T, m2 - m)
            hit = m + right * t[0]
            for a, b, over in ((m, hit, 1), (hit, m2, 0)):
                a, b = a + (b - a) * (0.0 if over else 0.05), b - (b - a) * (0.05 if over else 0.0)
                long = np.linalg.norm(b - a)
                many = max(1, int(round(long / 0.11)))
                for i in range(many):
                    p = c + a + (b - a) * (i + 0.5) / many
                    d, ang, up = roll(p[0], p[1], COLS, START)
                    if d @ Z > 0.78:
                        continue
                    s = np.cross(up, d)
                    one = 1030 * math.sin(ang) * math.tau / COLS
                    g = W.unit(s * (b - a)[0] + up * (b - a)[1])
                    w.part = "band"
                    w.plate(d * (1030 + 0.075 * one * (over if n == 8 else 1 - over)), d, g, (0.055 * one, 0.035 * one, long / many * 0.96 * one), GOLD if n == 8 else JADE)
        d, ang, up = roll(c[0], c[1], COLS, START)
        if d @ Z > 0.78:
            continue
        s = np.cross(up, d)
        one = 1070 * math.sin(ang) * math.tau / COLS
        w.part = "star"
        if n == 8:                                              # and there are stars
            for k in range(8):
                g = math.tau * k / 8
                o = s * math.cos(g) + up * math.sin(g)
                w.plate(d * 1070 + o * 0.115 * one, d, o, (0.070 * one, 0.03 * one, 0.12 * one), RUBY)
        else:
            w.plate(d * 1070, d, W.unit(up + s), (0.12 * one, 0.03 * one, 0.12 * one), W.BLUE)


def lantern(w):
    """So that people would look up."""
    w.part = "lantern"
    for k in range(8):
        for e in (-1, 1):
            for n in range(26):
                y = -1.25 + 2.5 * (n + 0.5) / 26
                d = at(y, math.tau * k / 8 + e * 1.25 * (y + 1.25) / 2.5 * math.pi / 2)
                q = at(y + 0.02, math.tau * k / 8 + e * 1.25 * (y + 1.27) / 2.5 * math.pi / 2)
                w.plate(d * (474 if e > 0 else 488), d, W.unit(q - d), (20, 13, 58), JADE if e > 0 else RUBY)
    for e in (-1, 1):
        turned(w, UP * 440 * e, UP * e, [(0, 130), (30, 96), (44, 40), (110, 26), (150, 6)], lambda t, a: GOLD, course=34, pane=38, thick=12)


def build(w):
    lantern(w)
    bands(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.3 else JADE if d @ X > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lantern", "star", "band")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Downbelow", "cytoplasm": ("Schoolroom", "even"), "sky": "Skylights"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Tulip", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Iris", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Hummingbird", "element": "Space", "count": 4},
    {"species": "Siskin", "element": "Mass", "count": 3},
]
HIVES = []
