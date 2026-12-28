"""A Venus flytrap, two red lobes on a hinge with a fence of teeth, half shut, and the core between them.

It has been touched once. It is counting.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "flytrap"
SEED = 2677
NAME = "Counting to Twenty"
DESCRIPTION = "There are three small hairs on each side, and you may touch one. Anybody can touch one. It might have been a bit of grit, or the rain, and it is not going to get up for the rain. But it has started counting, and if you touch another before it gets to twenty then it was not the rain. It can do this about seven times in its life, so it likes to be sure. Everything about it looks delicious. Fly in between the teeth, mind the hairs, go round the core, and be somewhere else by nineteen."
ORIGIN = {
    "maker": "a bog with nothing in it to eat, and some patience",
    "today": "a flora in a cell cannot tell one touch from another",
    "needs": "a flora that lets the first touch go, counts, and shuts on the second if it comes soon enough",
}
U = W.unit(np.array([0.04, 0.99, -0.03]))
G = W.unit(np.array([0.69, -0.06, -0.72]) - U * (np.array([0.69, -0.06, -0.72]) @ U))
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


def trap(w, c, k, up, side, along, red, green, tooth, gape, big=True):
    """Two shells on a hinge that runs along; up is the way that they open."""
    fl = 440 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1116
    part = w.part
    nu, nt = (27, 15) if big else (7, 5)
    HL, DEPTH = 760, 980                                        # half the hinge, and how deep a lobe is
    def lobe(e):
        def f(v, t, s=0.0):
            # v along the hinge, t from the hinge to the edge; a shell that bellies out and comes in again at the rim
            wd = HL * math.sqrt(max(0.0, 1 - (0.98 * t - 0.10) ** 2 * 0.80)) * (0.72 + 0.28 * math.sin(math.pi * min(1, 0.2 + t)))
            h = DEPTH * t * (1 - 0.14 * v * v)
            belly = 520 * math.sin(math.pi * min(1, 0.80 * t + 0.02)) ** 0.8 * (1 - 0.42 * v * v) + gape * t * t + s
            return c + (up * (h - 520) + side * e * belly + along * v * wd) * k
        return f
    V, TT = np.linspace(-1, 1, nu), np.linspace(0, 1, nt)
    for e in (-1, 1):
        f = lobe(e)
        w.part = part + " outside"
        T.sheet(w, lambda v, t: f(v, t, 34 if big else 0), V, TT, green, thick=12 if big else 11,
                skip=lambda i, j: not ok(f((V[i] + V[i + 1]) / 2, (TT[j] + TT[j + 1]) / 2, 34)) or not clear(f(V[i], TT[j]), 150))
        if big:
            w.part = part + " inside"
            T.sheet(w, lambda v, t: f(v, t, -6), V, TT, red, thick=12, skip=lambda i, j: not ok(f((V[i] + V[i + 1]) / 2, (TT[j] + TT[j + 1]) / 2, -6)) or not clear(f(V[i], TT[j]), 150))
        w.part = part + " teeth"                                # they go between each other, like fingers
        m = 17 if big else 6
        for i in range(m):
            v = -0.94 + 1.88 * (i + (0.25 if e < 0 else 0.75)) / m
            b = f(v, 1.0, 14)
            d = W.unit(up * 0.86 - side * e * (0.62 - gape / 900) + along * 0.42 * v)
            L = (330 - 110 * v * v) * k
            pts = [b + d * 20 * k, b + d * L * 0.5, b + d * L - side * e * 0.24 * L]
            pts = [p for p in W.resample(pts, 34 if big else 26) if ok(p) and clear(p, 180)]
            if len(pts) > 1:
                z = 34 if big else 11
                w.rod(pts, z, z * 0.8 if big else 11, 33 if big else 25, tooth, taper=lambda t: 1 - 0.66 * t)
        if big:
            w.part = part + " hairs"                            # you may touch one
            for i, (v, t) in enumerate(((-0.34, 0.62), (0.34, 0.62), (0.0, 0.34))):
                b = f(v, t, -20)
                n = W.unit(-side * e * 0.9 + up * 0.35)
                pts = [b, b + n * 80, b + n * 165]
                pts = [p for p in W.resample(pts, 27) if ok(p) and np.linalg.norm(p) > 462]
                if len(pts) > 1:
                    w.rod(pts, 17, 17, 26, tooth, taper=lambda t: 1 - 0.55 * t)
    w.part = part


def build(w):
    leaf_, tooth, red = W.TEAMS
    up = W.unit(U * 0.90 + G * 0.42)
    along = W.unit(S * 0.96 - G * 0.10)
    along = W.unit(along - up * (along @ up))
    side = np.cross(up, along)
    w.part = "great"
    trap(w, U * 0, 1.0, up, side, along, red, leaf_, tooth, 250)
    w.part = "stalk"                                            # the leaf that is really a leaf
    b = P(40, land(40, -330), -330)
    c0 = -up * 560
    mid = (c0 + b) / 2 - G * 60
    sd = S
    def pet(v, t):
        p = (1 - t) ** 2 * c0 + 2 * t * (1 - t) * mid + t * t * b
        return p + sd * v * (60 + 190 * math.sin(math.pi * t) ** 0.8) + G * 30 * v * v
    T.sheet(w, pet, np.linspace(-1, 1, 8), np.linspace(0, 1, 9), leaf_, thick=12, skip=lambda i, j: not 440 < np.linalg.norm(pet(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / 8)) < 1112)
    w.part = "others"                                           # some of them have got to twenty
    for q, (s, g, k, op) in enumerate(((-560, 480, 0.19, 330), (600, 430, 0.18, -120), (-800, -40, 0.18, -120), (810, -150, 0.19, 330), (-250, 730, 0.14, 330), (300, 730, 0.14, 330), (-660, -470, 0.19, 330), (640, -540, 0.18, -120))):
        b = P(s, land(s, g), g)
        lean = W.unit(P(-s, 0, -g))
        u2 = W.unit(U * 0.9 + 0.4 * lean)
        a2 = W.unit(np.cross(u2, lean))
        c = b + U * (150 + 520 * k) + lean * 20
        if not clear(c, 300) or np.linalg.norm(c) > 985:
            continue
        trap(w, c, k, u2, np.cross(u2, a2), a2, red, red, tooth, op, big=False)
        w.rod(list(W.resample([b + U * 8, (b + c) / 2 - lean * 40, c - u2 * 530 * k], 28)), 34, 12, 27, leaf_)
        for m in range(4):
            o = P(math.cos(1.57 * m + q), 0.12, math.sin(1.57 * m + q))
            T.leaf(w, b + U * 24 + W.unit(o) * 16, W.unit(o), U, 150, 60, leaf_, fold=0.2, thick=11)
    w.part = "fly"                                              # it has not noticed
    c = up * 700 + along * 60 - side * 10
    d = W.unit(along * 0.8 - up * 0.4)
    x = np.cross(d, up)
    if np.linalg.norm(c) > 520:
        T.turned(w, c - d * 60, d, lambda t: (np.interp(t, [0, 0.3, 0.55, 0.7, 1], [8, 34, 24, 32, 22]), 130 * t), 9, 7, tooth, thick=11)
        for e in (-1, 1):
            T.leaf(w, c + up * 32 + x * e * 20, W.unit(-d * 0.7 + x * e * 0.8 + up * 0.3), up, 150, 50, leaf_, fold=0.05, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, tooth, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(1030, 420, 300).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "front": {"pos": P(190, 620, 950).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-380, 1000, 280).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-540, -200, 970).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flytrap", "membrane": "Palmhouse", "cytoplasm": ("Touche", "layers"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Dragonfly", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
