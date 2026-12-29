"""The inside of a set of bagpipes, half way through the slow one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, stare, turned

KEY = "meanttosound"
SEED = 1249
NAME = "It Is Meant to Sound Like That"
DESCRIPTION = "The inside of a set of bagpipes, half way through the slow one. It is all tartan in here. The core is the breath. It was blown in a moment ago by a large man with a red face, and it is holding on to itself with both cheeks. The notes are waiting in a line for the three big pipes, in no hurry, humming. They only know the one note between them, but they have agreed never to stop. Somebody ought to tell the people outside that it is meant to sound like that. Now the wall has begun to lean in on one side. That will be the elbow."
ORIGIN = {
    "maker": "a sheep, a carpenter and a wet afternoon",
    "today": "a cell keeps what it needs under a little pressure, behind a wall that is always being leaned on",
    "needs": "a checked wall, three great pipes to leave by, and one side of the world coming in",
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
ELBOW = W.unit(X * 0.95 - UP * 0.12 + Z * 0.12)
PIPES = [at(0.80, math.pi / 2 + x) for x in (-0.95, 0.0, 0.95)]
BLOW = W.unit(-X * 0.9 + UP * 0.1 + Z * 0.35)
CHANT = W.unit(-UP * 0.62 + Z * 0.75 - X * 0.45)


def breath(w):
    """Holding on to itself with both cheeks."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.27, [(20, RUBY, 34), (56, W.BLUE, 32), (88, RUBY, 24)])
        arc(w, FACE, UP, [(e * 0.10, 0.60), (e * 0.26, 0.66), (e * 0.46, 0.55)], 34, 30, JADE, lift=500)
    w.part = "cheek"
    for e in (-1, 1):
        ball(w, spot(FACE, 0.54 * e, -0.27, 470)[0], 150, UP, RUBY, 42, 16, skip=lambda o: o @ FACE < -0.3)
    w.part = "mouth"
    c, m = spot(FACE, 0, -0.30, 520)
    w.ring(c, m, 34, 34, 30, 11, JADE, fill=0.93)
    w.part = "hair"                                             # it came in rather fast
    for k in range(13):
        x = 0.20 * (k - 6)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) + FACE * 0.30 * (1 if k % 2 else -0.5))
        pts = [a * (470 + 62 * t) + side * 40 * math.sin(1.4 * t + k) * t * 0.6 + X * 24 * t * t for t in np.linspace(0, 3.0 + 0.8 * (k % 3), 8)]
        limb(w, pts, 32, JADE, 40, lambda t: 1.15 - 0.8 * t)


def pipes(w):
    """Three to hum with, one to blow in and one for the tune."""
    for k, d in enumerate(PIPES):
        w.part = "pipe"
        turned(w, d * 800, d, [(0, 176), (26, 190), (70, 182), (90, 132), (200, 122), (226, 150), (262, 150), (290, 118), (346, 118)],
               lambda t, f, k=k: GOLD if t < 0.32 or 0.62 < t < 0.80 else (JADE if k % 2 else RUBY), course=36, pane=44, thick=15)
    w.part = "blowpipe"
    turned(w, BLOW * 860, BLOW, [(0, 96), (24, 104), (60, 74), (300, 66)], lambda t, f: GOLD if t < 0.35 else JADE, course=34, pane=36, thick=13)
    w.part = "chanter"
    turned(w, CHANT * 800, CHANT, [(0, 74), (30, 104), (60, 70), (330, 88)], lambda t, f: GOLD if t < 0.32 else RUBY, course=34, pane=36, thick=13)


def note(w, c, look, team, pair, size):
    """Humming."""
    u, s = UP, np.cross(UP, look)
    heads = (0, 1) if pair else (0,)
    for h in heads:
        q = c + s * 150 * size * (h - 0.5 * pair)
        ball(w, q, 58 * size, UP, team, 28 * size, 14)
        w.rod([q + s * 50 * size, q + s * 50 * size + u * 230 * size], 22 * size, 22 * size, 46, team, normal=look, fill=0.94)
        for e in (-1, 1):
            w.plate(q + look * 64 * size + s * 21 * e * size + u * 10 * size, look, u, (17 * size, 12, 24 * size), W.BLUE)
        w.plate(q + look * 64 * size - u * 22 * size, look, u, (26 * size, 12, 10 * size), W.BLUE)
    if pair:
        a = c + s * (50 - 75) * size + u * 238 * size
        w.rod([a, a + s * 150 * size], 44 * size, 24 * size, 40, team, normal=look, fill=0.94)
    else:
        a = c + s * 50 * size + u * 226 * size
        w.rod([a, a + s * 60 * size - u * 40 * size, a + s * 74 * size - u * 110 * size], 34 * size, 20 * size, 34, team, normal=look, fill=0.94)


def tartan(a, k, many):
    """By rows and columns, and the columns must meet from row to row."""
    row = {0: RUBY, 1: RUBY, 5: JADE}.get(a % 9)
    col = {0: RUBY, many // 2: JADE}.get(k) or (RUBY if k == 1 and many > 5 else None)
    return GOLD if row and col else row or col or W.BLUE


def bag(w):
    w.part = "wall"
    dent = ELBOW * 1330
    rows = 54
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        many = max(2, int(round(math.tau * math.cos(la) * WALL / 840)))
        n = 10 * many
        for b in range(n):
            d = at(la, math.tau * (b + 0.5) / n)
            if any(d @ p > math.cos(0.15) for p in PIPES) or d @ BLOW > math.cos(0.075) or d @ CHANT > math.cos(0.085):
                continue
            r, m = WALL, d
            h = float(d @ dent)
            under = h * h - (1330 ** 2 - 430 ** 2)
            if under > 0 and h - math.sqrt(under) < WALL:       # the elbow has got as far as this
                r = h - math.sqrt(under)
                m = W.unit(d * r - dent)
            t = W.unit(np.cross(UP, d))
            t = W.unit(t - m * float(t @ m))
            w.plate(d * (r + 12), m, t, (math.pi * r / rows * 0.95, 13, math.tau * math.cos(la) * r / n * 0.96), tartan(a, b % many, many))


def build(w):
    breath(w)
    pipes(w)
    w.part = "note"
    for k in range(9):
        lo = math.pi / 2 + 0.62 + (math.tau - 2.3) * k / 8
        d = at(0.16 + 0.13 * math.sin(k * 1.9), lo)
        if d @ ELBOW > 0.86:
            continue
        note(w, d * 840, W.unit(-d * np.array([1, 0, 1])), (GOLD, JADE, RUBY)[k % 3], k % 2, 1.15)
    bag(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else (JADE if d[1] > 0.2 else GOLD))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.45, -0.85)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "cheek", "hair", "pipe", "blowpipe", "chanter", "note", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 960 - X * 90 + UP * 20, UP * 60, UP, 118),
    "breath": eye(FACE * 1000, UP * 40, UP, 92),
    "pipes": eye(Z * 1010 - UP * 120, UP * 700 + Z * 300, UP, 96),
    "notes": eye(-X * 480 + Z * 620 - UP * 300, -X * 560 - Z * 800 + UP * 160, UP, 108),
    "elbow": eye(X * 260 - Z * 640 - UP * 420, X * 860 + Z * 160, UP, 104),
    "back": eye(-Z * 700 - UP * 560, UP * 160, UP, 116),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Score", "cytoplasm": ("Fanfare", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Jerboa", "element": "Charge", "count": 4},
    {"species": "Stag", "element": "Space", "count": 4},
    {"species": "Kestrel", "element": "Mass", "count": 3},
]
HIVES = []
