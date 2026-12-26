"""A kelp forest: ropes a thousand units long, all leaning with the same swell, laid over in a roof at the surface.

A kelp is held up by its floats and shaped by the water, so no plant here has a bend of its own: one slow swell is worked
out for the whole cell and every rope follows it. That is why the lanes between them open and close as a pilot goes by.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "kelpforest"
SEED = 131
NAME = "Kelp Forest"
DESCRIPTION = "Ropes of kelp rise from the core, bend with one slow swell and lie over in a roof at the rim. Weave between the ropes, then break up through the roof."
ORIGIN = {
    "maker": "living plants that hold the core with a fist of roots and are held up by a float at the foot of every blade",
    "today": "GiantKelp grows one rope from a crystal at any PlantScale; no plant bends to what flows past it",
    "needs": "a current the plants of a cell can feel, so a whole forest leans together and swings back",
}
PLANTS = T.spread(42, 3, jitter=0.85)
AXIS = W.unit(np.array([0.25, 0.93, -0.28]))
TOP = 1090.0


def swell(d, r):
    """How far the water has pushed a rope from the foot d by the time it is at radius r."""
    x = (r - T.FLOOR) / (TOP - T.FLOOR)
    to = W.unit(np.cross(AXIS, d))
    up = np.cross(d, to)
    a = 2.6 * np.dot(d, AXIS) + 1.3 * math.atan2(d[2], d[0])
    return to * 120 * x * math.sin(3.6 * x + a) + up * 62 * x * math.sin(5.4 * x + 1.7 * a)


def rope(w, d, k, i, dom):
    o = T.round_about(d, i * math.tau / 3 + k)
    top = TOP - 34 * i
    end = 0.0 if i else 1.0
    rise = lambda r: W.unit(d * r + swell(d, r) + o * (15 + 30 * max(0.0, math.sin(math.pi * (r - T.FLOOR) / (top - T.FLOOR))) ** 0.8)) * r
    P = [rise(r) for r in np.linspace(T.FLOOR + 14, top, 34)]
    go = W.unit(np.cross(AXIS, P[-1]))
    lay = W.unit(P[-1])
    s = np.cross(lay, go)
    for t in np.linspace(0.08, 1, 12):                            # at the surface it lies over, down the current
        P.append(W.unit(P[33] + go * (250 + 60 * end) * t + s * 42 * math.sin(4 * t + k + 2 * i)) * (top + 16 * math.sin(math.pi * min(1, t * 1.4)) + 7 * i))
    q = W.resample(P, 40)
    w.part = "rope"
    w.rod(q, 6.5, 6.5, 40, dom, taper=lambda t: 1.2 - 0.5 * t)
    n = len(q)
    for j in range(2, n - 1):
        c, g = q[j], W.unit(q[j + 1] - q[j - 1])
        flat = np.linalg.norm(c) > top - 6
        a = T.round_about(g, j * 2.4 + i + k)
        if flat:
            a = np.cross(W.unit(c), g) * (1 if j % 2 else -1)
        f = W.unit(a + g * 0.55)
        w.part = "float"
        w.add(c + f * 11, W.frame(f, g), (7.5, 7.5, 12), W.BLUE)
        w.part = "blade"
        L = 74 * (0.62 + 0.5 * j / n)
        h = W.unit(a * 0.8 + g * 0.35 + W.unit(np.cross(AXIS, c)) * 0.75)
        face = W.unit(np.cross(h, np.cross(W.unit(c), h) + 0.01)) if flat else np.cross(h, g)
        b = c + f * 18
        m = b + h * L * 0.5
        e = W.unit(h + W.unit(np.cross(AXIS, c)) * 0.5 - g * 0.15)
        w.plate(b + h * L * 0.26, face, h, (20, 2.4, L * 0.46), dom)
        w.plate(m + e * L * 0.27, W.unit(face + g * 0.25), e, (14, 2.2, L * 0.48), dom if j % 4 else W.BLUE)
    return q


def build(w):
    for k, d in enumerate(PLANTS):
        dom = W.TEAMS[k % 3]
        ropes = 3 if (k // 3) % 2 else 2
        for i in range(ropes):
            q = rope(w, d, k, i, dom)
            if i == 0:
                c = q[len(q) // 2]
                w.sow(c - W.unit(c) * 8, -W.unit(c), W.WATER)
        w.part = "holdfast"                                        # a fist of roots over the rock
        for j in range(8):
            o = T.round_about(d, j * math.tau / 8 + k)
            s = np.cross(d, o)
            L = 74 + 26 * math.sin(j * 2.1 + k)
            w.rod([T.ground(d, W.unit(o + s * 0.35 * math.sin(4 * t + j)), 9 + L * t, 40 * (1 - t) ** 1.7 + 3) for t in np.linspace(0, 1, 6)], 8, 7, 20, dom if j % 4 else W.BLUE, taper=lambda t: 1.25 - 0.8 * t)
        for a in (0.7, 3.5):
            b = T.ground(d, T.round_about(d, a + k), 128, 2)
            w.sow(b, b, W.BED)
    w.part = "stone"                                               # urchin-cropped cobbles between them
    for k, d in enumerate(T.spread(84, 8, jitter=0.9)):
        o = T.round_about(d, k)
        z = 13 + 11 * ((k * 0.618) % 1)
        w.plate(d * (T.FLOOR - 7 + 1.35 * z), W.unit(d + o * 0.25), T.round_about(d, k * 1.7), (z * 1.5, z, z * 1.9), W.TEAMS[k % 3] if k % 3 else W.BLUE)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, blade=W.TEAMS[0], rope=W.TEAMS[1], stone=W.TEAMS[2], holdfast=W.TEAMS[2])


A = PLANTS[int(np.argmin(np.abs(PLANTS @ AXIS)))]
UA, VA = W.unit(np.cross(AXIS, A)), np.cross(A, W.unit(np.cross(AXIS, A)))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.84, "centreOrigin": True, "fov": 48},
    "lane": {"pos": (W.unit(A + VA * 0.28) * 760 - UA * 260).tolist(), "target": (W.unit(A + VA * 0.2 + UA * .5) * 800).tolist(), "fov": 84},
    "up": {"pos": (W.unit(A + VA * 0.3) * 500).tolist(), "target": (W.unit(A + UA * 0.2) * 1050).tolist(), "fov": 88},
    "roof": {"pos": (A * 1240 - UA * 520).tolist(), "target": (A * 1040 + UA * 100).tolist(), "fov": 74},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Kelp", "cytoplasm": ("Minnow", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.3},
    {"species": "Anemone", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.4},
    {"species": "Anemone", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.2},
    {"species": "SeaFan", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.WATER, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Diadem", "Time"), ("Diadem", "Mass"), ("Octopus", "Space"), ("Glasscud", "Time"), ("Glasscud", "Charge"), ("Wisp", "Time"))]
HIVES = []
