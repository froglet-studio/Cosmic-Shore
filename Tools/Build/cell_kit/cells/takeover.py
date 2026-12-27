"""Dodder: a plant with no root and no leaf, only thread, that has got into a wood and is living on it.

It hatches, feels about in the air for a day, chooses by smell, winds on, and lets its own root die. After that it goes from
neck to neck. Everything on this side is under the net. On the far side the trees are still themselves.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "takeover"
SEED = 967
NAME = "The Takeover"
DESCRIPTION = "Something with no roots and no leaves has got into this wood. It is all thread, one colour, winding up every stem and slinging itself across to the next. Start where the trees are still whole and fly toward the middle of the net, and see how much of a tree is left there."
ORIGIN = {
    "maker": "a living parasite, a thread that chooses its host by smell",
    "today": "a vine here climbs a plant and does it no harm",
    "needs": "a flora that grows only on other flora, takes their prisms for its own, and dies when it has finished them",
}
N = 26
HEART = W.unit(np.array([-0.52, 0.40, 0.75]))


def held(d):
    """How far gone the plant at d is: 1 at the heart of the net, 0 on the clean side."""
    q = max(0.0, min(1.0, (float(d @ HEART) + 0.45) / 1.25))
    return q * q * (3 - 2 * q)


def build(w):
    thread, a_, b_ = W.TEAMS
    feet = T.spread(N, 967, jitter=0.35)
    lines = []
    for i, d in enumerate(feet):
        q = held(d)
        dom, other = (a_, b_) if i % 2 else (b_, a_)
        lean = T.round_about(d, i * 2.0)
        H = (430, 520, 370, 470)[i % 4]
        sag = 70 * q                                            # it bows under the weight
        at = lambda t, d=d, H=H, lean=lean, sag=sag: d * (T.FLOOR + 5 + H * t - sag * t * t) + lean * (24 + 90 * q) * t * t
        lines.append(at)
        w.part = "stem"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 16)], lambda t: 18 - 9 * t, 6, 32, dom, thick=7, stagger=0.5)
        w.part = "leaf"
        for j in range(15):                                     # broad leaves in pairs; what the net has had is gone
            if (j * 7 + i * 3) % 15 < 15 * (q * 1.05 - 0.06):
                continue
            t = 0.22 + 0.052 * j
            o = T.round_about(d, j * W.GOLDEN + i)
            s = np.cross(d, o)
            p = at(t) + o * (20 - 8 * t)
            L = 178 - 74 * t
            f = lambda u, v: p + o * (10 + L * v) + s * (u - 0.5) * L * 0.86 * math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.75 + d * (L * (0.46 * v - 0.44 * v * v) + 20 * abs(u - 0.5))
            T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(0, 1, 7), dom, thick=6)
        if q < 0.35:                                            # only the clean side is in flower
            w.part = "flower"
            c = at(1.0) + d * 12
            for z, (m, r) in enumerate(((5, 24), (8, 56), (10, 88))):
                for j in range(m):
                    o = T.round_about(d, j * math.tau / m + z * 0.4)
                    g = W.unit(o + d * (1.3 - 0.45 * z))
                    w.plate(c + o * r * 0.8 + d * (46 - 12 * z), np.cross(g, np.cross(d, g)), g, (28, 6, 50), other)
        if q > 0.12:                                            # the winding: two threads up every stem it has
            w.part = "coil"
            path = [at(t) for t in np.linspace(0.04, 1, 40)]
            p, t_, x, y = T.frames(path)
            for z in range(1 + (q > 0.45) + (q > 0.8)):
                tw = lambda t: t * (12 + 7 * q) + z * 2.1 + i
                k = np.linspace(0, len(p) - 1.001, 130)
                pts = []
                for v in k:
                    n, u = int(v), v - int(v)
                    c = p[n] * (1 - u) + p[n + 1] * u
                    r = 36 - 9 * v / len(p) + 7 * z
                    pts.append(c + (x[n] * math.cos(tw(v / len(p) * 1.6)) + y[n] * math.sin(tw(v / len(p) * 1.6))) * r)
                w.rod(pts, 13, 11, 28, thread)
        for j in range(2):
            b = T.ground(d, T.round_about(d, i + j * math.pi), 104, 2)
            w.sow(b, b, W.BED if q < 0.6 else W.LEDGE)
    # neck to neck: every pair near enough and far enough gone is slung together, more ropes nearer the heart
    n = 0
    for i in range(N):
        for j in range(i + 1, N):
            c = float(feet[i] @ feet[j])
            q = min(held(feet[i]), held(feet[j]))
            if c < 0.55 or q < 0.18:
                continue
            for z in range(1 + int(3.4 * q)):
                a = lines[i](0.96 - 0.19 * z)
                b = lines[j](0.94 - 0.17 * ((z * 2 + 1) % 4))
                m = W.unit(b - a)
                s = np.cross(W.unit(a + b), m)
                dip = 60 + 70 * abs(math.sin(n * 1.7))
                e = lambda t: a + (b - a) * t - W.unit(a + b) * dip * math.sin(math.pi * t) + s * 26 * math.sin(math.tau * t + n) * math.sin(math.pi * t)
                w.part = "sling"
                w.rod([e(t) for t in np.linspace(0.08, 0.92, 26)], 12, 10, 34, thread)
                for y in (0.3, 0.5, 0.7):                       # knots of small round flowers
                    if (n + int(y * 10)) % 3 == 0:
                        w.part = "knot"
                        T.turned(w, e(y), W.unit(e(y + 0.02) - e(y - 0.02)), lambda v: (31 * math.sin(math.pi * (0.08 + 0.84 * v)), -34 * math.cos(math.pi * (0.08 + 0.84 * v))), 7, 4, thread, thick=8, k=n)
                n += 1
    w.part = "feeler"                                           # and the front of it, feeling for the next one
    for i in range(N):
        q = held(feet[i])
        if 0.10 < q < 0.42:
            d = feet[i]
            o = W.unit(-HEART + d * (HEART @ d))
            for z in range(3):
                p = lines[i](0.95 - 0.14 * z)
                s = np.cross(d, o) * (z - 1)
                e = lambda t: p + o * 235 * t + s * 90 * t + d * (70 * t - 120 * t * t) + np.cross(d, o) * 24 * math.sin(7 * t + z) * t
                w.rod([e(t) for t in np.linspace(0.15, 1, 10)], 11, 9, 27, thread, taper=lambda t: 1.2 - 0.8 * t)


X, Y = W.tangent_pair(HEART)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "net": {"pos": (HEART * 960 + X * 560).tolist(), "target": (HEART * 760).tolist(), "fov": 94},
    "clean": {"pos": (-HEART * 960 + Y * 520).tolist(), "target": (-HEART * 740).tolist(), "fov": 92},
    "front": {"pos": (X * 980 - HEART * 420).tolist(), "target": (X * 700 + HEART * 160).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Bigmantis", "membrane": "Oldmanofthewood", "cytoplasm": ("Barb", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Lupin", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 7, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Space"), ("Ladybird", "Charge"), ("Butterfly", "Mass"), ("Hare", "Time"), ("Ant", "Space"), ("Stag", "Mass"))]
HIVES = [("Bee Hive", "Charge")]
