"""A garden gnome on a toadstool, fishing, with his line out over the core.

He has been told there are no fish in a wood. He has asked them not to shout.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "gnome"
SEED = 1861
NAME = "No Fish in Here"
DESCRIPTION = "He was made to fish. Nobody told him there had to be water. He walked out of the garden when they filled the pond in, found a good place to sit, and has had one bite in ninety years, and it is on the line at the moment. Fly round the core, under the rod and up the line, and out over his boots. Do not say anything about its size. He wants to."
ORIGIN = {
    "maker": "a pottery that also did drains",
    "today": "a creature in a cell goes to its food",
    "needs": "a dead fauna that sits still, lowers a thread, and is quite happy",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([0.71, 0.0, 0.7]) - U * (np.array([0.71, 0.0, 0.7]) @ U))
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
    leaf_, coat, skin = W.TEAMS
    def ball(c, r, up, n, m, dom, sx=1.0, sy=1.0, sz=1.0, skip=None, thick=10):
        x, y = W.tangent_pair(up)
        def f(v, a):
            b = math.pi * v
            d = up * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
            return c + (S * (d @ S) * sx + U * (d @ U) * sy + G * (d @ G) * sz) * r
        T.sheet(w, f, np.linspace(0.05, 0.95, m + 1), np.linspace(0, math.tau, n + 1), dom, skip=skip, thick=thick)
    w.part = "seat"                                             # a toadstool as broad as a table
    X, Z = 0, -775
    c = P(X, -560, Z)
    T.stem(w, [P(X, u, Z) for u in np.linspace(-850, -600, 6)], lambda t: 150 - 40 * t, 15, 50, leaf_, thick=12)
    def cap(v, a):
        r = 420 * math.sin(math.pi / 2 * min(1, v * 1.02)) ** 0.8
        return c + S * math.cos(a) * r + G * math.sin(a) * r * 0.86 + U * (150 * math.cos(math.pi / 2 * v) - 60 * v ** 4)
    inside = lambda p: 446 < np.linalg.norm(p) < 1145
    us, vs = np.linspace(0.10, 1, 9), np.linspace(0, math.tau, 41)
    def off(i, j):
        return not inside(cap((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2))
    T.sheet(w, cap, us, vs, lambda i, j: leaf_ if (i // 2 * 5 + j // 2 * 3) % 8 == 0 else coat, skip=off, thick=11)
    w.part = "body"
    T.turned(w, P(X, -430, Z + 20), W.unit(U + G * 0.06), lambda t: (250 * math.sin(math.pi * (0.20 + 0.60 * t)) ** 0.8 - 30 * t, 440 * t), 26, 9, coat, thick=11)
    for k in range(26):                                         # his belt
        a = math.tau * k / 26
        w.plate(P(X + 262 * math.cos(a), -290, Z + 32 + 262 * math.sin(a)), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (50, 18, 59), leaf_)
    for z in (-1, 1):
        w.plate(P(X, -290 + 36 * z, Z + 306), G, S, (17, 17, 88), skin)
        w.plate(P(X + 40 * z, -290, Z + 306), G, U, (17, 17, 62), skin)
    w.part = "head"
    H = P(X, 175, Z + 60)
    ball(H, 190, U, 24, 11, skin, 1.0, 0.95, 0.95)
    T.turned(w, H + G * 178 - U * 6, G, lambda t: (62 * math.sin(math.pi * (0.12 + 0.82 * t)), 96 * t), 12, 5, skin, thick=14)
    for z in (-1, 1):
        q = H + W.unit(G + S * z * 0.42 + U * 0.22) * 198
        T.turned(w, q, W.unit(G + S * z * 0.42 + U * 0.22), lambda t: (24 * math.cos(1.4 * t), 20 * math.sin(1.4 * t)), 8, 3, coat, thick=13)
        w.rod([H + W.unit(G + S * z * (0.20 + 0.42 * t) + U * (0.46 + 0.08 * math.sin(math.pi * t))) * 206 for t in np.linspace(0, 1, 4)], 28, 26, 27, leaf_)
        T.turned(w, H + W.unit(G + S * z * 0.66 - U * 0.14) * 186, W.unit(G + S * z * 0.66), lambda t: (42 * math.cos(1.4 * t), 18 * math.sin(1.4 * t)), 11, 3, coat, thick=13)
    w.part = "beard"
    for k in range(19):
        a = (k - 9) * 0.150
        o = P(math.sin(a), 0, math.cos(a))
        L = 330 - 2.3 * (k - 9) ** 2
        for j in range(7):
            t = (j + 0.5) / 7
            p = H + o * (196 + 66 * math.sin(math.pi * min(1, t * 0.9)) + 26 * t) + U * (-46 - L * t) + S * 10 * math.sin(5 * t + k)
            w.plate(p, W.unit(o + U * 0.15), U, (38 * (1 - 0.35 * t), 24, L / 7 * 0.93), leaf_)
    for z in (-1, 1):
        w.rod([H + G * (206 - 40 * t * t) + S * z * (20 + 150 * t) + U * (-62 + 30 * math.sin(math.pi * t) + 20 * t) for t in np.linspace(0, 1, 7)], 32, 26, 28, leaf_, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "hat"
    tip = [H + U * 96, H + U * 260 - G * 6, H + U * 420 - G * 30 + S * 24, H + U * 560 - G * 10 + S * 90, H + U * 610 + G * 40 + S * 190]
    tip = [p for p in W.resample(tip, 46) if np.linalg.norm(p) < 1120]
    T.stem(w, tip, lambda t: 216 * (1 - t) ** 0.85 + 14, 19, 46, coat, thick=12)
    w.ring(H + U * 92, U, 222, 44, 34, 24, leaf_)
    # legs over the edge, and boots
    w.part = "legs"
    for z in (-1, 1):
        path = W.resample([P(X + z * 130, -390, Z + 200), P(X + z * 220, -430, Z + 330), P(X + z * 330, -560, Z + 400), P(X + z * 350, -690, Z + 430)], 44)
        T.stem(w, path, lambda t: 80 - 14 * t, 12, 46, leaf_, thick=12)
        b = path[-1]
        T.stem(w, [b + U * 40, b - U * 40, b - U * 96 + G * 30, b - U * 112 + G * 110, b - U * 104 + G * 190], lambda t: 84 - 6 * t if t < 0.8 else 74 - 60 * (t - 0.8) / 0.2, 13, 42, skin, thick=13)
        w.ring(b + U * 46, U, 92, 34, 24, 15, skin)
    w.part = "arms"
    for z in (-1, 1):
        path = W.resample([P(X + z * 200, -40, Z + 40), P(X + z * 330, -130, Z + 130), P(X + 290 + z * 40, -60 + 0 * z, Z + 200), P(300 + z * 34, 10, -575)], 42)
        path = [p for p in path if np.linalg.norm(p) > 500]
        T.stem(w, path, lambda t: 74 - 12 * t, 12, 44, coat, thick=12)
        w.ring(path[-1], W.unit(path[-1] - path[-2]), 74, 30, 26, 12, leaf_)
    # the rod, bent, and what it is bent by
    w.part = "rod"
    pole = W.resample([P(250, -110, -690), P(300, 20, -590), P(420, 260, -420), P(490, 520, -170), P(470, 740, 150), P(370, 830, 430), P(230, 800, 640)], 44)
    T.stem(w, pole, lambda t: 27 - 15 * t, 7, 44, skin, thick=12)
    for i in range(6, len(pole), 5):
        w.ring(pole[i] - U * 34, W.unit(pole[min(i + 1, len(pole) - 1)] - pole[i - 1]), 20, 11, 13, 8, coat)
    T.turned(w, pole[1] - U * 60, S, lambda t: (56, 40 * t), 13, 1, skin, thick=16)
    hand = P(300, 20, -590)
    ball(hand, 66, U, 11, 5, skin)
    w.part = "line"                                             # down, once round the core, and into the leaves
    end = pole[-1]
    line = [end, P(210, 520, 700), P(120, 300, 650)]
    line += [P(math.sin(a) * 520, 190 - 62 * a, math.cos(a) * 520) for a in np.linspace(0.25, math.tau * 1.6, 60)]
    w.rod(W.resample(line, 34), 13, 13, 30, leaf_)
    f = P(200, 640, 680)
    ball(f, 52, U, 11, 6, lambda i, j: coat if i < 3 else skin, thick=13)
    w.rod([f + U * v for v in (56, 84, 112)], 12, 12, 26, coat)
    # his bucket, optimistic
    w.part = "bucket"
    q = P(640, land(640, -250), -250)
    T.turned(w, q + U * 6, U, lambda t: (100 + 40 * t, 200 * t), 19, 4, lambda i, j: skin if j != 2 else coat, thick=14)
    w.rod([q + U * (206 + 120 * math.sin(a)) + G * 142 * math.cos(a) for a in np.linspace(0.05, math.pi - 0.05, 12)], 16, 16, 34, skin)
    q = P(-660, land(-660, -180), -180)
    for k, r in enumerate((130, 86)):                           # and two small toadstools for company
        b = q + P(-60 * k, 0, 190 * k)
        T.stem(w, [b + U * v for v in np.linspace(0, r * 1.5, 5)], lambda t: r * 0.3, 8, 44, leaf_, thick=12)
        T.turned(w, b + U * r * 1.3, U, lambda t: (r * math.cos(1.45 * t), r * 0.7 * math.sin(1.45 * t)), 17, 5, lambda i, j: leaf_ if (i * 3 + j * 5) % 7 == 0 else coat, thick=12)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        foot = P(1000 * math.cos(a), 0, 1000 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)) and not (abs(foot @ S) < 420 and foot @ G < 0):
            fir(w, foot, 560 + 130 * math.sin(2 * q), 140, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 1.6
        r = 760 + 50 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and g > -260:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(1070, 190, 160).tolist(), "target": P(0, 80, -110).tolist(), "fov": 116},
    "face": {"pos": P(-830, 260, 330).tolist(), "target": P(0, 60, -330).tolist(), "fov": 108},
    "rod": {"pos": P(620, 330, 870).tolist(), "target": P(0, 100, -60).tolist(), "fov": 112},
    "above": {"pos": P(-330, 960, 420).tolist(), "target": P(0, 0, -80).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Toadstool", "membrane": "Fishofthedayagain", "cytoplasm": ("Barrowload", "layers"), "sky": "Allpoints"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Heron", "Mass"))]
HIVES = []
