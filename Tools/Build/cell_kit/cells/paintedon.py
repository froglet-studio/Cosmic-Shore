"""A tunnel that somebody has painted on a rock, very well, to play a trick on somebody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, picture, seen, turned

KEY = "paintedon"
SEED = 2411
NAME = "It Was Only Painted On"
DESCRIPTION = "It took all morning. There was a tin of black for the hole, and a tin of grey for the stones round the edge, and he did the rails last, getting smaller and smaller, and he stood back with his thumb up. You would have sworn. Then he hid behind a cactus. What was supposed to happen was that the other one would come along the road at eighty miles an hour, and go into it, and go flat. The other one came along the road at eighty miles an hour, and went into it, and went through. You could hear the feet getting quieter. He came out and felt the rock. It was rock. It was still wet. He was standing there with paint on his nose, and thinking about that, when he heard the whistle. The core is the front of the train. It would like to know who put a hill here."
ORIGIN = {
    "maker": "one tin of black paint, and a grudge",
    "today": "if you make a thing well enough then somebody will use it",
    "needs": "a painted tunnel mouth with painted rails, and the core coming out of the middle of it as the front of a steam engine",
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



def arch(x, y):
    """How far out from the middle of the hole this is, as an arch goes."""
    return math.hypot(x, y - 0.12) if y > 0.12 else abs(x) + 0.0


def rock(x, y):
    """There was a tin of black for the hole, and a tin of grey for the stones."""
    a = arch(x, y)
    if y < -1.18 and a > 0.95:
        return "sand", GOLD, 0.05 * math.sin(4 * x), (0.55, 1.0)
    if a < 1.02:
        return None                                             # the hole
    if a < 1.36:
        return None                                             # and the stones, which are laid one by one
    for px, wide in ((-1.74, 0.11), (1.70, 0.11)):              # he hid behind a cactus
        if abs(x - px) < wide and y < 0.42:
            return "cactus", JADE, math.pi / 2, (0.8, 1.0)
        for e, top in ((-1, 0.10), (1, 0.28)):
            if (abs(x - px - e * 0.27) < 0.075 and top - 0.55 < y < top) or (0 < e * (x - px) < 0.28 and abs(y - top + 0.55) < 0.06):
                return "cactus", JADE, math.pi / 2, (0.8, 1.0)
    if math.hypot(x - 1.55, y - 0.82) < 0.24:
        return "sun", GOLD, math.atan2(y - 0.82, x - 1.55)
    k = math.sin(3.1 * x + 1.7 * math.sin(2.3 * y)) + math.sin(4.3 * y - x)
    return "rock", RUBY if k > 1.05 else W.BLUE, 0.4 * math.sin(3 * x + 2 * y), (0.95, 0.95)


def stones(w):
    w.part = "stone"
    rows = [(1.0, y) for y in np.arange(-1.10, 0.12, 0.215)]
    for e in (-1, 1):
        for n, (_, y) in enumerate(rows):
            for c, (x, wide) in enumerate(((1.075, 0.12), (1.235, 0.17))):
                p, one, right, up, look = here(e * x, y, 1010)
                w.plate(p, look, W.unit(right), (0.20 * one, 0.05 * one, wide * one * 0.8), (GOLD, RUBY)[(n + c) % 2])
    for i in range(15):
        g = math.pi * (i + 0.5) / 15
        for r, long in ((1.11, 0.17), (1.27, 0.12)):
            p, one, right, up, look = here(r * math.cos(g), 0.12 + r * math.sin(g), 1010 if i != 7 else 985)
            o = right * math.cos(g) + up * math.sin(g)
            w.plate(p, look, W.unit(o), (math.pi * r / 15 * 0.92 * one, 0.05 * one, long * np.linalg.norm(o) * one), (GOLD, RUBY)[(i + (r > 1.2)) % 2] if i != 7 else JADE)


def rails(w):
    """He did the rails last, getting smaller and smaller."""
    for k in range(9):                                          # sleepers
        y = -0.60 * 1.135 ** k
        h = -y * 0.062
        p, one, right, up, look = here(0, y, 1035)
        w.part = "sleeper"
        for m in range(-2, 3):
            q = here(m * -y * 0.30, y, 1035)
            w.plate(q[0], q[4], W.unit(q[2]), (h * q[1], 0.03 * q[1], -y * 0.28 * q[1]), RUBY)
    w.part = "rail"
    for e in (-1, 1):
        for k in range(12):
            y0, y1 = -0.55 * 1.10 ** k, -0.55 * 1.10 ** (k + 1)
            y = (y0 + y1) / 2
            p, one, right, up, look = here(e * -y * 0.46, y, 990)
            o = right * e * 0.46 - up
            w.plate(p, look, W.unit(o), (-y * 0.075 * one, 0.03 * one, (y0 - y1) * 0.97 * np.linalg.norm(o) * one), JADE)


def engine(w):
    """It would like to know who put a hill here."""
    s = -X
    w.part = "engine"
    for r, team, wide in ((0.13, GOLD, 60), (0.52, RUBY, 34), (0.66, RUBY, 34), (0.86, JADE, 60), (1.02, GOLD, 24), (1.20, JADE, 60), (1.38, JADE, 60)):
        many = max(6, int(math.tau * 474 * math.sin(r) / 54))
        for i in range(many):
            g = math.tau * i / many
            d = Z * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(Z, d)), (wide, 16, math.tau * 474 * math.sin(r) / many * 0.94), team)
    for i in range(3):                                          # the hinges of the door
        c = Z * 484 + s * (-88 + 62 * i) - UP * 0
        w.plate(c + UP * 84, Z, s, (22, 14, 56), GOLD)
        w.plate(c - UP * 84, Z, s, (22, 14, 56), GOLD)
    lamp = W.unit(Z * 0.74 + UP * 0.67)
    turned(w, lamp * 470, Z, [(0, 44), (44, 48), (62, 52)], lambda t, f: GOLD, 24, 30, 9)
    w.ring(lamp * 470 + Z * 66, Z, 24, 7, 28, 9, W.BLUE, fill=0.95)
    turned(w, UP * 478 + Z * 80, UP, [(0, 60), (60, 46), (116, 46), (134, 74), (160, 78)], lambda t, f: GOLD if t > 0.75 else RUBY, 28, 36, 11)
    for k in range(5):                                          # and it is in a hurry
        ball(w, UP * (690 + 62 * k) + Z * (40 - 95 * k) + s * 34 * math.sin(2 * k), 44 + 9 * k, UP, W.BLUE, 34, 12)
    for e in (-1, 1):
        c = Z * 486 + s * e * 190 - UP * 318
        w.plate(c - Z * 20, Z, s, (64, 24, 150), RUBY)
        turned(w, c, Z, [(0, 22), (46, 22), (56, 50), (66, 50)], lambda t, f: JADE, 22, 26, 9)


def tins(w):
    """It was still wet."""
    w.part = "tin"
    for x, y, team in ((1.60, -0.92, W.BLUE), (-1.60, -0.90, JADE)):
        p, one, right, up, look = here(x, y, 905)
        turned(w, p - UP * 60, UP, [(0, 48), (104, 48), (108, 53)], lambda t, f: GOLD if 0.2 < t < 0.75 else team, 26, 30, 9)
        limb(w, [p + UP * 40, p + UP * 160 + X * 40], 8, RUBY, 30)


def build(w):
    engine(w)
    tins(w)
    stones(w)
    rails(w)
    picture(w, rock, 0.088, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "engine", "tin", "stone", "rail", "sleeper", "cactus", "sun", "rock", "sand")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Thisisyourcard", "cytoplasm": ("Studio", "streams"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Saguaro", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Vulture", "element": "Time", "count": 3},
    {"species": "Sidewinder", "element": "Charge", "count": 3},
    {"species": "Jerboa", "element": "Space", "count": 4},
    {"species": "Ostrich", "element": "Mass", "count": 3},
]
HIVES = []
