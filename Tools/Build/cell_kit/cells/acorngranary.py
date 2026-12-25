"""An acorn granary: dead oaks drilled full of holes, and one acorn hammered into every hole.

A family of woodpeckers keeps one tree for generations. Each hole is cut to fit, an acorn is tried in one after another
until it is tight, and as the store dries and shrinks it is moved along. The trees are long hollow. Some rows have been
eaten, and through those the light comes in.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "acorngranary"
SEED = 607
NAME = "Acorn Granary"
DESCRIPTION = "Hollow dead oaks drilled full of holes, with an acorn hammered into almost every one. Fly up inside a trunk, along the rows, and leave by a hole somebody has emptied."
ORIGIN = {
    "maker": "a family of woodpeckers, one hole at a time, for a hundred years",
    "today": "creatures eat what they find and keep nothing",
    "needs": "a creature that carries a crystal home and stores it in a wall, where a pilot can rob it",
}
N = 9
R = 118.0
ROUND = 9
GAP = 78.0


def acorn(w, c, d, r, dom, cup, k):
    """Point first into the wood: the cup outside, a stub of stalk on it. d points out of the tree."""
    w.part = "nut"
    T.stem(w, [c + d * z for z in (-r * 1.9, -r * 0.9, r * 0.1)], lambda t: r * (0.34 + 0.62 * min(1, t * 1.5)), 6, r * 1.0, dom, thick=5, stagger=0.5, fill=0.92)
    w.part = "cup"
    x, y = W.tangent_pair(d)
    for i in range(6):
        o = x * math.cos(i * math.tau / 6 + k) + y * math.sin(i * math.tau / 6 + k)
        w.plate(c + d * r * 0.46 + o * r * 0.80, W.unit(o + d * 0.45), np.cross(o, d), (r * 0.66, 6, r * 0.92), cup)
    w.plate(c + d * r * 0.84, d, x, (r * 0.95, 5, r * 0.95), cup)
    w.plate(c + d * r * 1.25, x, d, (5, 5, r * 0.6), cup)


def bird(w, c, up, out, s, coat, crest):
    """A woodpecker braced on its tail against the bark. `up` along the trunk, `out` away from it."""
    side = np.cross(up, out)
    w.part = "bird"
    body = [c + out * s * a + up * s * b for a, b in ((0.30, -0.62), (0.46, -0.30), (0.56, 0.05), (0.52, 0.40), (0.50, 0.62))]
    T.stem(w, body, lambda t: s * (0.10 + 0.21 * math.sin(math.pi * (0.10 + 0.86 * t))), 7, s * 0.22, coat, thick=6, stagger=0.5, fill=0.9)
    head = c + out * s * 0.44 + up * s * 0.86
    T.stem(w, [head - up * s * 0.17, head, head + up * s * 0.17], lambda t: s * (0.10 + 0.09 * math.sin(math.pi * t)), 6, s * 0.12, coat, thick=6, fill=0.9)
    w.part = "crest"
    for z in range(4):
        w.plate(head + up * s * (0.21 + 0.03 * z) + out * s * (0.02 + 0.09 * z), up, out, (s * 0.20, 7, s * 0.09), crest)
    w.part = "beak"
    w.plate(head - out * s * 0.33 + up * s * 0.02, up, out, (s * 0.08, s * 0.07, s * 0.27), W.BLUE)
    w.part = "tail"
    for q in (-1, 0, 1):
        g = W.unit(-up - out * 0.36 + side * q * 0.20)
        w.plate(c + out * s * 0.20 - up * s * 0.86 + g * s * 0.26 + side * q * s * 0.07, out, g, (s * 0.10, 5, s * 0.46), crest)
    w.part = "wing"
    for q in (-1, 1):                                           # folded round the back, clear of the body they cover
        f = lambda u, v: c + out * s * (0.50 - 0.06 * v) + (out * math.cos(0.35 + 1.05 * u) + side * q * math.sin(0.35 + 1.05 * u)) * (s * 0.42 + 9) * (1 - 0.30 * v) + up * s * (0.44 - 1.02 * v)
        T.sheet(w, f, (0, 0.5, 1), (0, 0.25, 0.5, 0.75, 1), lambda i, j: crest if j % 2 else coat, thick=5)


def build(w):
    feet = T.spread(N, 607, jitter=0.35)
    rng = np.random.default_rng(607)
    k = 0
    for i, d in enumerate(feet):
        wood = W.TEAMS[i % 3]
        x, y = W.tangent_pair(d)
        low, rows = T.FLOOR + 58, 7
        rad = lambda z: R * (1.10 - 0.18 * z / (rows * GAP)) + 40 * math.exp(-z / 55)
        door = i * 2.1
        for r in range(rows + 1):                               # rails between the rows of holes
            z = r * GAP
            for j in range(ROUND * 2):
                a = (j + 0.5 * (r % 2)) * math.tau / (ROUND * 2)
                o = x * math.cos(a) + y * math.sin(a)
                if r in (1, 2) and math.cos(a - door) > 0.86:
                    continue
                w.part = "bark"
                w.plate(d * (low + z) + o * rad(z), o, np.cross(d, o), (GAP * 0.37, 13, rad(z) * math.tau / (ROUND * 2) * 0.93), wood)
        for r in range(rows):
            z = (r + 0.5) * GAP
            for j in range(ROUND):
                a = (j + 0.5 * (r % 2)) * math.tau / ROUND
                o = x * math.cos(a) + y * math.sin(a)
                c = d * (low + z) + o * rad(z)
                if r < 3 and math.cos(a - door) > 0.86:
                    continue
                b = a + math.pi / ROUND                         # the post between two holes
                g = x * math.cos(b) + y * math.sin(b)
                w.part = "bark"
                if math.cos(b - door) < 0.90 or r > 2:
                    w.plate(d * (low + z) + g * rad(z), g, d, (rad(z) * math.tau / ROUND * 0.36, 13, GAP * 0.60), wood)
                if (i * 5 + r * 3 + j * 7) % 9 in (0, 4) or (r + i) % 7 == 5 and j % 3:
                    continue                                    # eaten
                acorn(w, c + o * 10, o, 21.5, T.after(wood, 1 if (r + i) % 5 else 2), T.after(wood, 2 if (r + i) % 5 else 1), k)
                k += 1
        for j in range(9):                                      # the flare of the foot
            a = j * math.tau / 9 + i
            o = x * math.cos(a) + y * math.sin(a)
            if math.cos(a - door) > 0.8:
                continue
            w.part = "root"
            w.rod([d * (low - 22) + o * (rad(0) + 6), T.ground(d, o, rad(0) + 34, 20), T.ground(d, o, rad(0) + 78, 14)], 27, 17, 34, wood, normal=W.unit, taper=lambda t: 1.15 - 0.5 * t)
        top = d * (low + rows * GAP + 14)                       # and three dead limbs, broken short
        for q in range(3):
            o = T.round_about(d, q * math.tau / 3 + i * 1.3)
            s = np.cross(d, o)
            L = (170, 140, 112)[(q + i) % 3]
            limb = [top + o * (R * 0.80 + L * 0.95 * t) + d * (72 * math.sin(1.5 * t)) + s * 26 * math.sin(3 * t + q) for t in np.linspace(0, 1, 9)]
            w.part = "limb"
            T.stem(w, limb, lambda t: 27 - 15 * t, 6, 30, wood, thick=7, stagger=0.5)
            for z in (4, 6):
                g = W.unit(o * 0.5 + s * (1 if z == 4 else -1) + d * 0.3)
                w.rod([limb[z] + g * t for t in (17, 50, 92)], 11, 10, 36, wood, normal=d, taper=lambda t: 1.2 - 0.6 * t)
            w.sow(limb[5] - d * 24, -d, W.LEDGE)
        a = door + 2.4                                          # one of the family at work
        o = x * math.cos(a) + y * math.sin(a)
        z = GAP * (3.1 + 1.2 * math.sin(i * 2.2))
        bird(w, d * (low + z) + o * (rad(z) + 44), d, o, 150, T.after(wood), T.after(wood, 2))
        for q in range(4):
            b = T.ground(d, T.round_about(d, q * math.pi / 2 + 0.5 * i), 218, 2)
            w.sow(b, b, W.BED)
    for j, d in enumerate(T.spread(34, 78, jitter=0.5)):         # those that were dropped
        if max(float(d @ f) for f in feet) > math.cos(0.42):
            continue
        g = T.round_about(d, j * 2.2)
        acorn(w, d * (T.FLOOR + 40), g, 24, W.TEAMS[j % 3], W.TEAMS[(j + 1) % 3], j)


D0 = T.spread(N, 607, jitter=0.35)[4]
X0, Y0 = W.tangent_pair(D0)
C0 = X0 * math.cos(8.4) + Y0 * math.sin(8.4)
B0 = X0 * math.cos(10.8) + Y0 * math.sin(10.8)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "store": {"pos": (D0 * 760 + C0 * 400 + D0 * 20).tolist(), "target": (D0 * 750 + C0 * 60).tolist(), "fov": 84},
    "inside": {"pos": (D0 * 520 + C0 * 30).tolist(), "target": (D0 * 900 - C0 * 40).tolist(), "fov": 96},
    "among": {"pos": (D0 * 900 - B0 * 420).tolist(), "target": (D0 * 640 + C0 * 330).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Cone", "membrane": "Roots", "cytoplasm": ("Leaf", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "ShelfStair", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Haircap", "element": "Time", "count": 18, "cap": 27, "sites": W.BED, "scale": 1.0},
    {"species": "Earthstar", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Charge", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("Rootvole", "Mass"), ("SugarGlider", "Space"), ("BarnOwl", "Charge"), ("Beetle", "Time"), ("Swallow", "Time"), ("StagBeetle", "Mass"))]
HIVES = [("Bee Hive", "Time")]
