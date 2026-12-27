"""One potato that was forgotten, half a peel off it, with the core inside and long pale shoots coming out of all its eyes and going to look for a window.

It has not given up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "sproutingpotato"
SEED = 2969
NAME = "Behind the Paper Bags"
DESCRIPTION = "Nobody meant it. It rolled to the back in October and somebody put the paper bags in front of it, and that was that. And it is dark, and there is no earth, and there is no rain, and it is a potato. So it thought about it for a bit. And then it put out one shoot, quite small, just to see. And there was a crack of light at the top of the door. Well, that was all it needed. It has been going for the crack ever since with everything it has, it is half the size it was, and one of the shoots has got there, and has put out a leaf, and the leaf is green. Fly in where the peel has come away, round the core, and follow the longest shoot. Do not open the cupboard and say eurgh."
ORIGIN = {
    "maker": "the back of a cupboard, a crack of light, and a very long winter",
    "today": "a flora that is fed by nothing withers",
    "needs": "a flora that spends its own prisms to grow a limb toward the nearest light, and lives if the limb gets there",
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


def lump(d, big=True):
    """How far out the skin is in this direction, of a potato that is long across."""
    s, u, g = d @ S, d @ U, d @ G
    r = 1 / math.sqrt((s / 860) ** 2 + (u / 575) ** 2 + (g / 610) ** 2)
    return r * (1 + 0.055 * math.sin(3.1 * s + 1.0) * math.cos(2.6 * u) + 0.045 * math.sin(4.3 * g + 2.2 * s))


EYES = [(-0.80, 0.55, 0.25), (-0.30, 0.90, 0.30), (0.30, 0.86, -0.20), (0.86, 0.42, 0.28), (0.60, 0.72, 0.36), (-0.92, -0.05, 0.38), (0.96, -0.18, 0.22),
        (-0.55, 0.60, -0.58), (0.62, 0.38, -0.68), (0.05, 0.72, 0.70), (-0.50, -0.62, 0.60), (0.46, -0.66, 0.58), (-0.10, 0.42, -0.90)]


def shoot(w, p, o, L, wide, dom, leaves, k, hem=1086):
    """One pale shoot, fat at the foot, with a knuckle now and then, making for the light."""
    side = T.round_about(U, 2.3 * k)
    pts, q, d = [p], p, o
    n = int(L / 34)
    for i in range(n):
        t = i / n
        d = W.unit(d + U * 0.16 + side * 0.09 * math.sin(5.5 * t + k))
        if np.linalg.norm(q) > hem - 130:
            d = W.unit(d - W.unit(q) * 0.55 * max(0.0, d @ W.unit(q)))
        q = q + d * 34
        if np.linalg.norm(q) > hem or not clear(q, 210):
            break
        pts.append(q)
    if len(pts) < 5:
        return None
    T.stem(w, W.resample(pts, 33), lambda t: wide * (1 - 0.62 * t), 7, 32, dom, thick=12)
    for i in range(3, len(pts) - 1, 4):
        a = T.round_about(W.unit(pts[i] - pts[i - 1]), 2.4 * i)
        r = wide * (1 - 0.62 * i / len(pts))
        c = pts[i] + a * (r + 15)
        w.rod([c, c + a * 34 + W.unit(pts[i] - pts[i - 1]) * 16], 17, 16, 36, dom)
    return pts


def build(w):
    leaf_, pale, skin = W.TEAMS
    w.part = "great skin"
    na, nv = 52, 26
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 0.97, nv + 1)
    def at(a, v):                                               # poles at the two ends
        return W.unit(S * math.cos(math.pi * v) + (G * math.cos(a) + U * math.sin(a)) * math.sin(math.pi * v))
    f = lambda a, v: at(a, v) * lump(at(a, v))
    def bare(d):                                                # where the peel has come away
        s, u = d @ S, d @ U
        return d @ G > 0 and ((s + 0.04) / 0.60) ** 2 + ((u - 0.02) / 0.56) ** 2 < 1
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    eyes = [W.unit(P(*e)) for e in EYES]
    def tone(i, j):
        d = at(mid(A, i), mid(V, j))
        return pale if max(d @ e for e in eyes) > 0.988 else skin
    T.sheet(w, f, A, V, tone, thick=16, skip=lambda i, j: bare(at(mid(A, i), mid(V, j))) or not clear(f(mid(A, i), mid(V, j)), 190))
    w.part = "edge"                                             # the flesh, all round it
    ring = []
    for q in range(73):
        a = math.tau * q / 72
        s, u = -0.04 + 0.60 * math.cos(a), 0.02 + 0.56 * math.sin(a)
        d = W.unit(P(s, u, math.sqrt(max(0.05, 1 - s * s - u * u))))
        ring.append(d)
    T.sheet(w, lambda q, m: ring[int(round(q))] * lump(ring[int(round(q))]) * m, np.arange(0, 73, 2.0), np.linspace(0.84, 1.03, 4), pale, thick=14)
    w.part = "peel"                                             # hanging off it in one
    pts = []
    for i in range(60):
        t = i / 59
        a = -2.0 + 7.2 * t
        pts.append(P(330 + 150 * t, -300 - 560 * t, 560 + 60 * t) + S * 130 * math.cos(a) * (0.5 + 0.5 * t) + G * 110 * math.sin(a) * (0.5 + 0.5 * t))
    pts = [p for p in W.resample(pts, 34) if 500 < np.linalg.norm(p) < 1090 and clear(p, 190) and p @ U > land(p @ S, p @ G) + 20]
    if len(pts) > 5:
        w.rod(pts, 92, 14, 33, skin)
    w.part = "shoots"
    best = None
    for q, d in enumerate(eyes):
        r = lump(d)
        for m in range(1 + (q % 3 != 0) + (q % 4 == 1)):
            o = W.unit(d + 0.28 * m * T.round_about(d, 2.0 * m + q))
            pts = shoot(w, d * (r + 24) + (o - d) * 130, o, (1150 if q == 3 else 800, 480, 300)[m] - 40 * (q % 4), 34 - 6 * m, pale, leaf_, q + 0.7 * m)
            if pts and q in (3, 4, 1) and m == 0:
                w.part = "leaves"                               # got there
                e = W.unit(pts[-1] - pts[-3])
                for z in range(7):
                    h = W.unit(T.round_about(e, z * W.GOLDEN) + 0.5 * e)
                    b = pts[-1 - z // 2]
                    L = 120
                    while L > 50 and np.linalg.norm(b + h * (L + 20)) > 1104:
                        L -= 14
                    T.leaf(w, b + h * 24, h, W.unit(e - h * (e @ h)), L, L * 0.62, leaf_, fold=0.16, thick=11)
                w.part = "shoots"
    w.part = "others"                                           # they are all in it together
    for q, (s, g, k) in enumerate(((-560, 560, 0.17), (610, 470, 0.15), (-820, 180, 0.19), (860, 120, 0.17), (-700, -430, 0.18), (640, -520, 0.20), (-60, -840, 0.17), (80, 780, 0.13), (-300, 700, 0.12), (400, 700, 0.12))):
        c = P(s, land(s, g) + 575 * k + 6, g)
        if not clear(c, 260) or np.linalg.norm(c) < 600:
            continue
        x = T.round_about(U, 1.9 * q); y = np.cross(U, x)
        f2 = lambda a, v: c + (x * math.cos(math.pi * v) * 860 + (y * math.cos(a) * 600 + U * math.sin(a) * 560) * math.sin(math.pi * v) ** 0.8) * k
        T.sheet(w, f2, np.linspace(0, math.tau, 10), np.linspace(0.05, 0.95, 8), skin, thick=12)
        for m in range(3):
            o = W.unit(U + 0.7 * T.round_about(U, 2.1 * m + q))
            pts = shoot(w, c + o * 580 * k + o * 14, o, 150 + 60 * ((q + m) % 3), 15, pale, leaf_, q + m)
            if pts and m == 0:
                e = pts[-1]
                for z in range(3):
                    h = W.unit(T.round_about(U, 2.1 * z) + 0.6 * U)
                    if np.linalg.norm(e + h * 80) < 1100:
                        T.leaf(w, e + h * 14, h, U, 66, 44, leaf_, fold=0.16, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(40, 120, 1115).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, 330, 560).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-460, 860, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -380, 960).tolist(), "target": P(0, 120, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Segments", "membrane": "Ivy", "cytoplasm": ("Harvest", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Time"), ("Wisp", "Space"), ("Ant", "Mass"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
