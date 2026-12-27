"""A holloway: a lane so old that feet and cartwheels and rain have worn it down as deep as a house.

The trees on top kept growing. Their roots came out of the banks as the banks went back, and hang there in nets; their
boughs met overhead. It runs all the way round the core and comes back to where it started, and it is dark in there at
noon.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "holloway"
SEED = 881
NAME = "The Holloway"
DESCRIPTION = "A lane worn down as deep as a house by a thousand years of feet, running right round the core between banks held up by roots, with the boughs shut overhead. Race it end to end, for it has no end."
ORIGIN = {
    "maker": "feet, wheels and rain, for a thousand years, and living trees that held on",
    "today": "a road is laid, and stays as it was laid",
    "needs": "ground that wears down where pilots pass most often",
}
AX = W.unit(np.array([0.30, 0.88, 0.37]))
U0, V0 = W.tangent_pair(AX)
HALF = 0.165                                                    # half the lane's width at the foot, in radians
RIM = 640.0


def mid(a):
    """The way the lane goes: once round, swinging off the great circle and back."""
    b = 0.30 * math.sin(2 * a + 0.4) + 0.13 * math.sin(5 * a)
    return W.unit((U0 * math.cos(a) + V0 * math.sin(a)) * math.cos(b) + AX * math.sin(b))


def across(a):
    m = mid(a)
    g = W.unit(mid(a + 0.01) - mid(a - 0.01))
    return m, g, np.cross(m, g)


def at(a, q, r):
    """`q` radians to the side of the lane, `r` from the middle."""
    m, _g, s = across(a)
    return (m * math.cos(q) + s * math.sin(q)) * r


def build(w):
    rng = np.random.default_rng(881)
    gate = lambda a, z: math.cos(3 * (a - 0.5 * z)) > 0.93      # field gates: gaps where a pilot can leave the lane
    n = 108
    side_dom = lambda a, z: W.TEAMS[int(3 * (a % math.tau) / math.tau) % 3]
    w.part = "floor"
    for i in range(n):                                          # two ruts and the hump between
        a = (i + 0.5) * math.tau / n
        for q, h in ((-0.095, 0), (0.0, 7), (0.095, 0)):
            p = at(a, q, T.FLOOR + 16 + h)
            w.plate(p, W.unit(p), at(a + 0.01, q, 440) - at(a - 0.01, q, 440), (34, 7, 24), W.TEAMS[(int(3 * i / n) + 2) % 3])
    for z in (-1, 1):
        w.part = "bank"                                         # the banks: undercut a little, bulging, ledged
        prof = lambda a, v: z * (HALF + 0.115 * v ** 1.6 + 0.020 * math.sin(3 * math.pi * v + 4 * a) + 0.018 * math.sin(9 * a + z))
        us = np.linspace(0, math.tau, n + 1)
        T.sheet(w, lambda a, v: at(a, prof(a, v), T.FLOOR + 22 + (RIM - T.FLOOR - 22) * v), us, np.linspace(0, 1, 5),
                lambda i, j: side_dom(us[i], z), skip=lambda i, j: gate(us[i], z) or False, thick=10, fill=0.92)
        m = 17
        for i in range(m):                                      # the trees on the rim
            a = (i + 0.5 + 0.25 * z) * math.tau / m + 0.05 * math.sin(3 * i)
            if gate(a, z):
                continue
            dom = T.after(side_dom(a, z))
            q0 = prof(a, 1.0) + z * 0.055
            foot = at(a, q0, RIM + 2)
            u = W.unit(foot)
            m_, g, s = across(a)
            inn = -z * W.unit(s - u * (s @ u))
            H = 265 + 45 * math.sin(i * 2.1 + z)
            e = lambda t: foot + u * H * t + inn * (125 * t ** 2.2) + g * 26 * math.sin(3 * t + i)
            w.part = "trunk"
            T.stem(w, [e(t) for t in np.linspace(0, 1, 13)], lambda t: 25 - 9 * t + 12 * math.exp(-10 * t), 7, 34, dom, thick=8, stagger=0.5, furrow=0.14)
            top = e(1.0)
            w.part = "bough"
            for k in range(4):                                  # boughs over the lane, and one out to the field
                o = W.unit(inn * (1.0 if k < 3 else -0.9) + g * (0.75 * (k - 1) if k < 3 else 0.2) + u * 0.28)
                L = 190 if k < 3 else 150
                b = lambda t: top + o * L * t - u * 46 * t * t
                w.part = "bough"
                w.rod([b(t) for t in np.linspace(0.06, 1, 7)], 17, 14, 34, dom, normal=u, taper=lambda t: 1.2 - 0.7 * t)
                w.part = "leaf"
                for y in range(5):
                    t = 0.40 + 0.15 * y
                    for r in (-1, 1):
                        h = W.unit(o + np.cross(u, o) * r * 0.95 + u * 0.12 * math.sin(y))
                        T.leaf(w, b(t) + h * 8, h, W.unit(u + h * 0.3 * math.sin(y * 2 + k)), 66, 46, dom)
            w.part = "root"                                     # and the roots the bank has gone away from
            for k in range(4):
                a1 = a + (k - 1.5) * 0.045
                sw = 0.055 * math.sin(k * 2.3 + i)
                f = lambda t: at(a1 + (k - 1.5) * 0.020 * t + sw * math.sin(3 * t), prof(a1, 1 - t) - z * 0.024 + z * 0.045 * (1 - t) ** 3, RIM + 6 - (RIM - T.FLOOR - 40) * t * (0.72 + 0.09 * k % 0.3))
                w.rod([f(t) for t in np.linspace(0, 1, 12)], 15, 13, 30, dom, normal=lambda p: W.unit(p), taper=lambda t: 1.4 - 0.9 * t)
            if i % 3 == 0:
                p = at(a + 0.09, prof(a + 0.09, 1.0) + z * 0.05, RIM + 4)
                w.sow(p, W.unit(p), W.LEDGE)
    for i, d in enumerate(W.fibonacci(70)):                     # the fields on either side, down at their own level
        far = min(math.acos(float(np.clip(d @ mid(a), -1, 1))) for a in np.linspace(0, math.tau, 50))
        if far > 0.52:
            b = d * (T.FLOOR + 2)
            w.sow(b, d, W.BED)
            if i % 2 == 0:
                s = T.round_about(d, i)
                T.sapling(w, d * (T.FLOOR + 4), 300 + 60 * math.sin(i), W.TEAMS[i % 3], whorls=5, spread_=90, accent=W.TEAMS[i % 3])


A0 = 1.15
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "lane": {"pos": at(A0, 0.0, 560).tolist(), "target": at(A0 + 0.40, 0.0, 545).tolist(), "fov": 100},
    "bank": {"pos": at(A0 + 1.2, 0.08, 590).tolist(), "target": at(A0 + 1.52, -0.20, 560).tolist(), "fov": 100},
    "over": {"pos": at(A0 + 2.4, 0.30, 1080).tolist(), "target": at(A0 + 2.7, 0.0, 640).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Gnome", "membrane": "Oldmanofthewood", "cytoplasm": ("Sprig", "streams"), "sky": "Threehumps"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Foxglove", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Charge"), ("Stag", "Mass"), ("Owl", "Charge"), ("Owl", "Space"), ("Rootvole", "Time"), ("Raccoon", "Mass"), ("Flittermouse", "Time"))]
HIVES = [("Bee Hive", "Space")]
