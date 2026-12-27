"""One gust in October: a wood's leaves let go together and go round the core in a long turning tunnel.

Leaves do not drop, they slip: each slides on the air edge first until it stalls, then slides the other way. So along the
tunnel they stand at every tilt, and the wall of it opens and shuts like a crowd of hands. Three trees gave them, so
there are three shapes: a star-cut maple, a fan of ginkgo and a waved oak.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "leaffall"
SEED = 449
NAME = "Leaf Fall"
DESCRIPTION = "Giant autumn leaves turn round the core on one gust, a tunnel with walls of maple, ginkgo and oak. Ride down the middle, or slip out between two leaves as they tilt."
ORIGIN = {
    "maker": "living trees letting go of a year's leaves in one afternoon",
    "today": "a plant's loose parts vanish where they come off",
    "needs": "leaves that ride the wake of whoever passes, so a fast lap leaves a tunnel behind it",
}
AXIS = W.unit(np.array([-0.35, 0.85, 0.40]))
UA, VA = W.tangent_pair(AXIS)
TURNS = 1.55


def gust(t):
    """The tunnel's middle line, from high over one pole, twice round, down to the far shore."""
    a = t * TURNS * math.tau
    lat = 1.0 - 2.0 * t
    r = 850 - 150 * abs(2 * t - 1) ** 3 + 45 * math.sin(a * 1.5)
    return ((UA * math.cos(a) + VA * math.sin(a)) * math.cos(lat) + AXIS * math.sin(lat)) * r


def lobe(w, c, up, g, L, wide, dom, n, k, rib):
    """A pointed lobe: a midrib, and ribs of blade slanting off it both ways."""
    s = np.cross(up, g)
    w.part = "rib"
    w.plate(c + g * L * 0.5 + up * 3, up, g, (6, 5, L * 0.96), rib)
    w.part = "blade"
    for i in range(n):
        t = (i + 0.5) / n
        x = wide * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.8 * (1.0 if i % 2 else 0.86)
        for q in (-1, 1):
            h = W.unit(s * q + g * 0.70)
            w.plate(c + g * L * t * 0.94 + h * x * 0.56 - up * 0.05 * x, W.unit(up + s * q * 0.16), h, (L / n * 0.78, 3.5, x), W.BLUE if (i + k + (q > 0)) % 23 == 0 else dom)


def maple(w, c, up, g, S, dom, k):
    s = np.cross(up, g)
    for i, (a, l) in enumerate(((0, 1.0), (0.95, 0.86), (-0.95, 0.86), (1.95, 0.52), (-1.95, 0.52))):
        h = g * math.cos(a) + s * math.sin(a)
        lobe(w, c + h * 7, up, h, S * l, S * 0.33 * l ** 0.5, dom, 5 if l > 0.6 else 3, k + i, dom)
    stalk(w, c, up, -g, S * 0.75, dom)


def oak(w, c, up, g, S, dom, k):
    s = np.cross(up, g)
    a = c - g * S * 0.55
    w.part = "rib"
    for i in range(4):
        w.plate(a + g * S * 1.72 * (i + 0.5) / 4 + up * 3, up, g, (8 - i, 5, S * 0.41), dom)
    w.part = "blade"
    for i in range(6):                                          # round lobes, each a short fan of three
        t = (i + 0.7) / 6.4
        x = S * 0.50 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.8
        for q in (-1, 1):
            for j in (-1, 0, 1):
                h = W.unit(s * q + g * (0.42 + 0.42 * j))
                l = x * (1 if j == 0 else 0.82)
                w.plate(a + g * S * 1.66 * t + g * j * 6 + h * (6 + l / 2), W.unit(up + s * q * 0.14), h, (S * 0.088, 3.5, l), W.BLUE if (i * 3 + j + k + q) % 29 == 0 else dom)
    stalk(w, a, up, -g, S * 0.38, dom)


def ginkgo(w, c, up, g, S, dom, k):
    s = np.cross(up, g)
    a0 = c - g * S * 0.5
    w.part = "blade"
    for i in range(16):                                         # veins that fork and never cross, and a notch in the middle
        a = (i - 7.5) * 0.128
        h = g * math.cos(a) + s * math.sin(a)
        L = S * (1.36 - (0.30 if i in (7, 8) else 0) + 0.05 * math.sin(i * 2.1))
        for j, (t0, t1) in enumerate(((0.26, 0.62), (0.64, 1.0))):
            if j == 0 and i % 2:
                continue
            m = (t0 + t1) / 2
            wide = L * m * 0.128 * (1.85 if j == 0 else 0.92)
            b = a0 + (g * math.cos(a + (0.064 if j == 0 else 0)) + s * math.sin(a + (0.064 if j == 0 else 0))) * L * m
            w.plate(b + up * 9 * math.sin(a * 2.6) * m, up + s * 0.3 * math.cos(a * 2.6), h, (wide, 3.5, L * (t1 - t0) * 0.95), W.BLUE if j == 1 and (i + k) % 15 == 3 else dom)
    stalk(w, a0 + g * S * 0.24, up, -g, S * 0.95, dom)


def stalk(w, c, up, g, L, dom):
    w.part = "stalk"
    pts = [c + g * L * t + up * L * 0.20 * t * t for t in np.linspace(0.02, 1, 5)]
    w.rod(pts, 6.5, 6, L / 3.1, dom, normal=up)


SHAPE = (maple, ginkgo, oak)


def build(w):
    rng = np.random.default_rng(SEED)
    path = W.resample([gust(t) for t in np.linspace(0, 1, 500)], 10)
    p, g, x, y = T.frames(path)
    n = 150
    for k in range(n):                                          # round the wall of the tunnel by the golden angle
        i = int((k + 0.5) / n * (len(p) - 1))
        a = k * 2.39996
        t = k / n
        o = x[i] * math.cos(a) + y[i] * math.sin(a)
        R = 186 + 30 * math.sin(k * 1.7)
        S = 138 + 26 * math.sin(k * 2.9)
        c = p[i] + o * R
        lo = 428 + S * 0.9
        if np.linalg.norm(c) < lo:
            c = W.unit(c) * lo
        slip = 0.68 * math.sin(k * 1.31)                        # which way it is sliding just now
        go = W.unit(g[i] * math.cos(k * 0.77) + np.cross(o, g[i]) * math.sin(k * 0.77))
        up = W.unit(o * math.cos(slip) + np.cross(go, o) * math.sin(slip))
        go = W.unit(go - up * np.dot(go, up))
        SHAPE[k % 3](w, c, up, go, S * (0.97, 0.84, 1.0)[k % 3], W.TEAMS[k % 3], k)
        if k % 4 == 0:
            w.sow(c + o * 22, o, W.LEDGE)
    for k, d in enumerate(T.spread(36, 31, jitter=0.6)):        # those already down, lying as they fell
        S = 60 + 14 * math.sin(k * 2.1)
        o = T.round_about(d, k * 2.2)
        up = W.unit(d + o * 0.18 * math.sin(k * 3.7))
        go = T.round_about(up, k * 1.9)
        SHAPE[(k + k // 3) % 3](w, d * (T.FLOOR + 18), up, go, S, W.TEAMS[(k + k // 3) % 3], k)
        b = T.ground(d, o, 100, 2)
        w.sow(b, b, W.BED)


def V(t, dt=0.0, off=0.0):
    return (gust(t + dt) + W.unit(gust(t)) * off).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tunnel": {"pos": V(0.40), "target": V(0.40, 0.07), "fov": 92},
    "leaf": {"pos": V(0.62, 0, 60), "target": V(0.62, 0.035, -40), "fov": 80},
    "down": {"pos": (gust(0.5) * 0.72).tolist(), "target": (gust(0.56) * 0.60).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Digger", "membrane": "Squirrels", "cytoplasm": ("Teahouse", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Earthstar", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "LanternCap", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Samara", "Time"), ("Samara", "Charge"), ("Porcupine", "Mass"), ("Porcupine", "Time"), ("Stag", "Time"), ("BarnOwl", "Space"), ("LeafInsect", "Time"))]
HIVES = [("Bee Hive", "Time")]
