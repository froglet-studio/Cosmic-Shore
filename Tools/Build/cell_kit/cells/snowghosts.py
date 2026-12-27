"""Snow ghosts: spruces on a windward ridge, so loaded with rime that no tree shows any more.

The cloud freezes to them all winter, always from the same side. They stoop, they lean on one another, they turn into people
in hoods. Under each hood there is a room, because the lowest boughs hold the snow off the trunk.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "snowghosts"
SEED = 977
NAME = "Snow Ghosts"
DESCRIPTION = "A spruce wood on a ridge in the worst of winter, so loaded with snow that the trees have turned into a crowd of stooping figures in hoods. They all have their backs to the wind. Every one is hollow. Go in under the hem and there is a tree inside, still green."
ORIGIN = {
    "maker": "a living wood, and one long wind",
    "today": "weather passes through a cell and leaves nothing on it",
    "needs": "a wind that lays prisms on the windward side of whatever stands in it",
}
N = 21


def wind(d):
    v = np.array([-d[2] + 0.2 * d[1], 0.5 * math.sin(2 * d[0] + 1), d[0]])
    return W.unit(v - d * (v @ d))


def build(w):
    feet = T.spread(N, 977, jitter=0.5)
    snow = T.share([1.0 + 0.35 * math.sin(i * 2.6) for i in range(N)])
    for i, d in enumerate(feet):
        dom = snow[i]
        tree = T.after(dom, 1 + i % 2)
        g = wind(d)
        s = np.cross(d, g)
        H = 430 + 130 * math.sin(i * 2.6)
        B = 0.215 * H + 26
        stoop = 0.34 + 0.22 * math.sin(i * 1.7)
        foot = T.ground(d, g, 1, 16)

        def spine(v):                                           # stooping away from the wind, the head hanging a little
            return foot + d * H * (v - 0.10 * v ** 4) + g * H * stoop * v ** 2.2
        lump = [(0.30, 0.9 + i, 0.16), (0.56, 3.6 + i * 1.3, 0.20), (0.76, 5.4 + i * 0.7, 0.15)]

        def f(a, v):
            c = spine(v)
            up = W.unit(spine(min(1, v + 0.02)) - spine(max(0, v - 0.02)))
            x = W.unit(g - up * (g @ up))
            y = np.cross(up, x)
            r = B * (1.0 - 0.52 * v ** 1.3) * math.sqrt(max(0.0, 1 - max(0, (v - 0.80) / 0.205) ** 2))
            for q, b, k in lump:                                # shoulders, folds, a chin
                r += B * k * math.exp(-((v - q) / 0.11) ** 2) * (0.6 + math.cos(a - b))
            r *= 1 + 0.07 * math.sin(3 * a + 9 * v + i)
            return c + (x * math.cos(a) + y * math.sin(a)) * r
        n, m = 18, max(9, round(H / 37))
        door = lambda p, q: (p in (0, 1, n - 1) and 0 <= q <= 2) or (p in (8, 9) and q == 0) or (p in (4, 13) and q <= 1)
        w.part = "snow"
        T.sheet(w, f, [math.tau * (p - 0.5) / n for p in range(n + 1)], np.linspace(0, 0.985, m + 1), dom, skip=door, thick=10)
        w.part = "rime"                                         # feathers of ice, built out into the wind
        for j in range(16):
            v = 0.16 + 0.048 * j
            a = math.pi + 1.15 * math.sin(j * 2.4 + i)
            p = f(a, v)
            o = W.unit(p - spine(v))
            h = W.unit(-g * 0.9 + o * 0.7 + d * 0.15)
            L = 34 + 14 * math.sin(j * 1.9)
            w.plate(p + o * 9 + h * L * 0.62, np.cross(h, s), h, (17, 6, L), dom)
        w.part = "trunk"                                        # and the tree, still standing in there
        path = [spine(v) for v in np.linspace(0.0, 0.84, 14)]
        w.rod(path, 15, 15, 30, tree, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "bough"
        for j in range(20):
            v = 0.10 + 0.034 * j
            a = j * W.GOLDEN + i
            o = W.unit(T.round_about(d, a))
            L = B * (0.80 - 0.62 * v)
            h = W.unit(o - d * 0.34)
            w.plate(spine(v) + h * (9 + L * 0.5), d + o * 0.3, h, (15, 5, L), tree)
        for j in range(2):
            b = T.ground(d, T.round_about(d, i + j * math.pi), B + 62, 2)
            w.sow(b, b, W.BED)
        w.sow(spine(0.985) + d * 8, d, W.LEDGE)
    w.part = "drift"                                            # drifts laid out behind them, one long tail each
    for i, d in enumerate(feet):
        g = wind(d)
        s = np.cross(d, g)
        for z in (-1, 0, 1):
            q = [T.ground(d, W.unit(g + s * z * 0.26), 125 + 165 * t, 9 + 13 * math.sin(math.pi * t) * (1.4 - 0.5 * abs(z))) for t in np.linspace(0, 1, 7)]
            w.rod(q, 32, 9, 33, snow[i], normal=W.unit, taper=lambda t: 1.15 - 0.7 * t)


F = T.spread(N, 977, jitter=0.5)
D0 = F[8]
G0 = wind(D0)
S0 = np.cross(D0, G0)
D1 = F[11]
G1 = wind(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "crowd": {"pos": (D0 * 760 - G0 * 560).tolist(), "target": (D0 * 660 + G0 * 80).tolist(), "fov": 94},
    "ghost": {"pos": (D1 * 780 + np.cross(D1, G1) * 460).tolist(), "target": (D1 * 660 + G1 * 40).tolist(), "fov": 82},
    "under": {"pos": (D1 * 462 + G1 * 175).tolist(), "target": (D1 * 640 + G1 * 10).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Telegraph", "cytoplasm": ("Pinewood", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Snowflake", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "FrostFlower", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "ReindeerLichen", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Mass", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Space"), ("Owl", "Time"), ("Wolf", "Mass"), ("Stag", "Charge"), ("Swift", "Space"), ("Waxwing", "Time"))]
HIVES = []
