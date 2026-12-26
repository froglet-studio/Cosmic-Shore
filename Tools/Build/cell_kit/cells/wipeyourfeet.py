"""The cave where the flying carpets are kept, hanging up, out of the light, because of moths."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, picture, seen

KEY = "wipeyourfeet"
SEED = 2447
NAME = "It Does Not Go Up for Just Anybody"
DESCRIPTION = "You will be wanting one that goes up. They all say that. That one goes up. It goes up when it feels like it, and it is not good with stairs. This one is from the hills, and was four years on the loom, and there were nine sisters, and one of them put a mistake in the corner on purpose, so that nobody could say that they were showing off. You can look for it. People have. It flew for a merchant who said please, and it would not fly for his son. There is a small one at the back that will do as far as the shops. They have to be hung up in the dark or they get ideas. They have to be beaten on a Friday, and they do not like it, and you must do it from behind. The core is the medallion in the middle. It is where you sit. It would like you to wipe your feet, and to stop saying giddy up."
ORIGIN = {
    "maker": "nine sisters and a great many knots",
    "today": "there is a mistake in it on purpose",
    "needs": "one huge knotted carpet across the back of the cave, border inside border, with the core for its medallion, a fringe at each end, and small ones flying round it",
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

ZOOM = 0.58                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def carpet(x, y):
    """Border inside border inside border."""
    m, h = abs(x), abs(y)
    if m > 2.32 or h > 1.52:
        return None
    if m > 2.16:
        return ("fringe", GOLD, 0, (0.45, 1.0)) if h < 1.46 else None
    edge = min(2.16 - m, 1.52 - h)
    along = (x if 1.52 - h < 2.16 - m else y)
    if edge < 0.075:
        return "border", RUBY
    if edge < 0.15:
        return "border", (GOLD, W.BLUE)[int((along + 9) / 0.077) % 2]
    if edge < 0.45:                                             # flowers and leaves, turn about
        k = (along + 9.24) % 0.462 / 0.462 - 0.5
        v = (edge - 0.30) / 0.15
        r = math.hypot(k * 1.5, v * 0.5)
        if r < 0.13:
            return "flower", GOLD
        if r < 0.36:
            return "flower", JADE if abs(math.sin(3 * math.atan2(v * 0.5, k * 1.5))) > 0.45 else RUBY
        return "border", W.BLUE if x < 1.7 or y > -1.06 else JADE          # you can look for it
    if edge < 0.52:
        return "border", (GOLD, RUBY)[int((along + 9) / 0.077) % 2]
    c = m / 1.64 + h / 1.0                                      # corners
    if c > 1.42:
        return "corner", (JADE, W.BLUE, JADE, GOLD)[int(c * 14) % 4]
    if c > 1.34:
        return "corner", GOLD
    d = m / 1.12 + h / 0.86                                     # and the medallion, with steps in its edge
    if d < 1.0:
        k = int(d * 11)
        return "medal", (JADE, GOLD, JADE, W.BLUE)[k % 4]
    if d < 1.10:
        return "medal", GOLD
    if h < 0.05 and m < 1.50:
        return "medal", GOLD
    if (int(round(x / 0.077)) % 6, int(round(y / 0.077)) % 6) in ((0, 3), (3, 0)):
        return "flower", GOLD
    return "field", RUBY


def seat(w):
    """It would like you to wipe your feet."""
    s = -X
    w.part = "seat"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 0.112, j * 0.112
            c = abs(x) + abs(y)
            if c > 1.06 or math.hypot(x, y) > 1.0:
                continue
            d = W.unit((Z * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))
            k = int(round(c / 0.112))
            w.plate(d * 474, d, W.unit(UP - d * (UP @ d)), (48, 15, 48), (RUBY, GOLD, RUBY, JADE, GOLD, RUBY, W.BLUE, GOLD, RUBY, RUBY)[min(9, k)])


def small_ones(w):
    """That one goes up when it feels like it."""
    w.part = "small"
    for k in range(9):
        g = math.pi / 2 + (1.45 + 0.42 * k if k < 9 else 0)
        d = at(0.52 * math.sin(1.9 * k + 0.6), g)
        c = d * (840 + 50 * (k % 3))
        f = W.unit(np.cross(UP, d))
        n0 = W.unit(UP + d * -0.35)
        b = np.cross(f, n0)
        for i in range(-4, 5):
            lift = 17 * math.sin(0.9 * i + k)                   # it goes along like a wave
            t = W.unit(f * 36 + n0 * 17 * 0.9 * math.cos(0.9 * i + k))
            n = np.cross(b, t)
            for j in range(-2, 3):
                team = (GOLD if abs(i) == 4 else RUBY if abs(j) == 2 or abs(i) == 3 else (JADE, W.BLUE, GOLD)[(k + abs(i) + abs(j)) % 3])
                w.plate(c + f * i * 36 + n0 * lift + b * j * 33, n, t, (31, 8, 34), team)


def build(w):
    seat(w)
    small_ones(w)
    picture(w, carpet, 0.077, near=0.50, far=2.9, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "seat", "small", "medal", "flower", "corner", "border", "fringe", "field")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Pawprints", "cytoplasm": ("Meadow", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Tulip", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Iris", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Peafowl", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
