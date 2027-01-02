"""A reed bed: ten thousand stems on one breath of wind, a channel through them, and nests slung between the stems.

A reed warbler has no branch to build on, so she ties her cup to three or four reeds and lets them carry it. The cup is
deep, because it has to hold its eggs when the whole bed leans over. The odd egg in one of them is a cuckoo's.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "reedbed"
SEED = 887
NAME = "The Reed Bed"
DESCRIPTION = "Reeds as tall as towers, all leaning on one breath of wind, with a channel cut through them that you can follow right round. Deep cups are slung between the stems, four reeds to a nest. One of them has an egg in it that does not belong."
ORIGIN = {
    "maker": "a living marsh, and the birds that tie their nests to it",
    "today": "a hive sits on one plant and falls with it",
    "needs": "a nest that hangs from several stems and stays up until the last but one is cut",
}
N = 170
NESTS = 11


def channel(d):
    """How far, as an angle, the direction d is from the winding water."""
    lon = math.atan2(d[2], d[0])
    return abs(math.asin(max(-1, min(1, d[1]))) - 0.42 * math.sin(2 * lon + 0.6))


def wind(d):
    v = np.array([-d[2], 0.35 * math.sin(3 * d[0]), d[0]])
    v = v - d * (v @ d)
    return v / max(0.35, np.linalg.norm(v))


def build(w):
    sites = [d for d in T.spread(N, 887, jitter=0.5) if channel(d) > 0.15]
    hold = [sites[k] for k in range(4, len(sites), max(1, len(sites) // NESTS))][:NESTS]
    # nests first: they are what must stay whole
    for i, d in enumerate(hold):
        dom = W.TEAMS[i % 3]
        g = wind(d)
        z = 0.50 + 0.10 * math.sin(i * 2.1)
        c = d * (T.FLOOR + 660 * z) + g * 170 * z * z
        up = W.unit(d + g * 0.45)
        R = 74 + 10 * (i % 3)
        w.part = "nest"
        prof = lambda v: (R * (0.16 + 0.92 * math.sin(math.pi * 0.62 * v ** 0.75) - 0.10 * v ** 4), R * (-1.05 + 1.9 * v))
        T.turned(w, c, up, prof, 18, 9, lambda a, b: dom, thick=9, k=i, skip=lambda a, b: (a * 5 + b * 3) % 17 == 0 and b > 1)
        w.ring(c + up * R * 0.90, up, R * 1.00, 17, 13, 18, dom, face="axis")
        w.part = "egg"
        x, y = W.tangent_pair(up)
        for j in range(4):
            odd = i == 5 and j == 0
            o = x * math.cos(j * math.tau / 4 + i) + y * math.sin(j * math.tau / 4 + i)
            s = 27 if odd else 19
            q = c - up * R * 0.38 + o * R * 0.40
            T.turned(w, q, W.unit(up + o * 0.5), lambda v: (s * math.sin(math.pi * (0.08 + 0.84 * v)), -s * 1.3 * math.cos(math.pi * (0.08 + 0.84 * v))), 6, 4, T.after(dom, 2 if odd else 1), thick=5, k=j)
        w.part = "tie"                                          # the four reeds that carry it
        for j in range(4):
            o = x * math.cos(j * math.tau / 4 + i + 0.5) + y * math.sin(j * math.tau / 4 + i + 0.5)
            s = W.unit(o - d * (o @ d))
            f0 = T.ground(d, s, 92, 3)
            e = lambda t: f0 + d * 610 * t + g * 170 * t * t - s * 10 * math.sin(math.pi * t)
            w.rod([e(t) for t in np.linspace(0, 1, 13)], 13, 13, 56, T.after(dom, 2), taper=lambda t: 1.15 - 0.5 * t)
            plume(w, e(1.0), W.unit(e(1.0) - e(0.94)), g, T.after(dom), 1.0, j)
    for i, d in enumerate(sites):
        if any(d @ h > 0.965 for h in hold):
            continue
        dom = W.TEAMS[int((math.atan2(d[2], d[0]) + math.pi) / math.tau * 6 + 0.6 * d[1]) % 3]   # drifts of one team
        g = wind(d)
        H = 520 + 90 * math.sin(i * 2.4)
        s = np.cross(d, g)
        for q in range(2):                                      # two from every root
            f0 = T.ground(d, T.round_about(d, i * 1.3 + q * math.pi), 17, 3)
            K = H * (1.0 if q == 0 else 0.76)
            e = lambda t: f0 + d * K * t + g * (0.27 * K) * t * t + s * (18 if q else -12) * t
            w.part = "reed"
            w.rod([e(t) for t in np.linspace(0, 1, 11)], 12, 12, 62, dom, taper=lambda t: 1.2 - 0.6 * t)
            w.part = "blade"
            for j in range(3):
                t = 0.30 + 0.19 * j + 0.06 * q
                m = W.unit(g * 0.9 + s * (0.8 if (j + q) % 2 else -0.8))
                p = e(t)
                b = lambda u: p + m * (8 + 128 * u) + d * (70 * u - 88 * u * u)
                w.rod([b(u) for u in np.linspace(0, 1, 5)], 16, 3.5, 36, dom, normal=lambda c_, m=m: d - m * 0.3, taper=lambda t: 1.2 - 0.8 * t)
            plume(w, e(1.0), W.unit(e(1.0) - e(0.92)), g, T.after(dom), 0.85 if q else 1.0, i)
        if i % 3 == 0:
            b = T.ground(d, T.round_about(d, i), 62, 2)
            w.sow(b, b, W.BED)
    for k in range(16):                                         # lilies along the water
        a = (k + 0.5) * math.tau / 16
        d = W.unit(np.array([math.cos(a), math.tan(0.42 * math.sin(2 * a + 0.6)), math.sin(a)]))
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


def plume(w, p, g, wind_, dom, s, k):
    """A feathery head, all blown to one side."""
    w.part = "plume"
    for j in range(7):
        c = p + g * (8 + 15 * j) * s
        o = W.unit(W.unit(wind_ + T.round_about(g, j * 2.4 + k) * 0.8) + g * 0.8)
        w.plate(c + o * 21 * s, np.cross(o, g) + g * 0.2, o, (13 * s, 5, (42 - 3.4 * j) * s), dom)


S_ = [d for d in T.spread(N, 887, jitter=0.5) if channel(d) > 0.15]
H_ = [S_[k] for k in range(4, len(S_), max(1, len(S_) // NESTS))][:NESTS]
D0 = H_[5]
G0 = wind(D0)


def _way(a, r):
    return W.unit(np.array([math.cos(a), math.tan(0.42 * math.sin(2 * a + 0.6)), math.sin(a)])) * r


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "channel": {"pos": _way(0.3, 640).tolist(), "target": _way(0.85, 640).tolist(), "fov": 96},
    "nest": {"pos": (D0 * 1010 - G0 * 230).tolist(), "target": (D0 * 745 + G0 * 50).tolist(), "fov": 84},
    "stems": {"pos": (_way(2.0, 560)).tolist(), "target": (H_[2] * 800).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Kingofthepond", "cytoplasm": ("Lilypond", "streams"), "sky": "Cygnets"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.7},
    {"species": "Cattail", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Iris", "element": "Charge", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 5, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Egret", "Time"), ("Dragonfly", "Charge"), ("Dragonfly", "Mass"), ("TreeFrog", "Time"), ("WeaverBird", "Mass"), ("WaterStrider", "Charge"))]
HIVES = []
