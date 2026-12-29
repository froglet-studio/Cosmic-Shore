"""Staghorn ferns: antlers growing out of trees, forked and forked again, each from a shield that has eaten its own dead.

There are two kinds of leaf. One is round and flat, clasps the trunk, goes brown and is kept, so that years of them make a
bracket full of soil. The other hangs out over the drop and branches like a deer's horn. An old plant goes all the way
round its tree in a collar.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "staghorns"
SEED = 751
NAME = "Staghorns"
DESCRIPTION = "Ferns like mounted antlers clasp every trunk with ribbed shields, and hang out over the drop in broad forking blades. Slalom the tines from collar to collar, and look for the gap behind a shield."
ORIGIN = {
    "maker": "living ferns that hold on to a tree and make their own ground out of old leaves",
    "today": "a plant roots in the core or in a ledge someone left for it",
    "needs": "a plant that can take hold of any wall, a pilot's trail too, and grow out from it",
}
N = 8


def antler(w, c, g, face, L, wide, dom, depth, k):
    """A flat blade that widens to a fork, and again. `face` its upper side; it droops as it goes."""
    s = np.cross(face, g)
    f = lambda u, v: c + g * L * v + s * (u - 0.5) * wide * (0.62 + 0.75 * v * v) - face * L * 0.13 * v * v + face * wide * 0.16 * (2 * u - 1) ** 2
    w.part = "blade"
    T.sheet(w, f, (0, 0.5, 1) if wide > 24 else (0, 1), np.linspace(0, 1, 4 if depth > 1 else 3), dom, thick=6)
    e = c + g * L * 1.0 - face * L * 0.13
    if depth == 0 or np.linalg.norm(e) > 1105 or np.linalg.norm(e) < 470:
        return
    for q in (-1, 1):
        a = 0.46 + 0.10 * math.sin(k * 1.9 + depth + q)
        h = W.unit(g * math.cos(a) + s * q * math.sin(a) - face * 0.16)
        fc = W.unit(face - h * (face @ h))
        antler(w, e + s * q * wide * 0.36 + h * 3, h, fc, L * (0.78 if (k + q) % 3 else 0.62), wide * 0.68, dom, depth - 1, 2 * k + q)


def shield(w, c, out, up, R, dom, k):
    """A round leaf pressed on the bark, lobed along the top, ribs forking up it."""
    s = np.cross(up, out)
    f = lambda a, r: c + (s * math.sin(a) + up * math.cos(a)) * R * r * (1 + 0.16 * math.cos(6 * a) * max(0, math.cos(a)) * r) + out * R * (0.34 - 0.30 * r * r + 0.42 * r ** 6 * max(0, math.cos(a)))
    w.part = "shield"
    T.sheet(w, f, np.linspace(-math.pi, math.pi, 15), (0.10, 0.40, 0.70, 1.0), dom, thick=6)


def build(w):
    feet = T.spread(N, 751, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        x, y = W.tangent_pair(d)
        lean = T.round_about(d, i * 1.4)
        axis = lambda h: d * (T.FLOOR + h) + lean * 36 * math.sin(h * 0.005 + i)
        rad = lambda h: 46 - 0.022 * h + 30 * math.exp(-h / 50)
        w.part = "trunk"
        T.stem(w, [axis(h) for h in np.linspace(4, 735, 28)], lambda t: rad(735 * t), 8, 42, bark, thick=9, stagger=0.5)
        for j in range(5):
            h = 150 + 130 * j
            a = j * 2.2 + i * 1.1
            green = T.after(bark, 1 + (j + i) % 2)
            ring = j == (i % 4) + 1                             # an old one, grown into a collar
            for z in range(4 if ring else 1):
                b = a + z * math.pi / 2
                o = x * math.cos(b) + y * math.sin(b)
                c = axis(h) + o * (rad(h) + 5)
                shield(w, c, o, d, 74 if ring else 98, green, k)
                s = np.cross(d, o)
                for q in ((-1, 1) if ring else (-1, 0, 1)):
                    g = W.unit(o * 0.95 + s * q * 0.75 + d * (0.30 if q == 0 else 0.02) - d * 0.30 * (z % 2))
                    fc = W.unit(d - g * (d @ g))
                    antler(w, c + o * 34 + s * q * 15, g, fc, (94 if ring else 118) + 8 * math.sin(k), 46 if ring else 58, green, 2 if ring else 3, k)
                    k += 1
            w.sow(axis(h - 60) - (x * math.cos(a) + y * math.sin(a)) * (rad(h) + 8), -(x * math.cos(a) + y * math.sin(a)), W.LEDGE) if j % 2 else None
        for j in range(3):                                      # three bare boughs for a crown, each with its own small one underneath
            a = j * math.tau / 3 + i
            g = x * math.cos(a) + y * math.sin(a)
            p = axis(690)
            f = lambda t: W.unit(p + g * 300 * t) * min(1132, np.linalg.norm(p) + 74 * math.sin(1.6 * t))
            w.part = "bough"
            T.stem(w, [f(t) for t in np.linspace(0.08, 1, 12)], lambda t: 20 - 13 * t, 6, 34, bark, thick=7, stagger=0.5)
            c = f(0.72)
            u = W.unit(c)
            green = T.after(bark, 1 + j % 2)
            shield(w, c - u * 16, -u, g, 46, green, j)
            for q in (-1, 1):
                h = W.unit(-u * 0.8 + np.cross(u, g) * q * 0.7 + g * 0.3)
                antler(w, c - u * 36 + np.cross(u, g) * q * 10, h, W.unit(g - h * (g @ h)), 82, 38, green, 2, k)
                k += 1
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 142, 2)
            w.sow(b, b, W.BED)
    blade, shield_, wood = W.TEAMS
    detail.paint(w, blade=blade, shield=shield_, trunk=wood, bough=wood)


D0 = T.spread(N, 751, jitter=0.3)[3]
X0, Y0 = W.tangent_pair(D0)
_a = 2 * 2.2 + 3 * 1.1
G0 = X0 * math.cos(_a) + Y0 * math.sin(_a)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "fern": {"pos": (D0 * 940 + G0 * 480).tolist(), "target": (D0 * 830 + G0 * 80).tolist(), "fov": 84},
    "below": {"pos": (D0 * 560 + G0 * 270).tolist(), "target": (D0 * 900 + G0 * 80).tolist(), "fov": 94},
    "wood": {"pos": (D0 * 760 + np.cross(D0, G0) * 520).tolist(), "target": (D0 * 800).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Dinosaurs", "cytoplasm": ("Sprig", "layers"), "sky": "Longnecks"}
FLORA = [
    {"species": "TreeFern", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Cycad", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "MossBeard", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Mass"), ("Stag", "Space"), ("Gecko", "Time"), ("Gecko", "Charge"), ("SugarGlider", "Time"), ("LeafInsect", "Mass"), ("Silkmoth", "Charge"))]
HIVES = [("Bee Hive", "Time")]
