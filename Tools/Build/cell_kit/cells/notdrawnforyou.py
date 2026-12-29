"""A drawing in a desert, which is so big that the people who made it never saw it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, loose, near_line, picture, seen

KEY = "notdrawnforyou"
SEED = 2521
NAME = "It Was Not Drawn for You"
DESCRIPTION = "There is a stony plain, and it has not rained on it to speak of for two thousand years. If you walk across it then you will see that somebody has moved the stones. They have been put to one side, very neatly, and there is a path, and it goes along, and it bends. That is all. It goes on for a mile and a half, and it comes back to where it started. You would have thought that they were lost. They were not lost. It is a bird. They did it with a piece of string and some sticks, and they never crossed the line, and there is no hill for miles that is high enough to see it from. A man found it from an aeroplane. He was looking for something else. He flew back and told everybody that it was a message. The core is the bird's heart. It says that it is not a message, or not to him. It was for whoever is up there, and it does not know if they ever got it."
ORIGIN = {
    "maker": "string, sticks, and a lot of stones",
    "today": "you can make a thing that you will never see",
    "needs": "a bird as big as the cave drawn with one bright line in a plain of small stones, wings and tail made of long loops, and the core for its heart",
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

ZOOM = 0.7                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def loops(x0, x1, y0, tips, n):
    """Feathers: along and back, and along and back, and never crossing."""
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        h = abs(x1 - x0) / n * 0.27
        y = y0 + (tips[1] - tips[0]) * i / max(1, n - 1) + tips[0]
        e = 1 if x1 > x0 else -1
        out += [(x - e * h, y0), (x - e * h, y), (x + e * h, y), (x + e * h, y0)]
    return out


BIRD = [(-0.50, 0.10), (-0.62, 0.22), (-0.78, 0.20), (-0.86, 0.09), (-1.62, 0.05), (-1.62, 0.00), (-0.86, -0.01), (-0.74, -0.08), (-0.52, -0.06)]
WING = [(-0.40, 0.36), (-0.52, 0.52), (-1.06, 1.05), (-0.98, 1.12), (-0.40, 0.62), (-0.60, 1.30), (-0.50, 1.35), (-0.20, 0.66), (-0.22, 1.46), (-0.11, 1.47), (0.0, 0.66), (0.14, 1.44), (0.25, 1.42), (0.18, 0.62), (0.48, 1.24), (0.58, 1.18), (0.38, 0.48)]
TAIL = [(0.52, 0.16), (0.74, 0.16), (1.30, 0.46), (1.35, 0.38), (0.86, 0.10), (1.52, 0.24), (1.55, 0.15), (0.88, 0.03), (1.60, 0.02), (1.60, -0.07), (0.88, -0.05), (1.53, -0.20), (1.50, -0.29), (0.84, -0.13), (1.28, -0.42), (1.22, -0.49), (0.72, -0.18), (0.52, -0.14)]
FOOT = [(-0.10, -0.52), (-0.18, -0.70), (-0.34, -0.74), (-0.18, -0.77), (-0.24, -0.90), (-0.12, -0.80), (-0.04, -0.92), (-0.04, -0.74), (0.02, -0.54)]
UNDER = [(x, -y) for x, y in WING[:10]] + [(-0.10, -1.05)]
PATHS = (BIRD, WING, TAIL, FOOT, [(x * 0.96 + 0.05, -y * 0.98) for x, y in WING[10:]], [(x * 0.96 - 0.10, -y * 0.98) for x, y in WING[:7]])


def plain(x, y):
    """Somebody has moved the stones."""
    d = min(near_line(x, y, q) for q in PATHS)
    if d < 0.034:
        return None                                             # the path is laid by itself
    if d < 0.085:
        return "heap", RUBY, 7.0 * x + 5.0 * y, (0.92, 0.92)    # put to one side, very neatly
    k = math.sin(127.1 * x + 311.7 * y) * 43758.5453
    k -= math.floor(k)
    if k < 0.42:
        return "stone", (W.BLUE, W.BLUE, JADE)[int(k * 7.1)], 9 * k, (0.35 + 0.9 * k, 0.40 + 0.9 * k)
    return None


def path(w):
    """It goes along, and it bends."""
    w.part = "path"
    for way in PATHS:
        for a, b in zip(way, way[1:]):
            a, b = np.array(a), np.array(b)
            long = np.linalg.norm(b - a)
            n = max(1, round(long / 0.06))
            for i in range(n):
                q = a + (b - a) * (i + 0.5) / n
                if math.hypot(*q) * ZOOM < 0.52:
                    continue
                p, one, right, up, look = here(*q, 1030)
                o = right * (b - a)[0] / long + up * (b - a)[1] / long
                w.plate(p, look, W.unit(o), (0.050 * one, 12, long / n * 0.94 * np.linalg.norm(o) * one), GOLD)


def heart(w):
    """It does not know if they ever got it."""
    f, s = Z, -X
    w.part = "heart"
    n = 60                                                      # one line, and it comes back to where it started
    pts = []
    for i in range(n + 1):
        t = math.tau * i / n
        r = 0.62 + 0.26 * math.cos(6 * t)
        pts.append((r * math.cos(t), r * math.sin(t)))
    arc(w, f, UP, pts, 26, 16, RUBY, 34)
    turn = [(0.030 * k * math.cos(0.62 * k), 0.030 * k * math.sin(0.62 * k)) for k in range(2, 14)]
    arc(w, f, UP, turn, 20, 16, JADE, 30)
    for i in range(26):
        d = at(0.9 * math.sin(2.4 * i), -math.pi / 2 + 1.25 * math.sin(1.7 * i))
        w.plate(d * 474, d, W.tangent_pair(d)[0], (44, 14, 44), RUBY)


def makers(w):
    """String, and sticks."""
    w.part = "stick"
    last = None
    for k in range(12):
        d = at(-0.60, math.pi / 2 + 0.62 + 0.46 * k)
        c = d * 900
        limb(w, [c - UP * 30, c + UP * 110], 9, JADE if k % 2 else RUBY, 30)
        top = c + UP * 86
        if last is not None:
            g = top - last
            for i in range(9):
                q = last + g * (i + 0.5) / 9 - UP * 40 * math.sin(math.pi * (i + 0.5) / 9)
                w.plate(q, UP, W.unit(g), (6, 6, np.linalg.norm(g) / 9 * 0.86), GOLD)
        last = top
    w.part = "plane"                                            # he was looking for something else
    c = X * 330 + UP * 470 + Z * 420
    _p, f, u, s = loose(c, UP, X * -0.9 - Z * 0.4)
    limb(w, [c - f * 95, c - f * 30, c + f * 70], 22, RUBY, 30, lambda t: 0.45 + 0.8 * t)
    for h in (-14, 34):
        for i in range(-3, 4):
            if i:
                w.plate(c + f * 26 + u * h + s * i * 40, u, s, (46, 7, 37), JADE)
    w.plate(c - f * 88 + u * 24, s, u, (30, 7, 40), JADE)
    for k in range(4):
        o = u * math.cos(math.pi / 2 * k + 0.5) + s * math.sin(math.pi / 2 * k + 0.5)
        w.plate(c + f * 90 + o * 22, f, o, (10, 6, 36), GOLD)


def build(w):
    heart(w)
    makers(w)
    path(w)
    picture(w, plain, 0.050, radius=1048, far=2.2, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "heart", "stick", "plane", "path", "heap", "stone")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sphinx", "membrane": "Insidepyramid", "cytoplasm": ("Saltroad", "layers"), "sky": "Oasis"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "CenturyPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Cholla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lithops", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Hummingbird", "element": "Mass", "count": 4},
    {"species": "Sidewinder", "element": "Time", "count": 3},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Vulture", "element": "Space", "count": 3},
    {"species": "Manis", "element": "Mass", "count": 2},
]
HIVES = []
