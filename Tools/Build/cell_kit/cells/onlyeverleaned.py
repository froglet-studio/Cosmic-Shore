"""A cave of marble on a lake, that the water has rubbed into shape."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, angle, choose

KEY = "onlyeverleaned"
SEED = 2963
NAME = "It Only Ever Leaned on It"
DESCRIPTION = "The water has never done anything sudden. It would like that written down. It came up against the marble one morning, about six thousand years ago, and it leaned on it. It went away, and it came back, and it leaned on it again. That is all. It did not have a plan. But if you lean on a thing for long enough in the one place then it goes in, and here are all the places. There are pillars with waists. There are rooms like the inside of a shell. The marble had stripes in it that nobody knew about, blue ones and gold ones, and wherever it has gone in you can see them, all bent round like the grain in a spoon. In the afternoon the light comes up off the lake and wobbles on the roof. The core is a pebble. It came in to see what the noise was. It used to have corners."
ORIGIN = {
    "maker": "a lake with nothing else on",
    "today": "there is no such thing as a small push, if you have the time",
    "needs": "pillars with narrow waists all round the cave, joining a scooped roof to its own reflection, with bent stripes of colour running through all of it",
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

rng = np.random.default_rng(29)
POSTS = [(0.70, 800, 70), (1.12, 960, 96), (1.52, 760, 66), (1.98, 930, 104), (2.44, 780, 74), (2.88, 960, 90), (3.30, 770, 70), (3.74, 950, 100), (4.18, 780, 66), (4.62, 940, 98), (5.02, 760, 72), (5.55, 930, 92)]


def grain(p):
    """Like the grain in a spoon."""
    s = p[1] / 88 + 1.5 * math.sin(p[0] / 260 + 0.7) + 1.4 * math.sin(p[2] / 230 + 2.0) + 0.7 * math.sin((p[0] + p[1]) / 150)
    return (W.BLUE, JADE, W.BLUE, W.BLUE, GOLD, W.BLUE, RUBY, W.BLUE)[int(math.floor(s * 1.1)) % 8]


def posts(w):
    """There are pillars with waists."""
    w.part = "pillar"
    for f, r, waist in POSTS:
        o = Z * math.cos(f) + X * math.sin(f)
        side = np.cross(UP, o)
        end = math.sqrt(1120 ** 2 - r * r)
        rows = int(2 * end / 40)
        for j in range(rows):
            t = -1 + 2 * (j + 0.5) / rows
            big = waist * (1 + 2.3 * abs(t) ** 2.6)
            c = o * (r + 26 * math.sin(3 * t + f)) + side * 34 * math.sin(2.2 * t + 2 * f) + UP * t * end
            n = max(8, int(math.tau * big / 44))
            slope = 2.3 * 2.6 * waist * abs(t) ** 1.6 * np.sign(t) / end
            for k in range(n):
                g = math.tau * (k + 0.5 * (j % 2)) / n
                q = o * math.cos(g) + side * math.sin(g)
                scoop = 1 - 0.10 * math.sin(3 * g + 4 * t + f) ** 2
                p = c + q * big * scoop
                if np.linalg.norm(p) < 1140:
                    w.plate(p, W.unit(q - UP * slope), W.unit(np.cross(UP, q)), (39, 15, math.tau * big / n * 0.94), grain(p))


def vault(w):
    """Rooms like the inside of a shell."""
    w.part = "scoop"
    cups = choose(70, 0.30, lambda d: abs(d[1]) > 0.30, 900)
    for d in W.fibonacci(3300):
        if d @ Z > 0.80 or abs(d[1]) < 0.20:
            continue
        near = max(cups, key=lambda m: float(d @ m))
        a = angle(d, near)
        p = d * (1140 - 75 * min(1, (a / 0.20) ** 2))
        n = W.unit(d + (d - near * float(d @ near)) * 1.5)
        w.plate(p, n, W.unit(np.cross(n, UP) + 1e-6 * X), (56, 14, 68), grain(p))
    w.part = "light"                                            # it wobbles on the roof
    for j, z in enumerate(range(-900, 700, 100)):
        pts = [np.array([x, 0, z + 34 * math.sin(x / 70 + j)]) for x in range(-1000, 1001, 24)]
        pts = [p + UP * 0.86 * math.sqrt(max(0, 1130 ** 2 - p @ p)) for p in pts if p @ p < 760 ** 2]
        if len(pts) > 6:
            w.rod(pts, 9, 7, 46, JADE, normal=UP, fill=0.55)


def lake(w):
    w.part = "lake"
    for j, z in enumerate(range(-1050, 900, 62)):
        for x in range(-1100, 1101, 96):
            p = np.array([x + 48 * (j % 2), 9 * math.sin(x / 90 + j), z], float)
            if 610 < np.linalg.norm(p) < 1120 and (x // 96 + 2 * j) % 3 and not (z > 500 and abs(p[0]) < 420):
                w.plate(p, UP, X, (13, 7, 74), JADE)


def build(w):
    posts(w)
    lake(w)
    vault(w)
    w.part = "floor"                                            # it used to have corners
    lean = W.unit(UP + X * 0.35 + Z * 0.25)
    floor(w, lean, FLOOR, lambda d: (GOLD, JADE, RUBY, GOLD, RUBY, JADE)[int(math.floor((d @ lean) * 6 + 0.5 * math.sin(4 * d[0]) + 12)) % 6] if math.floor(((d @ lean) * 6 + 0.5 * math.sin(4 * d[0])) * 2) % 2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((0.55, -0.55)[k % 2], math.tau * (k + 0.25) / 24)
        w.sow(d * 1050, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pillar", "light")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vault", "membrane": "Sunkencity", "cytoplasm": ("Tomb", "streams"), "sky": "Colossi"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "Reed", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "MossBeard", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Kingfisher", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "WaterStrider", "element": "Space", "count": 4},
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Koi", "element": "Time", "count": 2},
]
HIVES = []
