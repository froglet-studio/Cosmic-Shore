"""A canvas rucksack put down against nothing in the middle of a wood, by somebody who only stopped for a minute.

The map is out. That is never a good sign.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "rucksack"
SEED = 1669
NAME = "Back by Dark"
DESCRIPTION = "Three days of socks, a tin mug, half a pie, and at the bottom, where the thing you want always is, the core. One buckle is undone. Go in under the flap, down round the core with the lining on your wing, and out where the seam has gone. Then read the map, if you can. Whoever was reading it had it the wrong way up."
ORIGIN = {
    "maker": "a saddler's, and then an aunt with a very big needle",
    "today": "a vessel carries whatever it has picked up until it is hit",
    "needs": "a dead flora that opens, takes things in, and closes",
}
U = W.unit(np.array([0.1, 0.98, -0.12]))
G = W.unit(np.array([0.71, 0.1, 0.69]) - U * (np.array([0.71, 0.1, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 720.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


WS, WG = 590.0, 500.0


def bag(a, t, r=0.0):
    """The canvas: `a` round it, `t` up it (0 the bottom, 1 the neck). Boxy, fat in the middle, sagging."""
    c, s = math.cos(a), math.sin(a)
    k = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2)
    b = 1 + 0.06 * math.sin(math.pi * t) - 0.13 * max(0, t - 0.75) ** 1.2 * 4 - 0.32 * max(0, 0.13 - t) ** 1.4 * 12
    q = 14 * math.sin(6 * a + 5 * t) * math.sin(math.pi * t)
    return P(c * k * (WS * b + q + r), -640 + 1130 * t, s * k * (WG * b + q + r))


def build(w):
    leaf_, hide, cloth = W.TEAMS
    n = 60
    an = np.linspace(0, math.tau, n + 1)
    w.part = "canvas"
    m = 17
    def gone(i, j):
        a, t = (an[j] + an[j + 1]) / 2, (i + 0.5) / m
        seam = abs(a - 2.25 - 0.05 * math.sin(9 * t)) < 0.13 * math.sin(math.pi * min(1, max(0, (t - 0.18) / 0.55)))
        return seam or (abs(a - math.pi / 2) < 0.42 and 0.50 < t < 0.86)   # a split seam, and the top, sagging open
    T.sheet(w, lambda t, a: bag(a, t), np.linspace(0, 1, m + 1), an, cloth, thick=13, skip=gone)
    w.part = "bottom"                                           # leather, because it is always wet
    for i in range(4):
        for k in range(44 - 9 * i):
            a = math.tau * k / (44 - 9 * i)
            p = bag(a, 0.0)
            q = p * (1 - 0.2 * i) + U * (p @ U) * 0.2 * i - U * 24
            if np.linalg.norm(q) > 640:
                w.plate(q, W.unit(-U + W.unit(p) * 0.2), np.cross(U, W.unit(p)), (110, 14, 72), hide)
    w.part = "trim"
    for t, r in ((0.05, 20), (0.98, 20)):
        for k in range(56):
            a = math.tau * k / 56
            p, q = bag(a, t, r), bag(a + 0.05, t, r)
            w.plate(p, W.unit(np.cross(U, q - p)), W.unit(q - p), (52, 16, 58), hide)
    # the flap, thrown over, with one strap still done up
    w.part = "flap"
    def flap(u, v):
        s = v * (WS + 6)
        if u < 0.5:
            return P(s, 520 + 46 * math.sin(math.pi * 2 * u) - 22 * v * v, (4 * u - 1) * (WG + 34))
        k = (u - 0.5) * 2
        curl = max(0.0, v - 0.25) * k * k                       # the corner that is not done up
        return P(s, 520 - 22 * v * v - 40 * abs(v) ** 6 - (330 - 150 * curl) * k, WG + 34 + 46 * math.sin(math.pi * k * 0.7) + 210 * curl)
    T.sheet(w, flap, np.linspace(0, 1, 15), np.linspace(-1, 1, 17), cloth, thick=13)
    w.part = "straps"
    for z in (-1, 1):
        s = z * 270
        w.rod([P(s, -470 + 560 * t, WG + 74 + 26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], 62, 18, 62, hide, normal=G)
        c = P(s, 30 if z < 0 else -60, WG + 120)
        for k in range(4):                                      # the buckle
            o = U if k % 2 else S
            q = 1 if k < 2 else -1
            w.plate(c + o * q * (62 if k % 2 else 52), G, np.cross(G, o), (24, 28, 124 if k % 2 else 100), leaf_)
        w.plate(c + G * 14, G, U, (18, 18, 110), leaf_)
        if z > 0:                                               # the end that came undone
            w.rod([P(s + 60 * t, -90 - 330 * t, WG + 150 + 210 * math.sin(2.6 * t)) for t in np.linspace(0, 1, 7)], 58, 16, 62, hide, normal=G)
        else:
            w.rod([P(s, 90 + 330 * t, WG + 110 + 10 * t) for t in np.linspace(0, 1, 6)], 58, 16, 62, hide, normal=G)
    w.part = "pockets"
    for z in (-1, 1):
        def pocket(u, v, z=z):
            a = v * math.pi * 0.5
            return P(z * (WS + 34 + 150 * math.cos(a) ** 0.5 * (0.86 + 0.14 * math.sin(math.pi * u))), -430 + 470 * u, 290 * math.sin(a))
        T.sheet(w, pocket, np.linspace(0, 1, 7), np.linspace(-0.96, 0.96, 10), cloth, thick=13)
        T.sheet(w, lambda u, v, z=z: P(z * (WS + 40 + 180 * u), 74 - 60 * u * u, 310 * v), np.linspace(0, 1, 4), np.linspace(-1, 1, 8), hide, thick=13)
    # the blanket on top, the mug, the stick, the map
    w.part = "blanket"
    c = P(0, 742, -210)
    T.sheet(w, lambda t, a: c + S * 690 * t + (U * math.cos(a) + G * math.sin(a)) * (128 + 5 * math.cos(7 * a)), np.linspace(-1, 1, 15), np.linspace(0, math.tau, 15), hide, thick=13)
    for z in (-1, 1):                                           # rolled: the ends show it
        path = [c + S * z * 700 + (U * math.cos(5.2 * math.pi * t) + G * math.sin(5.2 * math.pi * t)) * (18 + 104 * t) for t in np.linspace(0, 1, 38)]
        w.rod(path, 34, 13, 33, cloth)
        w.ring(c + S * z * 330, S, 146, 44, 18, 20, leaf_)
    w.part = "mug"
    c = P(-690, -40, 330)
    T.turned(w, c, U, lambda t: (92 + 8 * t, 170 * t - 170), 14, 4, leaf_, thick=13)
    w.rod([c - S * 98 - U * 84 + (-S * 62 * math.sin(a) + U * 56 * math.cos(a)) for a in np.linspace(0, math.pi, 8)], 24, 18, 27, leaf_)
    w.rod([c + U * 200 * t + S * 60 * t for t in np.linspace(0, 1, 6)], 13, 12, 40, hide)
    w.part = "stick"
    a, b = P(840, -790, 200), P(560, 880, 260)
    T.stem(w, [a + (b - a) * t + G * 30 * math.sin(7 * t) for t in np.linspace(0, 1, 16)], lambda t: 25 + 14 * max(0, t - 0.9) * 10, 6, 62, leaf_, thick=13)
    w.part = "map"
    for i in range(6):
        for j in range(4):
            s, g = -470 + 118 * i, 640 + 96 * j
            z = (-1) ** i
            w.plate(P(s, land(s, g) + 54, g), W.unit(U + S * z * 0.34), G, (112, 13, 90), cloth if (i * 3 + j) % 7 else hide)
    path = [P(-470 + 590 * t, 0, 660 + 250 * (0.5 + 0.5 * math.sin(7 * t))) for t in np.linspace(0, 1, 13)]
    for p in path:
        w.plate(p + U * (land(p @ S, p @ G) + 84), U, T.round_about(U, 9 * (p @ S)), (20, 13, 34), hide)
    w.part = "robin"
    bird(w, P(330, 780, 130), W.unit(S * 0.5 + G * 0.86), U, 130, leaf_, hide, -0.7)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 1
        r = 850 + 110 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1080 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 190, leaf_)
    w.part = "trees"
    for k, (a_, H) in enumerate(((3.9, 1200), (4.6, 1250), (5.3, 1150))):
        s, g = 985 * math.cos(a_), 985 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H, 48, hide, leaf_, k, low=0.45, n=20, L=210)
    for d in T.spread(14, 307, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-330, 160, 1070).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "flap": {"pos": P(560, 330, 920).tolist(), "target": P(0, 40, 0).tolist(), "fov": 108},
    "seam": {"pos": P(-880, 60, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "blanket": {"pos": P(-800, 700, 420).tolist(), "target": P(0, 130, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Boots", "membrane": "Autumn", "cytoplasm": ("Button", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Ant", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
