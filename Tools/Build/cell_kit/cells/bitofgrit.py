"""A dripping cave where stone pearls lie in nests, turned over and over by the drops."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, turned

KEY = "bitofgrit"
SEED = 1879
NAME = "It Was Only Ever a Bit of Grit"
DESCRIPTION = "It gets in the way, a bit of grit. It lies at the bottom of the puddle and it is not doing any good to anybody. Then a drop falls on it, and it turns over. It takes about a minute for the next one. This goes on. Nobody is in charge, and nobody has anything in mind. After a hundred years it has got a coat on, and after a thousand it has eleven, and it is as round as anything you have ever seen, and so are all the others in there with it. They are not stuck down. If the drip moves over by the width of a finger they all set hard, and that is that. The core is the biggest. It still has the grit in the middle. It has never mentioned it, but if you are ever in there, and you are feeling small, it would like you to have a look."
ORIGIN = {
    "maker": "a leak in the roof, a bit of grit, and no plans",
    "today": "whatever is turned gently for long enough goes round",
    "needs": "shallow nests with stone rims all over the walls, each full of perfect pearls from a pea to a house",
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


def pearl(w, c, r, up, team, other):
    """It has got eleven coats on."""
    ball(w, c, r, up, lambda o: other if r > 50 and 0.62 < float(o @ up) < 0.86 else team, max(17, r * 0.70), max(8, r * 0.14))


def nest(w, d, size, k):
    """They are not stuck down."""
    u, v = W.tangent_pair(d)
    n = -d
    c = d * 1105
    w.part = "nest"
    for r, lift, team in ((size, 34, W.BLUE), (size * 1.13, 12, W.BLUE)):
        many = max(9, int(math.tau * r / 62))
        for i in range(many):
            g = math.tau * (i + 0.5 * (r > size)) / many
            o = u * math.cos(g) + v * math.sin(g)
            wob = 1 + 0.05 * math.sin(3 * g + k)
            w.plate(c + o * r * wob + n * lift, W.unit(n + o * 0.5), np.cross(n, o), (size * 0.16 + 10, 26, math.tau * r / many * 0.93), team)
    w.part = "pearl"
    team, other = ((GOLD, RUBY), (JADE, GOLD), (RUBY, JADE))[int(2.999 * abs(math.sin(k * 5.7 + 1)))]
    got = []
    for r, want in ((0.40, 1 + (k % 2) * (size > 120)), (0.25, 4), (0.15, 5), (0.10, 3)):
        r *= size
        if r < 13:
            continue
        done = 0
        for i in range(80):
            g = (i + k) * 2.39996
            q = size * 0.96 * math.sqrt((i + 0.5) / 80)
            if q + r > size * 0.93 or done >= want:
                continue
            p = c + (u * math.cos(g) + v * math.sin(g)) * q + n * (r + 8)
            if any(np.linalg.norm(p - a) < (r + b) * 1.05 for a, b in got):
                continue
            got.append((p, r))
            done += 1
            pearl(w, p, r, W.unit(n + u * 0.5 * math.sin(i) + v * 0.5 * math.cos(i)), team if (i + k) % 7 else other, other)
    w.part = "drip"                                             # about one a minute
    for i in range(3):
        q = c + n * (size * 1.0 + 60 + 58 * i)
        if np.linalg.norm(q) < 560 or q @ Z > 720:
            continue
        w.plate(q, u, n, (15, 15, 34), W.BLUE)


def nests(w):
    got, k = [], 0
    for size, tries in ((250, 300), (180, 800), (120, 1500), (78, 2600)):
        for i, d in enumerate(W.fibonacci(tries)):
            r = size * 1.24 / 1090
            if d @ W.unit(Z + UP * 0.02) > math.cos(0.36 + r) or any(math.acos(float(np.clip(d @ q, -1, 1))) < r + s + 0.015 for q, s in got) or math.sin(i * 7.3) < -0.75:
                continue
            got.append((d, r))
            nest(w, d, size, k)
            k += 1
            if k > 54:
                return


def biggest(w):
    """If you are ever feeling small."""
    w.part = "coat"
    for a, team in ((-0.42, GOLD), (0.0, RUBY), (0.42, GOLD), (0.98, RUBY)):
        n = int(math.tau * 474 * math.cos(a) / 60)
        for i in range(n):
            g = math.tau * i / n
            la = a + 0.055 * math.sin(3 * g + a * 4)
            d = at(la, g)
            w.plate(d * 474, d, W.unit(np.cross(UP, d) + UP * 0.165 * math.cos(3 * g + a * 4)), (40, 18, math.tau * 474 * math.cos(a) / n * 0.96), team)


def build(w):
    biggest(w)
    nests(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.20, -0.20)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat", "pearl", "nest", "drip", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(at(0.10, 1.15) * 700, at(0.05, 0.45) * 960, UP, 98),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "up": eye(Z * 700 - UP * 260, UP * 900 + X * 80, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Ripples", "cytoplasm": ("Cavern", "clumps"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Scallop", "element": "Mass", "count": 4},
    {"species": "Clawfish", "element": "Time", "count": 4},
    {"species": "Seahorse", "element": "Charge", "count": 2},
    {"species": "Starfish", "element": "Space", "count": 3},
    {"species": "Eel", "element": "Mass", "count": 3},
]
HIVES = []
