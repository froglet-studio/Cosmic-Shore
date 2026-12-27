"""Honesty gone to seed: the seeds have dropped, the pods have peeled, and what is left on the stalks is moons.

A pod of this plant is two lids and a window between them. When the lids fall the window stays, a skin so thin that light
goes through it, in a rim with a small beak. Some here still have a lid, some show the seeds pressed against the pane,
and some panes have torn, which is the way through.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "honesty"
SEED = 569
NAME = "Honesty"
DESCRIPTION = "A thicket of seed-heads like paper moons, each a bright pane in a beaked rim. Thread the torn ones as rings, and watch the whole ones turn edge on as you pass."
ORIGIN = {
    "maker": "living plants that hold a window up behind their seeds so the seeds are seen",
    "today": "prisms are solid; a vessel hides behind anything",
    "needs": "a pane that shows the shadow of whoever is behind it, and tears when it is flown through",
}
STALKS = T.spread(17, 179, jitter=0.35)
DOMS = T.share([1 + 0.002 * k for k in range(17)])


def moon(w, c, n, up, R, dom, k):
    """A rim, a pane in long gores, a beak, a stalk. One in three is torn, one in four still shows its seeds."""
    x = W.unit(up - n * np.dot(up, n))
    y = np.cross(n, x)
    wide = 0.80
    at = lambda a, r: c + x * math.cos(a) * r * R + y * math.sin(a) * r * R * wide
    w.part = "rim"
    m = 18
    for i in range(m):
        a, b = i * math.tau / m, (i + 1) * math.tau / m
        p, q = at(a, 1.0), at(b, 1.0)
        w.add((p + q) / 2, W.frame(q - p, n), (9, 11, np.linalg.norm(q - p) * 0.93), dom)
    w.plate(c + x * (R + 17), n, x, (6, 7, 27), dom)
    torn = k % 3 == 0
    w.part = "pane"
    if not torn:
        rows = 5
        for i in range(rows):
            v = ((i + 0.5) / rows * 2 - 1) * 0.92
            L = 2 * math.sqrt(max(0.05, 1 - v * v)) * R * 0.90
            half = 2 if L > R * 0.9 else 1
            for j in range(half):
                off = (j - (half - 1) / 2) * L / half
                w.plate(c + y * v * R * wide * 0.94 + x * off, n + y * 0.10 * (1 if i % 2 else -1), x, (2 * R * wide / rows * 0.84, 3, L / half * 0.95), T.after(dom))
        if k % 4 == 1:
            w.part = "seed"
            for i in range(5):
                a = i * math.tau / 5 + k
                e = at(a, 0.46) + n * 9
                w.plate(e, n, x + y * math.sin(a), (R * 0.21, 7, R * 0.24), T.after(dom, 2))
                w.plate((e + at(a, 0.93)) / 2 + n * 4, n, at(a, 0.93) - e, (4, 4, R * 0.26), T.after(dom, 2))
    else:                                                       # shreds left along the rim
        for i in range(0, 12, 2 if k % 2 else 3):
            a = i * math.tau / 12 + k
            p, q = at(a, 0.93), at(a + 0.2, 0.66)
            w.add((p + q) / 2, W.frame(q - p, n), (R * 0.20, 3, np.linalg.norm(q - p) * 0.9), T.after(dom))
    if k % 7 == 5:                                              # a lid just coming away
        w.part = "lid"
        h = W.unit(x + n * 0.55)
        for i in range(5):
            v = (i - 2) / 2.5
            L = 2 * math.sqrt(1 - (v * 0.92) ** 2) * R * 0.88
            w.plate(c + n * R * 0.58 + y * v * R * wide * 0.92 - x * R * 0.10, W.unit(n - x * 0.55), h, (R * 0.30, 5, L), dom)


def plant(w, d, k, dom):
    rng = np.random.default_rng(2100 + k)
    H = 600 + 50 * math.sin(k * 2.3)
    lean = T.round_about(d, k * 2.1)
    axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * (50 * t * t + 14 * math.sin(5 * t))
    w.part = "stem"
    w.rod([axis(t) for t in np.linspace(0, 1, 20)], 15, 14, 34, dom, normal=lean, fill=0.95, taper=lambda t: 1.25 - 0.75 * t)
    n = 0
    for i in range(6):                                          # side shoots, each with its own few moons
        t = 0.26 + 0.70 * i / 5
        o = T.round_about(d, i * 2.39996 + k)
        L = 225 * (1.08 - 0.55 * t)
        p = lambda s: axis(t) + o * L * s + d * L * 0.62 * s ** 1.6
        if i < 5:
            w.part = "stem"
            w.rod([p(s) for s in np.linspace(0.05, 1, 9)], 9, 9, 31, dom, normal=d, fill=0.94, taper=lambda s: 1.15 - 0.5 * s)
        for j in range(3 if i < 5 else 2):
            s = (0.42, 0.72, 1.0)[j]
            a = p(s) if i < 5 else axis(0.93 + 0.07 * j)
            g = W.unit(T.round_about(d, i * 2.4 + j * 2.6 + k) * 0.9 + d * 0.55 + (o * 0.7 if j == 2 else 0))
            R = 60 + 15 * rng.random() - 7 * (j == 2)
            e = a + g * 30
            w.part = "stem"
            w.rod([a + g * 5, e], 5.5, 5.5, 30, dom, normal=d)
            c = e + g * (R + 5)
            if np.linalg.norm(c) + R + 32 > 1168:
                c = W.unit(c) * (1168 - R - 32)
            face = W.unit(np.cross(g, T.round_about(g, 2.2 * n + k)))
            moon(w, c, face, g, R, dom, n + k)
            n += 1
        if i in (1, 3):
            w.sow(p(0.3) + d * 9, d, W.LEDGE)
    for i in range(7):                                          # broad toothed leaves at the foot
        o = T.round_about(d, i * math.tau / 7 + k)
        T.leaf(w, T.ground(d, o, 24, 16), W.unit(o + d * 0.42), d, 104, 66, T.after(dom), fold=0.3, thick=4)
    for i in range(3):
        b = T.ground(d, T.round_about(d, i * math.tau / 3 + k + 0.4), 142, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(STALKS):
        plant(w, d, k, DOMS[k])
    for k, d in enumerate(T.spread(40, 29, jitter=0.6)):        # fallen moons leaning on the ground
        if (STALKS @ d).max() > math.cos(0.20):
            continue
        o = T.round_about(d, k * 2.3)
        moon(w, d * (T.FLOOR + 48), W.unit(o + d * 0.35), W.unit(d - o * 0.35), 44, W.TEAMS[k % 3], k * 3)


D0 = STALKS[2]
O0 = T.round_about(D0, 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "plant": {"pos": (D0 * 800 + O0 * 430).tolist(), "target": (D0 * 800).tolist(), "fov": 88},
    "among": {"pos": (W.unit(D0 + O0 * 0.32) * 850).tolist(), "target": (W.unit(D0 - O0 * 0.3) * 820).tolist(), "fov": 92},
    "foot": {"pos": (W.unit(D0 + O0 * 0.5) * 530).tolist(), "target": (D0 * 700).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Sunheads", "membrane": "Insideflower", "cytoplasm": ("Shelling", "even"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Edelweiss", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "GreatCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Lacewing", "Time"), ("Lacewing", "Space"), ("Silkmoth", "Mass"), ("Mantid", "Time"), ("Crane", "Time"))]
HIVES = [("Bee Hive", "Time")]
