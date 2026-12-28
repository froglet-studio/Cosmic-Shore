"""A cocoa pod grown straight out of the trunk of its tree and opened down the front, with the core among the beans.

There is nothing about it yet to tell you what it is going to be.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cocoapod"
SEED = 2221
NAME = "Before It Was Chocolate"
DESCRIPTION = "It comes straight out of the trunk, with no twig and no warning, the way a door knob comes out of a door. Somebody has opened this one, to look. Fly in over the edge of the husk, round the core between the beans, which are white and slippery and taste of something quite else, down to the point at the bottom, and out by the flowers. They are the size of a fingernail. A midge you could not see does all of the work, and has never been told."
ORIGIN = {
    "maker": "a small tree in the shade of a large one, and a midge",
    "today": "every flora in a cell bears at the end of a branch",
    "needs": "a flora whose crystals come straight out of the side of its trunk",
}
U = W.unit(np.array([0.03, 0.99, -0.05]))
G = W.unit(np.array([-0.71, 0.04, 0.7]) - U * (np.array([-0.71, 0.04, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 910.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)



def pod(w, c, axis, face, r, half, hull, seam, n=30, m=14, open_=0.0, thick=12):
    """A ridged pod: ten ribs in pairs, a blunt neck above and a point below."""
    x = W.unit(np.cross(axis, face))
    z = np.cross(x, axis)
    z = z if z @ face > 0 else -z
    def f(a, v):
        s = max(0.05, (1 - abs(v) ** 2.2)) ** 0.72 + 0.26 * max(0, v) ** 6
        rib = 1 + 0.055 * math.cos(10 * a) * math.sin(math.pi * (v + 1) / 2)
        return c + axis * v * half + (z * math.cos(a) + x * math.sin(a)) * r * s * rib
    A, V = [math.tau * i / n for i in range(n + 1)], np.linspace(-1, 1, m + 1)
    def gone(i, j):
        a = ((A[i] + A[i + 1]) / 2 + math.pi) % math.tau - math.pi
        v = (V[j] + V[j + 1]) / 2
        return open_ > 0 and (a / open_) ** 2 + (v / 0.80) ** 2 < 1
    T.sheet(w, f, A, V, lambda i, j: seam if (i * 10 // n) != ((i + 1) * 10 // n) and n < 40 else hull, skip=gone, thick=thick)
    return f


def build(w):
    leaf_, bean, hull = W.TEAMS
    w.part = "pod"
    f = pod(w, U * -10, U, G, 690, 800, hull, hull, n=80, m=36, open_=1.12, thick=12)
    w.part = "pulp"                                             # the thick of the husk, seen where it is cut
    for k in range(76):
        t = math.tau * k / 76
        a, v = 1.12 * math.cos(t), 0.80 * math.sin(t)
        t2 = math.tau * (k + 1) / 76
        p, q = f(a, v), f(1.12 * math.cos(t2), 0.80 * math.sin(t2))
        o = W.unit(p - U * (p @ U) * 0.7)
        m = (p + q) / 2
        for i in range(3):
            c = m - o * (12 + 34 * i)
            if np.linalg.norm(c) > 452:
                w.plate(c, W.unit(np.cross(q - p, o)), q - p, (32, 26, np.linalg.norm(q - p) * 0.9), bean)
    w.part = "beans"                                            # five rows of them, each in its own wet coat
    for row in range(9):
        a = 0.46 + (math.tau - 0.92) * row / 8
        for j in range(8):
            v = -0.66 + 0.185 * j + 0.09 * (row % 2)
            s = np.linalg.norm(f(a, v) - U * (f(a, v) @ U))
            o = W.unit(f(a, v) - U * (f(a, v) @ U))
            r = min(s - 92, 548)
            c = o * r + U * (v * 800 - 10)
            if np.linalg.norm(c) < 505 or r < 120:
                continue
            d = W.unit(U + 0.35 * np.cross(U, o) * (1 if row % 2 else -1))
            T.turned(w, c - d * 74, d, lambda t: (50 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.8, 148 * t), 10, 5, bean, thick=11)
    w.part = "trunk"                                            # it grew out of this
    foot = P(-60, -790, -800)
    path = [P(-60 + 40 * math.sin(v / 300), v, -800 + 40 * math.cos(v / 260)) for v in np.arange(-760, 760, 44)]
    path = [p for p in path if np.linalg.norm(p) < 1100]
    T.stem(w, path, lambda t: 150 - 40 * t, 20, 44, leaf_, thick=13, furrow=0.10)
    w.rod(W.resample([U * 800 + G * -20, P(-10, 800, -300), P(-40, 700, -640)], 40), 96, 80, 39, leaf_)
    w.part = "flowers"                                          # a cushion here and there, straight out of the bark
    for k in range(16):
        c = path[2 + (k * 7) % (len(path) - 4)]
        a = 0.4 + 2.39996 * k
        o = S * math.cos(a) + G * abs(math.sin(a))
        c = c + o * 176
        for h in range(5):
            b = math.tau * h / 5
            x = W.unit(np.cross(o, U))
            d = W.unit(x * math.cos(b) + U * math.sin(b) + o * 0.5)
            w.plate(c + d * 34, W.unit(o + d * 0.4), d, (22, 12, 42), bean if k % 2 else hull)
    w.part = "small pods"                                       # next month's
    for k, (s, u, g, r) in enumerate(((330, 330, -760, 92), (-420, 60, -740, 116), (250, -330, -790, 120), (-330, 520, -660, 74), (390, 20, -800, 70))):
        c = P(s, u, g)
        if np.linalg.norm(c) < 1040:
            ax = W.unit(U + S * 0.25 * math.sin(3 * k))
            pod(w, c, ax, W.unit(P(s, 0, -200)), r, r * 1.5, hull, bean, n=20, m=8, thick=11)
            near = min(path, key=lambda q: np.linalg.norm(q - c - ax * r * 1.7))
            w.rod(W.resample([c + ax * r * 1.56, c + ax * r * 1.9, near + (c - near) * 0.42 + ax * r * 1.2], 34), 26, 24, 32, leaf_)
    w.part = "leaves"                                           # great hanging ones, soft and red when they are new
    for k in range(20):
        a = 2.39996 * k
        r = 500 + 330 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), 800 - 90 * ((k * 0.37) % 1), r * math.sin(a) - 160)
        if np.linalg.norm(c) > 1090 or not clear(c, 330) or (c @ G > 330):
            continue
        d = W.unit(P(0.35 * math.cos(a), -1, 0.35 * math.sin(a)))
        T.leaf(w, c, d, W.unit(P(math.cos(a), 0.2, math.sin(a))), 330, 118, leaf_ if k % 3 else hull, fold=0.2, thick=11)
    w.part = "spilled"
    for k in range(12):
        s, g = -330 + 62 * k, 610 + 70 * math.sin(2 * k)
        c = P(s, land(s, g) + 40, g)
        if np.linalg.norm(c) < 1100:
            d = W.unit(P(math.cos(2.4 * k), 0.15, math.sin(2.4 * k)))
            T.turned(w, c - d * 52, d, lambda t: (36 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.8, 104 * t), 9, 4, bean, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 830 or foot @ G > 340 or (foot @ G < -500 and abs(foot @ S) < 460)):
            tree(w, foot, 980, 48, hull, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 830 or p @ G > 340 or (p @ G < -500 and abs(p @ S) < 460)):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(260, 130, 1110).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1020, 200, 330).tolist(), "target": P(0, 0, -60).tolist(), "fov": 118},
    "beans": {"pos": P(-330, -260, 930).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "trunk": {"pos": P(-880, 330, -520).tolist(), "target": P(0, 0, -200).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Winepress", "membrane": "Butterflies", "cytoplasm": ("Bee", "layers"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
