"""A page out of a comic, at the best bit, from the inside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, near_line, picture, seen

KEY = "rightonthenose"
SEED = 2459
NAME = "And Then It Says Pow"
DESCRIPTION = "There is always a bit where he gets it on the nose. You turn over, and there it is, and it takes up the whole of the page. There are no words except for the one. It has got three letters, and the core is the O. All of it goes outwards. If you look very close there is nothing there but dots, red ones and blue ones, in rows, and the man who made it was paid by the page and had to have it in by five. The core never sees it coming. It would like to point out that it is on the good side, and that it was only standing there between a P and a W. But it does get the middle of the page, and people cut it out and pin it up. Nobody has ever pinned up a comma. Over the page everybody is quite all right again, with a small plaster. It is the word that has to stay here, all night, in the dark, being that loud."
ORIGIN = {
    "maker": "three colours of ink, and dots",
    "today": "everything here is going outwards, and has been since Thursday",
    "needs": "one great jagged star bursting out from behind the core, dots of ink in rows all round it, and the word POW standing out as big as houses with the core for its O",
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

ZOOM = 0.78                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def star(x, y, big=1.0):
    """How far inside the burst this is."""
    g = math.atan2(y * 1.25, x)
    k = (g / math.tau * 13) % 1
    edge = (1.28 + 0.62 * abs(2 * k - 1) ** 1.3 + 0.10 * math.sin(3 * g + 1)) * big
    return edge - math.hypot(x * 0.86, y * 1.15)


def ink(x, y):
    """All of it goes outwards."""
    s = star(x, y)
    g = math.atan2(y, x)
    if 0 < s < 0.10:
        return "line", W.BLUE, g + math.pi / 2
    if s >= 0.10:
        t = star(x, y, 0.70)
        if 0 < t < 0.09:
            return "line", W.BLUE, g + math.pi / 2
        return ("burst", RUBY, g) if t < 0 else ("inside", W.BLUE, g, (0.8, 1.0))
    return None


def dots(w):
    """The man was paid by the page."""
    S = 0.145
    w.part = "ink"
    for j in range(-22, 23):
        for i in range(-20, 21):
            x, y = (i + 0.5 * (j % 2)) * S, j * S * 0.87
            r = math.hypot(x, y)
            if r > 2.7 or star(x, y) > -0.05:
                continue
            p, one, right, up, look = here(x, y, 1060)
            if p @ Z > 0.8 * 1060:
                continue
            k = S * (0.23 + 0.10 * (r - 1.0)) * one
            team = JADE
            for e in (0, 1):
                a = W.unit(right * math.cos(0.785 * e) + up * math.sin(0.785 * e))
                if e == 0:
                    w.plate(p, look, a, (1.25 * k, 0.4 * k, 2.0 * k), team)
                    b = np.cross(look, a)
                    for f in (-1, 1):
                        w.plate(p + b * f * 0.82 * k, look, a, (0.36 * k, 0.4 * k, 1.25 * k), team)


P = (((-1.40, -0.66), (-1.40, 0.62)), ((-1.40, 0.62), (-1.02, 0.62), (-0.78, 0.44), (-0.78, 0.20), (-1.02, 0.02), (-1.40, 0.02)))
W_ = (((0.68, 0.66), (0.88, -0.60), (1.14, 0.26), (1.40, -0.60), (1.62, 0.66)),)


def letter(x, y):
    """How near this is to a P or a W."""
    return min(near_line(x, y, q) for q in (*P, *W_))


def word(w):
    """It has to stay here, all night, being that loud."""
    picture(w, lambda x, y: ("word", GOLD) if letter(x, y) < 0.105 else None, 0.0525, 955, 0.55, thick=0.05, zoom=ZOOM)
    picture(w, lambda x, y: ("shade", RUBY) if letter(x - 0.09, y + 0.09) < 0.105 else None, 0.0525, 1000, 0.55, zoom=ZOOM)


def the_o(w):
    """It never sees it coming."""
    s = -X
    w.part = "o"
    for r, team in ((0.0, W.BLUE), (0.15, W.BLUE), (0.29, W.BLUE), (0.43, W.BLUE), (0.57, RUBY), (0.71, GOLD), (0.85, GOLD), (0.99, GOLD), (1.13, GOLD), (1.27, RUBY)):
        many = max(1, int(math.tau * 474 * math.sin(r) / 58))
        for i in range(many):
            g = math.tau * i / many
            d = Z * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(Z, d) + s * 1e-6), (62, 16, math.tau * 474 * math.sin(r) / many * 0.94 if r else 60), team)


def stars(w):
    """And these go round, as they do."""
    w.part = "star"
    for k in range(7):
        g = math.tau * k / 7 + 0.2
        c = Z * (120 + 250 * math.sin(g)) - X * 640 * math.cos(g) + UP * (0 + 0 * k) + UP * (-250 + 60 * math.sin(2 * g))
        d = W.unit(eye_at - c)
        a0 = W.unit(np.cross(UP, d))
        b0 = np.cross(d, a0)
        for i in range(5):
            t = math.tau * i / 5 + math.pi / 2
            o = a0 * math.cos(t) + b0 * math.sin(t)
            w.plate(c + o * 27, d, o, (22, 12, 40), (GOLD, JADE)[k % 2])
        w.plate(c + d * 12, d, a0, (22, 10, 22), RUBY)


eye_at = Z * 1060


def build(w):
    the_o(w)
    word(w)
    stars(w)
    picture(w, ink, 0.080, near=0.50, far=2.3, zoom=ZOOM)
    dots(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "o", "word", "shade", "star", "line", "burst", "inside", "ink")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Comicpage", "cytoplasm": ("Barb", "clumps"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Thistle", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Kangaroo", "element": "Charge", "count": 4},
    {"species": "Horsefly", "element": "Space", "count": 4},
    {"species": "MantisShrimp", "element": "Mass", "count": 3},
]
HIVES = []
