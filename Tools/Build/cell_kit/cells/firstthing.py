"""A potter's kiln, going up nicely, with ninety-nine beautiful things in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, on_wall, stare, turned

KEY = "firstthing"
SEED = 1303
NAME = "The First Thing She Ever Made"
DESCRIPTION = "The inside of a potter's kiln, at nine hundred degrees and going up nicely. There are a hundred things in here tonight, and ninety-nine of them are for the shop. The core is the other one. It was meant to be a mug. It leans, and it has a thumb in it, and nobody can say what happened to the handle. The vases have asked if it could be moved. It has never been this warm before, and it would like to know if that is normal. There is a little hole in the door, to look through. The potter has been to look through it eleven times since supper. She has not once looked at the vases."
ORIGIN = {
    "maker": "a wheel, ten thumbs, and somebody who kept it",
    "today": "a cell can be made just the once, and what went wrong then is how you know it",
    "needs": "shelves of tall smooth things all alike, fire down below, and in the middle one that is not",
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


def mug(w):
    """It leans."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.28 * e, 0.10 + 0.07 * (e > 0), [(20, RUBY, 34), (54 + 6 * (e > 0), W.BLUE, 32), (86 + 8 * (e > 0), RUBY, 24)])
        arc(w, FACE, UP, [(e * 0.12, 0.44 + 0.06 * (e > 0)), (e * 0.30, 0.42 + 0.08 * (e > 0)), (e * 0.46, 0.30 + 0.08 * (e > 0))], 24, 26, RUBY, lift=502)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.34 + 0.55 * x * x + 0.10 * x) for x in np.linspace(-0.26, 0.26, 7)], 28, 28, RUBY, lift=496)
    w.part = "rim"                                              # round, more or less
    for a in range(3):
        many = 34
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            r = 340 + 26 * math.sin(3 * g + 0.6) + 14 * math.sin(5 * g)
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (r + 8 * a) + UP * (372 + 52 * a + 34 * math.sin(2 * g + 1)) + X * 12 * a, o, UP, (math.tau * r / many * 0.95, 34, 50), JADE)
    w.part = "drip"                                             # the glaze ran, and she let it
    for k in range(26):
        g = math.tau * k / 26
        o = X * math.cos(g) + Z * math.sin(g)
        long = 0.34 + 0.42 * abs(math.sin(k * 2.1)) + 0.12 * math.sin(k * 5.3)
        if o @ FACE > 0.80:
            long = min(long, 0.36)
        pts = [W.unit(UP * math.sin(la) + o * math.cos(la)) * 476 for la in np.linspace(0.92, 0.92 - long, 7)]
        w.rod(pts, 100 if long < 0.5 else 84, 24, 54, JADE, normal=lambda q: W.unit(q), fill=0.95)
        ball(w, pts[-1] * 1.015, 40, UP, JADE, 26, 13)
    w.part = "handle"                                           # nobody can say
    pts = [-X * 470 + UP * 190, -X * 620 + UP * 260 + Z * 30, -X * 740 + UP * 130 + Z * 20, -X * 700 - UP * 40, -X * 760 - UP * 170, -X * 640 - UP * 260 - Z * 20, -X * 460 - UP * 160]
    limb(w, pts, 56, GOLD, 40, lambda t: 1.0 + 0.28 * math.sin(9 * t))
    w.part = "thumb"
    q, m = spot(FACE, 0.62, -0.42, 480)
    for r in (16, 46, 76):
        many = max(5, int(math.tau * r / 30))
        for k in range(many):
            g = math.tau * k / many
            o = W.unit(np.cross(UP, m)) * math.cos(g) + UP * math.sin(g)
            w.plate(q + o * r, m, o, (math.tau * r / many * 0.86, 14, 15), RUBY)


VASES = (((0, 40), (16, 70), (80, 104), (170, 96), (250, 48), (300, 36), (330, 58)),
         ((0, 60), (10, 78), (60, 60), (200, 44), (290, 74), (330, 92)),
         ((0, 36), (30, 96), (90, 124), (150, 112), (200, 60), (220, 66)),
         ((0, 50), (120, 62), (180, 96), (230, 90), (260, 30), (340, 26), (350, 44)))


def shelves(w):
    for k in range(18):                                         # for the shop
        ring_, i = divmod(k, 9)
        lo = math.pi / 2 + 0.62 + (math.tau - 1.24) * i / 8
        o = at(0, lo)
        t = np.cross(UP, o)
        foot = o * 870 + UP * (60 if ring_ == 0 else -430)
        if ring_ == 0 and i == 8:                               # that is where the hole is
            continue
        shape = VASES[(i + 2 * ring_) % 4]
        team = (JADE, RUBY, GOLD)[(i + ring_) % 3]
        w.part = "vase"
        turned(w, foot, UP, shape, lambda a, f, team=team: team if not 0.44 < a < 0.56 else W.BLUE, course=36, pane=42, thick=14)
        h, r = max(shape, key=lambda s: s[1])
        for e in (-1, 1):                                       # it has asked if it could be moved
            c = foot + UP * h - o * (r + 12) + t * 26 * e
            for x in (-1, 0, 1):
                w.plate(c + t * 13 * x - UP * 5 * (1 - abs(x)), -o, t, (8, 10, 12), W.BLUE)
        w.plate(foot + UP * (h - 34) - o * (r + 10), -o, t, (8, 10, 20), W.BLUE)
        w.part = "shelf"
        for x in range(-1, 2):
            for z in range(-1, 2):
                w.plate(foot - UP * 22 + t * 98 * x + o * 82 * z, UP, o, (92, 26, 76), W.BLUE)
    w.part = "cone"                                             # three little cones, to say when
    for k in range(3):
        a = X * (-560 + 88 * k) - UP * 520 + Z * 560
        bend = (1.0, 0.45, 0.05)[k]
        limb(w, [a, a + UP * 100, a + UP * (180 - 60 * bend) + X * 70 * bend, a + UP * (240 - 190 * bend) + X * 130 * bend], 36, GOLD, 32, lambda t: 1.1 - 0.85 * t)
    w.rod([X * x - UP * 540 + Z * 560 for x in np.linspace(-640, -300, 6)], 90, 26, 60, RUBY, normal=UP, fill=0.96)


def kiln(w):
    w.part = "flame"
    for k in range(34):
        d = at(-0.80 - 0.42 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        a = d * 1060
        s = np.cross(UP, W.unit(d * np.array([1, 0, 1])))
        if np.linalg.norm(a - (-X * 470 - UP * 560 + Z * 560)) < 330:
            continue
        h = 170 + 150 * ((k * 0.377) % 1)
        limb(w, [a, a + UP * h * 0.4 + s * 30, a + UP * h * 0.75 - s * 24, a + UP * h + s * 20], 46, GOLD if k % 3 else RUBY, 38, lambda t: 1.15 * math.sin(math.pi * (0.25 + 0.72 * t)))
    w.part = "eyehole"                                          # eleven times since supper
    m = at(0.16, math.pi / 2 - 0.62)
    place = on_wall(m, 1120, UP)
    for r, team, wide in ((30, RUBY, 56), (84, JADE, 46), (132, W.BLUE, 44), (182, GOLD, 48)):
        many = max(6, int(round(math.tau * r / 50)))
        for k in range(many):
            g = math.tau * (k + 0.5) / many
            q, n, _ = place(r * math.cos(g), r * math.sin(g))
            q2, _, _ = place((r + 9) * math.cos(g), (r + 9) * math.sin(g))
            w.plate(q - n * (0 if team != GOLD else 16) * -1, n, q2 - q, (math.tau * r / many * 0.90, 18 if team != GOLD else 40, wide), team)
    wall(w, team=lambda d: W.BLUE, hole=lambda d: d @ m > math.cos(0.19) or d[1] > 0.975, rows=44, wide=170)


def build(w):
    mug(w)
    shelves(w)
    kiln(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "thumb", "handle", "rim", "drip", "cone", "eyehole", "vase", "shelf", "flame", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1020 + X * 40 + UP * 40, UP * 10, UP, 120),
    "mug": eye(FACE * 990, UP * 30, UP, 92),
    "potter": eye(-X * 330 + Z * 820 + UP * 20, at(0.16, math.pi / 2 - 0.62) * 1120, UP, 78),
    "vases": eye(-X * 560 - Z * 330 + UP * 60, X * 260 - Z * 900 + UP * 60, UP, 108),
    "cones": eye(-X * 60 + Z * 980 - UP * 300, -X * 470 - UP * 420 + Z * 560, UP, 72),
    "back": eye(-Z * 660 + X * 60 + UP * 330, UP * 40, UP, 118),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Strata", "cytoplasm": ("Ash", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Lemur", "element": "Space", "count": 3},
    {"species": "Swallow", "element": "Mass", "count": 3},
]
HIVES = []
