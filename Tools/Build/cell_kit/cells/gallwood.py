"""Oak galls: rooms that a tree builds for something that has asked it to, in a language of one word.

A wasp no longer than a comma lays an egg in a bud, and the oak, which has never done it for itself, puts up a house: an apple
with one cell slung in the middle on threads, or a mace, or a cup with a folded lip. Every wasp gets its own design.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "gallwood"
SEED = 997
NAME = "The Gall Wood"
DESCRIPTION = "Three oak twigs as big as roads, and on every one the houses that a wasp has talked the tree into building. Go in at the round hole of an oak apple and there is a second room inside, hung on threads. Mind the ones like maces."
ORIGIN = {
    "maker": "a living oak, built upon by a creature that never touches a brick",
    "today": "a nest here is made by those who live in it",
    "needs": "a fauna that lays in a plant and has the plant grow the hive, in a shape that belongs to the fauna",
}
RUNS = 3


def twig(z):
    a = T.spread(RUNS, 997, jitter=0.2)[z]
    x, y = W.tangent_pair(a)

    def f(t):
        q = t * math.tau * 0.80 + z * 2.1
        v = W.unit(x * math.cos(q) + y * math.sin(q) + a * 0.45 * math.sin(2 * q + z))
        return v * (735 + 85 * math.sin(3 * q + z) + 30 * (z - 1))
    return f


def oakleaf(w, p, o, up, L, dom, k, spangle):
    """An oak leaf, its edge in lobes, bitten here and there."""
    s = np.cross(up, o)
    half = lambda v: L * 0.36 * math.sin(math.pi * min(1, 0.08 + 0.86 * v ** 0.85)) ** 0.8 * (1 + 0.20 * math.cos(v * 19))
    f = lambda u, v: p + o * L * (0.14 + 0.9 * v) + s * (u - 0.5) * 2 * half(v) + up * L * (0.20 * math.sin(math.pi * v) - 0.10 * v + 0.09 * (2 * u - 1) ** 2)
    w.part = "stalk"
    w.rod([p, p + o * L * 0.07, p + o * L * 0.14], 10, 9, L * 0.07, dom)
    w.part = "leaf"
    T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(0, 1, 14), dom, thick=6, skip=lambda i, j: i in (0, 3) and (j * 5 + i + k) % 17 == 0)
    if spangle:                                                 # discs under the leaf, each with a boss
        w.part = "spangle"
        for j in range(7):
            u, v = 0.5 + 0.27 * (1 if j % 2 else -1), 0.20 + 0.10 * j
            c = f(u, v) - up * 17
            for q in range(5):
                h = s * math.cos(q * math.tau / 5) + o * math.sin(q * math.tau / 5)
                w.plate(c + h * 15, up + h * 0.25, h, (19, 6, 18), T.after(dom))
            w.plate(c - up * 11, up, o, (13, 13, 13), T.after(dom, 2))


def apple(w, c, g, R, dom, inner, k):
    """A hollow ball with one way out, and the wasp's own cell slung in the middle of it."""
    prof = lambda r: (lambda v: (r * math.sin(math.pi * (0.05 + 0.90 * v)) * (1 + 0.05 * math.sin(9 * v + k)), -r * math.cos(math.pi * (0.05 + 0.90 * v))))
    w.part = "apple"
    T.turned(w, c, g, prof(R), 16, 9, dom, thick=9, k=k, skip=lambda i, j: (i in (0, 1, 2, 3) and j in (3, 4, 5) and not (i in (0, 3) and j != 4)) or (i == 10 and j == 6))
    w.part = "cell"
    T.turned(w, c, g, prof(R * 0.27), 7, 5, inner, thick=7, k=k + 1)
    x, y = W.tangent_pair(g)
    for j in range(11):
        b = 1 - 2 * (j + 0.5) / 11
        a = j * W.GOLDEN + k
        o = g * b + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - b * b)
        w.rod([c + o * R * t for t in (0.36, 0.60, 0.84)], 6, 6, R * 0.23, inner)


def mace(w, c, g, R, dom, tip, k):
    w.part = "mace"
    T.turned(w, c, g, lambda v: (R * math.sin(math.pi * (0.06 + 0.88 * v)), -R * math.cos(math.pi * (0.06 + 0.88 * v))), 11, 7, dom, thick=8, k=k)
    x, y = W.tangent_pair(g)
    w.part = "spike"
    for j in range(42):
        b = 1 - 2 * (j + 0.5) / 42
        a = j * W.GOLDEN + k
        o = g * b + (x * math.cos(a) + y * math.sin(a)) * math.sqrt(1 - b * b)
        w.plate(c + o * (R + 30), np.cross(o, g + x * 0.1), o, (10, 8, 44), tip)


def cup(w, c, g, R, dom, inner, k):
    """A knopper: folded walls thrown up round an open mouth."""
    prof = lambda v: (R * (0.22 + 0.95 * math.sin(math.pi * 0.60 * v)), R * (-0.75 + 1.75 * v))
    w.part = "cup"
    T.turned(w, c, g, prof, 20, 7, dom, thick=9, k=k, flute=lambda a: 1 + 0.20 * math.cos(5 * a + k))
    w.part = "cell"
    T.turned(w, c - g * R * 0.18, g, lambda v: (R * 0.30 * math.sin(math.pi * (0.06 + 0.88 * v)), -R * 0.34 * math.cos(math.pi * (0.06 + 0.88 * v))), 7, 5, inner, thick=7)


def build(w):
    k = 0
    for z in range(RUNS):
        f = twig(z)
        path = W.resample([f(t) for t in np.linspace(0, 1, 200)], 40)
        dom, green, gall = W.TEAMS[z], T.after(W.TEAMS[z]), T.after(W.TEAMS[z], 2)
        w.part = "twig"
        T.stem(w, path, lambda t: 31 - 17 * t + 4 * math.sin(40 * t), 7, 40, dom, thick=8, stagger=0.5, furrow=0.12)
        n = len(path)
        for i in range(4, n - 1, 5):
            p = path[i]
            go = W.unit(path[i + 1] - path[i - 1])
            x, y = W.tangent_pair(go)
            a = i * 0.94 + z
            o = x * math.cos(a) + y * math.sin(a)
            up = np.cross(go, o)
            r = 31 - 17 * i / n
            if k % 2 == 0:
                for q in (-1, 1):
                    g = W.unit(o * q + go * 0.55)
                    e = p + g * (r + 6)
                    if np.linalg.norm(p + g * 260) < 1110 and np.linalg.norm(p + g * 260) > 480:
                        oakleaf(w, e, g, W.unit(np.cross(g, np.cross(up, g)) + up * 0.1), 285, green, k, q > 0 and k % 4 == 0)
            else:
                R = (88, 52, 66, 100)[(k // 2) % 4]
                h = W.unit(o + go * 0.2)
                c = p + h * (r + R * (1.0 if (k // 2) % 4 != 2 else 0.78) + 12)
                if np.linalg.norm(c) + R > 1150 or np.linalg.norm(c) - R < 440:
                    h, c = -h, p - h * (r + R + 12)
                [apple, mace, cup, apple][(k // 2) % 4](w, c, h, R, gall, green if (k // 2) % 4 != 1 else gall, k)
                if (k // 2) % 4 == 3:
                    w.sow(c + h * (R + 14), h, W.LEDGE)
            k += 1
    for i, d in enumerate(T.spread(26, 41, jitter=0.5)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


def _at(z, i):
    path = W.resample([twig(z)(t) for t in np.linspace(0, 1, 200)], 40)
    p, go = path[i], W.unit(path[i + 1] - path[i - 1])
    x, y = W.tangent_pair(go)
    a = i * 0.94 + z
    return p, go, x * math.cos(a) + y * math.sin(a)


P0, G0, O0 = _at(1, 39)
P1, G1, O1 = _at(0, 54)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "along": {"pos": (P0 + np.cross(G0, O0) * 400 + O0 * 260).tolist(), "target": (P0 + O0 * 60).tolist(), "fov": 92},
    "side": {"pos": (P1 + np.cross(G1, O1) * 430 + O1 * 60).tolist(), "target": P1.tolist(), "fov": 92},
    "far": {"pos": (P0 - np.cross(G0, O0) * 430 + G0 * 120).tolist(), "target": (P0 - G0 * 60).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Beekeeper", "membrane": "Treetown", "cytoplasm": ("Pinewood", "layers"), "sky": "Treehouses"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "MapLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Charge"), ("Beetle", "Mass"), ("Lacewing", "Time"), ("Ladybird", "Space"), ("Ant", "Mass"), ("Silkmoth", "Time"))]
HIVES = []
