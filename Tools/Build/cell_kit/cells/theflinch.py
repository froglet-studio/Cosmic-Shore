"""The sensitive plant, a moment after something touched it.

The leaf that was touched has shut and dropped, and it has told the next, and that one the next. The news is a third of the
way round the world. On this side everything is folded, on that side nothing knows yet, and between them runs the edge.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "theflinch"
SEED = 929
NAME = "The Flinch"
DESCRIPTION = "A thicket of leaves that shut when they are touched, one moment after something touched them. Behind you every leaf is folded and hanging. Ahead they are still spread wide, because nobody has told them yet. The edge between the two runs right round the world."
ORIGIN = {
    "maker": "a living plant that can be startled",
    "today": "a plant does not know that its neighbour was hit",
    "needs": "a plant that folds when it is brushed and passes the fold on, so a pilot leaves a wake through a wood",
}
N = 27
TOUCH = W.unit(np.array([0.55, 0.62, 0.56]))


def awake(p):
    """1 where nothing has happened yet, 0 where the leaf is shut: the news has gone 95 degrees and its edge is ragged."""
    a = math.acos(max(-1, min(1, float(W.unit(p) @ TOUCH))))
    a += 0.10 * math.sin(5 * math.atan2(p[2], p[0]))
    q = max(0.0, min(1.0, (a - 1.30) / 0.75))
    return q * q * (3 - 2 * q)


def frond(w, p, o, d, L, dom, back, k):
    """One leaf: a stalk that drops, four ribs that close like fingers, and leaflets that shut face to face."""
    s0 = np.cross(d, o)
    q = awake(p + o * L)
    droop = 0.50 - 1.35 * (1 - q)
    g = W.unit(o * math.cos(droop) + d * math.sin(droop))
    w.part = "stalk"
    w.rod([p + g * L * t for t in np.linspace(0.04, 1, 5)], 10, 10, L * 0.24, dom)
    e = p + g * L
    up = np.cross(s0, g)
    up = up if up @ d > 0 else -up
    for j in range(4):
        a = (j - 1.5) * (0.10 + 0.40 * q)
        r = W.unit(g * math.cos(a) + s0 * math.sin(a) - up * (0.15 + 0.5 * (1 - q)))
        m = np.cross(up, r)
        m = W.unit(m)
        n_ = np.cross(r, m)
        R = 178 - 16 * abs(j - 1.5)
        sag = lambda t: e + r * (8 + R * t) - d * 26 * q * t * t + m * (j - 1.5) * 13 * (1 - q)
        w.part = "rib"
        w.rod([sag(t) for t in np.linspace(0, 1, 5)], 6, 5, R * 0.24, dom)
        w.part = "leaflet"
        for i in range(8):
            t = 0.12 + 0.115 * i
            z = max(0.0, min(1.0, awake(sag(t)) * 1.0))
            B = 58 * math.sin(math.pi * (0.24 + 0.62 * t)) ** 0.7
            for h in (-1, 1):
                b = W.unit(m * h * math.cos(1.36 * (1 - z)) + n_ * math.sin(1.36 * (1 - z)) + r * (0.12 + 0.75 * (1 - z)))
                f = W.unit(np.cross(r, b)) * h
                w.plate(sag(t) + b * (5 + B * 0.5), f, b, (17.5, 4, B), back if z < 0.5 else dom)


def puff(w, c, d, R, dom, k):
    w.part = "puff"
    for i in range(30):
        y = 1 - 2 * (i + 0.5) / 30
        a = i * W.GOLDEN + k
        x_, z_ = W.tangent_pair(d)
        o = d * y + (x_ * math.cos(a) + z_ * math.sin(a)) * math.sqrt(1 - y * y)
        w.plate(c + o * R * 0.68, np.cross(o, d + x_ * 0.1), o, (6, 5, R * 0.62), dom)
        w.plate(c + o * R * 1.08, o, np.cross(o, d + x_ * 0.1), (9, 6, 9), dom)


def build(w):
    feet = T.spread(N, 929, jitter=0.4)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        back = T.after(dom, 1 + (i // 3) % 2)
        pink = T.after(dom, 2 - (i // 3) % 2)
        H = (330, 450, 390, 500)[i % 4]
        lean = T.round_about(d, i * 2.3)
        at = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 60 * math.sin(1.6 * t)
        w.part = "stem"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 16)], lambda t: 16 - 7 * t, 5, 32, dom, thick=6, stagger=0.5)
        w.part = "thorn"
        for j in range(7):
            o = T.round_about(d, j * W.GOLDEN + i)
            t = 0.08 + 0.12 * j
            w.plate(at(t) + o * (31 - 7 * t), d, W.unit(o - d * 0.5), (7, 7, 22), dom)
        for j in range(4):
            t = 0.52 + 0.155 * j
            o = T.round_about(d, i * 1.1 + j * 1.75)
            frond(w, at(t) + o * 9, o, d, 96, dom, back, j)
        if i % 2 == 0:
            for j in range(2):
                o = T.round_about(d, i * 1.1 + 0.85 + j * 1.75)
                p = at(0.66 + 0.2 * j)
                g = W.unit(o + d * 0.9)
                w.part = "stalk"
                w.rod([p + g * u for u in (14, 50, 86)], 8, 8, 30, dom)
                puff(w, p + g * 132, d, 44, pink, i + j)
        for j in range(2):
            b = T.ground(d, T.round_about(d, i + j * math.pi), 92, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 929, jitter=0.4)
E0 = W.unit(W.tangent_pair(TOUCH)[0] + TOUCH * -0.12)            # on the edge
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "edge": {"pos": (E0 * 1120 + W.tangent_pair(TOUCH)[1] * 200).tolist(), "target": (E0 * 700).tolist(), "fov": 98},
    "shut": {"pos": (TOUCH * 1090 + W.tangent_pair(TOUCH)[0] * 260).tolist(), "target": (TOUCH * 760).tolist(), "fov": 92},
    "open": {"pos": (-TOUCH * 1100 + W.tangent_pair(TOUCH)[1] * 240).tolist(), "target": (-TOUCH * 760).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Abitofftheside", "membrane": "Canopy", "cytoplasm": ("Wager", "clumps"), "sky": "Veil"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Saxifrage", "element": "Charge", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Morel", "element": "Mass", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Grasshopper", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Space"), ("Ant", "Charge"), ("Mantid", "Time"))]
HIVES = [("Bee Hive", "Space")]
