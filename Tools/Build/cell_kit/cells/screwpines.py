"""Screw pines: neither screws nor pines, but they do grow as a thread, three blades abreast, on legs of their own.

When a trunk begins to lean it lets down a prop on that side, so the oldest stand on a tent of poles with no trunk left
underneath at all.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "screwpines"
SEED = 947
NAME = "Screw Pines"
DESCRIPTION = "Every trunk is a screw, with its leaves for the thread. Follow one winding blade by blade from the props to the crown and you have gone round twelve times. The oldest have no trunk below at all, only a tent of legs you can fly between."
ORIGIN = {
    "maker": "a living shore tree that walks by letting down props",
    "today": "leaves on a stem here are set by the golden angle, so no line runs through them",
    "needs": "a plant whose leaves follow one thread, so that eating along it unwinds the tree",
}
N = 12


def screw(w, path, turns, L, r, dom, thread, k):
    """Three blades abreast up a curve; one of the three threads in its own colour."""
    p, t, x, y = T.frames(path)
    m = len(p)
    n = int(turns * 9)
    for i in range(n):
        q = (i + 0.5) / n
        j = q * (m - 1)
        a, z = int(j), j - int(j)
        a = min(a, m - 2)
        c = p[a] * (1 - z) + p[a + 1] * z
        up = W.unit(t[a] * (1 - z) + t[a + 1] * z)
        u, v = W.unit(x[a] * (1 - z) + x[a + 1] * z), W.unit(y[a] * (1 - z) + y[a + 1] * z)
        for s in range(3):
            b = q * turns * math.tau + s * math.tau / 3 + k
            if i % 3 != s:
                continue
            o = u * math.cos(b) + v * math.sin(b)
            e = np.cross(up, o)
            l = L * (0.62 + 0.50 * math.sin(math.pi * min(1, 0.12 + q)) + (0.12 if q > 0.8 else 0))
            f = lambda g, h: c + o * (r + l * (0.88 * h - 0.10 * h * h)) + up * l * (0.74 * h - 0.96 * h * h) + e * ((g - 0.5) * 36 * (1.12 - h) ** 0.6 + l * 0.10 * h * h) + up * 9 * abs(2 * g - 1)
            w.part = "blade"
            T.sheet(w, f, (0, 0.5, 1), np.linspace(0, 1, 7), thread if s == 0 else dom, thick=5)


def build(w):
    feet = T.spread(N, 947, jitter=0.35)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        thread = T.after(dom, 1 + (i // 3) % 2)
        wood = T.after(dom, 2 - (i // 3) % 2)
        lean = T.round_about(d, i * 2.0)
        s = np.cross(d, lean)
        tall = (225, 150, 290)[i % 3]                            # how high the legs carry it
        arms = 3 if i % 4 == 1 else 1
        knee = d * (T.FLOOR + tall) + lean * 24
        w.part = "leg"
        for j in range(9):
            o = T.round_about(d, j * math.tau / 9 + i)
            foot = T.ground(d, o, 105 + 0.24 * tall + 18 * math.sin(j * 2.2), 4)
            top = knee + d * (10 + 26 * (j % 3)) + o * 13
            e = lambda t: foot + (top - foot) * t + o * 34 * math.sin(math.pi * t) * (1 - t)
            w.rod([e(t) for t in np.linspace(0, 1, 9)], 15, 15, 34, wood, taper=lambda t: 1.15 - 0.3 * t)
        w.part = "trunk"
        H = (350, 420, 300)[i % 3]
        if arms == 1:
            at = lambda t: knee + d * (30 + H * t) + lean * 50 * math.sin(2.4 * t)
            T.stem(w, [at(t) for t in np.linspace(0, 1, 16)], lambda t: 20 - 7 * t, 6, 30, wood, thick=6, stagger=0.5)
            screw(w, [at(t) for t in np.linspace(0.10, 1, 30)], 6.0, 175, 24, dom, thread, i)
            ends = [(at(0.42), W.unit(lean + s * 0.4))]
        else:
            at = lambda t: knee + d * (30 + 120 * t)
            T.stem(w, [at(t) for t in np.linspace(0, 1, 6)], lambda t: 23 - 4 * t, 6, 30, wood, thick=6, stagger=0.5)
            ends = []
            for j in range(3):
                o = T.round_about(d, j * math.tau / 3 + i)
                f0 = at(1.0)
                q = lambda t: f0 + o * 175 * t ** 0.75 + d * 280 * t ** 1.25
                w.part = "trunk"
                T.stem(w, [q(t) for t in np.linspace(0.04, 1, 12)], lambda t: 15 - 5 * t, 5, 30, wood, thick=6, stagger=0.5)
                screw(w, [q(t) for t in np.linspace(0.34, 1, 20)], 3.0, 135, 18, dom, thread, i + j)
                if j == 0:
                    ends.append((q(0.30), -o))
        for p, o in ends:                                       # a fruit like a cannonball made of wedges
            g = W.unit(o - d * 0.5)
            w.part = "fruit"
            c = p + g * 105
            w.rod([p + g * 16, p + g * 50], 10, 10, 26, wood)
            prof = lambda v: (50 * math.sin(math.pi * (0.06 + 0.88 * v)), -54 * math.cos(math.pi * (0.06 + 0.88 * v)))
            T.turned(w, c, g, prof, 12, 7, thread, thick=12, k=i, fill=0.80)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3 + 0.4), 205, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 947, jitter=0.35)
D0, D1 = F[5], F[3]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "screw": {"pos": (D1 * 860 + W.tangent_pair(D1)[0] * 480).tolist(), "target": (D1 * 800).tolist(), "fov": 88},
    "crowns": {"pos": (D0 * 930 + X0 * 440 + Y0 * 120).tolist(), "target": (D0 * 850).tolist(), "fov": 90},
    "legs": {"pos": (D1 * 520 + W.tangent_pair(D1)[1] * 270).tolist(), "target": (D1 * 640).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Palacebyelephant", "cytoplasm": ("Helix", "twine"), "sky": "Harpists"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Rosette", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "CenturyPlant", "element": "Charge", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Crab", "Space"), ("Tern", "Charge"), ("Gecko", "Time"), ("Flittermouse", "Space"), ("Beetle", "Charge"))]
HIVES = []
