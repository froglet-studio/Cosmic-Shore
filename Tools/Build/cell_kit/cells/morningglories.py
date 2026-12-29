"""Morning glories at the minute the sun reaches them: rolled up like umbrellas on one side of the world, wide open on the other.

A morning glory opens once. It untwists at dawn, stands as a trumpet until noon, and by evening it is a wet scrap. So the line
between rolled and open is the line of sunrise.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "morningglories"
SEED = 941
NAME = "Morning Glories"
DESCRIPTION = "Trumpets as wide as a square, climbing strings from the ground to the sky, at the minute the sun comes round. On the dark side they are rolled up like umbrellas. On the bright side they stand open, and you can fly in at the star and out at the throat."
ORIGIN = {
    "maker": "a living vine that opens each flower once, at sunrise",
    "today": "a flower is open from the moment it grows",
    "needs": "a flower that untwists as light reaches it, so a cell has a morning that travels",
}
N = 15
SUN = W.unit(np.array([0.78, 0.35, -0.52]))


def day(p):
    q = max(0.0, min(1.0, (float(W.unit(p) @ SUN) + 0.42) / 0.75))
    return q * q * (3 - 2 * q)


def trumpet(w, c, g, S, dom, star, k):
    """From the throat at c out along g. Rolled, it is a twisted spindle; open, a wheel with five pale rays."""
    q = day(c)
    x, y = W.tangent_pair(g)

    def f(a, v):
        shut = S * (0.17 + 0.19 * math.sin(math.pi * min(1, v * 1.02)) ** 0.8) * (1 + 0.24 * math.cos(5 * a))
        wide = S * (0.27 + 0.10 * v + 0.72 * max(0, v - 0.38) ** 1.4 / 0.62 ** 1.4)
        r = shut * (1 - q) + wide * q
        b = a + k + 2.6 * v * (1 - q)
        h = S * (1.75 * v * (1 - q) + (1.10 * v - 0.10 * v ** 4) * q)
        return c + (x * math.cos(b) + y * math.sin(b)) * r + g * h
    n, m = 20, 8
    w.part = "trumpet"
    T.sheet(w, f, [math.tau * i / n for i in range(n + 1)], np.linspace(0, 1, m + 1), lambda i, j: star if i % 4 == 0 and j > 1 else dom, thick=6)
    w.part = "calyx"
    for z in range(5):
        a = z * math.tau / 5 + k
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * S * 0.33 - g * S * 0.02, o, g, (S * 0.16, 6, S * 0.30), T.after(dom) if T.after(dom) != star else T.after(dom, 2))


def heart(w, p, o, up, L, dom):
    """A heart-shaped leaf, hung by its notch."""
    s = np.cross(up, o)
    f = lambda u, v: p + o * L * (v - 0.14 * abs(2 * u - 1) * (1 - v)) + s * (u - 0.5) * L * 1.15 * math.sin(math.pi * (0.24 + 0.72 * v)) ** 0.8 - up * L * (0.34 * v * v - 0.16 * abs(2 * u - 1))
    w.part = "leaf"
    T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(0, 1, 5), dom, thick=4)


def build(w):
    feet = T.spread(N, 941, jitter=0.35)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        star = T.after(dom, 1 + (i // 3) % 2)
        green = T.after(dom, 2 - (i // 3) % 2)
        lean = T.round_about(d, i * 2.1)
        x, y = W.tangent_pair(d)
        H = 700
        mid = lambda t: d * (T.FLOOR + 6 + H * t) + lean * 70 * math.sin(math.pi * t)
        w.part = "string"
        w.rod([mid(t) for t in np.linspace(0, 1, 24)], 7, 7, 46, green)
        tw = lambda t: 9.5 * math.pi * t + i
        vine = lambda t: mid(t) + (x * math.cos(tw(t)) + y * math.sin(tw(t))) * (30 - 6 * t)
        w.part = "vine"
        w.rod([vine(t) for t in np.linspace(0.0, 0.97, 90)], 13, 11, 30, green, normal=lambda p, d=d: p - d * (p @ d))
        n = 4
        for j in range(n):
            t = 0.17 + 0.235 * j
            a = j * 2.4 + i * 1.1
            o = W.unit(T.round_about(d, a) + SUN * 0.35 - d * 0.1)
            o = W.unit(o - d * (o @ d))
            p = mid(t) + o * 34
            g = W.unit(o + d * 0.42)
            S = (128, 112, 100, 82)[j] * (1.0 + 0.08 * math.sin(i + j))
            c = p + g * 70
            w.part = "stalk"
            w.rod([p, p + g * 34, c - g * 5], 10, 10, 24, green)
            trumpet(w, c, g, S, dom, star, j)
            for z in (1, 2):
                b = T.round_about(d, a + math.pi + (z - 1.5) * 1.5)
                heart(w, mid(t + 0.07 * z - 0.05) + b * 36, W.unit(b + d * 0.25), d, 96 - 7 * j, green)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 96, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 941, jitter=0.35)
E1 = max(F, key=lambda d: d @ SUN)
E2 = min(F, key=lambda d: d @ SUN)
E3 = min(F, key=lambda d: abs(d @ SUN + 0.05))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "morning": {"pos": (E1 * 800 + W.tangent_pair(E1)[0] * 520).tolist(), "target": (E1 * 790).tolist(), "fov": 90},
    "sunrise": {"pos": (E3 * 800 + np.cross(E3, SUN) * 560).tolist(), "target": (E3 * 780).tolist(), "fov": 96},
    "night": {"pos": (E2 * 800 + W.tangent_pair(E2)[1] * 480).tolist(), "target": (E2 * 780).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Beekeeper", "membrane": "Weatherworks", "cytoplasm": ("Petal", "streams"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 9, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Poppy", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Marram", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Mass"), ("Butterfly", "Charge"), ("Bee", "Space"), ("Silkmoth", "Mass"), ("Swallow", "Charge"))]
HIVES = [("Bee Hive", "Mass")]
