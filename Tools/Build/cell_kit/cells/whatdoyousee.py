"""A blot of ink, folded once, which is being held up by a doctor."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, stare

KEY = "whatdoyousee"
SEED = 2767
NAME = "There Is No Wrong Answer"
DESCRIPTION = "It is ink. Somebody dropped it, and shut the paper, and opened it again. That is all that ever happened to it. And then people come in, one at a time, and they sit down, and they look at it, and they go quite pale. A man said that it was his mother. One lady said, two bears, and they are shaking hands on something. A little girl said that it was a blot. They had to have her back on the Thursday. The core is the doctor. He says that there is no wrong answer, and he writes something down, and he underlines it. What he has never told anybody is that he sees it too. It is always the same thing. It is there in all ten of them. It is a very big moth, with his own face in the middle, and it is waiting for him to say something. He says, and how does that make you feel. The moth writes it down."
ORIGIN = {
    "maker": "a pot of ink, and a clean sheet of paper",
    "today": "you brought that in with you",
    "needs": "a huge blot the same on both sides, with wings and claws and drips and little faces in it that may not be there, and the core for the doctor in the middle in round glasses",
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

ZOOM = 0.72
BLOBS = [(0.95, 0.42, 0.36, 0.30), (1.30, 0.62, 0.30, 0.20), (1.58, 0.80, 0.18, 0.12), (1.10, 0.02, 0.24, 0.26), (0.92, -0.42, 0.28, 0.24), (1.18, -0.62, 0.20, 0.26), (0.72, -0.78, 0.24, 0.16), (0.40, -0.92, 0.22, 0.14),
         (0.36, 0.94, 0.20, 0.16), (0.14, 1.06, 0.10, 0.18), (1.62, 0.26, 0.10, 0.16), (1.46, -0.20, 0.09, 0.12), (1.68, -0.52, 0.12, 0.09), (0.0, -0.98, 0.14, 0.18), (1.40, -0.90, 0.16, 0.10)]
HOLES = [(1.02, 0.44, 0.10, 0.07), (1.30, 0.62, 0.07, 0.05), (0.98, -0.42, 0.07, 0.09), (1.16, -0.70, 0.05, 0.05), (0.40, 0.98, 0.05, 0.05)]


def ink(x, y):
    """How much of it is here."""
    x = abs(x)
    wob = 0.13 * math.sin(9 * x + 5 * y) + 0.10 * math.sin(13 * y - 7 * x + 1) + 0.07 * math.sin(21 * x + 17 * y)
    much = sum(math.exp(-1.1 * (((x - a) / p) ** 2 + ((y - b) / q) ** 2)) for a, b, p, q in BLOBS)
    less = sum(math.exp(-1.0 * (((x - a) / p) ** 2 + ((y - b) / q) ** 2)) for a, b, p, q in HOLES)
    return much - 1.1 * less + wob * 0.8


SPLASH = [(1.80, 0.52, 0.045), (1.88, 0.66, 0.03), (1.76, 0.02, 0.05), (0.70, 1.10, 0.05), (0.86, 1.18, 0.03), (1.66, -0.76, 0.04), (0.56, -1.14, 0.045), (1.00, -1.02, 0.05), (1.84, -0.26, 0.035), (1.30, 1.02, 0.05), (1.44, 1.12, 0.03)]


def blot(x, y):
    """It is ink."""
    v = ink(x, y)
    if v > 0.42:
        if v > 0.98:
            return "thick", RUBY
        return ("ink", JADE) if v > 0.60 else ("edge", GOLD)
    if any(math.hypot(abs(x) - a, y - b) < r for a, b, r in SPLASH):
        return "splash", RUBY
    if abs(x) < 0.02 and abs(y) > 0.6:
        return None                                             # where it was folded
    if abs(x) > 2.02 or abs(y) > 1.30:
        return ("card", GOLD) if abs(x) < 2.10 and abs(y) < 1.38 else None
    return "paper", W.BLUE, 0.0, (0.62, 0.62)


def doctor(w):
    """He writes something down, and he underlines it."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.10, ((18, RUBY, 32), (48, W.BLUE, 30)))
        c, d = spot(Z, 0.34 * e, 0.10, 512)
        w.ring(c, W.unit(d + Z * 0.8), 92, 16, 18, 26, JADE, fill=0.95)
        limb(w, [spot(Z, 0.56 * e, 0.14, 510)[0], spot(Z, 0.90 * e, 0.18, 494)[0], spot(Z, 1.25 * e, 0.16, 488)[0]], 8, JADE, 26)
        arc(w, Z, UP, [(0.14 * e, 0.44), (0.32 * e, 0.50), (0.52 * e, 0.41)], 27, 20, RUBY)
    arc(w, Z, UP, [(-0.12, 0.10), (0.0, 0.14), (0.12, 0.10)], 14, 16, JADE, lift=508)
    w.part = "beard"
    for r in range(4):
        n = 9 - 2 * r
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.125
            p, d = spot(Z, x, -0.42 - 0.13 * r + 0.32 * x * x, 482)
            limb(w, [p, p + W.unit(-UP + Z * 0.5 + X * -x * 0.4) * 62], 24, RUBY, 30, lambda t: 1.2 - 0.5 * t)
    for e in (-1, 1):
        limb(w, [spot(Z, 0.03 * e, -0.23, 500)[0], spot(Z, 0.20 * e, -0.27, 505)[0], spot(Z, 0.38 * e, -0.20, 500)[0]], 20, RUBY, 28, lambda t: 1.2 - 0.7 * t)
    w.part = "hair"
    for e in (-1, 1):
        for k in range(5):
            d = W.unit(-X * e * 0.90 + UP * (0.05 + 0.16 * k) + Z * 0.10)
            ball(w, d * 462, 52, d, RUBY, 27, 10, skip=lambda o, d=d: o @ d < 0)


def pad(w):
    """And how does that make you feel."""
    p, f, u, s = loose(np.array([-420.0, -470.0, 480.0]), W.unit(np.array([0.15, 0.55, 0.85])), W.unit(np.array([0.2, 1.0, -0.6])))
    w.part = "pad"
    for i in range(-3, 4):
        for j in range(-2, 3):
            word = j in (-1, 0, 1) and i in (-2, 0, 1)
            w.plate(p(37 * i, 0, 37 * j), u, f, (35, 12, 35), W.BLUE if not word else RUBY)
    for j in range(-2, 3):
        w.ring(p(130, 6, 37 * j), s, 14, 9, 8, 8, GOLD, fill=0.95)
    limb(w, [p(20, 18, 40), p(90, 130, 90), p(150, 226, 130)], 12, GOLD, 28)
    ball(w, p(160, 240, 136), 18, u, JADE, 13, 8)


def build(w):
    doctor(w)
    pad(w)
    picture(w, blot, 0.050, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "beard", "hair", "pad", "card", "splash", "edge", "thick", "ink")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Mudflat", "cytoplasm": ("Inkcloud", "clumps"), "sky": "Verylikeher"}
FLORA = [
    {"species": "PixieCup", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Cuttlefish", "element": "Charge", "count": 4},
    {"species": "Ray", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
