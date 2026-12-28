"""One pistachio, open just far enough, with the core between its shells where the nut would be, and next to it the one that is not going to.

You have tried your teeth.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "pistachio"
SEED = 3011
NAME = "Every Bowl Has One"
DESCRIPTION = "It is a very civil sort of nut. It grows its own shell and then, when it is ready, one warm night, it opens it for you. You can hear them doing it. You can stand in an orchard in the dark and hear them all going click. All but one. There is one in every bowl. It is perfectly shut and it is perfectly smooth and there is nothing to get hold of, and you have tried a thumbnail, and you have tried half of another shell, and you put it back, and it is still there, and it is there at the end when the rest have gone, on its own, in the bowl, looking at you. Fly in at the smile, round the core, and out by the hinge. Leave the other one. It has made up its mind."
ORIGIN = {
    "maker": "an orchard at night, a warm wind, and a click",
    "today": "a flora is open from the day it is planted",
    "needs": "a flora that seals itself while it grows and springs open, one after another, when the cell has been warm enough for long enough",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def shells(w, c, k, long, up, gape, shell, rim, nut, big=True):
    """Two halves on a hinge at one end; no gape, no smile."""
    out = np.cross(long, up)
    ok = (lambda p: 444 < np.linalg.norm(p) < 1106 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1106)
    part = w.part
    na, nv = (20, 34) if big else (5, 8)
    hinge = -long * 800
    for z in (-1, 1):
        c_, s_ = math.cos(gape * z), math.sin(gape * z)
        def turn(p):
            q = p - hinge
            l, u = q @ long, q @ up
            return hinge + long * (l * c_ - u * s_) + up * (l * s_ + u * c_) + out * (q @ out)
        def f(a, v, m=1.0):                                     # `a` goes over the top from edge to edge, `v` from the hinge to the beak
            t = math.pi * v
            r = math.sin(t) ** 0.78 * (1 - 0.10 * math.cos(t))
            p = -long * 830 * math.cos(t) * (1 + 0.05 * (v > 0.9)) + (out * math.cos(a) + up * z * math.sin(a)) * r * 600 * m
            return c + turn(p) * k
        A, V = np.linspace(0.03, math.pi - 0.03, na + 1), np.linspace(0.03, 0.97, nv + 1)
        mid = lambda B, i: (B[i] + B[i + 1]) / 2
        w.part = part + " shell"
        T.sheet(w, f, A, V, (lambda i, j: rim if (i * 5 + j * 3) % 19 == 0 or j in (0, nv - 1) else shell) if big else shell, thick=17 if big else 12,
                skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))) or (big and i % 5 == 2 and 4 < j < nv - 5 and (j + i) % 8 > 1))
        if big:
            w.part = part + " rim"
            for a in (0.0, math.pi):
                run = [f(a, v) + turn(-up * z * 14 + hinge * 0) * 0 for v in np.linspace(0.03, 0.97, 70)]
                run = [p for p in W.resample(run, 34) if ok(p)]
                if len(run) > 3:
                    w.rod(run, 58, 26, 33, rim)
            w.part = part + " skin"                             # the papery one, that gets everywhere
            B, Q = np.linspace(0.3, math.pi - 0.3, 13), np.linspace(0.14, 0.86, 19)
            T.sheet(w, lambda a, v: f(a, v, 0.85 + 0.03 * math.sin(9 * a + 14 * v)), B, Q, nut, thick=12,
                    skip=lambda i, j: (i * 7 + j * 4) % 11 < 4 or not ok(f(mid(B, i), mid(Q, j), 0.85)))
    w.part = part


def build(w):
    leaf_, rim, shell = W.TEAMS
    long = W.unit(S * 0.80 + G * 0.52 + U * 0.10)
    up = W.unit(U - long * (U @ long))
    w.part = "great"
    shells(w, long * -30, 1.0, long, up, 0.27, shell, rim, leaf_)
    w.part = "that one"                                         # perfectly shut
    c = P(-760, -270, 420)
    l2 = W.unit(S * 0.25 - G * 0.45 + U * 0.85)
    shells(w, c, 0.29, l2, T.round_about(l2, 0.6), 0.0, shell, shell, leaf_, big=False)
    w.part = "bowl"                                             # the rest of them
    for q in range(26):
        a, r = q * W.GOLDEN, 300 + 128 * math.sqrt(q)
        s, g = r * math.cos(a), r * math.sin(a)
        if math.hypot(s, g) > 900:
            continue
        p = P(s, land(s, g) + 62 + 10 * (q % 3), g)
        if not clear(p, 250) or np.linalg.norm(p) < 620 or np.linalg.norm(p - c) < 330:
            continue
        l3 = W.unit(T.round_about(U, 2.3 * q) + 0.35 * U * math.sin(q))
        shells(w, p, 0.105 + 0.02 * (q % 3), l3, W.unit(U - l3 * (U @ l3)), 0.0 if q == 9 else 0.24 + 0.04 * (q % 4), shell, shell, leaf_, big=False)
        w.plate(p, U, l3, (60, 44, 100), leaf_)                 # with something in it
    w.part = "bunches"                                          # still up there, going click
    for q, (s, u, g) in enumerate(((-560, 720, 300), (420, 800, 330), (860, 380, 120), (-900, 330, -160), (-420, 760, -480), (520, 700, -500), (0, 960, -160))):
        c2 = P(s, u, g)
        if not clear(c2, 300):
            continue
        root = W.unit(c2) * 1060
        w.rod(W.resample([root, c2 - U * 40, c2 - U * 190], 44), 17, 15, 43, rim)
        for m in range(9):
            o = T.round_about(U, m * W.GOLDEN)
            p = c2 - U * (24 * m - 10) + o * (112 - 5 * m)
            if not 600 < np.linalg.norm(p) < 1060:
                continue
            w.rod([c2 - U * (24 * m - 22) + o * 12, p + U * 18 - o * 30], 11, 10, 74, rim)
            l3 = W.unit(o * 0.7 - U * 0.7)
            shells(w, p + l3 * 34, 0.066, l3, T.round_about(l3, m), 0.0 if m % 4 else 0.3, shell, shell, leaf_, big=False)
        for m in range(5):
            o = T.round_about(U, math.tau * m / 5 + q)
            h = W.unit(o + 0.35 * U)
            if np.linalg.norm(c2 + U * 30 + h * 240) < 1104:
                T.leaf(w, c2 + U * 30 + h * 26, h, U, 205, 104, leaf_, fold=0.14, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, rim, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(500, 110, 1000).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1060, 230, 230).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 930, 540).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-90, -430, 1020).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nineofthem", "membrane": "Comesundone", "cytoplasm": ("Barb", "layers"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Space"), ("Beetle", "Space"), ("Butterfly", "Time"), ("Wisp", "Mass"), ("Ant", "Charge"), ("Beetle", "Mass"))]
HIVES = []
