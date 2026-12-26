"""A map of some railways that are under a town, with a good deal of the town left out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, near_line, picture, seen, stare

KEY = "changeinthemiddle"
SEED = 2503
NAME = "Change in the Middle"
DESCRIPTION = "It is not a picture of where things are. A man at the office worked that out, at home, in the evenings. He saw that when you are down there in the dark you do not care where you are. You only want to know what comes next, and where to get off. So he let go of the hills, and he straightened out the river, and he made every corner the same corner. They told him that nobody would understand it. Now people live by it. They think that the town is that shape. They will go down two flights of stairs, and change, and wait for nine minutes, to get to a place that they could have hit with an apple. The core is where all of the lines cross. Everybody goes through it, and nobody has ever been to it. It has a tie on. It says mind the gap. It would love it if just once somebody were to come up the stairs, and look round, and say that this is nice."
ORIGIN = {
    "maker": "a man with a ruler, in the evenings",
    "today": "a map can be true by leaving things out",
    "needs": "coloured railway lines with neat corners running all over the wall between white rings, and every one of them goes through the core",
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

C = 0.40
ROUTES = (
    (GOLD, ((-2.3, 0.10), (-0.4, 0.10)), ((0.4, -0.10), (0.92, -0.10), (1.28, 0.26), (2.3, 0.26))),
    (RUBY, ((-2.3, -0.80), (-1.30, -0.80), (-0.68, -0.18), (-0.4, -0.18)), ((0.34, 0.22), (0.74, 0.22), (1.08, 0.56), (1.08, 1.30), (1.60, 1.82))),
    (JADE, ((-0.12, 0.4), (-0.12, 0.62), (-0.42, 0.92), (-0.42, 1.9)), ((0.10, -0.4), (0.10, -0.58), (0.52, -1.0), (0.52, -1.9))),
    (JADE, ((-1.9, 1.5), (-1.12, 0.72), (-1.12, -0.40), (-0.84, -0.68), (0.80, -0.68), (1.14, -0.34), (1.14, 0.0), (1.70, -0.56), (2.2, -0.56))),
    (GOLD, ((-1.70, -1.55), (-0.88, -0.90), (-0.88, 0.30), (-0.62, 0.56), (0.70, 0.56), (0.96, 0.30), (0.96, -0.90), (1.62, -1.56))),
    (RUBY, ((-2.2, 0.48), (-1.42, 0.48), (-0.90, 1.0), (0.80, 1.0), (1.42, 0.38), (1.42, -1.2), (1.9, -1.68))),
)
RIVER = tuple((x, -0.42 - 0.10 * math.sin(2.6 * x + 0.6)) for x in np.linspace(-2.3, 2.3, 24))


def lines(w):
    """He made every corner the same corner."""
    stops = []
    for n, (team, *ways) in enumerate(ROUTES):
        for way in ways:
            w.part = "line"
            for a, b in zip(way, way[1:]):
                a, b = np.array(a, float), np.array(b, float)
                long = np.linalg.norm(b - a)
                g = (b - a) / long
                many = max(1, round(long / 0.085))
                for i in range(many):
                    q = a + (b - a) * (i + 0.5) / many
                    if not 0.52 < math.hypot(*q) < 2.35:
                        continue
                    p, one, right, up, look = seen(q[0], q[1], 1000 - 7 * n)
                    if p @ Z > 0.8 * 1000:
                        continue
                    o = right * g[0] + up * g[1]
                    w.plate(p, look, W.unit(o), (0.050 * one, 9, long / many * 0.96 * np.linalg.norm(o) * one), team)
                    if i % 4 == 2 and long > 0.3:
                        stops.append((q, g, team, n))
    w.part = "stop"
    for m, (q, g, team, n) in enumerate(stops):
        t = np.array([-g[1], g[0]]) * (1 if m % 3 else -1)
        p, one, right, up, look = seen(*(q + t * 0.055), 985 - 7 * n)
        o = right * t[0] + up * t[1]
        w.plate(p, look, W.unit(o), (0.024 * one, 10, 0.055 * one), team)
        for k in range(2 + m % 3):                              # a name, too small to read
            e = q + t * 0.12 + np.array([1, 0]) * 0.034 * (k - 0.8)
            p, one, right, up, look = seen(*e, 985 - 7 * n)
            w.plate(p, look, W.unit(up), (0.022 * one, 6, 0.034 * one), W.BLUE)


def changes(w):
    """Get off here."""
    w.part = "change"
    for x, y in ((-1.12, 0.10), (-0.88, 0.10), (0.96, -0.10), (1.14, 0.12), (-0.86, -0.36), (0.96, 0.44), (-0.60, -0.68), (0.20, -0.68), (0.66, 0.56), (-0.42, 1.0), (1.08, 0.72), (1.42, 0.26), (-1.12, 0.78), (-0.16, 0.56)):
        p, one, right, up, look = seen(x, y, 945)
        w.ring(p, look, 0.050 * one, 12, 0.030 * one, 14, RUBY, fill=0.97)
        w.ring(p, look, 0.020 * one, 6, 0.026 * one, 12, W.BLUE, fill=0.95)


def paper(x, y):
    """He straightened out the river."""
    if near_line(x, y, RIVER) < 0.055:
        return "river", W.BLUE, 0.0, (1.0, 1.0)
    i, j = round(x / 0.075), round(y / 0.075)
    if i % 8 == 0 or j % 8 == 0:                                # and folded it up to go in a pocket
        return "fold", W.BLUE, 0.0, (0.22, 0.8) if j % 8 == 0 else (0.8, 0.22)
    return None


def middle(w):
    """It has a tie on. It says mind the gap."""
    f, s = Z, -X
    w.part = "core"
    for r, team in ((0.92, GOLD), (1.05, GOLD), (1.18, RUBY)):
        many = int(math.tau * 474 * math.sin(r) / 56)
        for i in range(many):
            g = math.tau * i / many
            d = f * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(f, d)), (54, 15, math.tau * 474 * math.sin(r) / many * 0.94), team)
    for e in (-1, 1):
        stare(w, f, UP, 0.30 * e, 0.20, ((22, RUBY, 42), (60, W.BLUE, 32), (84, RUBY, 18)))
        arc(w, f, UP, [(0.14 * e, 0.44), (0.30 * e, 0.50), (0.46 * e, 0.44)], 20, 16, RUBY)
    arc(w, f, UP, [(-0.20, -0.14), (0.0, -0.18), (0.20, -0.14)], 24, 16, RUBY)
    for k, wide in enumerate((44, 34, 42, 52, 60, 40)):         # the tie
        d = W.unit(f - UP * (0.40 + 0.085 * k))
        w.plate(d * 484, d, W.unit(UP - d * (UP @ d)), (wide, 16, 36), (RUBY, JADE)[k % 2])


def trains(w):
    """Nine minutes."""
    w.part = "train"
    for k in range(4):
        lo = math.pi / 2 + (1.15, 2.2, -1.15, -2.2)[k]
        for m in range(4):
            d = at((-0.30, 0.25, 0.20, -0.25)[k], lo + 0.155 * m)
            t = W.unit(np.cross(UP, d))
            c = d * 800
            team = (GOLD, JADE, RUBY, GOLD)[k]
            for i in range(-1, 2):
                for h in (-1, 0, 1):
                    w.plate(c + t * i * 36 + UP * h * 26 - d * 28, d, t, (24, 9, 33), W.BLUE if h == 0 else team)
                    w.plate(c + t * i * 36 + UP * h * 26 + d * 28, d, t, (24, 9, 33), W.BLUE if h == 0 else team)
                w.plate(c + t * i * 36 + UP * 44, UP, t, (54, 9, 33), team)


def build(w):
    middle(w)
    trains(w)
    changes(w)
    lines(w)
    picture(w, paper, 0.075, radius=1062)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "core", "train", "change", "line", "stop", "river", "fold")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Columns", "cytoplasm": ("Splinter", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "RootCurtain", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.3},
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "MapLichen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "StarMole", "element": "Space", "count": 3},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
