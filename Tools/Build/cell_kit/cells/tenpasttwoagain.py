"""A sundial that somebody has put in a cave, so as to keep the weather off it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, seen, stare, turned

KEY = "tenpasttwoagain"
SEED = 2551
NAME = "It Is Always Ten Past Two in Here"
DESCRIPTION = "They found it in a field. It was a very good one, and it had moss on it, and people were worried about the rain. So they brought it in here, where it is dry. They put a rail round it, and a little card, and one lamp. The core is the sundial. It has been right about everything for two thousand years. It told a Roman that he was late. It has never once been fast, and it has never been wound, and all it ever asked for was a sunny day. The lamp is over there on a hook. It does not go up and it does not come down. It is ten past two. It was ten past two when they put it in, and it will be ten past two at Christmas. A lady came last week and looked at it, and looked at her watch, and it was ten past two. It was the best moment that it has had in here. She said that it still works."
ORIGIN = {
    "maker": "some kind people who were worried about the rain",
    "today": "a thing that is wrong all day long is still right for one minute of it",
    "needs": "a great stone dial with twelve Roman numbers round the wall, the core for its worried face with a fin for a nose, one lamp on a hook, and one long shadow that never moves",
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

STROKES = {"I": [((0, -1), (0, 1))], "V": [((-0.5, 1), (0, -1)), ((0, -1), (0.5, 1))], "X": [((-0.5, 1), (0.5, -1)), ((0.5, 1), (-0.5, -1))]}
WIDE = {"I": 0.66, "V": 1.30, "X": 1.30}
NUMBERS = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
ZOOM = 0.50
LAMP = math.pi / 2 - math.tau * 8.17 / 12                       # where they hung it, and the shadow is on the other side
SHADE = LAMP + math.pi


def go(r, g, radius=1000.0):
    return seen(r * math.cos(g), r * math.sin(g), radius, zoom=ZOOM)


def bar(w, a, b, wide, team, radius=1000.0, thick=18):
    """One cut in the stone, from one place in the picture to another."""
    long = math.dist(a, b)
    n = max(1, round(long / 0.14))
    for i in range(n):
        t = (i + 0.5) / n
        p, one, right, up, look = seen(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, radius, zoom=ZOOM)
        o = right * (b[0] - a[0]) / long + up * (b[1] - a[1]) / long
        w.plate(p, look, W.unit(o), (wide * one, thick, long / n * 0.93 * np.linalg.norm(o) * one), team)


def numbers(w):
    """It told a Roman that he was late."""
    w.part = "number"
    for h, word in enumerate(NUMBERS):
        g = math.pi / 2 - math.tau * h / 12
        full = sum(WIDE[c] for c in word)
        x = -full / 2
        for c in word:
            m = x + WIDE[c] / 2
            x += WIDE[c]
            for lift, (a, b) in enumerate(STROKES[c]):
                ends = []
                for q in (a, b):
                    along, away = (m + q[0]) * 0.150, 1.215 + 0.135 * q[1]
                    ends.append((away * math.cos(g) + along * math.sin(g), away * math.sin(g) - along * math.cos(g)))
                bar(w, *ends, 0.052, GOLD if h != 2 else JADE, 990 - 24 * lift)
        bar(w, (1.40 * math.cos(g), 1.40 * math.sin(g)), (1.52 * math.cos(g), 1.52 * math.sin(g)), 0.06, GOLD, 985)
        for k in range(1, 4):
            q = g - math.tau * k / 48
            bar(w, (1.44 * math.cos(q), 1.44 * math.sin(q)), (1.52 * math.cos(q), 1.52 * math.sin(q)), 0.026, GOLD, 985)


def stone(w):
    """It was a very good one, and it had moss on it."""
    for k in range(14):
        r = 1.02 + 0.105 * k
        n = int(math.tau * r / 0.16)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            off = abs((g - SHADE + math.pi) % math.tau - math.pi) * r
            p, one, right, up, look = go(r, g, 1040)
            if p[2] > 820:
                continue
            o = -right * math.sin(g) + up * math.cos(g)
            dark = off < 0.30 - 0.16 * (r - 1.02) and r < 2.1
            moss = math.sin(5.1 * g + 2 * r) + math.sin(3.3 * g - 5 * r) > 1.78
            edge = k in (0, 1, 12, 13)
            w.part = "shadow" if dark else "stone"
            w.plate(p, look, W.unit(o), (0.099 * one, 20 if edge else 12, math.tau * r / n * 0.93 * one), RUBY if dark else JADE if moss or k in (0, 13) else W.BLUE)


def lamp(w):
    """It does not go up and it does not come down."""
    c = go(1.75, LAMP, 1000)[0] * 0.72 + np.array([0, 0, 420.0])
    p, f, u, s = loose(c, UP, W.unit(-c))
    w.part = "lamp"
    aim = W.unit(-c * 0.8 + UP * 0.25)
    turned(w, c - aim * 60, aim, [(0, 14), (18, 40), (66, 78), (76, 80)], lambda t, a: JADE, 24, 26, 9)
    ball(w, c + aim * 22, 34, aim, GOLD, 18, 9)
    for k in range(10):
        a, b = W.tangent_pair(aim)
        o = a * math.cos(math.tau * k / 10) + b * math.sin(math.tau * k / 10)
        d = W.unit(aim + o * 0.55)
        w.plate(c + aim * 40 + d * 95, np.cross(d, o), d, (9, 8, 44), GOLD)
        w.plate(c + aim * 40 + d * 160, np.cross(d, o), d, (7, 7, 26), GOLD)
    limb(w, [c - aim * 60, c - aim * 100 + UP * 60, c - aim * 60 + UP * 200, c * 1.25 + UP * 420], 6, JADE, 30)


def dial(w):
    """It has been right about everything."""
    q = lambda x, y: spot(Z, x, y, 474)                          # noqa: E731
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.36 * e, 0.20, ((20, RUBY, 36), (56, W.BLUE, 34), (82, GOLD, 18)))
        arc(w, Z, UP, [(0.18 * e, 0.53), (0.36 * e, 0.50), (0.54 * e, 0.38)], 24, 18, RUBY)
    arc(w, Z, UP, [(-0.24, -0.50), (0.0, -0.40), (0.24, -0.50)], 26, 18, RUBY)
    w.part = "fin"                                              # the part that does the work
    g = LAMP
    for i in range(9):
        t = i / 8
        y = 0.02 + 0.30 - 0.58 * t
        for j in range(1 + int(4 * t)):
            w.plate(UP * (440 * math.sin(y)) + Z * (440 * math.cos(y) + 26 + 40 * j), X, UP, (38, 20, 29), GOLD)
    w.part = "rail"
    for k in range(40):
        a0, a1 = math.tau * k / 40, math.tau * (k + 1) / 40
        a, b = ((X * math.cos(a) + Z * math.sin(a)) * 640 - UP * 560 for a in (a0, a1))
        w.plate((a + b) / 2, UP, W.unit(b - a), (14, 14, np.linalg.norm(b - a) * 0.95), JADE)
        if k % 4 == 0:
            for j in range(4):
                w.plate(a - UP * (28 + 44 * j), W.unit(np.cross(UP, a)), UP, (13, 13, 41), JADE)


def build(w):
    dial(w)
    lamp(w)
    numbers(w)
    stone(w)
    wall(w, hole=lambda d: d @ Z > 0.72 or -d @ Z > 0.0)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0.1 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "fin", "lamp", "rail", "number", "shadow")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Strata", "cytoplasm": ("Leaf", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "MapLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Grasshopper", "element": "Mass", "count": 3},
]
HIVES = []
