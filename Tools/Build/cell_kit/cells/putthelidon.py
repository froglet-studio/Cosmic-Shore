"""A blender with the lid off: the blades going round at the bottom, a whirlpool of fruit climbing the jug round the core, and the first of it on its way to the ceiling.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "putthelidon"
SEED = 2171
NAME = "Put the Lid On First"
DESCRIPTION = "There are four blades at the bottom, two that point up and two that point down, so that nothing can make up its mind. The core is a whole strawberry, or it was, and it has found the one quiet place, which is the middle. All round it is a wall of breakfast going past at two hundred miles an hour. Banana, mostly. Something green that is meant to be good for you. Get in with it, go round three times, and you will feel yourself starting to climb. It is higher at the sides than in the middle. It is quite a lot higher than it was. There is a button that says pulse, and nobody has ever known what for. The lid is on the side, next to the honey. It is a very good lid. Look up. Look at the ceiling."
ORIGIN = {
    "maker": "a bandleader who wanted a drink that he could sell from a van",
    "today": "the second of January",
    "needs": "a hole in the middle of something going round very fast, with a hard edge under it and no top",
}
JUG, BLADE, FRUIT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([-0.14, 0.98, 0.12])
X = W.unit(np.array([1.0, 0.0, 0.0]) - Y * Y[0])
Z = np.cross(X, Y)


def ring_dir(f):
    return X * math.cos(f) + Z * math.sin(f)


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def whirl(w):
    """The whirlpool: five bands winding up the inside of the jug, breaking up as they climb, and lumps riding in them."""
    rng = np.random.default_rng(SEED)
    for k in range(5):
        f0 = math.tau * k / 5
        for i in range(150):
            t = i / 149
            f = f0 + math.tau * 1.15 * t
            y = -640 + 1330 * t ** 1.25
            r = 330 + 320 * math.sqrt(t) + 60 * t
            r = max(r, math.sqrt(max(0.0, 480.0 ** 2 - y * y)) + 30)
            d = ring_dir(f)
            c = d * r + Y * y
            along = W.unit(np.cross(Y, d) * -r * math.tau * 1.15 + Y * 1660 * max(t, 0.02) ** 0.25)
            for j in range(3):
                if t < 0.05:
                    continue
                if t > 0.72 and rng.uniform() < (t - 0.72) * 2.4:
                    continue
                q = c + np.cross(along, d) * (j - 1) * 56 + d * rng.normal() * (4 + 26 * max(0.0, t - 0.6))
                if ok(q) and i % 3 == j % 3:
                    w.part = "swirl"
                    w.plate(q, d, along, (52, 13, 74 + 26 * (t < 0.7)), W.BLUE if k == 2 or j == 1 and i % 4 == 0 else FRUIT if k % 2 else BLADE)
    for i in range(34):                                                      # lumps: slices, each a rim of eight and a middle
        t = rng.uniform(0.12, 0.98)
        f = rng.uniform(0, math.tau)
        y = -640 + 1330 * t ** 1.25
        r = max(300 + 300 * math.sqrt(t), math.sqrt(max(0.0, 500.0 ** 2 - y * y)) + 60) + 80
        c = ring_dir(f) * r + Y * y
        if not 520 < np.linalg.norm(c) < 1060:
            continue
        n = W.unit(rng.normal(size=3) + ring_dir(f))
        a, b = W.tangent_pair(n)
        w.part = "slice"
        w.plate(c, n, a, (58, 26, 58), W.BLUE)
        for j in range(8):
            g = math.tau * j / 8
            d = a * math.cos(g) + b * math.sin(g)
            w.plate(c + d * 56, n, d, (40, 26, 34), FRUIT)


def blades(w):
    """The blades: two up, two down, bent, thin at the edge, on a hub with a nut."""
    c = -Y * 760
    for k in range(4):
        d = ring_dir(math.tau * k / 4 + 0.5)
        s = 1 if k % 2 else -1
        side = np.cross(Y, d)
        for i in range(6):
            x = 70 + 60 * i
            y = s * (0 if i < 2 else 34 * (i - 1.4))
            wide = 122 - 15 * i
            for j in (-1, 1):
                p = c + d * x + Y * y + side * j * wide * 0.25
                if ok(p):
                    w.part = "blade"
                    w.plate(p, Y + d * (-0.5 * s if i > 1 else 0) + side * j * 0.22, d, (wide * 0.47, 15, 56), W.BLUE if j > 0 else BLADE)
    for i in range(4):
        for j in range(6):
            d = ring_dir(math.tau * j / 6)
            p = c + d * 44 - Y * (70 - 46 * i + 70)
            if ok(p):
                w.part = "hub"
                w.plate(p, d, Y, (44, 20, 42), BLADE)


def jug(w):
    """The jug: eight-sided glass, marked on one side, with a lip, a handle and a foot, and a window left open at the front."""
    for i in range(-9, 8):
        y = i * 86.0
        r = 800 + 0.13 * y
        for s in range(8):
            f = math.tau * (s + 0.5) / 8
            d, u = ring_dir(f), np.cross(Y, ring_dir(f))
            half = r * math.tan(math.pi / 8)
            for j in range(-3, 4):
                if s in (1, 2) and abs(i) < 9 and i < 7:                      # the open front
                    continue
                if abs(j) < 3 and i not in (-9, 7) and (i + j + s) % 3 == 0:
                    continue
                p = d * r + u * j * half / 3.5 + Y * y
                if ok(p, 446, 1160):
                    w.part = "jug"
                    w.plate(p, d, Y, (half / 3.5 * 0.94, 12, 81), W.BLUE if abs(j) == 3 or i == 7 else JUG)
    d = ring_dir(math.pi)
    pts = [d * 830 + Y * 430, d * 960 + Y * 470, d * 1050 + Y * 330, d * 1070 + Y * 60, d * 1030 - Y * 220, d * 930 - Y * 330, d * 790 - Y * 330]
    w.part = "handle"
    w.rod([p for p in pts], 110, 46, 70, JUG)


def ceiling(w):
    """What has already left: drops going up out of the top and spreading."""
    rng = np.random.default_rng(SEED + 1)
    for i in range(90):
        f, t = rng.uniform(0, math.tau), rng.uniform(0, 1)
        d = ring_dir(f)
        p = d * (560 * (1 - 0.3 * t) + 100 * rng.normal()) + Y * (720 + 330 * t)
        if ok(p, 640):
            w.part = "drop"
            g = W.unit(Y + d * 0.3)
            w.plate(p, W.tangent_pair(g)[0], g, (28, 26, 54), FRUIT if i % 3 else BLADE)


def build(w):
    blades(w)
    whirl(w)
    ceiling(w)
    jug(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blade", "hub", "slice", "swirl", "drop", "handle", "jug")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


F = ring_dir(math.tau * 2 / 8)
SHOTS = {
    "whole": eye(F * 1090 + Y * 160, -Y * 20, 114),
    "blades": eye(F * 640 - Y * 420, -Y * 740, 100),
    "over": eye(Y * 1020 + F * 460, -Y * 60, 108),
    "side": eye(ring_dir(math.pi * 0.9) * 1130 + Y * 100, Y * 20, 110),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Motorworks", "cytoplasm": ("Bubbles", "layers"), "sky": "Rifling"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Crab", "Charge", 3), ("Hippo", "Mass", 1), ("Starling", "Space", 4))]
HIVES = []
