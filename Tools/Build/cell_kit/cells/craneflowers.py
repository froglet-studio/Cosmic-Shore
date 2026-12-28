"""Crane flowers: a green beak held level on a long neck, and a crest that stands up out of it one flower at a time.

A sunbird lands on the blue arrow, the arrow opens under its weight, and its feet are dusted. So the whole flower is a perch
with a lock in it.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "craneflowers"
SEED = 911
NAME = "Crane Flowers"
DESCRIPTION = "Beaks longer than a ship, held level on tall necks, and out of every beak a crest of flames with a dart in the middle. Fly down the open beak from the crest to the tip. They all look the same way, as if somebody had called."
ORIGIN = {
    "maker": "a living plant shaped by the feet of birds",
    "today": "a flower is a ring of petals round a crystal",
    "needs": "a flower that opens a part at a time out of one sheath, and gives when something lands on it",
}
N = 17


def head(w, c, o, d, S, neck, crest, dart, open_, k):
    """The beak from c along o; `open_` flowers standing out of it."""
    s = np.cross(d, o)

    def f(u, v):                                                # a canoe: deep behind, drawn to a point
        a = (u - 0.5) * 2
        wide = 0.17 * math.sin(math.pi * min(1, 0.16 + 0.84 * (1 - v) ** 0.8)) ** 0.8 if v > 0.02 else 0.08
        deep = 0.20 * (1 - v) ** 0.7 + 0.02
        return c + o * S * v + d * S * (0.05 * math.sin(math.pi * v) + deep * (abs(a) ** 1.7 - 0.55)) + s * a * S * wide * (1 + 0.25 * (1 - abs(a)))
    w.part = "beak"
    T.sheet(w, f, np.linspace(0, 1, 9), np.linspace(0, 0.97, 13), neck, thick=7)
    for j in range(open_):
        v = 0.08 + 0.17 * j
        p = c + o * S * v + d * S * 0.10
        tilt = -0.60 + 0.50 * j
        for z in range(3):                                      # three flames to a flower
            y = (z - 1) * 0.55
            g = W.unit(d * math.cos(tilt) + o * math.sin(tilt) + s * y)
            L = S * (0.92 - 0.07 * j) * (1.0 if z == 1 else 0.88)
            m = np.cross(g, s)
            w.part = "flame"
            q = lambda a, b, p=p, g=g, m=m, L=L: p + g * L * b + W.unit(s + 0 * g) * (a - 0.5) * S * 0.20 * math.sin(math.pi * (0.10 + 0.84 * b)) ** 0.8 + m * L * (0.12 * b * b - 0.05 * abs(a - 0.5) * 2)
            T.sheet(w, q, (0, 0.5, 1), np.linspace(0.03, 1, 7), crest, thick=5)
        w.part = "dart"
        g = W.unit(o * math.cos(0.35 - 0.12 * j) + d * math.sin(0.62 - 0.12 * j))
        a = p + d * S * 0.05
        w.rod([a + g * S * t for t in np.linspace(0.05, 0.42, 5)], 13, 11, S * 0.09, dart)
        for z in (-1, 1):
            b = W.unit(-g + s * z * 0.55)
            w.plate(a + g * S * 0.42 + b * S * 0.075, d, b, (S * 0.055, 7, S * 0.16), dart)


def build(w):
    feet = T.spread(N, 911, jitter=0.4)
    for i, d in enumerate(feet):
        neck = W.TEAMS[i % 3]
        crest = T.after(neck, 1 + (i // 3) % 2)
        dart = T.after(neck, 2 - (i // 3) % 2)
        v = np.array([-d[2], 0.4 * math.sin(2 * d[2] + 1), d[0]])  # they all look one way round the world
        o = W.unit(v - d * (v @ d) + T.round_about(d, i * 2.0) * 0.18)
        s = np.cross(d, o)
        H = (330, 430, 250)[i % 3]
        S = (330, 300, 350)[i % 3]
        foot = T.ground(d, -o, 60, 4)
        e = lambda t: foot + d * H * (t - 0.10 * t * t) + o * (18 * math.sin(math.pi * t) + 34 * t ** 5)
        w.part = "neck"
        T.stem(w, [e(t) for t in np.linspace(0, 1, 16)], lambda t: 15 + 3 * t + 7 * math.exp(-9 * t), 6, 32, neck, thick=6, stagger=0.5)
        head(w, e(1.0) + d * S * 0.10, W.unit(o + d * 0.10), d, S, neck, crest, dart, 3, i)
        for j in range(5):                                      # paddles behind, on their own stalks
            a = math.pi + (j - 2) * 0.62
            g = o * math.cos(a) + s * math.sin(a)
            L = 205 - 14 * abs(j - 2)
            K = (0.62 - 0.07 * abs(j - 2)) * H + 40
            b = foot + g * 30
            r = lambda t: b + d * K * t + g * 34 * t * t
            w.part = "stalk"
            w.rod([r(t) for t in np.linspace(0, 1, 7)], 10, 10, 40, dart)
            top, x = r(1.0), np.cross(d, g)
            q = lambda u, v: top + d * L * (0.92 * v - 0.30 * v * v) + g * L * (0.15 * v + 0.42 * v * v) + x * (u - 0.5) * 92 * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.7 + g * 18 * abs(u - 0.5) * 2
            w.part = "paddle"
            T.sheet(w, q, (0, 0.5, 1), np.linspace(0, 1, 7), dart, thick=5, skip=lambda a, b: (a + 2 * b + i + j) % 13 == 0)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 150, 2)
            w.sow(b, b, W.BED)
        w.sow(e(1.0) + d * S * 0.02 - o * 26, -o, W.LEDGE)


F = T.spread(N, 911, jitter=0.4)


def _look(i):
    d = F[i]
    v = np.array([-d[2], 0.4 * math.sin(2 * d[2] + 1), d[0]])
    o = W.unit(v - d * (v @ d) + T.round_about(d, i * 2.0) * 0.18)
    return d, o, np.cross(d, o)


D0, O0, S0 = _look(7)
D1, O1, S1 = _look(9)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "crane": {"pos": (D0 * 900 + S0 * 440 + O0 * 120).tolist(), "target": (D0 * 900 + O0 * 90).tolist(), "fov": 84},
    "beak": {"pos": (D0 * 1060 + O0 * 480 + S0 * 90).tolist(), "target": (D0 * 890).tolist(), "fov": 88},
    "below": {"pos": (D1 * 560 + S1 * 330 + O1 * 200).tolist(), "target": (D1 * 800).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Twostepsback", "membrane": "Viewfromuphere", "cytoplasm": ("Bulbfield", "layers"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Protea", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Space", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Groundsel", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Charge"), ("Hummingbird", "Space"), ("Crane", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = [("Bee Hive", "Time")]
