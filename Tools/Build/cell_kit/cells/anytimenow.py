"""The inside of a block of marble, with somebody in it, waiting to be let out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "anytimenow"
SEED = 1171
NAME = "Nearly Out"
DESCRIPTION = "The inside of a block of marble. It came down from the mountain on a cart, and six people walked round it and said that there was nothing in it. The core is what is in it. She has been here since before there was anybody to ask. She has a hand free, and a shoulder, and most of an ear, and she can hear him now, tap, tap, and then the long quiet while he stands back and scratches his head. He talks to her. He thinks that he is making it up as he goes along. She has started to lean, very slightly, to the left, so that he will go round that knot in the stone and not through it."
ORIGIN = {
    "maker": "a sea floor, pressed until it forgot that it was one",
    "today": "a cell makes what lives in it; this one only has to be got out of the way",
    "needs": "stone cut in steps, daylight wherever the chisel has come through, and a face",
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

FACE = W.unit(Z + UP * 0.10)
CUTS = [W.unit(np.array(q, float)) for q in ((0.72, 0.52, 0.46), (-0.86, 0.20, 0.47), (0.20, 0.95, -0.25), (0.90, -0.25, -0.35), (-0.55, 0.62, -0.56))]


def her(w):
    """There was never any question about the nose."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # closed. There is a lot of dust
        for k in range(7):
            t = (k - 3) / 3
            q, m = spot(FACE, e * (0.32 + 0.060 * (k - 3)), 0.10 - 0.060 * (1 - t * t), 480)
            w.plate(q, m, W.unit(np.cross(UP, m) + UP * 0.45 * t * e), (26, 24, 31), RUBY)
        for k in range(6):
            q, m = spot(FACE, e * (0.16 + 0.075 * k), 0.34 + 0.030 * math.sin(k * 0.75), 484)
            w.plate(q, m, W.unit(np.cross(UP, m)), (25, 24, 38), RUBY)
    w.part = "nose"
    limb(w, [spot(FACE, 0, 0.32, 474)[0], spot(FACE, 0, 0.05, 500)[0], spot(FACE, 0, -0.16, 540)[0]], 27, GOLD, 26, lambda t: 0.75 + 0.5 * t)
    w.part = "mouth"
    for k in range(-3, 4):
        q, m = spot(FACE, 0.060 * k, -0.40 + 0.007 * k * k, 480)
        w.plate(q, m, W.unit(np.cross(UP, m)), (28, 24, 27), RUBY)
    w.part = "hair"                                             # he is pleased with the hair
    for a in range(17):
        la = 1.40 - 0.128 * a
        many = max(6, int(round(math.tau * 486 * math.cos(la) / 60)))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            f, x = float(d @ FACE), abs(float(d @ side))
            if f > 0.30 - 0.10 * max(0, -d[1]) and not (d[1] > 0.60 + 0.35 * max(0, 0.35 - x) and f < 0.80):
                continue
            wave = math.sin(10 * la + 5 * math.atan2(float(d @ side), f) * (1 if d @ side > 0 else -1))
            t = W.unit(np.cross(UP, d))
            w.plate(d * (492 + 17 * wave), W.unit(d + t * 0.35 * wave), W.unit(np.cross(d, t) + t * 0.55 * wave), (math.tau * 486 * math.cos(la) / many * 0.86, 24, 58), JADE)
    w.part = "arm"                                              # that is one hand done
    a = W.unit(-X * 0.95 + Z * 0.30 - UP * 0.40) * 500
    b = -X * 640 - UP * 330 + Z * 320
    h = -X * 520 - UP * 20 + Z * 660
    limb(w, [a, b, h], 52, GOLD, 40, lambda t: 1.15 - 0.42 * t)
    ball(w, h + UP * 40, 46, UP, GOLD, 24, 13, tall=1.2)
    for k in range(4):
        o = W.unit(UP + X * 0.20 * (k - 1.5) + Z * 0.15)
        q = h + UP * 80 + X * 24 * (k - 1.5)
        limb(w, [q, q + o * 60, q + o * 100 + Z * 26 * (1 + (k == 2)), q + o * (120 - 10 * abs(k - 1.5)) + Z * 60], 14, GOLD, 23)
    limb(w, [h + UP * 30 + X * 40, h + UP * 70 + X * 92, h + UP * 120 + X * 104 + Z * 20], 15, GOLD, 23)


def stone(w):
    """Six people said that there was nothing in it."""
    w.part = "step"
    n = 210
    for k, d in enumerate(W.fibonacci(n)):
        near = max(float(d @ c) for c in CUTS)
        if near > 0.93 or d @ FACE > 0.86 or d @ W.unit(-X * 0.55 + Z * 0.80) > 0.93:
            continue
        ax = max((X, UP, Z), key=lambda a: abs(float(d @ a)))
        nn = ax * (1 if d @ ax > 0 else -1)
        u = Z if abs(float(nn @ UP)) > 0.5 else UP
        v = np.cross(nn, u)
        reach = 1010 - 250 * ((k * 0.618) % 1) * (1 if near < 0.80 else 0.2)
        size = 94 + 52 * ((k * 0.377) % 1)
        c = d * reach
        team = JADE if k % 13 == 0 else (RUBY if k % 17 == 0 else W.BLUE)
        w.plate(c - nn * 6, -nn, u, (size, 18, size), team)     # squared blocks, with their corners on
        for s in (-1, 1):
            for a, b in ((u, v), (v, u)):
                p = c + a * s * size / 2 + nn * 62
                if np.linalg.norm(p) < 1105:
                    w.plate(p, a * s, nn, (size * 0.94, 15, 108), team)
    w.part = "vein"
    for k in range(5):
        a, b = W.tangent_pair(CUTS[(k + 2) % 5])
        ax = W.unit(a + b * math.sin(k))
        u, v = W.tangent_pair(ax)
        pts = []
        for t in np.linspace(0, 1, 30):
            g = math.tau * (0.62 * t + 0.17 * k)
            pts.append(W.unit((u * math.cos(g) + v * math.sin(g)) + ax * (0.35 * math.sin(5 * t + k) + 0.2 * (k - 2))) * 1088)
        for p0, p1 in zip(pts, pts[1:]):
            m = W.unit(p0 + p1)
            if max(float(m @ c) for c in CUTS) < 0.95:
                w.plate(m * 1088, m, p1 - p0, (44, 16, float(np.linalg.norm(p1 - p0)) * 0.95), RUBY if k % 2 else JADE)


def tools(w):
    """Tap. Tap."""
    for k, d in enumerate(CUTS):
        u, v = W.tangent_pair(d)
        w.part = "chip"
        for ring in range(2):
            for j in range(15):
                g = math.tau * (j + 0.5 * ring) / 15
                o = u * math.cos(g) + v * math.sin(g)
                r = 300 + 62 * ring + 30 * math.sin(j * 2.9 + k)
                w.plate(d * (1040 - 46 * ring) + o * r, W.unit(o * 0.6 - d * 0.7 + v * 0.3 * math.sin(j * 1.3)), W.unit(np.cross(d, o) + o * 0.4 * math.sin(j)), (76, 22, 58), GOLD if j % 3 == 0 else W.BLUE)
        if k in (1, 3):
            continue
        w.part = "chisel"
        go = W.unit(-d + u * 0.30)
        a = d * 1150 - u * 60
        limb(w, [a, a + go * 330], 36, lambda j, m: RUBY if j < 3 else JADE, 44)
        for s in (-1, 0, 1):
            w.plate(a + go * 368 + np.cross(go, v) * 0 + v * 26 * s, W.unit(np.cross(go, v)), go, (24, 17, 62), JADE)
    w.part = "crumb"
    for k in range(64):
        d = W.fibonacci(90)[89 - k]
        if d @ FACE > 0.80:
            continue
        r = 660 + 190 * ((k * 0.618) % 1)
        w.plate(d * r, W.unit(np.array([math.sin(k * 2.1), math.cos(k * 1.3), math.sin(k * 3.7)])), W.unit(np.array([math.cos(k), math.sin(k * 2.7), 0.4])), (34, 24, 30), GOLD if k % 4 == 0 else W.BLUE)
    w.part = "looker"                                           # standing back, scratching his head
    d = CUTS[1]
    c = d * 1125
    side = W.unit(np.cross(UP, d))
    v = W.unit(np.cross(d, side)) * np.sign(np.cross(d, side)[1])
    for e in (-1, 1):
        for r, team in ((16, RUBY), (44, JADE), (76, W.BLUE)):
            many = max(5, int(math.tau * r / 27))
            for j in range(many):
                g = math.tau * j / many
                o = side * math.cos(g) + v * math.sin(g)
                w.plate(c + side * 116 * e + o * r + v * 20, d, o, (math.tau * r / many * 0.9, 16, 27), team)
        for j in range(4):
            w.plate(c + side * (116 * e + 40 * (j - 1.5)) + v * (128 - 6 * (j - 1.5) ** 2 + 24 * (e > 0)) - d * 16, d, side, (30, 18, 37), GOLD)


def skin(d):
    if d @ FACE > 0.12:
        side = np.cross(UP, FACE)
        for e in (-1, 1):
            if d @ spot(FACE, e * 0.52, -0.20, 1)[1] > 0.984:
                return RUBY
        return GOLD
    s = math.sin(5 * d[0] + 2 * d[1]) + math.sin(6 * d[2] - 3 * d[1])
    return JADE if s > 1.25 else None


def build(w):
    her(w)
    tools(w)
    stone(w)
    wall(w, hole=lambda d: any(float(d @ c) > 0.955 for c in CUTS))
    w.part = "floor"
    floor(w, UP, FLOOR, skin)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.2:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.40, -0.35)[k % 2], math.tau * (k + 0.25) / 18)
        if max(float(d @ c) for c in CUTS) < 0.945 and d @ Z < 0.88:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "arm", "hair", "looker", "chisel", "chip", "vein", "crumb", "step")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 + X * 180 + UP * 130, UP * 20, UP, 112),
    "her": eye(FACE * 1010, UP * 10, UP, 88),
    "hand": eye(Z * 900 + X * 60 + UP * 40, -X * 480 + Z * 560 + UP * 40, UP, 92),
    "chisel": eye(-X * 160 + Z * 660 + UP * 230, CUTS[0] * 1000, UP, 104),
    "him": eye(Z * 860 + X * 330 + UP * 40, CUTS[1] * 1080 - UP * 40, UP, 84),
    "back": eye(-Z * 700 - X * 330 + UP * 200, X * 300 + UP * 80, UP, 108),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Hourglasses", "cytoplasm": ("Carpentry", "clumps"), "sky": "Marbling"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Time"), ("Isopod", "Mass"), ("Firefly", "Charge"), ("Silkmoth", "Space"))]
HIVES = []
