"""Love-in-a-mist: a flower that grows its own fog, and a balloon with horns after it.

The threads round it are leaves, cut so fine there is nothing left but the veins. In the mist a ring of blue petals opens
flat. When they drop, the middle blows up into a ribbed balloon and the mist stays on round it like a cage.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "loveinamist"
SEED = 853
NAME = "Love in a Mist"
DESCRIPTION = "Ribbed balloons with horns, each floating in a cage of forked threads, and flat flowers lying in the same mist. Pick your way through the threads, slip between the ribs, and rest in the round room inside."
ORIGIN = {
    "maker": "a living plant that spends more on its veil than on its flower",
    "today": "a shield is a wall with no way in",
    "needs": "a guard you can thread if you are careful and cannot if you are fast",
}
N = 17


def mist(w, c, up, R, n, dom, k):
    """The cage: ribs that go out and close over, each forked into finer ones."""
    x, y = W.tangent_pair(up)
    for i in range(n):
        a = i * math.tau / n + k
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        e = lambda q, z=0.0: c + (o * math.cos(z) + s * math.sin(z)) * R * math.sin(q) - up * R * math.cos(q) * 1.05
        w.part = "rib"
        w.rod([e(q) for q in np.linspace(0.16, 2.30, 9)], 8, 7, R * 0.27, dom, normal=lambda p: W.unit(p - c), taper=lambda t: 1.2 - 0.6 * t)
        w.part = "thread"
        for q0, z in ((0.75, 1), (0.75, -1), (1.35, 1), (1.35, -1), (1.85, 1), (1.85, -1)):
            p0, p1 = e(q0), e(q0 + 0.42, z * 0.42 / max(0.5, math.sin(q0 + 0.42)) * 0.62)
            m = W.unit(p1 - p0)
            n_ = W.unit((p0 + p1) / 2 - c)
            l = np.linalg.norm(p1 - p0)
            w.add((p0 + p1) / 2 + m * 3, W.frame(m, n_), (5, 5, l * 0.86), dom)
            for t in (-1, 1):
                h = W.unit(m + np.cross(n_, m) * t * 0.62 + n_ * 0.35)
                w.add(p1 + h * R * 0.10, W.frame(h, n_), (4.5, 4.5, R * 0.18), dom)


def balloon(w, c, up, R, dom, horn, k):
    """Five chambers blown up side by side, open slits between them near the top, and five horns let go outward."""
    x, y = W.tangent_pair(up)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    r = lambda a, q: R * math.sin(q) ** 0.85 * (0.80 + 0.22 * abs(math.sin(2.5 * a)) ** 0.7)
    f = lambda a, q: c + o_(a + k) * r(a, q) - up * R * 1.12 * math.cos(q)
    w.part = "balloon"
    T.sheet(w, f, np.linspace(0, math.tau, 21), np.linspace(0.20, 2.86, 9), dom, skip=lambda i, j: (i % 4 in (3,) and j in (4, 5, 6)) or (i % 4 == 0 and j in (4, 5, 6) and i % 8 == 0), thick=7)
    w.part = "horn"
    for i in range(5):
        o = o_((i + 0.5) * math.tau / 5 + k)
        w.rod([c + up * R * (1.08 + 0.62 * t) + o * R * (0.20 + 0.72 * t ** 1.7) for t in np.linspace(0, 1, 6)], 13, 11, R * 0.24, horn, normal=o, taper=lambda t: 1.3 - 0.8 * t)


def flower(w, c, up, R, dom, heart, k):
    """Petals in a flat ring, each with a waist, and a crown of stamens."""
    x, y = W.tangent_pair(up)
    for ring in (0, 1):
        for i in range(8):
            a = (i + 0.5 * ring) * math.tau / 8 + k
            o = x * math.cos(a) + y * math.sin(a)
            s = np.cross(up, o)
            L = R * (1.0 - 0.22 * ring)
            wide = lambda v: L * (0.12 + 0.44 * math.sin(math.pi * min(1, 0.10 + 0.86 * v)) ** 1.5)
            w.part = "petal"
            T.sheet(w, lambda u, v: c + o * L * (0.20 + 0.80 * v) + s * (u - 0.5) * wide(v) + up * (L * 0.10 * ring + L * 0.20 * v * v + L * 0.10 * (2 * u - 1) ** 2), (0, 0.5, 1), np.linspace(0, 1, 5), dom, thick=5)
    w.part = "stamen"
    for i in range(22):
        a = i * W.GOLDEN
        o = x * math.cos(a) + y * math.sin(a)
        g = W.unit(up + o * (0.25 + 0.035 * i))
        w.rod([c + o * R * 0.10 + g * R * t for t in (0.10, 0.28, 0.44)], 5, 5, R * 0.17, heart, normal=o)


def build(w):
    feet = T.spread(N, 853, jitter=0.3)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        veil = T.after(dom, 1 + (i // 3) % 2)
        H = (350, 470, 250, 400)[i % 4]
        lean = T.round_about(d, i * 2.3)
        at = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 52 * t * t
        w.part = "stalk"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 14)], lambda t: 15 - 5 * t + 9 * math.exp(-10 * t), 5, 34, veil, thick=6, stagger=0.5)
        up = W.unit(d + lean * 0.28)
        R = (92, 78, 104, 84)[i % 4]
        c = at(1.0) + up * R * 1.10
        if i % 3 != 1:
            balloon(w, c, up, R, dom, T.after(dom, 2 - (i // 3) % 2), i)
            mist(w, c, up, R * 1.62, 8, veil, i)
        else:
            flower(w, c - up * R * 0.4, up, R * 1.5, dom, T.after(dom, 2 - (i // 3) % 2), i)
            mist(w, c - up * R * 0.1, up, R * 1.75, 8, veil, i)
        for j in range(4):                                      # threads for leaves, up the stalk
            t = 0.22 + 0.17 * j
            o = T.round_about(d, j * W.GOLDEN + i)
            g = W.unit(o + d * 0.55)
            p = at(t)
            w.part = "thread"
            w.rod([p + g * z for z in (12, 50, 88)], 6, 6, 34, veil, normal=d)
            for z in (44, 84):
                for q in (-1, 1):
                    h = W.unit(g + np.cross(d, o) * q * 0.8)
                    w.add(p + g * z + h * 26, W.frame(h, d), (5, 5, 42), veil)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 118, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 853, jitter=0.3)[2]
D1 = T.spread(N, 853, jitter=0.3)[4]
X0, Y0 = W.tangent_pair(D0)
X1, Y1 = W.tangent_pair(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "balloon": {"pos": (D0 * 830 + X0 * 400).tolist(), "target": (D0 * 800).tolist(), "fov": 78},
    "flower": {"pos": (D1 * 1120 + X1 * 200).tolist(), "target": (D1 * 890).tolist(), "fov": 90},
    "among": {"pos": (D0 * 620 - Y0 * 420).tolist(), "target": (D0 * 780 + X0 * 80).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Shehasawarmheart", "membrane": "Balloonrace", "cytoplasm": ("Lawn", "swell"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Gentian", "element": "Charge", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Butterfly", "Time"), ("Ladybird", "Time"), ("Hummingbird", "Charge"), ("Lacewing", "Space"), ("Rootvole", "Mass"), ("Silkmoth", "Space"))]
HIVES = [("Bee Hive", "Space")]
