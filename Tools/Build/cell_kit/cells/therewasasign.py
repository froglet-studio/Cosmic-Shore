"""A door that was painted this morning, with a thumb print on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, seen, stare

KEY = "therewasasign"
SEED = 2791
NAME = "There Was a Sign"
DESCRIPTION = "There was a sign. It was a perfectly clear sign. It said WET PAINT, and it was in capitals, and it had been underlined. He read it. He read it twice. And then he put out his thumb. Everybody does. You could write anything else on a sign, you could write that the bridge is out, and people will take your word for it. The core is the thumb. It is very sorry. It has got it all down one side. But have you seen it. It never knew that it could do that. There are sixty lines in it, and they go round, and round, and there is one place where a line comes in from the side and stops, and one where it turns into two. Nobody has ever had one the same. Not one, not in the whole of the world, not since there were thumbs. And it is there now, for as long as there is a door. The man with the brush has seen it. He has not said a word. He has put his own beside it."
ORIGIN = {
    "maker": "a wet door, and a man who could read",
    "today": "the one thing you did wrong may be the only thing with your name on it",
    "needs": "ridges winding round and round on a great smooth wall, forking, stopping and starting again, all round a guilty thumb with paint down one side, and drips",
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


def line(w, pts, wide, team, zoom=0.72, radius=1040.0, step=0.055, gap=0.9, thick=16):
    """A bent line in the picture round the way in: one long plate after another, each lying the way the line goes."""
    pts = [np.array([x, y, 0.0]) for x, y in pts]
    pts = W.resample(pts, step)
    for a, b in zip(pts, pts[1:]):
        m, d = (a + b) / 2, b - a
        if math.hypot(m[0], m[1]) * zoom < 0.52:
            continue
        p, one, right, up, look = seen(m[0], m[1], radius, zoom=zoom)
        if p[2] > 0.80 * radius:
            continue
        o = right * d[0] + up * d[1]
        w.plate(p, look, W.unit(o), (wide * one, thick, np.linalg.norm(o) * one * gap), team)

ZOOM = 0.72


def ridge(k, g):
    """They go round, and round."""
    r = 0.66 + 0.118 * (k + g / math.tau)
    down = max(0.0, -math.sin(g)) ** 3                          # and open out towards the bottom
    return r * math.cos(g) * (0.92 + 0.10 * down), r * math.sin(g) * (1.02 + 0.12 * max(0.0, math.sin(g)) - 0.10 * down) - 0.03


def printed(w):
    """Nobody has ever had one the same."""
    for k in range(-1, 11):
        n = 24
        for q in range(n):                                      # short runs, so that some stop, and some turn into two
            g0, g1 = math.tau * q / n, math.tau * (q + 1) / n
            odd = (k * 7 + q * 5 + k * q) % 23
            pts = [ridge(k, g0 + (g1 - g0) * t) for t in (0, 0.33, 0.66, 1)]
            if max(math.hypot(x / 1.52, y / 1.13) for x, y in pts) > 1.0:
                continue
            if odd == 0:                                        # it stops
                pts = pts[:2]
            w.part = "ridge"
            team = JADE if odd != 9 else RUBY
            line(w, pts, 0.062, team, ZOOM, step=0.085)
            if odd in (4, 9):                                   # and here it turns into two
                w.part = "fork"
                a, b = np.array(ridge(k, g0)), np.array(ridge(k + 0.5, g1))
                line(w, [tuple(a + (b - a) * t) for t in (0.25, 0.9)], 0.040, GOLD, ZOOM, step=0.085)


def door(w):
    """And now it is on the door for as long as there is a door."""
    w.part = "door"
    for i in range(-15, 16):
        for j in range(-11, 12):
            x, y = 0.145 * i, 0.145 * j
            edge = math.hypot(x / 1.60, y / 1.20)
            if edge < 1.0 or math.hypot(x, y) * ZOOM < 0.52:
                continue
            p, one, right, up, look = seen(x, y, 1075, zoom=ZOOM)
            if p[2] > 850:
                continue
            w.plate(p, look, W.unit(up), (0.137 * np.linalg.norm(right) * one, 16, 0.137 * np.linalg.norm(up) * one), W.BLUE)
    w.part = "drip"
    for i, x in enumerate((-1.45, -1.18, -0.70, 0.42, 0.98, 1.30, 1.62)):
        long = 0.20 + 0.10 * (i * 3 % 4)
        line(w, [(x, -0.92), (x, -0.92 - long)], 0.05, JADE, ZOOM, radius=1010, step=0.07)
        p = seen(x, -0.95 - long, 1000, zoom=ZOOM)[0]
        ball(w, p, 32, UP, JADE, 20, 9, tall=1.3)


def second(w):
    """He has put his own beside it."""
    w.part = "second"
    for k in range(5):
        n = 26
        for i in range(n):
            g0 = math.tau * i / n
            r = 0.055 + 0.052 * k
            if (i * 3 + k * 5) % 17 == 0:
                continue
            x, y = 1.42 + r * 0.8 * math.cos(g0), 0.70 + r * math.sin(g0)
            p, one, right, up, look = seen(x, y, 965, zoom=ZOOM)
            o = right * -math.sin(g0) * 0.8 + up * math.cos(g0)
            w.plate(p, look, W.unit(o), (0.030 * one, 14, math.tau * r / n * 0.9 * one * np.linalg.norm(o)), RUBY)


def thumb(w):
    """It has got it all down one side."""
    w.part = "nail"
    top = W.unit(UP * 0.86 + Z * 0.46)
    side = X
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) == 3 and abs(j) == 3:
                continue
            d = W.unit(top + side * 0.125 * i + np.cross(top, side) * 0.125 * j)
            w.plate(d * (474 - 3 * i * i), d, np.cross(d, side), (55, 14, 55), W.BLUE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.02, ((19, RUBY, 34), (54, W.BLUE, 32), (76, RUBY, 14)))
        arc(w, Z, UP, [(0.12 * e, 0.34), (0.32 * e, 0.32), (0.50 * e, 0.22)], 25, 20, RUBY)
    arc(w, Z, UP, [(-0.26, -0.44), (-0.13, -0.37), (0.0, -0.35), (0.13, -0.37), (0.26, -0.44)], 24, 18, RUBY)
    w.part = "paint"
    for i in range(6):
        x = 0.62 + 0.13 * i
        pts = [spot(Z, x, y, 474)[0] for y in np.linspace(0.62, -0.30 - 0.15 * ((i * 2) % 5), 6)]
        limb(w, pts, 25, JADE, 38)
        ball(w, pts[-1], 32, UP, JADE, 20, 9)


def sign(w):
    """And it had been underlined."""
    w.part = "sign"
    p, one, right, up, look = seen(-1.42, 0.66, 960, zoom=ZOOM)
    a, b = W.unit(right), W.unit(up)
    for i in range(-4, 5):
        for j in range(-2, 3):
            w.plate(p + a * 38 * i + b * 38 * j, look, b, (36, 13, 36), GOLD)
    w.part = "word"
    for i in range(-3, 4):
        w.plate(p + look * 14 + a * 38 * i + b * 38, look, b, (13, 9, 44), RUBY)
        w.plate(p + look * 14 + a * 38 * i + b * -12, look, W.unit(b + a * (0.5 if i % 2 else -0.5)), (13, 9, 40), RUBY)
    for k in range(2):
        for i in range(-3, 4):
            w.plate(p + look * 14 + a * 38 * i - b * (52 + 16 * k), look, a, (8, 9, 35), RUBY)


def build(w):
    thumb(w)
    sign(w)
    second(w)
    printed(w)
    door(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "nail", "paint", "sign", "word", "second", "fork", "ridge", "drip")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nest", "membrane": "Mudflat", "cytoplasm": ("Schoolroom", "even"), "sky": "Verylikeher"}
FLORA = [
    {"species": "MossBeard", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "ReindeerLichen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Chameleon", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Koala", "element": "Mass", "count": 3},
]
HIVES = []
