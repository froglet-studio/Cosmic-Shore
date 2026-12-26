"""The top of a snooker table, from down among the balls, with the lamp on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, turned

KEY = "onlyeverhitfirst"
SEED = 2579
NAME = "Everybody I Meet Goes Down a Hole"
DESCRIPTION = "There is a great deal of chalk. The core is the white one. It is the only one that ever gets hit with the stick. All of the others get hit by it, and they do seem to hold it against it. It has said sorry to every one of them, by now. It has said sorry to the brown one nine hundred times. It does not choose. It goes where it is sent, and it goes with a click, and then somebody that it knows quite well is gone. And at the end there is only the black, and the black never says a word. It just looks at the pocket. They all come out again in a minute, in a row, as if nothing had happened. That is what makes it so hard. The stick has come down. It is very straight. It has gone back a little, and it has come forward, and it has gone back. It would help if one of them would just say that it is all right."
ORIGIN = {
    "maker": "two men who have not spoken since the interval",
    "today": "it is hard to be the one who starts it",
    "needs": "a green room with a lamp in a fringe over it, ten red balls in a triangle and the colours with worried faces, black pockets, and a long stick pointing at the core",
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

TOP = -452.0                                                    # the cloth
R = 84


def on_table(x, z, r=R):
    return np.array([float(x), TOP + r + 8, float(z)])


def ball_with_face(w, c, team, dark, look, mood=0.0, r=R):
    """They do seem to hold it against it."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, team, 27, 11, skip=lambda o: o @ f > 0.80)
    for i in range(-2, 3):                                      # the flat of its face
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                w.plate(c + f * r * 0.90 + s * 26 * i + u * 26 * j, f, u, (24.5, 9, 24.5), dark if (abs(i), j) == (1, 1) or (j == -1 and abs(i) < 2) else team)
    for e in (-1, 1):
        w.plate(c + f * r * 1.0 + s * 26 * e + u * 26, f, u, (12, 11, 14), W.BLUE)
        w.plate(c + f * r * 0.97 + s * 28 * e + u * 55, f, W.unit(s + u * e * mood), (9, 11, 38), dark)


REDS = [(470 + 150 * row * 0.55 + 86 * (2 * k - row) * 0.84, -90 - 150 * row * 0.84 + 86 * (2 * k - row) * 0.55) for row in range(4) for k in range(row + 1)]


def balls(w):
    """Somebody that it knows quite well."""
    w.part = "red"
    for x, z in REDS:
        if np.linalg.norm(on_table(x, z)) < 1060:
            c = on_table(x, z)
            ball_with_face(w, c, RUBY, GOLD, W.unit(np.array([0, 0, 900.0]) - c * 0.9), 0.4)
    w.part = "colour"
    for (x, z), team, dark, mood in (((-560, -60), GOLD, RUBY, 0.5), ((-830, -330), JADE, RUBY, -0.4), ((-520, -520), GOLD, JADE, 0.4), ((560, 420), JADE, RUBY, 0.5), ((-430, 440), GOLD, RUBY, -0.5)):
        c = on_table(x, z)
        ball_with_face(w, c, team, dark, W.unit(np.array([0, -100, 0.0]) + Z * 700 - c), mood)


def table(w):
    """There is a great deal of chalk."""
    w.part = "cloth"
    step = 74
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = i * step, j * step
            if math.hypot(x, z) > 965 or math.hypot(x, z) < 120 or min(math.hypot(x - a, z - b) for a, b, _ in POCKETS) < 138:
                continue
            w.plate(np.array([x, TOP - 8, z]), UP, X, (step * 0.93, 14, step * 0.93), W.BLUE if (i + 2 * j) % 11 else JADE)
    w.part = "cushion"
    n = 90
    for k in range(n):
        g = math.tau * (k + 0.5) / n
        d = X * math.cos(g) + Z * math.sin(g)
        if min(math.hypot(d[0] * 985 - a, d[2] * 985 - b) for a, b, _ in POCKETS) < 150 or d[2] > 0.80:
            continue
        w.plate(d * 975 + UP * (TOP + 22), d, np.cross(UP, d), (50, 34, math.tau * 975 / n * 0.95), JADE)
        w.plate(d * 1030 + UP * (TOP + 44), UP, np.cross(UP, d), (62, 22, math.tau * 1030 / n * 0.95), RUBY if k % 9 else GOLD)
    w.part = "pocket"
    for a, b, g in POCKETS:
        c = np.array([a, TOP, b])
        for j in range(4):
            w.ring(c - UP * (6 + 40 * j), UP, 118 - 13 * j, 34, 12, 20, GOLD if j == 0 else JADE, fill=0.9 if j == 0 else 0.5)


POCKETS = [(955 * math.cos(g), 955 * math.sin(g), g) for g in (-0.42, -1.27, -1.87, -2.72, 0.62, 2.52)]


def lamp(w):
    """With the lamp on."""
    w.part = "lamp"
    c = UP * 690 - Z * 120
    for k in range(3):
        o = c + X * 390 * (k - 1) - UP * (30 if k != 1 else 0)
        turned(w, o, UP, [(150, 40), (120, 90), (40, 158), (0, 176)], lambda t, a: JADE if int(a / math.tau * 12) % 2 else RUBY, 40, 44, 11)
        ball(w, o + UP * 44, 44, UP, GOLD, 24, 10)
        for i in range(24):                                     # the fringe
            g = math.tau * i / 24
            d = X * math.cos(g) + Z * math.sin(g)
            w.plate(o + d * 176 - UP * 32, d, UP, (17, 7, 46), GOLD)
        limb(w, [o + UP * 160, o * 1.0 + UP * 320], 7, JADE, 34)


def stick(w):
    """It has gone back a little, and it has come forward."""
    w.part = "stick"
    tip = np.array([330.0, 90.0, 480.0])
    way = W.unit(np.array([0.86, 0.20, 0.34]))
    limb(w, [tip, tip + way * 30], 21, JADE, 28)
    limb(w, [tip + way * 32, tip + way * 58], 24, W.BLUE, 26)
    limb(w, [tip + way * 62, tip + way * 560], 25, GOLD, 40, lambda t: 1.0 + 0.5 * t)
    w.part = "chalk"
    for i, (x, z) in enumerate(((-250, 640), (90, 560), (330, 700))):
        box(w, np.array([x, TOP + 26, z]), X, UP, Z, (44, 44, 44), JADE if i % 2 else RUBY)


def score(w):
    """Since the interval."""
    d = at(0.24, -math.pi / 2 - 0.86)
    s = np.cross(UP, d)
    w.part = "score"
    for i in range(-5, 6):
        for j in range(-3, 4):
            edge = abs(i) == 5 or abs(j) == 3
            mark = (i, j) in ((2, 1), (-3, -1))
            w.plate(d * (1050 if mark else 1068) + s * 52 * i + UP * 52 * j, d, UP, (49, 26 if edge else 12, 49), GOLD if edge else RUBY if mark else JADE if j else GOLD)


def white(w):
    """It would help if one of them would just say that it is all right."""
    f = W.unit(Z + UP * 0.02)
    w.part = "face"
    for e in (-1, 1):
        stare(w, f, UP, 0.32 * e, 0.10, ((22, RUBY, 38), (60, W.BLUE, 34), (86, GOLD, 18)))
        arc(w, f, UP, [(0.14 * e, 0.50), (0.32 * e, 0.45), (0.50 * e, 0.31)], 24, 18, RUBY)
    arc(w, f, UP, [(-0.22, -0.40), (-0.11, -0.33), (0.0, -0.39), (0.11, -0.33), (0.22, -0.40)], 24, 18, RUBY)


def build(w):
    white(w)
    stick(w)
    balls(w)
    lamp(w)
    score(w)
    table(w)
    wall(w, hole=lambda d: d[1] * 1130 < TOP + 90 or d @ Z > 0.78)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.3 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "stick", "red", "colour", "lamp", "score", "chalk", "pocket", "cushion")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Scales", "cytoplasm": ("Grain", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Spore", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
