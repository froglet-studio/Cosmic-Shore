"""A rambutan with the top half of its hairy skin off, and the core sitting in the other half, peeled.

It looks as if it would mind being touched. It does not mind at all.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "rambutan"
SEED = 2243
NAME = "Softer Than It Looks"
DESCRIPTION = "People see the hair and take a step back. It is only hair. It is quite soft, and goes in all directions, and has never once been brushed. Fly in over the torn edge, round the core, which is the cool part that everybody came for, down along the inside of the skin, and out through the hair as fast as you like. There are more of them up in the branches, shut, and looking fierce, and hoping somebody will come."
ORIGIN = {
    "maker": "a tree that wanted to be left alone, but not entirely",
    "today": "what looks like a spike in a cell is one",
    "needs": "a flora whose spines bend out of the way for a pilot, and spring back",
}
U = W.unit(np.array([-0.05, 0.99, 0.03]))
G = W.unit(np.array([-0.7, 0.05, 0.71]) - U * (np.array([-0.7, 0.05, 0.71]) @ U))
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



def hair(w, p, o, L, k, dom, wide=22, step=38):
    """One soft spine: straight out, and then it hooks over."""
    q = T.round_about(o, 2.1 * k)
    pts = [p + o * L * (t - 0.30 * t ** 3) + q * L * 0.62 * t ** 2.6 for t in np.linspace(0.02, 1, 8)]
    if all(430 < np.linalg.norm(y) < 1125 for y in pts):
        w.rod(pts, wide, wide * 0.8, step, dom, taper=lambda t: 1.25 - 0.85 * t)


def build(w):
    leaf_, pale, skin_ = W.TEAMS
    dirn = lambda a, b: (S * math.cos(a) + G * math.sin(a)) * math.cos(b) + U * math.sin(b)
    n = 72
    A = [math.tau * i / n for i in range(n + 1)]
    R = 620.0
    edge = lambda a: 0.02 + 0.09 * math.sin(3 * a + 1) + 0.07 * math.sin(7 * a) - 0.22 * math.exp(-((((a - 1.45 + math.pi) % math.tau) - math.pi) / 0.6) ** 2)
    w.part = "skin"
    f = lambda a, t: dirn(a, -1.50 + (edge(a) + 1.50) * t) * R
    T.sheet(w, f, A, np.linspace(0, 1, 18), skin_, thick=12)
    w.part = "lining"                                           # white inside, and very clean
    T.sheet(w, lambda a, t: dirn(a, -1.30 + (edge(a) - 0.02 + 1.30) * t) * (R - 44), A[::1], np.linspace(0, 1, 13), pale, thick=11)
    w.part = "hair"
    for k in range(170):
        z = -0.96 + 0.98 * (k + 0.5) / 170
        a = W.GOLDEN * k
        b = math.asin(z)
        if b > edge(a) - 0.06:
            continue
        o = dirn(a, b)
        if (o * 840) @ U < -780:
            continue
        hair(w, o * (R + 10), o, 250 + 50 * math.sin(2.7 * k), k, leaf_ if k % 5 == 0 else skin_)
    w.part = "other half"                                       # put down on its back, off to one side
    c = P(-640, land(-640, 330) + 250, 330)
    up = W.unit(P(0.62, 0.62, 0.48))
    x = W.unit(np.cross(up, G))
    y = np.cross(up, x)
    r = 250.0
    dd = lambda a, b: (x * math.cos(a) + y * math.sin(a)) * math.cos(b) + up * math.sin(b)
    if True:
        T.sheet(w, lambda a, b: c + dd(a, b) * r, A[::2], np.linspace(-1.45, 0.05, 10), skin_, thick=12)
        T.sheet(w, lambda a, b: c + dd(a, b) * (r - 34), A[::3], np.linspace(-1.3, 0.02, 7), pale, thick=11)
        for k in range(52):
            z = -0.95 + 0.95 * (k + 0.5) / 52
            o = dd(W.GOLDEN * k, math.asin(z))
            hair(w, c + o * (r + 8), o, 128, k, leaf_ if k % 5 == 0 else skin_, wide=17, step=30)
    w.part = "bunch"                                            # the ones that nobody has got to yet
    top = P(330, 900, -430)
    for k, (s, u, g, r2) in enumerate(((430, 560, -560, 130), (640, 420, -330, 112), (120, 700, -620, 120), (560, 640, -130, 96), (-190, 800, -430, 104))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 960:
            c = c * 960 / np.linalg.norm(c)
        T.turned(w, c - U * r2, U, lambda t: (r2 * math.sin(math.pi * (0.06 + 0.88 * t)), r2 * (1 - math.cos(math.pi * (0.06 + 0.88 * t)))), 16, 9, skin_, thick=11)
        for h in range(40):
            z = -0.94 + 1.86 * (h + 0.5) / 40
            b = math.asin(z)
            o = dirn(W.GOLDEN * h, b)
            hair(w, c + o * (r2 + 8), o, 84, h + k, leaf_ if h % 4 == 0 else skin_, wide=15, step=26)
        line = [p for p in W.resample([c + U * (r2 + 16), (c + top) / 2 + U * 110, top], 36) if np.linalg.norm(p) < 1120]
        if len(line) > 1:
            w.rod(line, 26, 22, 35, leaf_)
    w.part = "leaves"
    for k in range(18):
        a = 2.39996 * k
        r3 = 560 + 330 * ((k * 0.618) % 1)
        c = P(r3 * math.cos(a), 760 - 160 * ((k * 0.37) % 1), r3 * math.sin(a))
        if np.linalg.norm(c) > 1080 or not clear(c, 420) or c @ G > 200:
            continue
        d = W.unit(P(math.cos(a), -0.55, math.sin(a)))
        T.leaf(w, c, d, W.unit(U + 0.3 * dirn(a, 0)), 260, 118, leaf_ if k % 3 else pale, fold=0.25, thick=11)
    w.part = "stone"                                            # somebody has already had one
    for s, g in ((330, 640), (450, 600), (380, 740)):
        c = P(s, land(s, g) + 44, g)
        if np.linalg.norm(c) < 1100:
            d = W.unit(P(math.cos(s), 0.2, math.sin(s)))
            T.turned(w, c - d * 60, d, lambda t: (40 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.8, 120 * t), 10, 5, pale, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 360):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 360):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(230, 330, 1070).tolist(), "target": P(0, -30, 0).tolist(), "fov": 122},
    "side": {"pos": P(1010, 200, 380).tolist(), "target": P(0, -30, 0).tolist(), "fov": 118},
    "above": {"pos": P(-430, 930, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "below": {"pos": P(680, -300, 830).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Winepress", "membrane": "Veins", "cytoplasm": ("Cordial", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hornet", "Charge"))]
HIVES = []
