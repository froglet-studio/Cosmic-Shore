"""Liquid crystal in a pocket calculator: sheets of small rods, each sheet turned a little from the one below, except where a figure is switched on.

A twist runs right through it from the bottom to the top. In front of the lit bars every rod has let go of the twist and stands up straight.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "faceth"
SEED = 1409
NAME = "Everybody Face This Way"
DESCRIPTION = "The figures on a pocket calculator, from inside the glass. It is full of little rods that are not quite a liquid and not quite a solid. Left alone they lie in sheets, and each sheet turns its shoulder a little to the one below, so that the whole crowd is a spiral staircase. Then somebody presses a button. A bar behind them comes on, and everybody near it stops what they were doing and stands to attention. From outside that is part of a four. Go in at the notch, climb the staircase the way it turns, and look out through the lit bars at the back."
ORIGIN = {
    "maker": "a crowd of long molecules, and somebody doing a sum",
    "today": "every rod in a cell keeps the way it was laid",
    "needs": "rods that turn to face whatever is switched on, and drift back into the twist when it goes off",
}
TURN = W.TEAMS
UP = W.unit([0.05, 1.0, 0.0])
Z = np.array([0.22, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
STEP = 104                                                                   # from sheet to sheet
WIND = math.radians(20)                                                      # and how far each is turned from the last

# A four, in the seven bars of a calculator: (x, y, lies flat, is on)
BARS = ((0, 270, 1, 0), (-150, 135, 0, 1), (150, 135, 0, 1), (0, 0, 1, 1), (-150, -135, 0, 0), (150, -135, 0, 1), (0, -270, 1, 0))
BACK = -800


def lit(x, y):
    """How near a point across the back is to a bar that is on, from 0 to 1."""
    best = 0.0
    for bx, by, flat, on in BARS:
        if on:
            dx, dy = abs(x - bx), abs(y - by)
            far = math.hypot(max(0, dx - (95 if flat else 20)), max(0, dy - (20 if flat else 95)))
            best = max(best, 1 - far / 75)
    return max(0.0, best)


def rod(w, c, along, up, dom, long=132):
    """One molecule: a stiff middle, and a thin loose tail at either end."""
    w.part = "rod"
    w.plate(c, up, along, (27, 19, long * 0.62), dom)
    for s in (-1, 1):
        w.part = "tail"
        w.plate(c + along * s * long * 0.45, up, W.unit(along + up * 0.35 * s), (9, 8, long * 0.24), W.BLUE)


def sheets(w):
    rng = np.random.default_rng(SEED)
    for k in range(-10, 11):
        y, a = k * STEP, k * WIND
        g = X * math.cos(a) + Z * math.sin(a)
        s = np.cross(UP, g)
        dom = TURN[(k + 12) // 3 % 3]
        for i in range(-8, 9):
            for j in range(-14, 15):
                p = g * (i * 158 + 79 * (j % 2)) + s * j * 82
                r = math.hypot(np.linalg.norm(p), y)
                px, pz = float(p @ X), float(p @ Z)
                if r < 480 or r > 1120:
                    continue
                if pz > 0 and abs(px) < 200 + 0.52 * pz and abs(y) < 170 + 0.42 * pz:       # the notch the pilot comes in by
                    continue
                hall = (i + 2 * j + k) % 9 == 0                              # and somebody missing here and there, or nobody could move
                if hall or (abs(j) % 5 == 2 and r > 560):
                    continue
                on = lit(px, y) * (1.0 if pz < -330 else 0.0)
                if pz < BACK + 95:
                    continue
                along = W.unit(g * (1 - on) + Z * on * 1.4 + rng.normal(size=3) * 0.05)
                up = W.unit(UP - along * float(UP @ along))
                rod(w, p + UP * y, along, up, dom)


def glass(w):
    """The back of the display: seven bars in frames, and the ones that are on filled in."""
    for bx, by, flat, on in BARS:
        c = X * bx + UP * by + Z * BACK
        a, b = (X, UP) if flat else (UP, X)
        n = 5
        for i in range(n):
            q = c + a * (i - (n - 1) / 2) * 46
            wide = 44 if 0 < i < n - 1 else 27
            if on:
                w.part = "bar"
                w.plate(q, Z, a, (wide, 15, 42), TURN[2])
            for s in (-1, 1):
                w.part = "frame"
                w.plate(q + b * s * (wide / 2 + 13), Z, a, (9, 22, 41), W.BLUE)
        for s in (-1, 1):
            w.part = "frame"
            w.plate(c + a * s * 124, Z, b, (9, 22, 36), W.BLUE)


def build(w):
    glass(w)
    sheets(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bar", "frame", "rod", "tail")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1160, -Z * 200, 108),
    "stair": eye(X * 1080 + UP * 420 + Z * 300, -UP * 60, 100),
    "four": eye(-Z * 1165 + X * 30, Z * 200, 104),
    "back": eye(-Z * 560 - X * 420 + UP * 120, X * 120 + UP * 20 + Z * BACK, 104),
}
PARTS = {"nucleus": "Itisagiant", "membrane": "Wicker", "cytoplasm": ("Grain", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Quill", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Horsetail", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("StickInsect", "Space", 4), ("Penguin", "Mass", 3), ("Minnow", "Charge", 5), ("Starling", "Time", 4))]
HIVES = []
