"""A cave where the stone grows in curls, any way that it likes, except for one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "neverheardofdown"
SEED = 1697
NAME = "It Has Never Heard of Down"
DESCRIPTION = "Stone in a cave grows down. It is a drop at a time, and a drop falls, and that is that. In this cave there has never been enough water for a drop. It only creeps, up the inside of a stone thinner than a straw, and comes out at the end, wherever the end has got to. So the stone goes up. It goes sideways, and round, and back to see where it came from. Nobody can say why. People have written books. There are nine great tangles of it, and no two twigs in them agree about anything. There is one stalactite. It hangs from the middle of the roof, and it goes straight down. It has always gone straight down. It has begun to wonder if it has missed something."
ORIGIN = {
    "maker": "a very little water, and no instructions",
    "today": "a cell that is pulled by nothing grows by whatever happened last",
    "needs": "nine tangles of curling stone, each in one colour, and one thing hanging dead straight in the middle",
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


def twig(w, foot, go, long, r, team, seed, fork=True):
    """It goes wherever the end has got to."""
    rng = np.random.default_rng(seed)
    d = W.unit(go)
    a, b = W.tangent_pair(d)
    g = rng.uniform(0, math.tau)
    turn = (0.10 + 0.17 * rng.random()) * (1 if rng.random() < 0.5 else -1)
    axis = W.unit(a * math.cos(g) + b * math.sin(g) + d * 0.35)
    q = np.asarray(foot, float)
    pts, step, n = [q], 32.0, max(4, int(long / 32))
    for k in range(n):
        if k == n // 3 or k == 2 * n // 3:                      # it changes its mind
            o = rng.normal(size=3)
            axis = W.unit(axis * 0.5 + W.unit(o))
            turn *= -1.35
        d = W.unit(d * math.cos(turn) + np.cross(axis, d) * math.sin(turn) + axis * float(axis @ d) * (1 - math.cos(turn)))
        q = q + d * step
        size = float(np.linalg.norm(q))
        if size < 640:                                          # there is somebody in the middle
            d = W.unit(d + W.unit(q) * 0.6)
            q = q + W.unit(q) * 14
        if size > 1070:
            d = W.unit(d - W.unit(q) * 0.7)
            q = q * (1066 / size)
        pts.append(q)
    limb(w, pts, r, team, 33, lambda t: 1.15 - 0.75 * t)
    if fork:
        for j in (n // 2, 3 * n // 4):
            v = W.unit(pts[j] - pts[j - 1])
            s, _ = W.tangent_pair(v)
            twig(w, pts[j] + s * r * 1.1, s + v * 0.3, long * 0.36, r * 0.62, team, seed * 7 + j, False)


TANGLES = ((0.62, 0.02, JADE), (2.50, -0.06, RUBY), (3.35, 0.20, GOLD), (4.15, -0.24, JADE), (4.90, 0.22, RUBY), (5.65, -0.10, GOLD), (1.10, -0.74, GOLD), (3.80, -0.90, RUBY), (2.05, 0.72, JADE))


def tangles(w):
    """No two of them agree about anything."""
    w.part = "twig"
    for k, (lo, la, team) in enumerate(TANGLES):
        d = at(la, lo)
        a, b = W.tangent_pair(d)
        for j in range(8):
            g = 2.39996 * j
            r = 46 * math.sqrt(j)
            foot = d * (1094 - r * 0.12) + (a * math.cos(g) + b * math.sin(g)) * r
            twig(w, foot, -d + (a * math.cos(g) + b * math.sin(g)) * (0.25 + 0.012 * r), 560 - 34 * j, 27 - 1.3 * j, team, 100 * k + j)
        for i in range(12):                                     # the wet patch that it came out of
            g = math.tau * i / 12
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(W.unit(d * 1084 + o * 210) * 1088, d, o, (84, 20, 46), team)


def straight(w):
    """It has begun to wonder if it has missed something."""
    w.part = "straight"
    turned(w, UP * 480, UP, [(0, 7), (60, 24), (240, 50), (470, 88), (600, 128)], lambda t, f: W.BLUE if int(t * 13) % 3 else GOLD, course=40, pane=40, thick=13)


def middle(w):
    """What fell off the end of it, before anybody was counting."""
    w.part = "cap"
    for j, (r, y) in enumerate(((92, 452), (196, 418), (292, 360))):
        n = int(math.tau * r / 62)
        for k in range(n):
            g = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate((o * r + UP * y) * 1.05, W.unit(o * r + UP * y), o, (58, 22, 74), GOLD)
    w.part = "twig"
    for k in range(11):                                         # and it went off on its own account
        g = math.tau * k / 11
        o = X * math.cos(g) + Z * math.sin(g)
        if o[2] > 0.5:
            continue
        d = W.unit(o + UP * (0.10 + 0.4 * math.sin(k * 2.3)))
        twig(w, d * 478, d + np.cross(UP, o) * 0.6, 250, 17, (RUBY, JADE)[k % 2], 3000 + k, False)


def build(w):
    straight(w)
    middle(w)
    tangles(w)
    rock(w, lambda d: d @ W.unit(X * -0.5 + UP * 0.74 - Z * 0.45) > 0.955 or d @ W.unit(X * 0.7 - UP * 0.70 + Z * 0.2) > 0.965, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if abs(d[1]) < 0.34 else RUBY if d[1] < 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.50, -0.50)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "straight", "cap", "twig", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 40, UP * 60, UP, 122),
    "straight": eye(Z * 900 - X * 200 + UP * 60, UP * 600, UP, 104),
    "tangle": eye(-X * 60 + Z * 900 + UP * 60, at(0.02, 0.62) * 900, UP, 92),
    "through": eye(X * 760 + Z * 60 + UP * 120, X * 120 - Z * 900 + UP * 60, UP, 110),
    "back": eye(-X * 560 - Z * 560 + UP * 60, X * 500 - Z * 700 - UP * 80, UP, 110),
}
PARTS = {"nucleus": "Batroost", "membrane": "Cavehunt", "cytoplasm": ("Roost", "clumps"), "sky": "Skylights"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Scutiger", "element": "Mass", "count": 2},
    {"species": "Trapdoor", "element": "Time", "count": 4},
    {"species": "VelvetWorm", "element": "Charge", "count": 4},
    {"species": "Olm", "element": "Space", "count": 3},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
