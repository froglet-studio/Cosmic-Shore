"""Snake's head fritillaries: bells with a chessboard printed on them, and nobody has ever said what for.

They come up in water meadows for a fortnight. Every flower hangs its head from a crook, so from above you see a field
of bent necks, and only from the ground do you see the squares. One in every field is plain.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "fritillaries"
SEED = 863
NAME = "Chequered Bells"
DESCRIPTION = "Hanging bells as big as houses, each printed all over with a chessboard. Come up under one and go in between its six tongues. One bell in the meadow is plain, and it is worth finding."
ORIGIN = {
    "maker": "a living bulb, with a pattern nobody has explained",
    "today": "a plant wears one colour",
    "needs": "a flower two teams can own in alternate squares, and take from each other a square at a time",
}
N = 19
PLAIN = 7


def bell(w, c, up, S, a_, b_, k):
    """`c` the shoulder, the mouth toward -up. Six petals, joined above and parted below, each folded along its middle."""
    x, y = W.tangent_pair(up)

    def f(a, v):
        fold = abs(math.cos(3 * a))                             # 1 in the middle of a petal, 0 where two meet
        r = S * (0.30 + 0.42 * math.sin(math.pi * min(1, 0.06 + v * 0.92) ** 0.72) ** 0.7 + 0.05 * v)
        r *= 0.93 + 0.09 * fold
        r += S * 0.20 * max(0, v - 0.80) / 0.20 * fold
        h = -S * (1.62 * v - 0.10 * math.sin(math.pi * v)) - S * 0.12 * fold * v ** 3
        return c + (x * math.cos(a + k) + y * math.sin(a + k)) * r + up * h
    n, m = 30, 11
    skip = lambda i, j: i % 5 == 0 and j >= m - 3               # between the tongues
    w.part = "bell"
    T.sheet(w, f, [math.tau * (i + 0.5) / n for i in range(n + 1)], np.linspace(0, 1, m + 1), lambda i, j: a_ if (i + j) % 2 else b_, skip=skip, thick=7, fill=0.95)
    w.part = "crown"
    for z in range(6):
        o = x * math.cos(z * math.tau / 6 + k) + y * math.sin(z * math.tau / 6 + k)
        w.plate(c + o * S * 0.15 + up * S * 0.03, W.unit(up + o * 0.4), o, (S * 0.17, 8, S * 0.24), a_)
    w.part = "clapper"
    for z in range(6):
        o = x * math.cos(z * math.tau / 6 + k) + y * math.sin(z * math.tau / 6 + k)
        w.rod([c - up * S * t + o * S * (0.10 + 0.13 * t) for t in np.linspace(0.12, 0.88, 5)], 8, 8, S * 0.18, b_, normal=o)
        w.plate(c - up * S * 1.02 + o * S * 0.25, o, up, (S * 0.09, 11, S * 0.24), a_)


def build(w):
    feet = T.spread(N, 863, jitter=0.35)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        other = T.after(dom, 1 + (i // 3) % 2)
        green = T.after(dom, 2 - (i // 3) % 2)
        S = (150, 118, 134, 104, 142)[i % 5]
        H = (560, 440, 640, 500)[i % 4]
        o = T.round_about(d, 0.9 + 0.7 * math.sin(i))            # they all nod more or less the same way
        s = np.cross(d, o)
        foot = d * (T.FLOOR + 4)

        def e(t):                                               # a mast, then a crook
            if t < 0.78:
                q = t / 0.78
                return foot + d * (H - 74) * q + s * 22 * math.sin(3 * q + i) * q
            q = (t - 0.78) / 0.22 * math.pi
            return foot + d * (H - 74) + s * 22 * math.sin(3 + i) + o * 68 * (1 - math.cos(q)) + d * 82 * math.sin(q)
        w.part = "stalk"
        T.stem(w, [e(t) for t in np.linspace(0, 1, 60)], lambda t: 15 - 6 * t + 9 * math.exp(-12 * t), 5, 30, green, thick=7, stagger=0.5)
        up = W.unit(e(0.97) - e(1.0) + d * 0.35)
        bell(w, e(1.0) - up * 4, up, S, dom, dom if i == PLAIN else other, i)
        for j in range(5):                                      # leaves: long grey straps that twist as they rise
            t0 = 0.10 + 0.11 * j
            p = e(t0)
            g = T.round_about(d, j * W.GOLDEN + i)
            m0 = np.cross(d, g)
            L = 215 - 16 * j

            def f(u, v):
                q = 1.5 * v * (1 if j % 2 else -1)
                m = m0 * math.cos(q) + d * math.sin(q) * 0.6
                return p + g * L * (0.06 + 0.72 * v) + d * L * (0.78 * v - 0.62 * v * v) + m * (u - 0.5) * 30 * math.sin(math.pi * (0.16 + 0.78 * v)) ** 0.7
            w.part = "leaf"
            T.sheet(w, f, (0, 0.5, 1), np.linspace(0, 1, 7), green, thick=5)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 104, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 863, jitter=0.35)
D0 = F[10]
O0 = T.round_about(D0, 0.9 + 0.7 * math.sin(10))
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bell": {"pos": (D0 * 880 + S0 * 440 + O0 * 260).tolist(), "target": (D0 * 930 + O0 * 130).tolist(), "fov": 78},
    "into": {"pos": (D0 * 620 + O0 * 250 + S0 * 60).tolist(), "target": (D0 * 960 + O0 * 130).tolist(), "fov": 92},
    "meadow": {"pos": (F[PLAIN] * 700 + W.tangent_pair(F[PLAIN])[0] * 520).tolist(), "target": (F[PLAIN] * 760).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Bandstand", "membrane": "Clocktower", "cytoplasm": ("Snakegrass", "streams"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Iris", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Reed", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Hare", "Mass"), ("Heron", "Space"), ("Dragonfly", "Charge"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Beaver", "Mass"))]
HIVES = [("Bee Hive", "Time")]
