"""Draw a bow down the edge of a plate with sand on it and the plate sings, and the sand runs to wherever it is standing still.

Six square plates stand round the core like the sides of a box that never closes, each held by its middle and each singing a different note. The sand has
banked itself up along the lines that do not move, so every plate wears another figure. Where the plate shakes hardest it has burst through.
"""
import math

import numpy as np
from scipy.spatial import cKDTree

import land
import room
import world as W

KEY = "heldnote"
SEED = 809
NAME = "Held Note"
DESCRIPTION = "Draw a bow down the edge of a plate with sand on it, and the sand runs to where the plate holds still. Six plates, six notes, six figures. Race the lanes between the banks, drop through a burst place, and slip between a bow and its hair."
ORIGIN = {
    "maker": "a plate that is never quite still, and loose grains that settle only where nothing moves",
    "today": "prisms stay where they were laid and nothing shakes them",
    "needs": "a pulse through the cell that walks loose prisms away from where it is loud, so the quiet lines draw themselves",
}
PLATE, BOW, SAND = W.TEAMS
F = W.frame([0.34, 0.30, 0.89], [0.86, -0.49, -0.16])
HIGH, HALF = 640.0, 450.0
NOTES = ((3, 5, 1), (2, 6, 1), (2, 4, 1), (3, 6, 1), (1, 5, 1), (2, 5, 1))


def go(p):
    return F @ np.asarray(p, float)


SIDES = []
for _k in range(3):
    for _s in (1, -1):
        _o = np.zeros(3)
        _o[_k] = _s
        _x = np.zeros(3)
        _x[(_k + 1) % 3] = 1
        SIDES.append((_o, _x, np.cross(_o, _x)))


def note(k, x, y):
    """How far plate k moves at x, y (each from -1 to 1): 0 is where it stands still."""
    n, m, s = NOTES[k]
    a, b = (np.asarray(x) + 1) * math.pi / 2, (np.asarray(y) + 1) * math.pi / 2
    return np.cos(n * a) * np.cos(m * b) + s * np.cos(m * a) * np.cos(n * b)


def slope(k, x, y):
    e = 1e-4
    return np.array([note(k, x + e, y) - note(k, x - e, y), note(k, x, y + e) - note(k, x, y - e)]) / (2 * e)


def at(k, x, y, up=0.0):
    o, u, v = SIDES[k]
    return o * (HIGH + up) + u * x * HALF + v * y * HALF


def plate(w, k):
    o, u, v = SIDES[k]
    n = 15
    for i in range(n):
        for j in range(n):
            x, y = (2 * i + 1) / n - 1, (2 * j + 1) / n - 1
            f = float(note(k, x, y))
            if abs(f) > 1.12 and max(abs(x), abs(y)) < 0.95 and math.hypot(x, y) > 0.2:
                continue                                        # burst
            w.part = "plate"
            w.plate(go(at(k, x, y, -9)), go(o), go(u), (2 * HALF / n * 0.93, 10, 2 * HALF / n * 0.93), PLATE)
    for m in (-1, 1):                                            # a pale rim all round
        for i in range(n):
            q = (2 * i + 1) / n - 1
            w.part = "rim"
            w.plate(go(at(k, m * 1.03, q, -9)), go(u * m), go(v), (24, 9, 2 * HALF / n * 0.94), W.BLUE)
            w.plate(go(at(k, q, m * 1.03, -9)), go(v * m), go(u), (24, 9, 2 * HALF / n * 0.94), W.BLUE)
    for q in range(4):                                           # the clamp it is held by, open down the middle
        w.part = "clamp"
        for i in range(8):
            a = math.tau * (i + 0.5 * (q % 2)) / 8
            d = u * math.cos(a) + v * math.sin(a)
            w.plate(go(o * (HIGH - 44 - 42 * q) + d * (62 + 5 * q)), go(d), go(o), (44, 9, 38), BOW)
    for m in range(4):                                           # four arms under it, out to the corners
        d = W.unit(u * (1 if m in (0, 3) else -1) + v * (1 if m < 2 else -1))
        w.part = "arm"
        w.rod([go(o * (HIGH - 92 + 66 * q ** 1.5) + d * (74 + 500 * q)) for q in np.linspace(0, 1, 14)], 34, 17, 40, BOW, normal=go(o), taper=lambda q: 1.25 - 0.6 * q)
    w.sow(go(at(k, 0.62, -0.62)), go(o), W.BED if k % 2 else W.WATER)
    w.sow(go(at(k, -0.8, 0.3, -20)), go(-o), W.BASKET)


def lines(k):
    s = np.linspace(-0.985, 0.985, 170)
    X, Y = [g.ravel() for g in np.meshgrid(s, s)]
    near = np.abs(note(k, X, Y)) < 0.10
    out = []
    for x, y in zip(X[near], Y[near]):
        p = np.array([x, y])
        for _ in range(5):
            g = slope(k, *p)
            p = p - g * float(note(k, *p)) / max(1e-3, float(g @ g))
        if np.abs(p).max() < 0.985 and abs(float(note(k, *p))) < 0.01:
            out.append(p)
    out = np.array(out)
    tree, gone, keep = cKDTree(out), np.zeros(len(out), bool), []
    for i in range(len(out)):
        if not gone[i]:
            keep.append(out[i])
            gone[tree.query_ball_point(out[i], 31 / HALF)] = True
    return keep


def sand(w, k):
    """A bank like a tent: two leaning sides with a pale crest."""
    o, u, v = SIDES[k]
    for n, (x, y) in enumerate(lines(k)):
        g = slope(k, x, y)
        size = np.linalg.norm(g)
        if size < 1e-3:
            continue
        g = (u * g[0] + v * g[1]) / size
        t = np.cross(o, g)
        w.part = "bank"
        for m in (-1, 1):
            w.plate(go(at(k, x, y, 26) + g * m * 16), go(g * m + o * 0.42), go(t), (46, 9, 31), SAND)
        w.part = "crest"
        w.plate(go(at(k, x, y, 58)), go(o), go(t), (13, 9, 31), W.BLUE)
        if n % 4 == 1:
            a = n * 2.4
            w.part = "grain"
            w.plate(go(at(k, x, y, 78 + 26 * abs(math.sin(a))) + g * 26 * math.sin(a * 1.3)), go(W.unit(o + g * math.sin(a))), go(t), (10, 10, 10), SAND)


def bow(w, k):
    """Drawn down one edge of the plate: a ribbon of hair against the rim and an arched stick over it."""
    o, u, v = SIDES[k]
    turn = 1 if k % 2 else -1
    c = at(k, 0.40 * turn, 1.12, 10)
    along = W.unit(o * 0.93 + u * 0.36 * turn)                    # the bow stands across the edge
    out = v
    a0, a1 = -430.0, 300.0
    n = 18
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        s = (i + 0.5) / n
        p = c + along * a
        side = np.cross(along, out)
        w.part = "hair"
        for j in range(-2, 3):
            w.plate(go(p + side * j * 14), go(out), go(along), (11, 6, (a1 - a0) / n * 0.95), W.BLUE)
        q = p + out * (112 + 34 * math.sin(math.pi * s))
        w.part = "stick"
        for z in range(6):
            e = math.tau * z / 6
            d = out * math.cos(e) + side * math.sin(e)
            w.plate(go(q + d * 17), go(d), go(along), (17, 8, (a1 - a0) / n * 0.95), BOW if i % 6 != 4 else W.BLUE)
    for a in (a0 - 8, a1 + 8):
        for q in range(4):
            w.part = "frog"
            w.plate(go(c + along * a + out * (14 + 32 * q)), go(along), go(out), (74, 17, 29), BOW)
    w.sow(go(c + along * 0 + out * 172), go(out), W.LEDGE if k % 2 else W.CLIMB)


def build(w):
    for k in range(6):
        plate(w, k)
        sand(w, k)
        bow(w, k)
    land.first(w, "bank", "crest", "hair", "stick", "frog", "arm", "plate", "rim", "clamp", "grain")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye((1085, -330, 300), (150, 0, 0), 104),
    "figure": eye((60, 1130, 60), (0, 600, 0), 92, (0, 0, 1)),
    "lane": eye(at(1, -0.93, 0.05, 80), at(1, 0.2, 0.12, 20), 96, SIDES[1][0]),
    "bow": eye(at(0, -0.4, 1.9, 330), at(0, -0.3, 1.0, 0), 92),
    "inside": eye((330, 330, 330), (640, -120, 40), 104),
}
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Carillon", "cytoplasm": ("Saltroad", "streams"), "sky": "Notfinished"}
FLORA = [
    {"species": "Trumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
    {"species": "GlowThreads", "element": "Time", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.3},
    {"species": "DesertRose", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cicada", "Time"), ("Grasshopper", "Charge"), ("MoleCricket", "Mass"), ("Siskin", "Space"))]
HIVES = []
