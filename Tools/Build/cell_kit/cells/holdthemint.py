"""A yard full of round stone pits with a different colour in every one, and people standing in them up to the knee."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, angle, line

KEY = "holdthemint"
SEED = 3347
NAME = "Hold This Under Your Nose"
DESCRIPTION = "You go up some stairs at the back of a shop, and a man gives you a bit of mint. You say thank you and you put it in your pocket. Then you come out at the top, and you get the mint out again. It is all pits down there, round ones, hundreds of them, side by side like a box of paints. There is one with poppies in it and one with blue. The yellow is the dear one. There are people standing in the colours up to the knee, treading, and they have been doing it since before there was a road. There is another lot of pits that are only white. Nobody says what is in those. It is pigeons, mostly. The core is the last hide in, turning over. One man has done the blue for forty years, and he says that he cannot smell a thing. He has got very nice blue knees."
ORIGIN = {
    "maker": "a town with a lot of goats, and somebody who found out what pigeons are good for",
    "today": "a beautiful colour can have a very bad smell",
    "needs": "round stone vats side by side all the way round the cell, each one with a level of its own colour in it and a pale rim, people standing in some of them, and coloured hides on lines across the top",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def places():
    """Side by side like a box of paints."""
    out = []
    for i, la in enumerate((-1.16, -0.84, -0.52, -0.20, 0.12, 0.44)):
        n = max(5, int(math.tau * math.cos(la) * 1040 / 318))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.82:
                out.append((i, k, d))
    return out


def pit(w, i, k, d):
    r = 118
    u, v = W.tangent_pair(d)
    team = (JADE, RUBY, GOLD, W.BLUE)[(k * 2 + i * 3 + (k // 3)) % 4]
    w.part = "colour"
    for rad, many in ((22, 3), (62, 8), (98, 13)):
        for b in range(many):
            f = math.tau * (b + 0.3 * (rad > 50)) / many
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(d * 1074 + o * rad, d, o, (math.tau * rad / many * 0.90, 14, 34), team)
    w.part = "rim"
    w.ring(d * 1040, d, r + 10, 58, 15, 16, W.BLUE, fill=0.93)
    w.part = "edge"
    w.ring(d * 1008, d, r + 6, 28, 14, 16, W.BLUE if team != W.BLUE else (GOLD, RUBY)[k % 2], face="axis", fill=0.90)
    return team


def treading(w, d, team, flip):
    """He has got very nice blue knees."""
    fwd = np.cross(UP, d) * flip
    w.part = "person"
    person(w, d * 1062, -d, fwd, {JADE: GOLD, GOLD: RUBY, RUBY: GOLD, W.BLUE: JADE}[team], team, 1.7, arms=((0.7, -0.7), (0.9, 0.9)))


def hides(w):
    """Out on a line to dry."""
    for j, z in enumerate((520, 40, -440, -860)):
        a, b = np.array([-760.0, 560, z]), np.array([760.0, 560, z])
        if np.linalg.norm(a) > 1150:
            a, b = a * 0.86, b * 0.86
        w.part = "line"
        pts = [a + (b - a) * t - UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
        w.rod(pts, 9, 9, 90, W.BLUE)
        w.part = "hide"
        for i in range(9):
            t = (i + 0.8) / 9.7
            c = a + (b - a) * t - UP * (60 * math.sin(math.pi * t) + 70)
            team = (GOLD, RUBY, JADE)[(i + j) % 3]
            for y, wide in ((44, 116), (0, 88), (-44, 122)):
                w.plate(c + UP * y, Z, X, (40, 9, wide), team)


def build(w):
    spots = places()
    for i, k, d in spots:
        team = pit(w, i, k, d)
        if (k * 3 + i) % 5 == 0 and i < 5:
            treading(w, d, team, 1 if k % 2 else -1)
    hides(w)
    w.part = "stone"
    mids = [d for _, _, d in spots]
    for d in W.fibonacci(900):
        if d @ Z < 0.80 and d[1] < 0.62 and min(angle(d, m) for m in mids) > 0.138:
            w.plate(d * 1064, d, line(d, 0.4), (52, 20, 52), W.BLUE)
    w.part = "house"
    for a in range(5):
        la = 0.68 + 0.13 * a
        n = max(5, int(math.tau * math.cos(la) * 1110 / 92))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / n)
            if d @ Z < 0.80:
                w.plate(d * 1120, d, np.cross(UP, d), (124, 15, 84), GOLD if a == 0 else RUBY if (k % 5 == 0 and a in (1, 3)) else W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: (RUBY if d[1] > 0.55 + 0.10 * math.sin(4 * math.atan2(d[0], d[2])) else GOLD if abs(d[1] + 0.25 - 0.12 * math.sin(5 * math.atan2(d[0], d[2]))) < 0.10 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "person", "hide", "edge", "colour")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Scales", "cytoplasm": ("Petal", "layers"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Camel", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
