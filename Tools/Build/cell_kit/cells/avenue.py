"""Two roads round one world, each lined with old beeches whose boughs met overhead long ago and grew on past each other.

They were planted as a hedge and then left alone. With light only above the road, every bough went that way, snaked round
the ones already there, and came down the far side. Where the two roads cross there are two crossings, one on each side
of the world, and at each the four walls open together.
"""
import math

import numpy as np

import land
import world as W
import wood as T

KEY = "avenue"
SEED = 521
NAME = "The Avenue"
DESCRIPTION = "Two roads circle the world under old beeches whose twisted boughs meet overhead. Race down the tunnel, take the crossing at speed, or climb out through the roof."
ORIGIN = {
    "maker": "living trees set out in rows by somebody, and then forgotten by them",
    "today": "crystals and lanes are laid out by the cell, and nothing grows toward them",
    "needs": "trees that lean over any line pilots keep flying, until a favourite route has a roof",
}
AX = W.unit(np.array([0.30, 0.88, 0.36]))
U1, V1 = W.tangent_pair(AX)


def road(n, a):
    """Road n (0 or 1) at angle a: a great circle with a slow swerve that is still at the crossings."""
    s = 0.17 * math.sin(2 * a)
    if n == 0:
        return W.unit(U1 * math.cos(a) + V1 * math.sin(a) + AX * s)
    return W.unit(U1 * math.cos(a) + AX * math.sin(a) - V1 * s)


def way(n, a):
    return W.unit(road(n, a + 0.01) - road(n, a - 0.01))


def beech(w, d, over, go, k, dom, bough):
    """A trunk that starts at the road's edge, and five boughs that cross over it and come down past the far side."""
    rng = np.random.default_rng(1700 + k)
    H = 150 + 22 * math.sin(k * 2.3)
    p = lambda t: d * (T.FLOOR + 4 + H * t) - over * 16 * math.sin(t * 2.2) + go * 9 * math.sin(4 * t + k)
    w.part = "trunk"
    T.stem(w, [p(t) for t in np.linspace(0, 1, 7)], lambda t: 21 - 4 * t + 15 * math.exp(-t * 7), 7, 42, dom, thick=7, twist=0.5, stagger=0.5)
    top = p(1.0)
    for i in range(5):
        back = i == 4                                           # one goes out to the field side
        s = -1 if back else 1
        f = (i - 1.5) * 0.52 + rng.uniform(-0.12, 0.12)
        L = (420 if not back else 250) * rng.uniform(0.88, 1.12)
        rise = (285, 205, 250, 160, 200)[i] * rng.uniform(0.92, 1.08)
        ph, wave = rng.uniform(0, 6), 20 + 9 * rng.random()

        def q(t):
            return top + over * s * L * (0.06 * t + 0.94 * t ** 1.25) + d * rise * math.sin(t * 2.45) + go * (f * 105 * t + wave * math.sin(7.5 * t + ph) * t) + d * wave * 0.6 * math.cos(6 * t + ph) * t

        w.part = "bough"
        path = [q(t) for t in np.linspace(0, 1, 15)]
        w.rod(path, 17, 15, 44, dom, normal=d, fill=0.93, taper=lambda t: 1.15 - 0.80 * t)
        for j in range(5, 15, 2):                               # twigs, and leaves on the outer side of the roof
            g = W.unit(path[j] - path[j - 1])
            x = W.unit(np.cross(g, d)) * (1 if j % 4 == 1 else -1)
            h = W.unit(x + g * 0.6 + d * 0.45)
            w.part = "twig"
            w.plate(path[j] + h * 24, d, h, (5, 5, 42), dom)
            w.part = "leaf"
            for z in (0.45, 1.55):                               # a pair, one lying over the other so that both stay whole
                b = W.unit(h + np.cross(h, d) * (z - 1) * 0.9 + d * 0.1)
                w.plate(path[j] + h * 47 + b * 24 + W.unit(np.cross(b, np.cross(d, b))) * 8 * (z - 1), d - b * (d @ b), b, (33, 4, 44), W.BLUE if (k * 5 + i + j + int(z)) % 53 == 0 else bough)
        if i == 1:
            w.sow(path[6] + d * 11, d, W.LEDGE)
    w.part = "root"
    for j in range(4):
        o = W.unit(-over * math.cos(j * 0.9 - 1.35) + go * math.sin(j * 0.9 - 1.35))
        w.rod([T.ground(d, o, 26 + 62 * t, 4 + 15 * (1 - t) ** 2) for t in np.linspace(0, 1, 5)], 11, 8, 22, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)


CROSS = [road(0, 0.0), road(0, math.pi)]
A, B, C = W.TEAMS


def build(w):
    half = 0.245                                                # half the road's width, as an angle on the shore
    k = 0
    for n in (0, 1):
        m = 20
        for i in range(m):
            for q in (-1, 1):
                a = (i + 0.5 + 0.22 * q) * math.tau / m
                d0, go = road(n, a), way(n, a)
                s = W.unit(np.cross(go, d0)) * q
                d = W.unit(d0 * math.cos(half) + s * math.sin(half))
                if min(max(float(d @ c) for c in CROSS), 1) > math.cos(0.40):
                    continue
                over = W.unit(-s - d * np.dot(-s, d))
                g = W.unit(go - d * np.dot(go, d))
                beech(w, d, over, g, k, (C, B)[n], A)       # gold timber on one road, ruby on the other, one jade roof
                if k % 2 == 0:
                    b = T.ground(d, W.unit(-over), 96, 2)
                    w.sow(b, b, W.BED)
                k += 1
        w.part = "road"                                         # two worn ruts and a crown of cobbles between
        N = 96
        for i in range(N):
            a = (i + 0.5) * math.tau / N
            d, go = road(n, a), way(n, a)
            s = W.unit(np.cross(go, d))
            if n == 1 and max(float(d @ c) for c in CROSS) > math.cos(0.12):
                continue
            for q in (-2, -1, 1, 2):
                c = W.unit(d * T.FLOOR + s * q * 24)
                w.plate(c * (T.FLOOR + (8 if abs(q) == 1 else 13)), c, go, (20, 6, 24), (C, B)[n] if abs(q) == 2 or (i + q) % 4 else W.BLUE)
    for c in CROSS:                                             # a finger post at each crossing
        w.part = "post"
        w.rod([c * (T.FLOOR + 4 + 190 * t) for t in np.linspace(0, 1, 6)], 13, 13, 36, A, normal=U1 + AX)
        for i, h in enumerate((V1, AX, -V1, -AX)):
            g = W.unit(h - c * np.dot(h, c))
            w.plate(c * (T.FLOOR + 176 - 30 * (i % 2)) + g * 58, np.cross(g, c), g, (24, 7, 92), (B, C)[i % 2])
    w.part = "stone"                                            # field walls in the quarters between the roads
    for i, d in enumerate(W.fibonacci(420)):
        near = max(max(float(d @ road(n, a)) for a in np.linspace(0, math.tau, 48, endpoint=False)) for n in (0, 1))
        if near > math.cos(0.42):
            continue
        o = T.round_about(d, 0.0)
        s = np.cross(d, o)
        for z in range(2):
            w.plate(T.ground(d, o * (1 if z else -1), 15, 9), W.unit(d + s * 0.15), s, (24, 13, 19), A)
        if i % 4 == 0:
            b = T.ground(d, s, 40, 2)
            w.sow(b, b, W.BED)
    land.first(w, "root")


def V(n, a, h):
    return (road(n, a) * (T.FLOOR + h)).tolist()


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tunnel": {"pos": V(0, 1.0, 120), "target": V(0, 1.6, 110), "fov": 94},
    "crossing": {"pos": V(0, -0.62, 130), "target": V(0, 0.05, 90), "fov": 94},
    "roof": {"pos": V(0, 1.3, 560), "target": V(0, 1.75, 230), "fov": 88},
}
PARTS = {"nucleus": "Schoolglobe", "membrane": "Middleoftheroad", "cytoplasm": ("Acorn", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.0},
    {"species": "Allium", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "TreeFern", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "GreatCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Charge"), ("BarnOwl", "Time"), ("Porcupine", "Mass"), ("Butterfly", "Space"), ("Firefly", "Time"), ("Peafowl", "Mass"))]
HIVES = [("Bee Hive", "Time")]
