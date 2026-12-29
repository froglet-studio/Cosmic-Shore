"""A tin mine that goes out a long way under the bottom of the sea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thatisthesea"
SEED = 3433
NAME = "That Is the Sea, That Noise"
DESCRIPTION = "You go down the cliff on a ladder, and then you go down a hundred more, and then you walk out under the sea. It takes an hour before you start work, and nobody pays you for it. There is a rumbling. The new boy has stopped with one foot up. That is the sea, that noise, they tell him. There is a storm on, and those are the big stones on the bottom, rolling about on the roof. How thick is the roof, he says. Well, says the old one. He has a think. It is about up to there. They have followed the tin, and the tin went up, and it was very good tin, so they went up after it, and somebody has put a bit of wood in the hole, and a rag. It is salty when it drips. The core is a kettle. There is nothing to be done about any of it, and there is just time for some tea."
ORIGIN = {
    "maker": "a very good seam of tin that did not stop at the beach",
    "today": "you can get used to a noise if you know what it is",
    "needs": "waves at the top of the cell, great round boulders rolling along under them on a thin roof of rock, a bright seam slanting down through it, and men with candles on their hats among ladders and wooden props below",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

LID = -70.0


def sea(w):
    """There is a storm on."""
    w.part = "wave"
    for i in range(15):
        for x in range(-12, 13):
            z = -900 + 112 * i
            f = x * 0.62 + i * 1.1
            p = np.array([x * 78.0, 600 + 60 * math.sin(f), z + 0.0])
            if np.linalg.norm(p) > 1130 or W.unit(p) @ Z > 0.80:
                continue
            n = W.unit(UP - X * 0.55 * math.cos(f))
            w.plate(p, n, Z, (76, 14, 104), W.BLUE if math.sin(f) < 0.45 else JADE)
    w.part = "stone"
    r = np.random.default_rng(4)
    for i, (x, z, k) in enumerate(((-600, 320, 112), (-740, 60, 92), (640, 300, 104), (820, 40, 110), (560, -60, 70), (700, -330, 100), (-600, -330, 108), (-880, -190, 76), (330, -700, 96), (-300, -760, 104), (20, -880, 88), (-560, 560, 62), (520, 560, 74))):
        up = W.unit(r.normal(0, 1, 3))
        ball(w, np.array([x, LID + 34 + k, z + 0.0]), k, up, lambda o: RUBY if abs(o @ up) > 0.24 else GOLD, 36, 13)


def lid(w):
    """It is about up to there."""
    for ix in range(-12, 13):
        for iz in range(-12, 11):
            x, z = ix * 84.0, iz * 84.0 + 42 * (ix % 2)
            p = np.array([x, LID + 10 * math.sin(ix * 2.1 + iz), z])
            if np.linalg.norm(p) > 1120 or W.unit(p) @ Z > 0.82:
                continue
            if math.hypot(x, z) < 500 or math.hypot(x - 520, z - 470) < 78 or (z > 480 and abs(x) < 430):
                continue
            w.part = "lid"
            w.plate(p, UP, Z, (79, 26, 79), GOLD if abs(abs(x) * 0.5 + z * 0.2 - 330) < 34 else W.BLUE)
    w.part = "plug"                                             # a bit of wood in the hole, and a rag
    c = np.array([520.0, LID, 470.0])
    for k in range(-1, 2):
        w.plate(c + X * 42 * k - UP * 22, UP, Z, (38, 14, 150), GOLD)
    for k in range(4):
        w.plate(c - UP * (46 + 24 * k) + X * 8 * math.sin(k * 2), Z, UP, (34 - 6 * k, 10, 22), RUBY)
    w.part = "drip"
    for k in range(5):
        ball(w, c - UP * (150 + 56 * k), 11, UP, JADE, 10, 6, tall=1.6)


def mine(w):
    w.part = "rock"
    rows = 34
    for i in range(rows):
        la = -1.45 + 1.96 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1110 / 86))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            p = d * 1120
            if d @ Z > 0.80 or p[1] > 420 and (i + k) % 2 or p[1] > 520:
                continue
            seam = abs(p[0] * 0.75 + p[1] * 0.55 + p[2] * 0.18 - 10)
            w.part = "seam" if seam < 70 else "rock"
            w.plate(d * (1120 - (24 if seam < 70 else 14 * ((i * 7 + k * 5) % 3))), d, np.cross(UP, d), (60, 18, 80), GOLD if seam < 46 else JADE if seam < 70 else W.BLUE)
    w.part = "prop"
    for x, z in ((-640, 330), (640, 330), (-700, -60), (700, -60), (-560, -520), (560, -520), (-200, -820), (200, -820)):
        a, b = np.array([x, -520.0, z]), np.array([x, LID - 46, z])
        w.rod([a, b], 44, 44, 98, RUBY, normal=X)
        w.rod([b + UP * 26 - Z * 90, b + UP * 26 + Z * 90], 52, 24, 58, RUBY, normal=UP)
    w.part = "ladder"
    for x, z in ((-480, 400), (500, -200)):
        for e in (-1, 1):
            w.rod([np.array([x + 40 * e, -540, z]), np.array([x + 40 * e, LID - 40, z])], 14, 14, 96, JADE, normal=Z)
        for k in range(17):
            w.plate(np.array([x, -510 + 58 * k, z + 0.0]), Z, X, (13, 13, 66), JADE)
    w.part = "ground"
    for ix in range(-9, 10):
        for iz in range(-11, 9):
            p = np.array([ix * 88.0, -560 + 12 * math.sin(ix + iz * 1.7), iz * 88.0])
            if np.linalg.norm(p) < 1100 and W.unit(p) @ Z < 0.82:
                w.plate(p, UP, Z, (83, 18, 83), W.BLUE)


def men(w):
    """The new boy has stopped with one foot up."""
    for x, z, k, coat, arms in ((-250, 560, 2.2, JADE, ((0.9, 1.9), (0.4, -0.6))), (240, 540, 1.6, RUBY, ((0.3, -0.7), (0.3, -0.7))), (380, 420, 2.1, JADE, ((0.9, 0.2), (0.4, -0.6)))):
        w.part = "man"
        foot = np.array([x, -546.0, z])
        fwd = W.unit(np.array([-x * 0.6, 0, 300.0]))
        person(w, foot, UP, fwd, coat, W.BLUE, k, arms=arms)
        h = foot + UP * 97 * k
        w.ring(h, UP, 15 * k, 12 * k, 8, 8, GOLD, face="axis")
        limb(w, [h + UP * 6 * k + fwd * 8 * k, h + UP * 20 * k + fwd * 8 * k], 4.5 * k, W.BLUE, 16)
        ball(w, h + UP * 28 * k + fwd * 8 * k, 5 * k, UP, GOLD, 9, 7, tall=1.7)


def build(w):
    men(w)
    w.part = "spout"
    q = W.unit(Z * 0.35 + X * 0.94 - UP * 0.05)
    limb(w, [q * 452, q * 540 + UP * 16, q * 600 + UP * 96, q * 660 + UP * 128], 34, GOLD, 32, lambda t: 1.35 - 0.7 * t)
    w.part = "handle"
    limb(w, [W.unit(UP * 0.72 + X * s) * 470 + UP * h for s, h in ((-0.7, 0), (-0.72, 0))] + [UP * 520 - X * 210], 17, RUBY, 30)
    w.part = "knob"
    ball(w, UP * 474, 30, UP, RUBY, 20, 9)
    sea(w)
    lid(w)
    mine(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.80 else RUBY if 0.70 < d[1] else JADE if d[1] < -0.72 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "spout", "knob", "stone", "plug", "prop", "seam", "ladder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Divingbell", "membrane": "Minecarts", "cytoplasm": ("Procession", "streams"), "sky": "Wellshaft"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Krill", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Seal", "element": "Charge", "count": 4},
    {"species": "Angelfish", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
