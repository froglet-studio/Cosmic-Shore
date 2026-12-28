"""Artichokes, which are thistles that somebody loved: great scaled heads on stout stems, some let go to flower.

A head is one spiral of spoons, each tucked behind the two before it, from hard little ones at the stalk to a cone at the
top. Cut in time it is supper. Left alone it opens, scale by scale, and sends up a blue fire of threads.
"""
import math

import numpy as np

import land
import world as W
import wood as T

KEY = "artichokes"
SEED = 787
NAME = "Artichokes"
DESCRIPTION = "Heads built of spoon shaped scales, laid in a spiral like the tiles of a dome. Some are shut tight. Some have opened, and you can fly in between the scales and up through a bonfire of threads."
ORIGIN = {
    "maker": "living thistles, bred big by people and then forgotten in the garden",
    "today": "a flower is open from the moment it is planted",
    "needs": "a bud that opens scale by scale as the cell around it is claimed",
}
N = 13


def head(w, c, up, R, opened, dom, fire, k):
    """`opened` 0 to 1. Scales from the stalk upward, each a spoon two cells wide."""
    x, y = W.tangent_pair(up)
    n = 34
    w.part = "scale"
    for i in range(n - 1, -1, -1):
        t = i / (n - 1)                                         # 0 the outermost and lowest
        a = i * W.GOLDEN + k
        o = x * math.cos(a) + y * math.sin(a)
        phi = 2.45 - 2.05 * t ** 0.85                           # from the pole its foot sits at
        q = R * (0.50 + 0.10 * opened)
        foot = c + (o * math.sin(phi) + up * math.cos(phi) * 0.95) * q
        tilt = 0.24 + opened * (0.95 - 0.62 * t) - 0.42 * t * (1 - opened)
        g = W.unit(up * math.cos(tilt) + o * math.sin(tilt))
        s = np.cross(up, o)
        nrm = np.cross(s, g)
        nrm = nrm if nrm @ o > 0 else -nrm
        L = R * (0.62 + 0.36 * math.sin(math.pi * min(1, 0.18 + t)))
        B = R * (0.60 - 0.20 * t)
        wide = lambda v: B * (0.62 + 0.55 * v) * (1 - max(0, v - 0.55) ** 1.6 * 2.9)
        f = lambda u, v: foot + g * L * v + s * (u - 0.5) * max(3.0, wide(v)) - nrm * (B * 0.20 * (2 * u - 1) ** 2 + (L * (0.22 - 0.42 * opened) * v * v)) + nrm * R * 0.05
        T.sheet(w, f, (0, 0.5, 1), (0, 0.34, 0.68, 1.0), dom, thick=7)
    if opened > 0.4:
        w.part = "fire"
        for i in range(64):
            r = math.sqrt((i + 0.5) / 64)
            a = i * W.GOLDEN
            o = x * math.cos(a) + y * math.sin(a)
            p = c + up * R * 0.22 + o * R * 0.42 * r
            g = W.unit(up + o * 0.62 * r)
            L = R * (0.95 + 0.14 * math.sin(i * 2.1))
            w.rod([p + g * L * t + o * R * 0.13 * r * t * t for t in np.linspace(0, 1, 4)], 7, 6, L / 3, fire, normal=o, fill=0.9)


def cut(w, foot, d, g, L, dom, k):
    """The leaf: a long arch, slashed to the rib, silver underneath."""
    s = np.cross(d, g)
    e = lambda t: foot + g * L * t + d * L * (0.95 * t - 0.92 * t * t)
    w.part = "rib"
    w.rod([e(t) for t in np.linspace(0, 1, 10)], 13, 11, 30, dom, normal=d, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "lobe"
    for j in range(8):
        t = 0.16 + 0.10 * j
        h0 = W.unit(e(t + 0.03) - e(t - 0.03))
        n = np.cross(h0, s)
        n = n if n @ d > 0 else -n
        for q in (-1, 1):
            l = L * 0.34 * math.sin(math.pi * (0.16 + 0.78 * t)) ** 0.8
            h = W.unit(h0 * 0.62 + s * q * 0.85 + n * 0.16)
            m = W.unit(np.cross(n, h))
            T.sheet(w, lambda u, v: e(t) + h * (7 + l * v) + m * (u - 0.5) * L * 0.085 * (1.15 - 0.85 * v) - n * l * 0.16 * v * v, (0, 1), (0, 0.5, 1), dom, thick=5)


def build(w):
    feet = T.spread(N, 787, jitter=0.3)
    heads = T.share([(150, 118, 136, 106)[i % 4] ** 2 for i in range(N)])
    for i, d in enumerate(feet):
        dom = heads[i]
        green = T.after(dom, 1 + i % 2)
        R = (150, 118, 136, 106)[i % 4]
        opened = (0.0, 1.0, 0.45, 0.85, 0.15)[i % 5]
        H = (265, 390, 330)[i % 3]
        lean = T.round_about(d, i * 2.3)
        axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 46 * t * t
        w.part = "stalk"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 12)], lambda t: 26 - 5 * t + 12 * math.exp(-9 * t), 8, 34, green, thick=8, furrow=0.16)
        up = W.unit(d + lean * 0.30)
        c = axis(1.0) + up * R * 0.50
        head(w, c, up, R, opened, dom, T.after(dom, 2 - i % 2), i)
        if i % 2 == 0:                                          # a side bud, small and shut
            o = T.round_about(d, i * 2.3 + 2.4)
            p = axis(0.42)
            e = lambda t: p + o * 128 * t + d * 96 * t ** 1.8
            w.part = "stalk"
            T.stem(w, [e(t) for t in np.linspace(0.1, 1, 6)], lambda t: 13, 6, 28, green, thick=6, stagger=0.5)
            head(w, e(1) + d * 30, W.unit(d + o * 0.25), 60, 0.0, dom, dom, i + 3)
        for j in range(5):
            a = j * math.tau / 5 + i * 0.7
            o = T.round_about(d, a)
            cut(w, axis(0.02 + 0.05 * (j % 3)) + o * 26, d, o, 235 + 35 * math.sin(i + j * 2), green, j)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i * 0.7 + 0.63 + j * math.tau * 0.4), 150, 2)
            w.sow(b, b, W.BED)
    land.first(w, "fire")


D0 = T.spread(N, 787, jitter=0.3)[1]
D1 = T.spread(N, 787, jitter=0.3)[5]
X0, Y0 = W.tangent_pair(D0)
X1, Y1 = W.tangent_pair(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "open": {"pos": (D0 * 1040 + X0 * 330).tolist(), "target": (D0 * 850).tolist(), "fov": 86},
    "shut": {"pos": (D1 * 860 + X1 * 400).tolist(), "target": (D1 * 750).tolist(), "fov": 80},
    "garden": {"pos": (D0 * 640 - Y0 * 420).tolist(), "target": (D0 * 800).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Allotments", "cytoplasm": ("Meadow", "even"), "sky": "Veil"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Foxglove", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Space"), ("Ladybird", "Charge"), ("Hummingbird", "Mass"), ("Rootvole", "Mass"), ("Hare", "Space"), ("Hummingbird", "Charge"))]
HIVES = [("Bee Hive", "Time")]
