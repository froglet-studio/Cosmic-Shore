"""A cave full of dots, some big and some small, that somebody says is an owl."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, limb, seen

KEY = "standfurtherback"
SEED = 2389
NAME = "You Have to Stand Further Back"
DESCRIPTION = "Go right up to it. It is dots. This one is quite a big dot. That is a smaller one. They are in rows, and nobody could tell you anything about them, and you may start to wonder why you paid to come in. Now go back a bit. No, further. Go back until your heels are on the step. There. You see that it was looking at you. It has been looking at you the whole time, while you were in there with your nose against its left eye, saying that it was only dots. It was too polite to mention it. It is an owl, and it is a very fine likeness, and not one of the dots knows. You cannot tell them. You go up and say, you are part of an owl, and it says, well, I am a dot. The core is the beak. It has always suspected that it was something, but it could not think what."
ORIGIN = {
    "maker": "dots in rows",
    "today": "the person who is in it cannot see it",
    "needs": "an owl as big as the cave made only of diamonds in rows, big where there is light and small where there is not, with the core for a beak",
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



def owl(x, y):
    """How much light there is on it here, and what colour that is."""
    m = abs(x)
    r = math.hypot(m - 0.80, y - 0.36)
    head = math.hypot(x / 1.78, (y - 0.32) / 1.22)
    tuft = m > 0.75 and y > 0.9 and abs((m - 0.75) * 0.95 - (y - 0.95)) < 0.24 * (1.95 - y) and y < 1.9
    if r < 0.20:
        return (0.95, W.BLUE) if math.hypot(m - 0.80 - 0.07 * (1 if x > 0 else -1), y - 0.44) < 0.06 else (0.12, W.BLUE)
    if r < 0.40:
        return 1.0, GOLD
    if r < 0.47:
        return 0.25, RUBY
    if y > 0.30 + 0.62 * m and y < 0.62 + 0.80 * m and m < 1.35 and r > 0.47 and y < 1.45:
        return 0.95, RUBY                                       # it always looks a bit cross
    if r < 0.80 and head < 1:
        return 0.55 + 0.35 * math.cos(24 * math.atan2(y - 0.36, m - 0.80)) * (r - 0.4), JADE
    if tuft:
        return 0.9, RUBY
    if head < 1:
        return 0.62 - 0.3 * head + 0.25 * math.sin(16 * y) * math.sin(13 * x), GOLD
    if y < -0.4 and m < 1.5 + 0.25 * (y + 0.4):                 # and its front, all in rows
        k = (x / 0.36 + 0.5 * (int(math.floor(y / 0.24)) % 2)) % 1 - 0.5
        v = (y / 0.24) % 1
        return (0.95, GOLD) if v > 0.25 + 2.6 * k * k else (0.35, RUBY)
    if (x + 1.8) ** 2 + (y - 1.25) ** 2 < 0.30:
        return 0.9, W.BLUE                                      # the moon has come up behind it
    return 0.22, W.BLUE


def dots(w):
    """Well, I am a dot."""
    S = 0.082
    for j in range(-28, 29):
        for i in range(-29, 30):
            if (i + j) % 2:
                continue
            x, y = i * S * 0.86, j * S * 0.86
            if not 0.53 < math.hypot(x, y) < 2.33:
                continue
            light, team = owl(x, y)
            p, one, right, up, look = seen(x, y)
            if p @ Z > 0.78 * 1040:
                continue
            k = S * 1.16 * math.sqrt(max(0.05, light)) * one
            w.part = "bright" if light > 0.5 else "dim"
            w.plate(p, look, W.unit(right + up), (k, 0.3 * k + 4, k), team)


def beak(w):
    """It could not think what."""
    f, s = Z, -X
    w.part = "beak"
    P = [f * 470 + UP * 190, f * 540 + UP * 70, f * 560 - UP * 60, f * 520 - UP * 190]
    limb(w, P, 130, RUBY, 42, lambda t: 1.0 - 0.85 * t)
    for e in (-1, 1):
        d = W.unit(f * 0.84 + s * e * 0.36 + UP * 0.42)
        w.ring(d * 482, d, 20, 8, 20, 14, W.BLUE, fill=0.95)
    for i in range(60):                                         # and it is only made of dots as well
        y = 1 - 2 * (i + 0.5) / 60
        g = i * 2.399963
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ Z < 0.72:
            w.plate(d * 474, d, W.unit(np.cross(d, UP) + np.cross(d, np.cross(d, UP))), (52, 14, 52), RUBY if i % 2 else W.BLUE)


def build(w):
    beak(w)
    dots(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beak", "bright", "dim")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Witches", "cytoplasm": ("Spore", "clumps"), "sky": "Stalagmites"}
FLORA = [
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
