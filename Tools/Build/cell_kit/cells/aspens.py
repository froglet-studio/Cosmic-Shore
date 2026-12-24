"""One aspen: thirty six trunks that are a single plant, rooted in the rim, its crowns turned in toward the light.

An aspen wood is one root with many stems. Here the root is a net along the membrane and the stems grow inward, so a
pilot flies between bare columns that close in, with the sky underfoot. It is autumn. Every tree lets its leaves go in a
turning column that falls all the way to the core, and they lie there in drifts.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "aspens"
SEED = 91
NAME = "Falling Aspens"
DESCRIPTION = "Thirty six trunks grow inward from one root around the rim, and their leaves fall to the core in turning columns. Ride a column down, then weave back up between the trunks."
ORIGIN = {
    "maker": "one living plant that sent up stem after stem from a single root, dropping its leaves as the light goes",
    "today": "flora seed new plants near old ones, each on its own crystal; a grazed leaf is gone at once and nothing falls",
    "needs": "a plant that spreads by its root, so many stems share one life, and a season that lets go of leaves as loose mass",
}
TREES = T.spread(36, 6, jitter=0.75)
RIM = 1150.0


def stem_at(d, k):
    a, b = T.round_about(d, k * 2.4), T.round_about(d, k * 1.3 + 1)
    h = (420, 340, 480)[k % 3]
    return lambda t: d * (RIM - 16 - h * t) + a * 30 * math.sin(2.4 * t + k) * t + b * 12 * math.sin(5 * t + k)


def tree(w, d, k, dom, rng):
    wood = W.TEAMS[(k + 1) % 3]                                      # the trunk is never the colour of its own leaves
    p = stem_at(d, k)
    path = [p(t) for t in np.linspace(0, 1, 26)]
    eye = lambda row, i: (row * 5 + i * 3 + k) % 13 == 0
    w.part = "trunk"
    T.stem(w, path, lambda t: 17 * (1 - 0.66 * t) + 16 * math.exp(-t / 0.05), 6, 37, lambda row, i: W.BLUE if eye(row, i) else wood, thick=4.5, twist=0.3, stagger=0.0, fill=0.92, long=0.95)
    w.part = "twig"
    n = 22
    for j in range(n):
        t = 0.36 + 0.62 * j / (n - 1)
        c = p(t)
        go = W.unit(p(min(1, t + 0.03)) - p(t - 0.03))
        o = T.round_about(go, j * W.GOLDEN + k)
        L = 30 + 72 * math.sin(math.pi * min(1, 0.12 + 0.95 * (t - 0.36) / 0.62)) ** 0.8
        g = W.unit(o + go * 0.75)
        r = 17 * (1 - 0.66 * t) + 5
        tip = c + g * (r + L)
        w.rod([c + g * r, c + g * (r + L * 0.55), tip + go * 5], 4.2, 4.2, max(18, L / 2), wood, taper=lambda x: 1.2 - 0.5 * x)
        for i in range(4):
            q = T.round_about(g, i * 1.7 + j)
            at = tip - g * (0.34 * L * i) + W.unit(q + g * 0.4) * 17
            f = W.unit(q * 0.6 + np.cross(g, q) * 0.9 + d * 0.3 * math.sin(3 * i + j))
            w.plate(at, f, W.unit(q + g * 0.5), (17, 2.2, 17), dom)
        if j % 9 == 4:
            w.sow(tip + g * 14, -d, W.LEDGE)


def fall(w, d, k, dom, rng):
    """The leaves it let go: a loosening turn down to the core, then a drift."""
    p = stem_at(d, k)(1.0)
    u, v = W.tangent_pair(d)
    top, low = float(np.dot(p, d)) - 24, T.FLOOR + 26
    n = max(10, int((top - low) / 6.0))
    w.part = "falling"
    for j in range(n):
        t = j / n
        a = j * 0.20 + math.pi * (j % 2) + k                      # two streams of leaves, winding round each other
        r = 24 + 52 * t ** 0.8
        o = u * math.cos(a) + v * math.sin(a)
        at = p * (1 - t) + d * low * t + o * r
        f = W.unit(d * math.cos(j * 1.1) + o * math.sin(j * 1.1) + np.cross(d, o) * 0.4)
        w.plate(at, f, np.cross(f, o) + o * 0.3, (20, 2.4, 20), dom if j % 6 else W.BLUE)
    w.part = "drift"
    for j in range(22):
        o = T.round_about(d, j * W.GOLDEN)
        r = 13.5 * math.sqrt(j + 0.3)
        at = T.ground(d, o, r * 1.35, 5 + 15 * math.exp(-(r / 40) ** 2))
        w.plate(at, W.unit(d + T.round_about(d, j * 1.9) * 0.33), T.round_about(d, j * 0.8), (18, 2.4, 18), dom if j % 7 else W.BLUE)
    b = T.ground(d, T.round_about(d, k), 104, 2)
    w.sow(b, b, W.BED)
    b = T.ground(d, T.round_about(d, k + 2.5), 118, 2)
    w.sow(b, b, W.BED)


def root(w):
    """The one root: a net round the rim from stem to stem, thickest at the stems, with hair roots."""
    w.part = "root"
    pairs = sorted({tuple(sorted((i, int(j)))) for i in range(len(TREES)) for j in np.argsort(-(TREES @ TREES[i]))[1:4]})
    for k, (i, j) in enumerate(pairs):
        a, b = TREES[i], TREES[j]
        s = W.unit(np.cross(a, b))
        g = math.acos(float(np.dot(a, b)))
        p = lambda t: W.unit((a * math.sin(g * (1 - t)) + b * math.sin(g * t)) / math.sin(g) + s * 0.055 * math.sin(math.pi * t) * math.sin(5 * t + k)) * (RIM + 3 - 7 * math.sin(3 * math.pi * t) ** 2)
        w.rod([p(t) for t in np.linspace(0.07, 0.93, 26)], 12, 7, 33, lambda q, n, i=i, j=j: W.TEAMS[(i if q < n / 2 else j) % 3], normal=W.unit, taper=lambda t: 0.75 + 0.75 * abs(2 * t - 1) ** 2)
        for m in range(4):
            t = 0.2 + 0.2 * m
            q, side = p(t), s * (1 if m % 2 else -1)
            f = W.unit(b - a)
            w.rod([W.unit(q + side * (10 + 58 * x) + f * 24 * x * x) * (RIM + 2) for x in np.linspace(0, 1, 5)], 4.5, 3.5, 21, W.BLUE, normal=W.unit, taper=lambda x: 1.15 - 0.6 * x)
        c = p(0.5)
        w.sow(c - W.unit(c) * 9, -W.unit(c), W.WATER)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3], w.rng)
    root(w)
    for k, d in enumerate(TREES):
        fall(w, d, k, W.TEAMS[k % 3], w.rng)


A, B = TREES[7], TREES[int(np.argsort(-(TREES @ TREES[7]))[1])]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.84, "centreOrigin": True, "fov": 48},
    "between": {"pos": (W.unit(A + B + np.cross(A, B)) * 900).tolist(), "target": (W.unit(A - np.cross(A, B) * .8) * 820).tolist(), "fov": 84},
    "column": {"pos": (A * 640 + T.round_about(A, 1) * 190).tolist(), "target": (A * 600).tolist(), "fov": 88},
    "drift": {"pos": (W.unit(A + B) * 500).tolist(), "target": (W.unit(A * 2 - B) * 520).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Knot", "membrane": "Roots", "cytoplasm": ("Leaf", "streams"), "sky": "River"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.5},
    {"species": "Fiddlehead", "element": "Space", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.3},
    {"species": "Haircap", "element": "Time", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.2},
    {"species": "BeardLichen", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.0},
    {"species": "GlowThreads", "element": "Time", "count": 14, "cap": 20, "sites": W.WATER, "scale": 1.2},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 16, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Trumpet", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Swift", "Space"), ("Swift", "Charge"), ("Tern", "Time"), ("Beetle", "Mass"), ("Rootvole", "Time"), ("Wisp", "Space"))]
HIVES = [("Bee Hive", "Space")]
