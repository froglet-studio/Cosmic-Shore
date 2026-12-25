"""Compass palms (traveller's palms): each is a single fan, flat as a hand, and every fan in the wood stands on the same line.

It is said that they point the way, and that the cups at the feet of the leaves keep rain for whoever is walking. In
this wood both are true. Seen from the side it is a street of open hands. Seen along the line it is hardly there.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "travellers"
SEED = 907
NAME = "Compass Palms"
DESCRIPTION = "Every tree is one flat fan, as wide as a street, and every fan stands on the same line round the world. Fly across the line and there is a wall of open hands. Fly along it and the forest turns to blades. There is rain in the cups where the leaves cross."
ORIGIN = {
    "maker": "a living tree that sorts its leaves into a single plane",
    "today": "crowns are round and look the same from everywhere",
    "needs": "a crown grown in one plane, on a bearing the whole wood shares",
}
N = 21


def line(d):
    """The way every fan is spread: one bearing for the whole world, turning gently, never still anywhere."""
    v = np.array([-d[2] + 0.35 * d[1], 0.55 * math.sin(2.2 * d[0]), d[0]])
    return W.unit(v - d * (v @ d))


def fan(w, c, d, g, S, m, dom, blade, k, torn):
    s = np.cross(d, g)
    for j in range(m):
        q = (j / (m - 1) - 0.5) * 2.75
        o = W.unit(d * math.cos(q) + g * math.sin(q))
        x = np.cross(s, o)
        flip = 7 if j % 2 else -7                               # one before, one behind, as they really cross
        base = c + s * flip
        w.part = "stalk"
        w.rod([base + o * S * t for t in np.linspace(0.05, 0.50, 5)], 13, 10, S * 0.12, dom, normal=s, taper=lambda t: 1.5 - 0.7 * t)
        L = S * (0.60 + 0.05 * math.sin(j * 2.2 + k))
        w.part = "blade"
        f = lambda u, v: base + o * (S * 0.52 + L * v) + x * (u - 0.5) * S * 0.205 * (0.42 + 0.85 * math.sin(math.pi * (0.10 + 0.72 * v))) + s * (10 * math.sin(3 * v + j) + 16 * abs(u - 0.5))
        gone = lambda a, b: (a * 3 + b * 7 + j * 5 + k) % 23 == 0 or (torn and (a + b * 2 + j) % 5 == 0)
        T.sheet(w, f, (0, 0.5, 1), np.linspace(0, 1, 8), blade, skip=gone, thick=5)
    w.part = "cup"                                              # the crossing feet, and the rain in them
    for j in range(m - 2):
        q = ((j + 1) / (m - 1) - 0.5) * 2.3
        o = W.unit(d * math.cos(q) + g * math.sin(q))
        for z in (-1, 1):
            w.plate(c + o * S * 0.17 + s * z * 27, s + o * 0.25 * z, o, (S * 0.036, 6, S * 0.13), dom)


def build(w):
    feet = T.spread(N, 907, jitter=0.45)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        blade = T.after(dom, 1 + (i // 3) % 2)
        flower = T.after(dom, 2 - (i // 3) % 2)
        g = line(d)
        s = np.cross(d, g)
        young = i % 4 == 2
        H = 0 if young else (300, 215, 265)[i % 3]
        S = 300 if young else (350, 390, 330)[(i // 3) % 3]
        if not young:
            w.part = "trunk"
            at = lambda t: d * (T.FLOOR + 5 + H * t) + s * 12 * math.sin(2.5 * t + i)
            T.stem(w, [at(t) for t in np.linspace(0, 1, 10)], lambda t: 25 - 5 * t + 9 * math.exp(-9 * t), 8, 24, dom, thick=6, furrow=0.10)
        c = d * (T.FLOOR + 34 + H)
        fan(w, c, d, g, S, 13 if young else 15, dom, blade, i, i % 7 == 3)
        if not young:
            for z in (-1, 1):                                   # flowers: a ladder of boats between the stalks
                p = c + s * z * 40
                w.part = "flower"
                e = lambda t: p + d * 200 * t + s * z * 42 * math.sin(math.pi * 0.6 * t)
                w.rod([e(t) for t in np.linspace(0, 1, 6)], 9, 9, 40, dom)
                for q in range(5):
                    y = g * (1 if q % 2 else -1)
                    a = e(0.24 + 0.17 * q)
                    for h in (-1, 1):
                        w.plate(a + y * 42 + d * 12 + s * h * 9, s * h + d * 0.5, y + d * 0.45, (17, 5, 72 - 6 * q), flower)
        for q in range(3):
            b = T.ground(d, W.unit(s * (1 if q % 2 else -1) + g * (q - 1) * 0.8), 116, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 907, jitter=0.45)
D0 = F[9]
G0 = line(D0)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "hands": {"pos": (D0 * 800 + S0 * 520).tolist(), "target": (D0 * 820).tolist(), "fov": 90},
    "blades": {"pos": (D0 * 800 + G0 * 640).tolist(), "target": (D0 * 780).tolist(), "fov": 88},
    "cups": {"pos": (D0 * 640 + S0 * 150 + G0 * 40).tolist(), "target": (D0 * 900).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Leaf", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Heliconia", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "Orchid", "element": "Space", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("LeafInsect", "Mass"), ("Gecko", "Space"), ("Flittermouse", "Time"), ("Hummingbird", "Charge"), ("TreeFrog", "Space"), ("Silkmoth", "Time"))]
HIVES = []
