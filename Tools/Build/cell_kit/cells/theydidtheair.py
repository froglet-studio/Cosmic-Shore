"""The oldest living things that there are, sitting in warm water and breathing out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, choose, line

KEY = "theydidtheair"
SEED = 2939
NAME = "They Did the Air"
DESCRIPTION = "They look like stones. They would like you to know that they have heard that one. Each of them is a sort of cushion, and on the top of the cushion there is a film of slime about as thick as a stamp, and that is them, that is all of them. A bit of mud comes down. They climb up through it and start again. They do a millimetre in a good year. For three thousand million years there was nobody else, there was only this, and it was green, and the water was warm, and all along the top of it there were bubbles. It was just something that they gave off. They did not want it. It went up. After a while there was enough of it to turn the sky blue. The core is a bubble. Take a deep breath. That was them. They do not need thanking, but nobody ever has."
ORIGIN = {
    "maker": "mud, sunshine, and somebody who did not give up",
    "today": "the greatest thing that was ever done was done by slime, a stamp's thickness at a time",
    "needs": "crowds of fat stone cushions built up in thin layers all over the inside of the cave, each layer in a colour of its own, and strings of bubbles going up from every one to the great bubble in the middle",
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

rng = np.random.default_rng(3)


def cushion(w, d, big, layers, teams):
    """They climb up through it and start again."""
    o = -d
    base = d * 1128
    y = 0.0
    for j in range(layers):
        t = (j + 0.5) / layers
        r = big * (0.60 + 0.42 * math.sin(math.pi * min(1.0, 0.16 + 0.62 * t)))      # narrow in the foot, like a loaf
        high = 33.0
        if j >= layers - 2:
            r *= (0.86, 0.60)[j - layers + 2]
        n = max(6, int(math.tau * r / 60))
        w.part = "layer"
        w.ring(base + o * (y + high / 2), o, r, high * 0.90, 24, n, teams[j % len(teams)], fill=0.95)
        y += high
    w.part = "slime"                                            # and that is them, that is all of them
    for rr, n in ((0, 1), (big * 0.30, 6)):
        for k in range(n):
            u, v = W.tangent_pair(o)
            f = math.tau * k / n
            p = base + o * (y + 4 - rr * 0.10) + (u * math.cos(f) + v * math.sin(f)) * rr
            w.plate(p, W.unit(o + (u * math.cos(f) + v * math.sin(f)) * 0.3 * (rr > 0)), u * -math.sin(f) + v * math.cos(f), (big * 0.30, 12, big * 0.30), JADE)
    return base + o * y, o


def bubble(w, c, r, up):
    u, v = W.tangent_pair(up)
    n = 6 if r < 15 else 8
    for a, m, q in ((0.0, n, 1.0), (0.85, 4, 1.0)):
        for k in range(m):
            f = math.tau * k / m
            o = (u * math.cos(f) + v * math.sin(f)) * math.cos(a) + up * math.sin(a)
            w.plate(c + o * r, o, W.unit(np.cross(up, o)), (r * 0.7, 5, math.tau * r * math.cos(a) / m * 0.86), W.BLUE)


def crowd(w):
    ways = choose(100, 0.305, lambda d: d @ Z < 0.80, 1500)
    bands = ((W.BLUE, GOLD, W.BLUE, RUBY), (GOLD, W.BLUE, GOLD, JADE), (RUBY, W.BLUE, W.BLUE, GOLD), (W.BLUE, RUBY, GOLD, RUBY))
    for i, d in enumerate(ways):
        big = 92 + 36 * ((i * 7) % 5) / 4
        top, o = cushion(w, d, big, 4 + (i * 5) % 6, bands[i % 4])
        if i % 5 < 2:
            w.part = "bubble"                                   # it was just something that they gave off
            u, v = W.tangent_pair(o)
            x = top + o * 34
            for k in range(5):
                r = 10 + 4.5 * k
                if np.linalg.norm(x) < FLOOR + 40 + r:
                    break
                bubble(w, x + (u * math.sin(1.7 * k + i) + v * math.cos(2.1 * k + i)) * 15, r, o)
                x = x + o * (62 + 14 * k)


def build(w):
    crowd(w)
    w.part = "mud"
    for d in W.fibonacci(1500):
        if d @ Z < 0.80:
            w.plate(d * 1146, d, line(d, 3 * d[0] + 5 * d[1]), (72, 12, 72), W.BLUE)
    w.part = "floor"
    shine = W.unit(FACE + UP * 0.62 + X * 0.55)
    floor(w, FACE, FLOOR, lambda d: GOLD if 0.90 < d @ shine < 0.965 else RUBY if d @ FACE < 0.22 and d @ FACE > 0.02 else GOLD if -0.18 < d @ FACE <= 0.02 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.2:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k, d in enumerate(choose(100, 0.305, lambda d: d @ Z < 0.80, 1500)[:40]):
        w.sow(W.unit(d + line(d, k) * 0.13) * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "slime", "layer")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Germs", "cytoplasm": ("Ordovician", "globes"), "sky": "Aquarium"}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "BrainCoral", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Trilobite", "element": "Mass", "count": 2},
    {"species": "Paramecium", "element": "Time", "count": 4},
    {"species": "Rotifer", "element": "Charge", "count": 4},
    {"species": "Starfish", "element": "Space", "count": 3},
    {"species": "Vorticella", "element": "Mass", "count": 3},
    {"species": "Ray", "element": "Time", "count": 3},
]
HIVES = []
