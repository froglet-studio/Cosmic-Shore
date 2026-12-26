"""Nine dice in the air, each with holes for pips and a hollow inside, and the rings they knocked out of the ground when they bounced.

The two faces across from each other always add up to seven, as they do on real dice, so every pip on the way in can be counted on the way out.
"""
import math

import numpy as np

import land
import world as W

KEY = "dice"
SEED = 773
NAME = "Lucky Seven"
DESCRIPTION = "Nine hollow dice have been thrown and none has landed yet. Go in by a pip and out by another. Opposite faces always make seven, so count on your way through."
ORIGIN = {
    "maker": "forms that settle on a side by chance and must live with it",
    "today": "every creature here is born knowing which way it faces (ECOSYSTEM 41.3)",
    "needs": "a life that begins with a fall",
}
Q = W.frame([0.3, 0.5, 0.8], [0.9, -0.2, -0.2])
SITES = [Q @ d for d in W.fibonacci(9)]
SIZE = [120, 98, 134, 106, 126, 96, 115, 132, 104]
HIGH = [690, 850, 660, 905, 720, 610, 860, 700, 800]
T = 1 / 3.4
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        5: [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def die(w, k):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 1.9 * k + 0.4
    F = W.frame(d + 0.8 * a * math.cos(e) + 0.8 * b * math.sin(e), a * math.sin(2 * e) + b)
    c, S = d * HIGH[k], SIZE[k]
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    pale = k % 2
    x, y, z = F[:, 0], F[:, 1], F[:, 2]
    n = 9
    cell = 2 * S * 0.9 / n
    for (o, u, v), num in zip(((x, y, z), (y, z, x), (z, x, y), (-x, z, y), (-y, x, z), (-z, y, x)), (1, 2, 3, 6, 5, 4)):
        holes = [(p * 3, q * 3) for p, q in PIPS[num]]           # each pip is a three by three hole less its corners, on a nine by nine face
        for i in range(n):
            for j in range(n):
                p, q = i - 4, j - 4
                m = min((max(abs(p - g), abs(q - h)) + 0.5 * (abs(p - g) == 1 and abs(q - h) == 1) for g, h in holes))
                if m < 1.6:
                    continue
                w.part = "face"
                w.plate(c + o * S + u * p * cell + v * q * cell, o, u, (cell * 0.93, 7, cell * 0.93), W.BLUE if pale else team)
        w.part = "pip"
        for g, h in holes:                                       # the rim, sunk into the face
            for i in range(8):
                t = math.tau * (i + 0.5) / 8
                r = u * math.cos(t) + v * math.sin(t)
                w.plate(c + o * (S - 3) + (u * g + v * h) * cell + r * cell * 1.3, W.unit(r + 0.5 * o), np.cross(o, r), (15, 6, cell * 1.0), trim)
    w.part = "edge"                                              # round edges
    for s, t, l in ((x, y, z), (y, z, x), (z, x, y)):
        for p in (-1, 1):
            for q in (-1, 1):
                o = W.unit(s * p + t * q)
                for i in (-1, 0, 1):
                    w.plate(c + (s * p + t * q) * S * 0.965 + l * i * S * 0.6, o, l, (S * 0.13, 7, S * 0.56), trim if pale else team)
    w.sow(c + W.unit(x + y + z) * S * 1.74, W.unit(x + y + z), W.BASKET if k % 2 else W.LEDGE)
    w.part = "spin"                                              # which way it is turning
    ax = W.unit(x + 0.6 * y - 0.3 * z)
    m1, m2 = W.tangent_pair(ax)
    for s in range(2):
        for i in range(9):
            t = math.pi * s + 0.16 * i
            r = m1 * math.cos(t) + m2 * math.sin(t)
            w.plate(c + r * S * 1.8, r, np.cross(ax, r), (4 + 1.5 * i, 5, S * 0.27), trim)


def bounces(w):
    """Where each has struck: a square dent and rings of ground pushed up round it, then the arc it took from there."""
    w.part = "ring"
    marks = []
    for k, d in enumerate(SITES):
        a, b = W.tangent_pair(d)
        e = 1.9 * k + 2.0
        o = a * math.cos(e) + b * math.sin(e)
        hit = W.unit(d + 0.36 * o)
        marks.append(hit)
        w.part = "arc"
        for t in np.linspace(0.1, 1, 11):
            g = W.unit(hit * (1 - t) + d * t)
            r = 470 + (HIGH[k] - SIZE[k] * 2.0 - 470) * math.sin(t * math.pi / 2)
            g2 = W.unit(hit * (0.96 - t) + d * (t + 0.04))
            if r - 470 > 8:
                w.plate(g * r, np.cross(g, np.cross(g2, g)), g, (5 + 9 * t, 5 + 9 * t, 16), W.TEAMS[k % 3])
    M = np.array(marks)
    H = W.frame([0.7, 0.2, 0.6], [0, 1, 0])
    w.part = "table"
    rows = 33
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 452 * math.sin(t) / 46))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            c = H @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            near = np.arccos(np.clip(M @ c, -1, 1))
            q, g = int(near.argmin()), near.min()
            if g < 0.075:
                continue
            wave = 15 * math.cos(g * 30) * math.exp(-g * 3.4)
            crest = wave > 5
            w.plate(c * (453 + wave), c, np.cross(H[:, 2], c), (36, 7, math.tau * 452 * math.sin(t) / m * 0.92), W.TEAMS[q % 3] if crest else W.BLUE)
            if g > 0.3 and (3 * i + 5 * j) % 37 == 0:
                w.sow(c * 462, c, (W.WATER, W.BED, W.CLIMB)[(i + j) % 3])


def build(w):
    for k in range(9):
        die(w, k)
    bounces(w)
    land.first(w, "pip", "edge", "face", "arc")


def by(k, a, b, r, tr, fov=86):
    d = SITES[k]
    x, y = W.tangent_pair(d)
    return {"pos": (d * r + x * a + y * b).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "die": by(2, 270, 190, 760, 650, 84),
    "pip": by(4, 250, 130, 980, 720, 84),
    "low": by(0, -330, 180, 560, 640, 92),
    "many": by(7, 330, -330, 960, 600, 92),
}
PARTS = {"nucleus": "Cone", "membrane": "Veins", "cytoplasm": ("Splinter", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Lupin", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 6), ("Hare", "Mass", 5), ("Swallow", "Time", 5), ("Firefly", "Charge", 5), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 5))]
HIVES = []
