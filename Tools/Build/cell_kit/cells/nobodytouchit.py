"""A foot that somebody has been sitting on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare

KEY = "nobodytouchit"
SEED = 2897
NAME = "Nobody Touch It"
DESCRIPTION = "It had gone. For a quarter of an hour there was simply no foot there. You could have knocked on it. There was a very good film on, and one of them was tucked up underneath, and nobody noticed that it had dropped off. And then she stood up. The core is the foot. It is just coming round. It does not know where it has been, and it thinks that it may have been somewhere lovely, and now there are nine thousand pins in here. They come in rows. They come up the wall in a wave, and over the top, and down again, and then there is another wave behind that one. Do not touch it. Nobody touch it. Do not make her laugh. The dog has come over to see what the matter is, and he is putting out his nose. It does get better. It always has. In a minute it will only be rather warm, and then it will only be a foot. But it will remember that for a moment it was the most interesting thing in the whole house."
ORIGIN = {
    "maker": "a good film, and a leg folded under",
    "today": "it hurts most when it is coming back",
    "needs": "thousands of pins standing up out of the wall in long waves, tall and short, each with a coloured head, sweeping in rings towards a sleepy foot with five round toes, and a dog's nose coming nearer",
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


def height(d):
    """They come up the wall in a wave."""
    g = math.atan2(d[0], d[2])
    v = math.sin(7.5 * math.asin(max(-1, min(1, d[1]))) + 1.1 * math.sin(3 * g) + 0.6 * math.sin(5 * g + 1))
    return 0.5 + 0.5 * v


def pins(w):
    """There are nine thousand pins in here."""
    for i, d in enumerate(W.fibonacci(1750)):
        if d @ Z > 0.79 or d @ DOG > 0.93:
            continue
        h = height(d)
        tall = 40 + 235 * h ** 1.6
        a, b = W.tangent_pair(d)
        lean = W.unit(d + 0.10 * (a * math.sin(i) + b * math.cos(i * 1.7)))
        n = 1 if tall < 90 else 2 if tall < 180 else 3
        w.part = "pin"
        for k in range(n):
            w.plate(d * 1125 - lean * (tall * (k + 0.5) / n), a, lean, (6, 6, tall / n * 0.93), W.BLUE)
        w.part = "head"
        team = RUBY if h > 0.72 else GOLD if h > 0.34 else JADE
        w.plate(d * 1125 - lean * (tall + 12), lean, a, (24 + 9 * h, 20, 24 + 9 * h), team)


DOG = W.unit(np.array([0.86, -0.24, -0.30]))


def dog(w):
    """He is putting out his nose."""
    p, f, u, s = loose(DOG * 930, UP, W.unit(-DOG + Z * 0.55))
    w.part = "dog"
    ball(w, p(-20, 10), 112, u, JADE, 38, 12)
    limb(w, [p(70, -14), p(150, -26), p(206, -30)], 60, W.BLUE, 32, lambda t: 1.1 - 0.25 * t)
    ball(w, p(222, -14), 34, u, RUBY, 20, 10)
    for e in (-1, 1):
        w.ring(p(78, 48, 46 * e), W.unit(f + s * 0.35 * e), 25, 15, 13, 12, GOLD, fill=0.95)
        w.plate(p(84, 48, 46 * e), W.unit(f + s * 0.35 * e), u, (17, 13, 21), RUBY)
        limb(w, [p(-20, 90, 66 * e), p(-20, 66, 138 * e), p(-10, -30, 156 * e)], 32, RUBY, 30, lambda t: 0.8 + 0.5 * t)


def foot(w):
    """It is just coming round."""
    w.part = "toe"
    for k, (x, y, r) in enumerate(((-250, 420, 128), (-60, 488, 88), (90, 468, 78), (216, 412, 70), (318, 326, 62))):
        c = np.array([x, y, 120.0])
        c = c * max(1.0, (452 + r * 0.72) / np.linalg.norm(c))
        ball(w, c, r, W.unit(c), GOLD, 33, 12)
        n = W.unit(Z + UP * 0.55)
        for i in range(-1, 2):
            for j in range(-1, 2):
                if abs(i) + abs(j) < 2:
                    w.plate(c + n * (r + 9) + X * r * 0.24 * i + W.unit(np.cross(n, X)) * r * 0.24 * j, n, X, (r * 0.23, 11, r * 0.23), RUBY)
    w.part = "face"
    stare(w, Z, UP, -0.32, 0.02, ((20, RUBY, 34), (54, W.BLUE, 32), (76, RUBY, 14)))
    arc(w, Z, UP, [(0.16, 0.02), (0.25, -0.05), (0.36, -0.07), (0.47, -0.04), (0.55, 0.03)], 24, 20, RUBY)
    arc(w, Z, UP, [(0.14, 0.30), (0.33, 0.26), (0.52, 0.24)], 24, 18, RUBY)
    arc(w, Z, UP, [(-0.14, 0.34), (-0.32, 0.42), (-0.52, 0.36)], 24, 18, RUBY)
    arc(w, Z, UP, [(-0.26, -0.32), (-0.16, -0.40), (-0.05, -0.32), (0.06, -0.40), (0.17, -0.32), (0.27, -0.40)], 22, 18, RUBY)
    w.part = "spark"                                            # nobody touch it
    for k in range(20):
        d = W.fibonacci(20)[k]
        if d @ Z > 0.55 or d[1] > 0.55:
            continue
        a, b = W.tangent_pair(d)
        g = k * 1.3
        o, q = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        for i, (x, y) in enumerate(((-44, 14), (-14, -12), (16, 14), (46, -12))):
            w.plate(d * 482 + o * x + q * y * 0.2, d, W.unit(o + q * (0.8 if i % 2 else -0.8)), (12, 12, 42), RUBY)


def build(w):
    foot(w)
    dog(w)
    pins(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.35 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "line", "face", "toe", "spark", "dog", "head", "pin")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Secretbase", "cytoplasm": ("Burr", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Thistle", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Sundew", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GlowThreads", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Diadem", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Ant", "element": "Space", "count": 4},
    {"species": "Porcupine", "element": "Mass", "count": 2},
]
HIVES = []
