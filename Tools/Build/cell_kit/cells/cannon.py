"""An old cannon left in a wood with the core in its mouth, and wrens nesting on the carriage.

It was loaded. Nobody can now remember who was meant to say when.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cannon"
SEED = 2129
NAME = "Nobody Said When"
DESCRIPTION = "Everybody was ready. The man with the match was ready. Then there was some discussion about whether it was today, and they all went off to find out, and the wood came up. Fly in at the muzzle past the core, down the barrel in the dark, and out at the touch hole. There are wrens on the axle. They have asked if it might be left as it is, at least until the little ones are up."
ORIGIN = {
    "maker": "a bell founder, in a bad year",
    "today": "a cell has nothing in it that is about to happen",
    "needs": "a dead flora that has been about to go off for three hundred years, and has birds in it",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([0.71, -0.05, 0.7]) - U * (np.array([0.71, -0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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



def build(w):
    leaf_, wood, iron = W.TEAMS
    D = W.unit(P(0.94, 0.27, 0.20))                             # the way it points
    e1 = W.unit(np.cross(U, D))
    e2 = np.cross(D, e1)
    n = 48
    A = [math.tau * i / n for i in range(n + 1)]
    xs = [-1010, -900, -700, -300, 60, 200, 330, 400]
    rs = [410, 545, 560, 535, 510, 520, 590, 560]
    rad = lambda v: np.interp(v, xs, rs)
    tube = lambda a, v: D * v + (e1 * math.cos(a) + e2 * math.sin(a)) * rad(v)
    keep = lambda p: np.linalg.norm(p) < 1140
    vent = lambda p: np.linalg.norm(p - (D * -600 + e2 * 556)) < 90
    V = np.linspace(-900, 400, 27)
    w.part = "barrel"
    T.sheet(w, tube, A, V, iron, skip=lambda i, j: vent(tube((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)) or not keep(tube(A[i], V[j])), thick=12)
    w.part = "bore"                                             # smooth inside, and a good deal of it
    V2 = np.linspace(-640, 392, 20)
    T.sheet(w, lambda a, v: D * v + (e1 * math.cos(a) + e2 * math.sin(a)) * 462, A, V2, iron, skip=lambda i, j: vent((D * (V2[j] + 27) + e2 * 556)) and 10 <= i <= 13, thick=11)
    T.sheet(w, lambda a, r: D * 398 + (e1 * math.cos(a) + e2 * math.sin(a)) * r, A, [464, 512, 560], wood, thick=13)
    for v, h in ((-880, 40), (-420, 30), (-40, 28), (250, 34), (392, 44)):
        w.ring(D * v, D, rad(v) + 20, h, 26, int(rad(v) / 8.5), wood)
    w.part = "breech"
    T.sheet(w, lambda a, t: D * (-900 - 110 * math.sin(t * 1.5)) + (e1 * math.cos(a) + e2 * math.sin(a)) * 540 * math.cos(t * 1.5), A[::2], np.linspace(0, 0.94, 8), iron, skip=lambda i, j: not keep(D * (-900 - 110 * math.sin(j / 7 * 1.4)) + e1 * 540 * math.cos(j / 7 * 1.4)), thick=12)
    w.part = "dolphins"                                         # two handles on the top, to lift it by, if you were six
    for z in (-1, 1):
        w.rod([D * (-170 + 110 * math.cos(v)) + e2 * (520 + 120 * math.sin(v)) + e1 * z * 110 for v in np.linspace(0, math.pi, 12)], 30, 26, 33, wood)
    w.part = "crest"                                            # and whose it was
    for i in range(5):
        for j in range(5 - abs(i - 2)):
            o = W.unit(e2 * 0.75 + G * 0.66)
            q = np.cross(D, o)
            w.plate(D * (60 + 44 * (i - 2)) + o * 540 - q * 40 * (j - (4 - abs(i - 2)) / 2), o, D, (37, 14, 41), leaf_)
    w.part = "wheels"                                           # you can see through this one, and the other one is behind it
    for z in (-1, 1):
        g = z * 640
        s = -330
        u = land(s, g) + 330 if z > 0 else land(s, g) + 330
        c = P(s, u, g)
        for r, dom, wd in ((318, wood, 44), (274, wood, 34), (70, wood, 40)):
            w.ring(c, G, r, wd, 54, int(r / 7), dom)
        for k in range(12):
            a = math.tau * k / 12 + 0.1
            o = S * math.cos(a) + U * math.sin(a)
            w.rod([c + o * v for v in (98, 140, 182, 224, 252)], 26, 22, 39, wood)
        w.ring(c, G, 344, 13, 62, 46, iron)
        T.turned(w, c + G * z * 14, G * z, lambda t: (62 - 26 * t, 74 * t), 12, 3, iron, thick=12)
    w.part = "carriage"                                         # two great planks, and a tail that sits on the ground
    for z in (-1, 1):
        for i in range(17):
            t = i / 16
            s = -160 - 760 * t
            top = np.interp(t, [0, 0.3, 1], [-420, -560, -760])
            for j in range(3):
                p = P(s, top - 52 * j, z * (520 - 250 * t))
                if keep(p) and np.linalg.norm(p) > 440:
                    w.plate(p, W.unit(P(-0.3 * z, 0, 1)), S, (48, 14, 45), wood)
    w.part = "nest"                                             # in where the axle meets the plank
    c = P(120, land(120, 610) + 60, 610)
    for k in range(44):
        a, t = 2.39996 * k, k / 44
        o = S * math.cos(a) + G * math.sin(a)
        w.plate(c + o * (72 + 56 * t) + U * (84 * t - 24), W.unit(o - U * 0.5), W.unit(np.cross(U, o) + U * 0.3 * math.sin(3 * k)), (13, 12, 58), leaf_)
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        T.turned(w, c + (S * math.cos(a) + G * math.sin(a)) * 32 + U * 2, U, lambda t: (25 * math.sin(math.pi * (0.1 + 0.8 * t)), 62 * t), 8, 4, iron, thick=11)
        w.plate(c + (S * math.cos(a) + G * math.sin(a)) * 32 + U * 76, G, U, (17, 11, 26), wood)
    w.part = "balls"                                            # the rest of them, in a heap, as they come
    b0 = P(560, land(560, 560) + 52, 560)
    for i, (x, y, z) in enumerate(((0, 0, 0), (1, 0, 0), (0.5, 0, 0.87), (0.5, 0, -0.87), (-0.5, 0, 0.87), (0, 0.82, 0.58 - 0.29), (0.5, 0.82, 0), (0.25, 1.6, 0.2))):
        c = b0 + (S * x + U * y + G * z) * 112
        if keep(c * 1.05):
            T.turned(w, c - U * 50, U, lambda t: (52 * math.sin(math.pi * (0.06 + 0.88 * t)), 50 - 50 * math.cos(math.pi * (0.06 + 0.88 * t))), 11, 6, iron, thick=11)
    w.part = "rammer"
    a = P(860, land(860, -120) + 30, 260)
    b = P(640, 330, 330)
    w.rod(W.resample([a, b], 42), 28, 24, 39, wood)
    T.turned(w, b, W.unit(b - a), lambda t: (np.interp(t, [0, 0.15, 0.85, 1], [30, 72, 72, 40]), 150 * t), 14, 4, leaf_, thick=12)
    w.part = "moss"                                             # three hundred years of it, along the top
    for k in range(60):
        v = -860 + 1180 * ((k * 0.618) % 1)
        a = math.pi / 2 + 1.0 * math.sin(2.39996 * k) * ((k * 0.37) % 1)
        o = e1 * math.cos(a) + e2 * math.sin(a)
        p = D * v + o * (rad(v) + 50)
        if keep(p) and not vent(p):
            w.plate(p, o, W.unit(D + 0.7 * math.sin(k) * np.cross(o, D)), (44, 14, 52), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 780 or foot @ G > 330):
            tree(w, foot, 980, 48, wood, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 780 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(380, 70, 1060).tolist(), "target": P(-70, -40, 0).tolist(), "fov": 120},
    "muzzle": {"pos": P(1080, 330, 90).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "wheel": {"pos": P(-560, -260, 960).tolist(), "target": P(-80, -120, 0).tolist(), "fov": 116},
    "above": {"pos": P(200, 1040, -330).tolist(), "target": P(-60, 0, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Cone", "membrane": "Rigging", "cytoplasm": ("Noongun", "layers"), "sky": "Asagreed"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
