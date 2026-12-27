"""A red cloak with a hood, standing up by itself on a path through a wood.

She was told to keep to the path, and she did, all but once. The cloak has gone on without her, because it knows the way.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "redcloak"
SEED = 1607
NAME = "Keep to the Path"
DESCRIPTION = "There is nobody in it. There is a hood, a cloak, a basket for somebody's grandmother, and the core where the face should be. Fly in under the hood and round behind the core in the warm, drop down through the cloak and out by the hem. Then go between the trees. Some of the lights in there are in pairs, and they blink."
ORIGIN = {
    "maker": "a grandmother who could sew, and could not see what might come of it",
    "today": "whatever hunts in a cell does not dress up for it",
    "needs": "a dead flora that keeps the shape of whoever wore it, and a fauna that will wait behind a tree",
}
U = W.unit(np.array([0.0, 1.0, 0.0]))
G = W.unit(np.array([0.86, 0.0, 0.51]) - U * (np.array([0.86, 0.0, 0.51]) @ U))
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



def cloth(t, a, r=0.0):
    """The cloak from the crown of the hood (0) to the hem (1); `a` is 0 at the back and runs to the open edge at each side."""
    if t < 0.52:                                                # the hood, drawn up to a soft point that falls behind
        x = t / 0.52
        b = 0.06 + 2.42 * x
        q = 566 * math.sin(b) ** 0.72 * (1 - 0.20 * max(0, (x - 0.72) / 0.28) ** 2)
        v = 40 + 610 * math.cos(b) + 96 * max(0, 1 - 3.2 * x) ** 1.5
        lean = -40 - 130 * max(0, 1 - 2.4 * x)
        open_ = 2.10 + 1.02 * min(1.0, max(0.0, 1 - (x - 0.12) / 0.24)) + 0.80 * max(0.0, (x - 0.82) / 0.18)
    else:                                                       # the shoulders, and then the fall of it
        x = (t - 0.52) / 0.48
        q = 458 + 250 * math.sin(min(1, 1.9 * x) * math.pi / 2) - 30 * x + (26 + 40 * x) * math.sin(9 * a + 1.5 * x) * x
        v = -440 - 440 * x ** 1.25
        lean = -40
        open_ = 2.98 - 0.42 * x
    a = a * open_
    return P((q + r) * math.sin(a) * 0.98, v + (r if t < 0.15 else 0), -(q + r) * math.cos(a) + lean * (1 - 0.6 * abs(a) / math.pi))


def eyes(w, c, to, gap, r, dom):
    x = W.unit(np.cross(U, to))
    for z in (-1, 1):
        w.plate(c + x * z * gap, to, W.unit(x + U * 0.34 * z), (r * 0.8, 16, r * 2), dom)


def build(w):
    green, red, light = W.TEAMS
    w.part = "cloak"
    ts, an = np.linspace(0.01, 1.0, 31), np.linspace(-1, 1, 47)
    tear = lambda i, j: 20 <= i <= 23 and j in (9, 10, 11) or i in (9, 10, 11) and j in (20, 21, 22)
    T.sheet(w, lambda t, a: cloth(t, a), ts, an, red, thick=18, skip=tear)
    w.part = "lining"                                           # the hem of the hood, turned back and stitched
    for z in (-1, 1):
        w.rod([cloth(t, z * 1.0, 36) for t in np.linspace(0.03, 0.51, 24)], 46, 26, 44, light, normal=lambda p: W.unit(p))
        w.rod([cloth(t, z * 1.0, 34) for t in np.linspace(0.55, 1.0, 13)], 34, 24, 44, light, normal=lambda p: G)
    w.rod([cloth(1.0, a, 34) + U * 6 for a in np.linspace(-0.98, 0.98, 74)], 34, 26, 50, light, normal=lambda p: W.unit(P(p @ S, 0, p @ G)))
    w.part = "bow"                                              # tied under the chin
    c = P(0, -478, 470)
    for z in (-1, 1):
        T.sheet(w, lambda t, q: c + S * z * (24 + 170 * math.sin(math.pi * t) ** 0.8) + U * (110 * (t - 0.45) * 1.3) + G * (30 * math.sin(math.pi * t) + 44 * q), np.linspace(0.05, 0.95, 9), np.linspace(0, 1, 3), light, thick=14)
        T.sheet(w, lambda t, q: c + S * z * (16 + 110 * t + 46 * (q - 0.5)) - U * 260 * t + G * (20 + 60 * math.sin(2.4 * t)), np.linspace(0.05, 1, 8), np.linspace(0, 1, 3), light, thick=14)
    w.plate(c + G * 28, G, U, (50, 40, 50), red)
    # the basket, with a cloth over it, held by nobody
    w.part = "basket"
    b = P(640, -700, 420)
    def pot(t, a):
        r = 128 + 46 * t
        return b + P(r * 1.2 * math.cos(a), -110 + 150 * t, r * math.sin(a))
    for j in range(5):
        for k in range(26):
            a = math.tau * (k + 0.5) / 26
            p = pot((j + 0.5) / 5, a)
            o = W.unit(P(math.cos(a), 0, math.sin(a)))
            w.plate(p + o * (9 if (j + k) % 2 else -9), o, np.cross(U, o), (28, 14, 40), light if (j + k) % 4 else green)
    w.rod([b + P(0, 40 + 260 * math.sin(a), 0) + G * 170 * math.cos(a) for a in np.linspace(0.02, math.pi - 0.02, 16)], 28, 20, 48, light)
    T.sheet(w, lambda q, a: b + P(214 * q * math.cos(a), 74 - 14 * q - 60 * max(0, q - 0.75) * 4 * abs(math.sin(2.5 * a)), 180 * q * math.sin(a)), np.linspace(0.05, 1.05, 6), np.linspace(0, math.tau, 21), lambda i, j: red if (i + j) % 2 else light, thick=12)
    # the path
    w.part = "path"
    way = lambda t: P(170 * math.sin(2.6 * t), 0, 1000 - 2000 * t)
    for k in range(44):
        for q in range(-2, 3):
            t = (k + 0.5 * (q % 2)) / 44
            d = W.unit(way(t + 0.01) - way(t))
            p = way(t) + np.cross(U, d) * 62 * q
            s, g = p @ S, p @ G
            w.plate(P(s, land(s, g) + 6, g), W.unit(U - P(s, 0, g) / 1140 * (0.8 if math.hypot(s, g) > 700 else 0)), W.unit(d + S * 0.2 * math.sin(3 * k + q)), (52, 22, 40), light)
    w.part = "floor"
    for m in range(560):
        a, r = m * W.GOLDEN, 1105 * math.sqrt((m + 0.5) / 560)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(s - way((1000 - g) / 2000) @ S) < 180:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 650 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (64, 15, 68), green)
        if m % 46 == 0:
            w.sow(p + up * 14, up, W.BED)
        if m % 9 == 4 and clear(p + up * 90, 270):              # the flowers that were the trouble
            H = 90 + 50 * abs(math.sin(m))
            w.rod([p + up * H * t for t in (0.1, 0.5, 1)], 12, 12, H * 0.45, green)
            for q in range(5):
                h = W.unit(T.round_about(up, 1.257 * q + m) + up * 0.35)
                w.plate(p + up * H + h * 26, W.unit(up - h * 0.3), h, (24, 11, 40), red if m % 2 else light)
    # the trees: straight, close, and older than the path
    w.part = "trunks"
    for k in range(21):
        a = math.tau * (k + 0.3 * math.sin(4 * k)) / 21
        r = 860 + 150 * abs(math.sin(2.3 * k))
        s, g = r * math.cos(a), r * math.sin(a)
        if math.hypot(s + 830, g - 380) < 400 or math.hypot(s + 480, g - 700) < 260:
            continue
        if abs(s - way(min(1, max(0, (1000 - g) / 2000))) @ S) < 230:
            continue
        lo, hi = land(s, g), math.sqrt(1125 ** 2 - r * r)
        lean = T.round_about(U, 3.0 * k) * 40
        path = [P(s, lo + (hi - lo) * t, g) + lean * math.sin(2 * t) for t in np.linspace(0, 1, 13)]
        path = [p for p in path if np.linalg.norm(p) < 1130]
        if min((np.linalg.norm(p - np.array(q["pos"])) for p in path for q in SHOTS.values())) < 250:
            continue
        T.stem(w, path, lambda t: 58 - 22 * t + 40 * max(0, 1 - 9 * t), 9, 70, green, thick=15, furrow=0.12)
        for q in range(9):                                      # dead snags below, needles above
            p = path[3 + q % (len(path) - 4)]
            h = W.unit(T.round_about(U, 2.4 * q + k) + U * (0.25 - 0.06 * q))
            e = 90 + 60 * abs(math.sin(q + k))
            b_ = [p + h * (40 + e * t) for t in (0, 0.5, 1)]
            if np.linalg.norm(b_[-1]) < 1150 and clear(b_[-1], 240) and np.linalg.norm(b_[-1]) > 760:
                w.rod(b_, 14, 13, e * 0.5, green)
    # who is behind them
    w.part = "eyes"
    for k in range(17):
        a = math.tau * (k * 0.618 % 1)
        r = 960 + 60 * math.sin(3 * k)
        v = -520 + 700 * ((k * 0.414) % 1)
        p = P(r * math.cos(a), v, r * math.sin(a))
        p = p * min(1.0, 1105 / np.linalg.norm(p))
        if clear(p, 330) and abs(p @ S) > 180:
            eyes(w, p, -W.unit(p), 34 + 10 * math.sin(k), 26 + 8 * math.sin(2 * k), light)
    w.part = "wolf"                                             # and one who has come out as far as the edge of it
    f = P(-830, -380, 380)
    n = W.unit(P(0.42, 0.10, 0.62) - f / 2600)
    x = W.unit(np.cross(U, n))
    y = np.cross(n, x)
    at = lambda i, j, k: f + x * i + y * j + n * k
    T.turned(w, at(0, 0, -60), n, lambda t: (150 * math.cos(t * 1.2) + 4, 190 * t), 11, 4, light, thick=17)
    T.turned(w, at(0, -46, 90), W.unit(n - y * 0.22), lambda t: (72 - 30 * t, 200 * t), 8, 4, light, thick=15)
    w.plate(at(0, -76, 306), n, x, (40, 30, 52), red)
    for z in (-1, 1):
        for q in range(3):
            w.plate(at(z * (104 + 6 * q), 120 + 44 * q, -10), W.unit(n + x * z * 0.3), W.unit(y + x * z * 0.25), (100 - 30 * q, 20, 46), light)
        w.plate(at(z * 70, 52, 152), W.unit(n + x * z * 0.3), W.unit(x * z + y * 0.5), (40, 40, 70), red)
        for q in range(4):
            w.plate(at(z * (34 - 2 * q), -104, 170 + 34 * q), x, y, (18, 16, 40), green)
    T.stem(w, [at(0, -20, -80), at(10, -60, -170), at(20, -130, -215), at(20, -230, -225), at(0, -330, -200)], lambda t: 128 + 24 * t, 10, 72, light, thick=16)
    for d in T.spread(14, 241, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, -60, 1060).tolist(), "target": P(0, -90, 0).tolist(), "fov": 112},
    "wolf": {"pos": P(-240, -330, 1010).tolist(), "target": P(-240, -220, 0).tolist(), "fov": 106},
    "behind": {"pos": P(500, 420, -860).tolist(), "target": P(0, -40, 0).tolist(), "fov": 108},
    "basket": {"pos": P(960, -360, 330).tolist(), "target": P(60, -170, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Storybook", "membrane": "Spillikins", "cytoplasm": ("Button", "layers"), "sky": "Woodland"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Mass"), ("Butterfly", "Time"))]
HIVES = []
