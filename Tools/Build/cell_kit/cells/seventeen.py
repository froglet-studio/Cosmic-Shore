"""The night the seventeen year cicadas come up.

They have been counting winters in the dark. On one evening they all climb the nearest upright thing, hold on, and split down
the back, and something pale with crumpled wings pulls itself out of its own shape. In the morning there is a wood full of
empty suits.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "seventeen"
SEED = 1009
NAME = "Seventeen Years"
DESCRIPTION = "They have been under this wood for seventeen years, and tonight they have all come up at once. On every trunk there are empty suits, still holding on with hooked feet, each split down the back. The way in is the way they got out. Some of them are still drying their wings."
ORIGIN = {
    "maker": "living creatures that keep a calendar underground",
    "today": "a creature here is born grown and leaves nothing when it dies",
    "needs": "a fauna that spends most of its life as a root feeder nobody sees, comes up all at once, and leaves its shell behind as scenery",
}
N = 9


def suit(w, c, up, out, S, dom, trim, k):
    """An empty nymph on the bark: `up` the way it climbs, `out` its back, split from the head to the waist."""
    s = np.cross(up, out)

    def f(a, v):
        r = S * (0.10 + 0.30 * math.sin(math.pi * min(1, 0.10 + 0.86 * v ** 0.9)) ** 0.75 + (0.05 if v > 0.62 else 0))
        o = s * math.cos(a) + out * math.sin(a)
        return c + up * S * (-0.72 + 1.45 * v) + o * r + out * S * (0.34 + 0.10 * math.sin(math.pi * v))
    n, m = 14, 11
    us = [math.tau * (i + 0.5) / n for i in range(n + 1)]       # cells 2 and 3 straddle the back
    split = lambda i, j: (i in (2, 3) and 4 <= j <= 9) or (i in (1, 4) and 6 <= j <= 8)
    w.part = "suit"
    T.sheet(w, f, us, np.linspace(0, 1, m + 1), lambda i, j: trim if j < 5 and j % 2 else dom, skip=split, thick=7)
    w.part = "eye"
    for z in (-1, 1):
        w.plate(f(0.35 if z > 0 else math.pi - 0.35, 0.93) + s * z * S * 0.07 + up * S * 0.05, s * z + out * 0.4, up, (S * 0.13, S * 0.09, S * 0.13), trim)
    w.part = "leg"
    for z in (-1, 1):
        for j, (h, reach_, bend) in enumerate(((0.52, 0.55, 0.55), (0.20, 0.50, 0.12), (-0.04, 0.62, -0.42))):
            a = c + up * S * h + out * S * 0.30 + s * z * S * 0.36
            b = a + s * z * S * reach_ * 0.55 + out * S * 0.16 + up * S * bend * 0.5
            e = b + s * z * S * 0.06 - out * S * 0.40 + up * S * bend * 0.6
            th = S * (0.085 if j == 0 else 0.055)
            w.rod([a, (a + b) / 2, b], th, th, S * 0.17, dom)
            w.rod([b, (b + e) / 2, e], th * 0.8, th * 0.8, S * 0.21, dom)


def fresh(w, c, up, out, S, dom, wing, k):
    """One that is out, hanging above its suit with its wings filling."""
    s = np.cross(up, out)
    w.part = "body"
    c = c + out * S * 0.36
    T.turned(w, c, up, lambda v: (S * (0.06 + 0.25 * math.sin(math.pi * min(1, 0.06 + 0.90 * v)) ** 0.8 + (0.04 if v > 0.7 else 0)), S * (-0.70 + 1.35 * v)), 9, 8, dom, thick=9)
    for z in (-1, 1):
        w.part = "eye"
        w.plate(c + up * S * 0.60 + s * z * S * 0.27, s * z, up, (S * 0.15, S * 0.10, S * 0.15), wing)
        w.part = "wing"
        g = W.unit(-up + s * z * 0.42 + out * 0.10)
        e = W.unit(np.cross(out, g)) * z
        for q, (L, B) in enumerate(((1.75, 0.62), (1.05, 0.50))):
            r0 = c + up * S * (0.34 - 0.24 * q) + s * z * S * 0.24 + out * S * (0.12 - 0.12 * q)
            f = lambda u, v: r0 + g * S * L * v + e * S * B * (u - 0.12) * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7 + out * S * 0.10 * math.sin(3 * u) + s * z * S * 0.10 * v
            T.sheet(w, f, np.linspace(0, 1, 4), np.linspace(0, 1, 7), wing, thick=4, fill=0.86)


def build(w):
    feet = T.spread(N, 1009, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        shell = T.after(dom, 1 + (i // 3) % 2)
        pale = T.after(dom, 2 - (i // 3) % 2)
        lean = T.round_about(d, i * 2.0)
        H = 690
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 44 * math.sin(2.4 * t + i)
        rad = lambda t: 52 - 16 * t + 34 * math.exp(-9 * t)
        w.part = "trunk"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 22)], rad, 9, 44, dom, thick=10, stagger=0.5, flute=lambda t, a: 1 + 0.22 * math.exp(-8 * t) * math.cos(4 * a))
        for j in range(5):
            t = 0.19 + 0.155 * j
            a = j * W.GOLDEN + i
            o = T.round_about(d, a)
            S = 136 + 22 * math.sin(k * 2.3)
            up = W.unit(at(t + 0.02) - at(t - 0.02))
            o = W.unit(o - up * (o @ up))
            c = at(t) + o * (rad(t) + 8)
            tilt = 0.35 * math.sin(k * 1.9)
            u = W.unit(up * math.cos(tilt) + np.cross(up, o) * math.sin(tilt))
            if j % 3 == 2:
                fresh(w, c, u, o, S * 0.9, pale, shell, k)
            else:
                suit(w, c, u, o, S, shell, pale, k)
            k += 1
        for j in range(5):                                      # the way they came: holes with chimneys of mud
            o = T.round_about(d, i + j * math.tau / 5)
            q = T.ground(d, o, 175 + 45 * (j % 2), 4)
            h = 46 + 26 * (j % 3)
            w.part = "chimney"
            T.turned(w, q, W.unit(q), lambda v: (30 - 9 * v + 4 * math.sin(9 * v + j), 6 + h * v), 9, 3, dom, thick=9, k=j)
            b = T.ground(d, T.round_about(d, i + (j + 0.5) * math.tau / 5), 215, 2)
            if j < 4:
                w.sow(b, b, W.BED)


F = T.spread(N, 1009, jitter=0.3)
D0, D1 = F[4], F[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "trunk": {"pos": (D0 * 800 + X0 * 460).tolist(), "target": (D0 * 770).tolist(), "fov": 86},
    "climb": {"pos": (D0 * 560 - Y0 * 300).tolist(), "target": (D0 * 860).tolist(), "fov": 96},
    "suits": {"pos": (D1 * 760 + W.tangent_pair(D1)[1] * 330).tolist(), "target": (D1 * 740).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Itsabottletop", "membrane": "Underthebed", "cytoplasm": ("Horology", "clumps"), "sky": "Burrow"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "FallFern", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
    {"species": "Morel", "element": "Charge", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cicada", "Charge"), ("Cicada", "Space"), ("Cicada", "Time"), ("Raccoon", "Mass"), ("BarnOwl", "Space"), ("Firefly", "Charge"))]
HIVES = []
