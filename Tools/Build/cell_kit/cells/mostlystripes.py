"""A cave with some long grass in it, and something in the grass that thinks you have not noticed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, limb, seen

KEY = "mostlystripes"
SEED = 2383
NAME = "The Rest of It Is Grass"
DESCRIPTION = "There is nobody here. It is long grass, with the light coming through it in stripes, and it is a nice day, and you could sit down. That is what he would like you to think. The core is his nose. He has been standing perfectly still since breakfast. He has the right sort of stripes for it, and he breathes in when the wind goes one way and he breathes out when it goes the other. He is extremely good. There is only one difficulty, and it is the eyes. He has tried shutting them, but then he does not know what is going on. So there is the grass, and the light, and the stripes, and two green lamps about a yard apart that do not blink. A mouse came by and said good morning to him. He did not answer. He was so pleased with how it was going that he had started, very quietly, to purr."
ORIGIN = {
    "maker": "long grass and sunlight, and a cat who has been practising",
    "today": "the one part of you that you cannot hide is the part that you are looking with",
    "needs": "a tiger's face as big as the cave, made of short strokes of fur, with stripes that run out into the long grass on both sides",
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

ZOOM = 0.88                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def tiger(x, y):
    """What there is here: how long a stroke, what colour, and which way it lies."""
    m = abs(x)
    out = math.atan2(y + 0.1, x)
    ear = math.hypot(m - 1.18, y - 1.34)
    head = math.hypot(x / 1.72, (y + 0.05) / 1.60)
    lid = 0.30 * (1 - ((m - 0.88) / 0.40) ** 2)
    ey = y - 0.46 - 0.22 * (m - 0.88)
    if abs(m - 0.88) < 0.40 and -0.8 * lid < ey < lid:
        r = math.hypot(m - 0.84, ey)
        return (0, W.BLUE, 0) if r < 0.09 else (0, JADE, out)
    if abs(m - 0.88) < 0.50 and -0.8 * lid - 0.10 < ey < lid + 0.08:
        return 0.9, RUBY, 0.15 * (1 if x > 0 else -1)
    if ear < 0.42 and head > 0.96:
        return (0.9, W.BLUE, math.pi / 2) if ear < 0.20 else (1.0, RUBY if ear > 0.33 else GOLD, out)
    if head > 1:                                                # long grass
        return (0.95 if math.sin(17 * x + 1.3 * math.sin(2 * y)) > -0.1 else 0, JADE if math.sin(6.3 * x + 2) > -0.2 else W.BLUE, math.pi / 2 + 0.10 * math.sin(5 * x))
    if y < -0.42 and math.hypot(m - 0.40, (y + 0.78) * 1.1) < 0.44:
        if abs(y + 0.62 + 0.30 * (m - 0.2) ** 2) < 0.035 and m < 0.75:
            return 0.9, RUBY, 0
        return 0.8, W.BLUE, out                                 # whiskers grow here
    if m < 0.10 and -0.95 < y < -0.42:
        return 0.9, RUBY, math.pi / 2
    stripe = False
    if y > 0.62 and m < 0.80:                                   # on his forehead
        stripe = math.sin(13.5 * (y - 0.42 * m ** 1.4)) > 0.25 and m > 0.05 + 0.10 * math.sin(4 * y) ** 2
    elif m > 1.02 or y < -0.95:                                 # and on his cheeks
        stripe = math.sin(9.0 * (math.atan2(y + 0.1, m) * 1.35 + 0.35 * m)) > 0.35
    return 1.0, RUBY if stripe else GOLD, out


def fur(w):
    n = 0
    r = 0.62
    while r < 3.0:
        step = 0.072 + 0.022 * r
        many = int(math.tau * r / (0.052 + 0.012 * r))
        for i in range(many):
            g = math.tau * (i + 0.5 * (n % 2)) / many
            x, y = r * math.cos(g), r * math.sin(g)
            size, team, way = tiger(x, y)
            if not size:
                continue
            p, one, right, up, look = here(x, y, 1040 + 14 * (i % 2))
            if p @ Z > 0.78 * 1040:
                continue
            w.part = "eye" if team == JADE and math.hypot(x / 1.72, y / 1.6) < 1 else "grass" if team == JADE else "stripe" if team == RUBY else "fur"
            w.plate(p, look, W.unit(right * math.cos(way) + up * math.sin(way)), ((0.036 + 0.008 * r) * size * one, 0.03 * one, step * 0.98 * one), team)
        r += step
        n += 1


def lamps(w):
    """Two green lamps about a yard apart that do not blink."""
    w.part = "eye"
    S = 0.066
    for e in (-1, 1):
        for i in range(-6, 7):
            for j in range(-5, 7):
                m, ey = 0.88 + i * S, j * S
                lid = 0.30 * (1 - ((m - 0.88) / 0.40) ** 2)
                if not -0.8 * lid < ey < lid:
                    continue
                p, one, right, up, look = here(e * m, 0.46 + 0.22 * (m - 0.88) + ey, 1030)
                if math.hypot(m - 0.86, (ey - 0.02) * 0.8) < 0.075:
                    continue
                w.plate(p, look, W.unit(up), (S * 0.95 * one, 0.03 * one, S * 0.95 * one), JADE)


def nose(w):
    """It is his nose."""
    f, s = Z, -X
    w.part = "nose"
    for i in range(-7, 8):
        for j in range(8):
            x, y = 0.105 * i, 0.34 - 0.105 * j
            if abs(x) > 0.62 * (1 - ((0.34 - y) / 0.82) ** 1.6) + 0.04:
                continue
            d = W.unit((f * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))
            hole = math.hypot(abs(x) - 0.33, (y - 0.02) * 1.3) < 0.12
            w.plate(d * (474 if not hole else 462), d, UP, (47, 18, 47), W.BLUE if hole else RUBY)
    for e in (-1, 1):
        for k in range(3):
            a = W.unit(f * 0.62 + s * e * 0.75 - UP * (0.28 + 0.12 * k)) * 478
            limb(w, [a, a + s * e * 170 + f * 60 + UP * (20 - 20 * k), a + s * e * 330 + UP * (10 - 45 * k)], 6, W.BLUE, 48)


def build(w):
    nose(w)
    lamps(w)
    fur(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose", "eye", "stripe", "grass", "fur")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waterhole", "membrane": "Bison", "cytoplasm": ("Boxingmatch", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Bamboo", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Tiger", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Mantid", "element": "Space", "count": 2},
    {"species": "Macaw", "element": "Mass", "count": 3},
]
HIVES = []
