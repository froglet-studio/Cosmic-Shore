"""A fingerprint on the side of a glass, and the eye of the person who has found it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, limb, seen, turned

KEY = "woregloves"
SEED = 2609
NAME = "He Wore Gloves for Everything Else"
DESCRIPTION = "It was a very good job. He came in by the roof. He did the alarm, and he did the dog, who had a chop, and he did the safe in four minutes with his ear. He never touched a thing. He was so pleased with it that he had a glass of their milk, and he took his glove off, because you cannot enjoy a glass of milk in a glove. The core is the eye of the inspector. It is only as big as that through the glass. It has been looking at this for some time. It has gone all the way along that line, and round the middle, and out again, and there is a little scar just there, where he once had an argument with a tin of peaches. There is nobody else in the world who has this. The inspector thinks that it is one of the loveliest things that they have ever seen. It seems a pity to send him to prison. It says here that he washed up the plate."
ORIGIN = {
    "maker": "a glass of milk, and one minute without a glove on",
    "today": "everybody carries a maze about that is nobody else's",
    "needs": "a cave of ridges going round and round in a whorl, with forks and dead ends and one scar, and the core for a huge eye in the ring of a magnifying glass",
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

ZOOM = 0.80


def ridges(w):
    """There is nobody else in the world who has this."""
    rows = 25
    for n in range(rows):
        r0 = 0.74 + 0.094 * n
        many = int(math.tau * r0 / 0.082)
        cut = (n * 2.399) % math.tau                            # where one stops, or splits
        for i in range(many):
            g = math.tau * (i + 0.5) / many
            # taller than it is wide, a little turned, and flatter towards the bottom
            def there(g):
                s = r0 + 0.094 * (g / math.tau if n % 2 else 1 - g / math.tau)
                y = math.sin(g)
                x = s * math.cos(g) * (0.88 + 0.05 * n / rows) + 0.10 * math.sin(2.1 * y * s)
                y = s * y * (1.05 if y > 0 else 0.92 - 0.10 * n / rows)
                return x, y
            a, b = there(g - math.pi / many), there(g + math.pi / many)
            m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if math.hypot(*m) * ZOOM < 0.62 or math.hypot(*m) * ZOOM > 2.2:
                continue
            off = abs((g - cut + math.pi) % math.tau - math.pi) * r0
            if off < 0.06:
                continue
            scar = abs((m[0] - 0.95) * 0.80 + (m[1] - 0.52) * 0.60)
            along = (m[0] - 0.95) * -0.60 + (m[1] - 0.52) * 0.80
            if scar < 0.055 and abs(along) < 0.52:
                continue
            p, one, right, up, look = seen(*m, 1010 + 14 * math.sin(7 * g + n), zoom=ZOOM)
            if p[2] > 800:
                continue
            o = right * (b[0] - a[0]) + up * (b[1] - a[1])
            w.part = "ridge"
            team = (JADE, W.BLUE, W.BLUE, RUBY, W.BLUE, W.BLUE)[n % 6]
            w.plate(p, look, W.unit(o), (0.050 * one, 34, np.linalg.norm(o) * 0.96 * one), team)
            if off < 0.30 and n % 3 == 0:                       # a short one, that starts in the gap
                q, one, right, up, look = seen(m[0] * (1 + 0.047 / r0), m[1] * (1 + 0.047 / r0), 1010, zoom=ZOOM)
                w.plate(q, look, W.unit(o), (0.022 * one, 26, np.linalg.norm(o) * 0.9 * one), GOLD)


def scar(w):
    """An argument with a tin of peaches."""
    w.part = "scar"
    for i in range(13):
        t = (i - 6) / 6 * 0.47
        p, one, right, up, look = seen(0.95 - 0.60 * t, 0.52 + 0.80 * t, 985, zoom=ZOOM)
        w.plate(p, look, W.unit(right * -0.60 + up * 0.80), (0.045 * one, 18, 0.074 * one), GOLD)
        if i % 3 == 1:                                          # with the marks of the stitches
            w.plate(p + look * 22, look, W.unit(right * 0.80 + up * 0.60), (0.016 * one, 10, 0.17 * one), GOLD)


def glass(w):
    """It is only as big as that through the glass."""
    w.part = "rim"
    for k, (r, z) in enumerate(((535, 20), (566, 40), (566, 0))):
        w.ring(Z * z, Z, r, 34, 30, 60, (GOLD, RUBY, GOLD)[k], fill=0.95)
    way = W.unit(-X * 0.80 - UP * 0.60)
    w.part = "handle"
    limb(w, [way * 612 + Z * 20, way * 690 + Z * 20], 30, GOLD, 30)
    limb(w, [way * 700 + Z * 20, way * 1010 + Z * 20], 48, lambda k, n: RUBY if k % 4 else GOLD, 34, lambda t: 0.85 + 0.35 * math.sin(math.pi * t))


def looking(w):
    """It has been looking at this for some time."""
    w.part = "eye"
    for k, (a, team) in enumerate(((0.05, RUBY), (0.13, RUBY), (0.21, RUBY), (0.30, JADE), (0.39, GOLD), (0.48, JADE), (0.57, GOLD), (0.66, RUBY))):
        n = max(6, int(math.tau * math.sin(a) * 474 / 34))
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = X * math.cos(g) + UP * math.sin(g)
            d = Z * math.cos(a) + o * math.sin(a)
            shine = a < 0.36 and abs(g - 2.2) < 0.55 and k == 2
            w.plate(d * 474, d, W.unit(o * math.cos(a) - Z * math.sin(a)), (math.tau * math.sin(a) * 474 / n * 0.92, 18, 38), W.BLUE if shine else team)
    w.part = "lid"
    for e in (-1, 1):
        for i in range(25):
            x = -1.02 + 2.04 * i / 24
            y = e * (0.86 if e > 0 else 0.80) * math.cos(x * 1.45)
            p, d = spot(Z, x, y, 486)
            w.plate(p, d, W.unit(np.cross(UP, d) - UP * e * 1.1 * math.sin(x * 1.45)), (40, 26, 44), RUBY)
            if i % 2 == 0 and 2 < i < 22:
                o = W.unit(d + UP * e * 0.55 + np.cross(UP, d) * x * 0.3)
                w.plate(p + o * 44, np.cross(o, W.unit(np.cross(UP, o))), o, (11, 11, 58), RUBY)
    for k in range(7):                                          # it has been a long night
        g = (0.25, -0.2, 0.05, 2.9, 3.3, 3.12, -2.75)[k]
        pts = [W.unit(Z * math.cos(r) + (X * math.cos(g + 0.10 * math.sin(9 * r)) + UP * math.sin(g + 0.10 * math.sin(9 * r))) * math.sin(r)) * 468 for r in np.linspace(0.80, 1.15, 6)]
        w.rod(pts, 9, 12, 28, RUBY, normal=lambda q: W.unit(q), fill=0.9)


def build(w):
    looking(w)
    glass(w)
    scar(w)
    ridges(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None if d @ Z > 0.35 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "lid", "rim", "handle", "scar")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Knitting", "cytoplasm": ("Toasting", "layers"), "sky": "Drifters"}
FLORA = [
    {"species": "PixieCup", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "ReindeerLichen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "LanternCap", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Raccoon", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
