"""One line of pylons that winds round the whole world without ever crossing itself, as the seam does on a ball.

The wires sag between the towers, lowest halfway, so the way along them is a long roll up and down. The ground is fields, and the line walks
straight over all of them.
"""
import math

import numpy as np

import land
import world as W

KEY = "pylons"
SEED = 743
NAME = "The Long Line"
DESCRIPTION = "Sixteen steel giants carry six wires in one line that winds round the whole world and never crosses itself. Ride the dip and rise between them, and thread each tower under its arms."
ORIGIN = {
    "maker": "a colony that stands far apart and stays one animal by holding hands",
    "today": "members of a colony must touch to count as one (ECOSYSTEM 41.3)",
    "needs": "a bond as long as a flight",
}
H = W.frame([0.3, 0.55, 0.78], [0.8, -0.5, 0.1])
N, TALL = 16, 372.0
ARMS = ((214.0, 92.0), (272.0, 118.0), (330.0, 84.0))            # how high each arm is, and how far it reaches


def seam(t):
    a, b = 0.72, 0.28
    return H @ W.unit(np.array([a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), 2 * math.sqrt(a * b) * math.sin(2 * t)]))


FINE = np.array([seam(t) for t in np.linspace(0, math.tau, 2001)])
RUN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FINE, axis=0), axis=1))])


def along(f):
    """(up, the way the line goes, across it) a share f of the way round"""
    s = (f % 1) * RUN[-1]
    at = lambda q: W.unit(np.array([np.interp(q % RUN[-1], RUN, FINE[:, i]) for i in range(3)]))
    d = at(s)
    go = at(s + 0.01) - at(s - 0.01)
    go = W.unit(go - d * (go @ d))
    return d, go, np.cross(d, go)


def tower(w, k):
    d, go, x = along(k / N)
    c = d * 458
    team = W.TEAMS[k % 3]
    wide = lambda h: 62 * (1 - h / 262) + 17 if h < 214 else 24 - 12 * (h - 214) / 158
    levels = [0, 62, 118, 168, 214, 272, 330, TALL]
    corner = lambda h, i: c + d * h + (go * (1, 1, -1, -1)[i % 4] + x * (1, -1, -1, 1)[i % 4]) * wide(h)
    w.part = "leg"
    for h0, h1 in zip(levels[:-1], levels[1:]):
        for i in range(4):
            w.rod([corner(h0 + 5, i), corner(h1 - 5, i)], 9, 9, 62, team, normal=lambda _c: go)
    w.part = "brace"
    for j, (h0, h1) in enumerate(zip(levels[:-2], levels[1:-1])):
        for i in range(4):
            if j == 0 and i % 2 == 1:
                continue                                         # the way through between the feet
            a, b = (i, i + 1) if j % 2 else (i + 1, i)
            p, q = corner(h0 + 9, a), corner(h1 - 9, b)
            w.plate((p + q) / 2, np.cross(q - p, d), q - p, (6, 5, np.linalg.norm(q - p) - 20), W.BLUE)
    for h, out in ARMS:
        for s in (-1, 1):
            w.part = "arm"
            tip = c + d * h + x * s * (out + 14)
            for g in (-1, 1):
                w.rod([c + d * h + x * s * (wide(h) + 9) + go * g * 11, tip + go * g * 5], 9, 9, 44, team, normal=lambda _c: d)
            w.rod([c + d * (h + 30) + x * s * (wide(h + 30) + 10), tip + d * 6 - x * s * 12], 6, 6, 50, W.BLUE)
            w.part = "hanger"                                    # the string of discs that holds the wire off the steel
            for q in range(4):
                w.plate(c + d * (h - 13 - 9 * q) + x * s * out, d, go, (17 - 2 * (q % 2) * 3, 5, 17), W.TEAMS[(k + 1) % 3])
    w.sow(c + d * (TALL + 10), d, W.BASKET)
    w.sow(W.unit(c + x * 150) * 462, d, (W.CLIMB, W.BED)[k % 2])


def wires(w):
    w.part = "wire"
    for k in range(N):
        for m, (h, out) in enumerate(ARMS):
            for s in (-1, 1):
                pts = []
                for q in np.linspace(0.035, 0.965, 13):
                    d, go, x = along((k + q) / N)
                    pts.append(d * (458 + h - 52 - 250 * q * (1 - q)) + x * s * out)
                w.rod(np.array(pts), 6, 6, 40, W.TEAMS[m], normal=lambda c: c)


def fields(w):
    """The country it crosses: fields each ploughed its own way, with a lane under the wires."""
    seeds = W.fibonacci(30)
    way = [W.tangent_pair(p) for p in seeds]
    lane = np.array([along(f)[0] for f in np.linspace(0, 1, 260)])
    w.part = "field"
    for k, p in enumerate(seeds):
        a, b = way[k]
        e = 2.4 * k
        u = a * math.cos(e) + b * math.sin(e)
        v = np.cross(p, u)
        for i in range(-7, 8):
            for j in range(-5, 6):
                c = W.unit(p * 452 + u * i * 28 + v * (j + 0.5 * (i % 2)) * 48)
                o = seeds @ c
                if o.argmax() != k or np.sort(o)[-2] > o.max() - 0.026 or (lane @ c).max() > math.cos(0.055):
                    continue
                w.plate(c * 450, c, v, (23, 7, 44), W.TEAMS[k // 4 % 3] if k % 4 == 0 else W.BLUE)
        w.sow(p * 462, p, (W.WATER, W.BED, W.CLIMB)[k % 3])
    w.part = "lane"
    pts = np.array([along(f)[0] * 455 for f in np.linspace(0, 1, 260)])
    w.rod(pts, 24, 6, 44, W.TEAMS[1], normal=lambda c: c, closed=True)


def build(w):
    for k in range(N):
        tower(w, k)
    wires(w)
    fields(w)
    land.first(w, "hanger", "wire", "leg", "arm")


def by(f, a, r, df, ta, tr, fov=88):
    d, go, x = along(f)
    e, _g, y = along(f + df)
    return {"pos": (d * r + x * a).tolist(), "target": (e * tr + y * ta).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "line": by(0.02, 40, 790, 0.09, 0, 660, 90),
    "tower": by(0.29, 260, 600, 0.06, 0, 650, 86),
    "under": by(0.51, 0, 520, 0.045, 0, 590, 100),
    "far": by(0.7, -420, 900, 0.03, 40, 560, 88),
}
PARTS = {"nucleus": "Signposts", "membrane": "Telegraph", "cytoplasm": ("Filament", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Swallow", "Space", 5), ("Crane", "Space", 3), ("Hare", "Mass", 5), ("Firefly", "Charge", 5), ("Ram", "Mass", 3))]
HIVES = []
