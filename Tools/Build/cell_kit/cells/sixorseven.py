"""A cave stacked with boxes, unless you look at them the other way."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, roll, turned

KEY = "sixorseven"
SEED = 2269
NAME = "Is It Six or Is It Seven"
DESCRIPTION = "They were delivered on a Monday. There is a slip to sign. It says six on the slip, and the man counted them, and there were six. Then he blinked, and there were seven. He has not moved. They have not moved either. It is only that the tops of the boxes turned out to be the undersides, and the corners that stuck out now go in, and he is not looking down on a heap of them any more. He is standing underneath. If he holds on to one with his eyes, and does not blink, he can keep it a box. But then he starts to think about the one next to it. He has been here since Monday. He has signed for six, and crossed it out, and signed for seven. The core is a ball that somebody left on top of the pile. It would like to know, before it rolls off, which way that is."
ORIGIN = {
    "maker": "three slanted tiles that share a corner",
    "today": "you see what you think you are standing on",
    "needs": "boxes piled right round the cave, with a bright side, a dark side and a top, that turn inside out as you look at them",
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


ROUND = 9                                                       # nine boxes to a turn
COLS, START = ROUND * math.sqrt(3), -1.85
BARS = 5


def boxes(w):
    """The corners that stuck out now go in."""
    def way(deg):
        return np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    for j in range(9):
        for i in range(ROUND):
            c = np.array([math.sqrt(3) * (i + 0.5 * (j % 2)), 1.5 * j])
            for team, u, v in ((GOLD, way(30), way(150)), (JADE, way(150), way(270)), (RUBY, way(270), way(30))):
                for k in range(BARS):
                    for h in (0.25, 0.75):
                        m = c + u * h + v * (k + 0.5) / BARS
                        d, a, up = roll(m[0], m[1], COLS, START)
                        if d @ Z > 0.78:
                            continue
                        s = np.cross(up, d)
                        one = 1040 * math.sin(a) * math.tau / COLS
                        g = W.unit(s * u[0] + up * u[1])
                        w.part = "side"
                        w.plate(d * 1040, d, g, (0.866 / BARS * 0.86 * one, 0.07 * one, 0.49 * one), team)


def left_on_top(w):
    """Which way is that?"""
    w.part = "ball"
    for k in range(6):
        for n in range(-9, 10):
            y = 0.150 * n
            d = at(y, math.tau * k / 6 + 0.55 * math.sin(y))
            w.plate(d * 474, d, UP, (24, 14, 66), RUBY if k % 2 else JADE)
    for e in (-1, 1):
        turned(w, UP * 452 * e, UP * e, [(0, 120), (20, 90), (34, 20)], lambda t, a: RUBY, course=30, pane=38, thick=12)


def slip(w):
    """He has signed for six, and crossed it out."""
    w.part = "slip"
    c = W.unit(Z * 0.70 + X * 0.62 - UP * 0.42) * 700
    n = W.unit(Z * 900 - c)
    b = W.unit(np.cross(UP, n))
    v = np.cross(n, b)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(c + b * 36 * i + v * 36 * j, n, v, (34, 11, 34), W.BLUE)
    for i, (x, bars) in enumerate(((44, "afgedc"), (-44, "abc"))):
        bar = {"a": (0, 26, 1), "g": (0, 0, 1), "d": (0, -26, 1), "b": (13, 13, 0), "c": (13, -13, 0), "f": (-13, 13, 0), "e": (-13, -13, 0)}
        for k in bars:
            bx, by, flat = bar[k]
            w.plate(c - b * (x - bx) + v * by + n * 12, n, b if flat else v, (7, 7, 22), GOLD)
    w.plate(c - b * 44 + n * 22, n, W.unit(b + v), (7, 7, 84), RUBY)


def build(w):
    left_on_top(w)
    slip(w)
    boxes(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball", "slip", "side")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Tumbleweed", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Leopard", "element": "Mass", "count": 3},
]
HIVES = []
