"""A beetroot sliced and pulled apart, every slice ringed like a target, with the core threaded through the middle of them.

It is on the cloth. It is on the ceiling. Nobody touched it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "beetroot"
SEED = 2777
NAME = "It Gets on Everything"
DESCRIPTION = "You were careful. You had the apron on, and the old board, and you cut it under the tap as you were told. Six slices, that was all, and they fell over sideways very prettily, with their rings in, like the inside of a tree that only ever thought about jam. Now look at your hands. Look at the cat. There is some on the letter from the bank, and that was in the other room. Fly in along the slices, through the gap between any two you like, round the core, out by the leaves at the top, and wipe your feet."
ORIGIN = {
    "maker": "a kitchen, a sharp knife, and a white tablecloth",
    "today": "a prism has the colour of the pilot who owns it and nothing else can stain it",
    "needs": "a flora root that dyes whatever brushes past a cut in it, so that a pilot leaves a trail of its colour afterwards",
}
U = W.unit(np.array([-0.05, 0.99, 0.02]))
G = W.unit(np.array([0.71, -0.04, -0.7]) - U * (np.array([0.71, -0.04, -0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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


AXI = W.unit(S * 0.94 + U * 0.28 + G * 0.12)                    # root to leaves
B1 = W.unit(U - AXI * (U @ AXI))
B2 = np.cross(AXI, B1)


def slab(w, c, n, x, y, r0, r1, th, dark, pale, skin, k=1.0, big=True):
    """One slice. Ring in ring, and the skin still on round the outside."""
    ok = (lambda p: 442 < np.linalg.norm(p) < 1112) if big else (lambda p: 540 < np.linalg.norm(p) < 1112)
    d = lambda a: x * math.cos(a) + y * math.sin(a)
    part = w.part
    rings = max(1, int((r1 - r0) / (62 if big else 26)))
    for r in range(rings):
        ra = r0 + (r1 - r0) * (r + 0.12) / rings
        rb = r0 + (r1 - r0) * (r + 0.88) / rings
        m = max(8, int(math.tau * rb / (112 if big else 46)))
        AA = np.linspace(0, math.tau, m + 1) + 0.13 * r
        rim = lambda a, h, ra=ra, rb=rb: c + d(a) * (ra + (rb - ra) * h) * (1 + 0.018 * math.sin(5 * a) + 0.012 * math.sin(3 * a + 1))
        w.part = part + (" pale rings" if r % 2 else " dark rings")
        T.sheet(w, rim, AA, np.array([0.0, 1.0]), pale if r % 2 else dark, thick=th, skip=lambda i, j, f=rim, AA=AA: not ok(f(AA[i], 0.5)) or not clear(f(AA[i], 0.5), 160))
    w.part = part + " skin"
    m = max(8, int(math.tau * r1 / (100 if big else 46)))
    AA = np.linspace(0, math.tau, m + 1)
    edge = lambda a, h: c + d(a) * (r1 + (16 if big else 8)) * (1 + 0.018 * math.sin(5 * a) + 0.012 * math.sin(3 * a + 1)) + n * h
    T.sheet(w, edge, AA, np.array([-1.0, 1.0]) * (34 if big else 15), skin, thick=12 if big else 11, skip=lambda i, j: not ok(edge(AA[i], 0)) or not clear(edge(AA[i], 0), 160))
    w.part = part


def build(w):
    leaf_, pale, dark = W.TEAMS
    w.part = "slice"
    zs = (-760, -500, -250, 0, 250, 500, 760)
    for q, z in enumerate(zs):
        t = z / 1000.0
        r1 = 960 * math.sqrt(1 - t * t) * (0.96 if z > 0 else 1.0)
        tip = 0.10 * math.sin(2.3 * q)                          # they lean, as slices do
        n = W.unit(AXI + B1 * tip + B2 * 0.12 * math.cos(1.7 * q))
        x = W.unit(B1 - n * (B1 @ n)); y = np.cross(n, x)
        hole = math.sqrt(max(0, 470 ** 2 - z * z)) if abs(z) < 470 else 40
        slab(w, AXI * z, n, x, y, hole, r1, 13, dark, pale, dark)
    w.part = "leaves"                                           # with the red ribs still in
    for q in range(8):
        a = math.tau * q / 8
        o = W.unit(AXI + 0.62 * (B1 * math.cos(a) + B2 * math.sin(a)))
        c = AXI * 830 + (o - AXI) * 60
        sd = W.unit(np.cross(o, AXI))
        L = 300
        def lf(v, t, c=c, o=o, sd=sd):
            wd = 78 * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.7 * (1 + 0.16 * math.sin(24 * t))
            return c + o * L * t + sd * v * wd - U * 60 * t * t + np.cross(o, sd) * 16 * v * v
        T.sheet(w, lf, np.linspace(-1, 1, 5), np.linspace(0, 1, 9), leaf_, thick=11,
                skip=lambda i, j, f=lf: not 600 < np.linalg.norm(f(0, (j + 0.5) / 8)) < 1106 or not clear(f(0, (j + 0.5) / 8), 180))
    w.part = "root"
    pts = [p for p in W.resample([-AXI * 800, -AXI * 930 - U * 20, -AXI * 1050 - U * 80], 30) if np.linalg.norm(p) < 1106]
    if len(pts) > 2:
        w.rod(pts, 60, 54, 29, dark, taper=lambda t: 1 - 0.75 * t)
    w.part = "drips"                                            # it was under the tap the whole time
    for q in range(26):
        z = -700 + 1400 * ((q * 0.618) % 1)
        b = 0.7 * math.sin(3 * q)
        r = 960 * math.sqrt(1 - (z / 1000) ** 2)
        c = AXI * z + W.unit(-U + 0.4 * b * B2) * r * 0.98
        L = 40 + 70 * ((q * 0.382) % 1)
        c = c - U * 40
        e = c - U * L
        if np.linalg.norm(e) < 1090 and clear(c, 230) and np.linalg.norm(c) > 460:
            w.rod([c, (c + e) / 2, e], 15, 13, L * 0.48, dark, taper=lambda t: 0.5 + 0.5 * t)
            w.plate(e - U * 16, U, G, (26, 30, 26), dark)
    w.part = "splashes"
    for q in range(54):
        a = 2.39996 * q
        r = 160 + 660 * math.sqrt((q + 0.5) / 54)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 34, g)
        if clear(c, 220):
            z = 34 + 56 * ((q * 0.618) % 1) ** 2
            w.plate(c, U, T.round_about(U, q), (z, 14, z * 1.2), dark)
    w.part = "small slices"
    for q, (s, g) in enumerate(((-520, 520), (560, 500), (-740, 40), (760, 20), (-420, -620), (450, -620))):
        for m in range(3):
            c = P(s, land(s, g), g) + P(60 * m, 60 + 26 * m, 16 * m)
            if not clear(c, 280):
                continue
            n = W.unit(U + (0.35 + 0.2 * m) * S + 0.2 * G * math.sin(q))
            x = T.round_about(n, q)
            slab(w, c, n, x, np.cross(n, x), 14, 96 - 8 * m, 11, dark, pale, dark, big=False)
    w.part = "knife"
    c = P(120, land(120, 720) + 70, 720)
    h = W.unit(P(0.90, 0.08, -0.28)); z = W.unit(U + 0.15 * G); z = W.unit(z - h * (z @ h))
    if clear(c, 250):
        for m in range(9):
            w.plate(c + h * 36 * m, z, h, (62 - 5 * m, 11, 35), pale)
        w.rod([c - h * 26, c - h * 100, c - h * 170], 42, 28, 72, leaf_, normal=z)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-430, 240, 1020).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "end": {"pos": P(-1060, -120, 380).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 1020, 420).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -420, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Allotment", "membrane": "Trellis", "cytoplasm": ("Spoon", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Gecko", "Mass"))]
HIVES = []
