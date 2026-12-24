"""A drowned wood and its reflection, with the water between them.

Trees stand on the core and go up to a still water half way to the rim; from the same water the same trees go on, upside
down, to a second ground at the rim. The one below is whole. The one above is what water does to a tree: cut in bands,
each band slid a little sideways, in the next team's colour. Rings on the water say where a pilot can go through.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "mirrorwood"
SEED = 191
NAME = "Mirror Wood"
DESCRIPTION = "Bare trees stand up to a still water, and their broken reflections hang on from the other side. Skim the surface, dive through a ring, and find the same wood upside down."
ORIGIN = {
    "maker": "living trees drowned to the crown, and a second wood that grew down from the rim to meet every one of them",
    "today": "a plant can grow inward as well as outward (hanging flora are sown pointing at the core); none copies another",
    "needs": "a plant that grows where another of its kind casts its shape, twig for twig, on the far side of a surface",
}
WATER = 792.0
TREES = T.spread(22, 61, jitter=0.6)


def ripple(d):
    """How high the water stands: rings spreading from every tree that breaks it."""
    a = np.arccos(np.clip(TREES[::3] @ d, -1, 1)) * WATER
    return float((7.5 * np.cos(a / 15.5) * np.exp(-a / 150)).sum())


def tree(w, d, k, rng):
    dom, far = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    H = WATER - T.FLOOR - 24
    a, b = T.round_about(d, k * 2.4), T.round_about(d, k * 2.4 + 1.6)
    p = lambda t: d * (T.FLOOR + 6 + H * 0.52 * t) + a * 22 * math.sin(3.1 * t + k) * t + b * 12 * math.sin(6 * t) * t
    r = 19 + 4 * (k % 3)
    top = p(1.0)
    n = 34
    goals = []
    for _ in range(n):
        o = T.round_about(d, rng.uniform(0, math.tau))
        z = rng.uniform(0, 1)
        goals.append(top + d * H * 0.44 * z + o * 128 * math.sin(math.pi * (0.22 + 0.62 * z)) * math.sqrt(rng.uniform(0.15, 1)))
    q = T.reach(rng, [p(0.84), p(0.92), top], goals, 25, kill=0.85, hold=0.45, shy=0.8)
    path = [p(t) for t in np.linspace(0, 1, 12)]

    def over(c):
        """Where a point of the tree shows on the other side."""
        c = np.asarray(c, float)
        h = np.linalg.norm(c)
        u = c / h
        m = WATER + (WATER - h) * 0.93
        band = math.floor((m - WATER) / 30)
        slide = 0.017 * math.sin(band * 2.4 + k) * min(1, 0.4 + band * 0.12)
        return W.unit(u + np.cross(u, a) * slide) * m
    w.part = "trunk"
    T.stem(w, path, lambda t: r * (1 - 0.45 * t + 0.8 * math.exp(-t / 0.10)), 7, 30, lambda i, j: W.BLUE if (i * 3 + j * 5 + k) % 12 == 0 else dom, thick=5.5, twist=0.8, stagger=0.5)
    T.stem(w, [over(c) for c in path], lambda t: r * (1 - 0.45 * t + 0.8 * math.exp(-t / 0.10)), 6, 30, lambda i, j: W.BLUE if i % 3 == 0 else far, thick=4, twist=0.8, fill=0.86, long=0.78)
    w.part = "bough"
    T.limbs(w, q, lambda v: 4.6 + 2.6 * v ** 0.58, dom)
    q2 = T.Wood(np.array([over(c) for c in q.P]), q.parent, q.load, q.kids)
    T.limbs(w, q2, lambda v: 4.6 + 2.6 * v ** 0.58, far, fill=0.76)
    w.part = "leaf"
    for i, (tip, v) in enumerate(T.ends(q)):
        for j in range(3):
            f = W.unit(v + T.round_about(d, j * math.tau / 3 + i) * 0.9)
            c = tip + f * 13
            w.plate(c, W.unit(np.cross(f, np.cross(d, f) + 0.01)), f, (9, 2.2, 21), W.BLUE if (i + j) % 6 == 0 else dom)
            if j < 2:
                w.plate(over(c), W.unit(c), W.unit(f - 2 * d * np.dot(f, d)), (15, 2.2, 9), far)
    w.part = "root"
    for j in range(8):
        o = T.round_about(d, j * math.tau / 8 + k)
        s = np.cross(d, o)
        L = [T.ground(d, W.unit(o + s * 0.25 * math.sin(5 * t + j)), r * 1.4 + 88 * t, 5 + 24 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)]
        w.rod(L, 10, 8, 20, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        if j % 2:
            w.rod([over(c) for c in L], 13, 7, 30, far, normal=W.unit, fill=0.8, taper=lambda t: 1.2 - 0.8 * t)
    foot = T.ground(d, a, 116, 2)
    w.sow(foot, foot, W.BED)
    c = over(T.ground(d, b, 110, 4))
    w.sow(c, -c, W.WATER)
    for z in (0.42, 0.62):
        o = T.round_about(d, k + 9 * z)
        w.sow(p(z) + o * (r + 9), W.unit(o + d * 0.3), W.CLIMB)


def water(w):
    """The surface: rings round each tree that stands through it, broken glints between."""
    w.part = "ring"
    for k, d in enumerate(TREES):
        for j in range(4):
            r = 58 + 31 * j + 5 * (k % 3)
            n = max(10, int(math.tau * r / 34))
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * math.tau / n
                if math.sin(2 * a + j * 1.9 + k) < -0.35 + 0.12 * j - 0.3:
                    continue
                q = W.unit(d * WATER + T.round_about(d, a) * r)
                if (TREES @ q).max() > d @ q + 1e-9:                      # it stops where the next tree's rings begin
                    continue
                w.plate(q * (WATER + 3 * math.cos(j * math.pi)), q, T.round_about(d, a + math.pi / 2), (9 - 1.1 * j, 3, 29), W.BLUE)
    w.part = "glint"
    axis = W.unit(np.array([0.2, 0.9, 0.4]))
    for i, d in enumerate(W.fibonacci(1500)):
        near = math.acos(min(1, float((TREES @ d).max()))) * WATER
        if near < 172 or math.sin(6 * d[0] + 9 * d[1] * d[2] + 3 * d[1]) < -0.1:
            continue
        w.plate(d * (WATER + 5 * math.sin(i)), d, np.cross(axis, d), (7, 2.6, 34 + 14 * math.sin(i * 1.3)), W.BLUE if i % 4 else W.TEAMS[i // 4 % 3])
        if i % 37 == 0:
            w.sow(d * (WATER + 9), d, W.LEDGE)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, w.rng)
    water(w)


A = TREES[6]
UA, VA = W.tangent_pair(A)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "surface": {"pos": (W.unit(A * 0.86 + UA * .52) * 815).tolist(), "target": (W.unit(A - UA * .1) * 790).tolist(), "fov": 88, "up": A.tolist()},
    "both": {"pos": (A * 795 + UA * 520 + VA * 40).tolist(), "target": (A * 795).tolist(), "fov": 84, "up": A.tolist()},
    "under": {"pos": (W.unit(A + VA * .5) * 560).tolist(), "target": (W.unit(A + UA * .1) * 760).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.4},
    {"species": "BeardLichen", "element": "Time", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 0.8},
    {"species": "VeilLantern", "element": "Space", "count": 12, "cap": 18, "sites": W.WATER, "scale": 1.0},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 14, "sites": W.BED, "scale": 1.3},
    {"species": "Saxifrage", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Heron", "Time"), ("Glasscud", "Charge"), ("Silkmoth", "Mass"), ("Wisp", "Time"))]
HIVES = []
