"""A cave with ferns pressed into the rock that were never alive."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll

KEY = "notafern"
SEED = 2339
NAME = "It Is Not a Fern"
DESCRIPTION = "People find these and they are so pleased. They wrap them in a handkerchief and take them to somebody. They say that it is a fern, and it must be ever so old. Look, you can see all the fronds. And the somebody looks at it, and is kind, and says that it is not a fern. It is metal. Some water got into a crack, with a bit of metal in it, and it crept, and where it crept the metal stayed. It had to go one way or another. So it forked. Then each of the forks did. There is only one good way to get into every corner of a place, starting from a line, and a fern found it, and frost, and rivers, and lightning, and your own insides, and none of them had met. The core has got it as well. It has been told about it. It says that it knows it is not a fern, and that it is a fern to him."
ORIGIN = {
    "maker": "dirty water in a crack",
    "today": "things that have never met will do a thing the same way, if it is the best way",
    "needs": "branching sprays that grow in from cracks all round the wall, forking finer and finer, in a wall of pale stone",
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


COLS, START = 96, -1.80


def grow(w):
    """Then each of the forks did."""
    rng = np.random.default_rng(SEED)
    taken = {}

    def free(p, own):
        cx, cy = int(p[0] // 2), int(p[1] // 2)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for q, who in taken.get(((cx + i) % (COLS // 2), cy + j), ()):
                    dx = (q[0] - p[0] + COLS / 2) % COLS - COLS / 2
                    if who not in own and math.hypot(dx, q[1] - p[1]) < 1.15:
                        return False
        return True

    todo, name = [], 0
    for k, (y, sign, team) in enumerate(((2.0, 1, JADE), (20.0, -1, RUBY), (20.6, 1, GOLD), (41.0, -1, JADE))):
        for i in range(10):                                     # all along the crack
            x = (i + 0.5 * (k % 2)) * COLS / 10 + rng.uniform(-1.5, 1.5)
            name += 1
            todo.append((0, np.array([x, y]), math.pi / 2 * sign + rng.normal(0, 0.12), 12.0, team, (name,), 1.0))
    while todo:
        todo.sort(key=lambda t: t[0])
        age, p, g, left, team, own, thick = todo.pop(0)
        side = 1
        for n in range(int(left)):
            q = p + np.array([math.cos(g), math.sin(g)])
            if not 0 < q[1] < 43 or not free(q, own):
                break
            taken.setdefault((int(q[0] % COLS // 2), int(q[1] // 2)), []).append((q, own[-1]))
            d, a, up = roll(*((p + q) / 2), COLS, START)
            if d @ Z < 0.78:
                s = np.cross(up, d)
                one = 1030 * math.sin(a) * math.tau / COLS
                w.part = "frond"
                w.plate(d * 1030, d, s * math.cos(g) + up * math.sin(g), (0.66 * thick * one, 0.5 * thick * one, 1.0 * one), team)
            p = q
            g += rng.normal(0, 0.05)
            if n >= 1 and left - n > 2.5 and thick > 0.4:
                name += 1
                todo.append((age + n + 1, p, g + side * 0.95, (left - n) * 0.62, team, own + (name,), thick * 0.72))
                side = -side
    w.part = "crack"
    for y in (2.0, 20.3, 41.0):
        for i in range(COLS):
            d, a, up = roll(i + 0.5, y + 0.5 * math.sin(i * 0.7) + 0.3 * math.sin(i * 1.9), COLS, START)
            if d @ Z > 0.78:
                continue
            one = 1040 * math.sin(a) * math.tau / COLS
            w.plate(d * 1050, d, np.cross(up, d), (0.5 * one, 0.4 * one, 0.97 * one), W.BLUE)


def slab(w):
    """Pale stone behind it."""
    w.part = "slab"
    for j in range(8):
        for i in range(16):
            d, a, up = roll((i + 0.5 * (j % 2) + 0.5) * 6, (j + 0.5) * 6, COLS, START)
            if d @ Z > 0.80:
                continue
            one = 1130 * math.sin(a) * math.tau / COLS
            w.plate(d * 1130, d, up, (5.7 * one, 14, 5.6 * one), W.BLUE)


def keepsake(w):
    """It is a fern to him."""
    w.part = "leaf"
    f = W.unit(Z + UP * 0.05)
    s = np.cross(UP, f)
    put = lambda x, y: W.unit((f * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))   # noqa: E731
    def stem(a, b, wide, team):
        n = max(1, int(np.linalg.norm(put(*a) - put(*b)) * 474 / 34))
        for i in range(n):
            p, q = (put(*(np.array(a) + (np.array(b) - np.array(a)) * t)) for t in (i / n, (i + 1) / n))
            d = W.unit(p + q)
            w.plate(d * 474, d, W.unit(q - p), (wide, 16, np.linalg.norm(q - p) * 474 * 1.0), team)
    stem((0, -1.0), (0, 1.05), 24, JADE)
    for i in range(12):
        y = -0.85 + 0.155 * i
        for e in (-1, 1):
            long = 0.86 * math.sin(math.pi * (i + 1.2) / 13.5)
            tip = (long * e, y + 0.42 * long)
            stem((0.03 * e, y), tip, 15, JADE)
            for k in range(1, int(long / 0.13)):
                t = k * 0.13 / long
                b = (tip[0] * t, y + 0.42 * long * t)
                stem(b, (b[0] + 0.03 * e, b[1] + 0.085), 9, RUBY)


def build(w):
    keepsake(w)
    grow(w)
    slab(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.1 else JADE if d @ X > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leaf", "frond", "crack", "slab")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Croziers", "membrane": "Fangs", "cytoplasm": ("Sprig", "clumps"), "sky": "Notyetthought"}
FLORA = [
    {"species": "DesertRose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "MapLichen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Snowflake", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.05},
]
FAUNA = [
    {"species": "Trilobite", "element": "Mass", "count": 2},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
