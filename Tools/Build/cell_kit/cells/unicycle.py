"""A unicycle standing up by itself in a wood with the core for a hub, and three clubs still in the air over it.

He has just gone to see where the other wheel got to.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "unicycle"
SEED = 2083
NAME = "It Had Two When I Left"
DESCRIPTION = "He came through the wood with it on his shoulder and told everybody that it was meant to be like that. Then he got on, and threw the clubs up, and went. Fly in between the spokes, round the core that they are all laced to, up the fork, and out over the saddle, before the clubs come down. As long as nobody mentions it, it will stay up. It has been thinking about falling to the left."
ORIGIN = {
    "maker": "half of a bicycle maker",
    "today": "a cell turns about its core and never leans",
    "needs": "a dead flora on one wheel, that stays up only while something is going round it",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.7, -0.01, 0.71]) - U * (np.array([0.7, -0.01, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 870.0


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
    leaf_, rubber, steel = W.TEAMS
    lean = W.unit(U + S * 0.05)
    RT = 768.0
    rim = lambda a: S * math.cos(a) + U * math.sin(a)
    n = 92
    w.part = "tyre"                                             # a fat one, with a tread on it
    A = [math.tau * i / n for i in range(n + 1)]
    B = [math.tau * j / 11 for j in range(12)]
    T.sheet(w, lambda a, b: rim(a) * (RT + 58 * math.cos(b)) + G * 64 * math.sin(b), A, B, rubber, thick=14)
    for k in range(n // 2):
        a = math.tau * (k + 0.5) / (n // 2)
        for z in (-1, 1):
            w.plate(rim(a) * (RT + 66) + G * z * 24, rim(a), W.unit(G * z + np.cross(G, rim(a)) * 0.8), (22, 17, 52), leaf_ if k % 2 else rubber)
    w.part = "rim"
    for z in (-1, 0, 1):
        w.ring(P(0, 0, z * 44), G, RT - 74 - 10 * (z == 0), 30, 38, 92, steel)
    w.part = "hub"                                              # two flanges, one either side of the core
    for z in (-1, 1):
        w.ring(P(0, 0, z * 330), G, 312, 44, 26, 44, steel)
        w.ring(P(0, 0, z * 396), G, 226, 40, 24, 32, rubber)
        w.ring(P(0, 0, z * 450), G, 120, 44, 24, 18, steel)
        T.turned(w, P(0, 0, z * 462), G * z, lambda t: (74 * math.cos(1.4 * t), 40 * math.sin(1.4 * t)), 14, 3, steel, thick=14)
    w.part = "spokes"                                           # laced three across, the way that they should be
    for z in (-1, 1):
        for k in range(20):
            a = math.tau * k / 20 + (0.16 if z > 0 else 0)
            tw = 0.42 * (1 if k % 2 else -1)
            p, q = rim(a) * 326 + G * z * 352, rim(a + tw) * (RT - 92) + G * z * 18
            pts = W.resample([p, q], 44)
            pts = [v for v in pts if np.linalg.norm(v) > 440]
            w.rod(pts, 13, 13, 42, leaf_ if k % 2 else steel)
            w.plate(q, rim(a + tw), W.unit(q - p), (22, 22, 30), steel)
    w.part = "fork"
    for z in (-1, 1):
        pts = [P(0, 30, z * 512), P(0, 260, z * 505), P(0, 560, z * 400), P(0, 800, z * 200), P(0, 890, z * 70), P(0, 905, 0)]
        T.stem(w, W.resample(pts, 44), lambda t: 30, 9, 44, rubber, thick=13)
        w.ring(P(0, 0, z * 512), G, 66, 26, 34, 16, rubber)
    T.stem(w, [P(0, u, 0) for u in (905, 950, 1000)], lambda t: 34, 9, 46, steel, thick=13)
    w.ring(P(0, 925, 0), U, 48, 22, 26, 12, leaf_)
    w.part = "saddle"                                           # long, and turned up at both ends
    us, vs = np.linspace(-1, 1, 13), np.linspace(-1, 1, 8)
    top = lambda t, v: P(300 * t, 1010 + 92 * abs(t) ** 2.2 - 34 * v * v, 84 * v * (0.62 + 0.38 * math.cos(1.5 * t - 0.9)))
    T.sheet(w, top, us, vs, rubber, skip=lambda i, j: np.linalg.norm(top((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)) > 1150, thick=16)
    for z in (-1, 1):
        w.rod([top(t, z) - U * 30 for t in us if np.linalg.norm(top(t, z)) < 1130], 34, 14, 46, steel)
    w.part = "pedals"
    for z in (-1, 1):
        d = W.unit(P(z * 0.80, z * 0.60, 0))
        a = P(0, 0, z * 556)
        w.rod([a + d * v for v in np.linspace(20, 330, 8)], 36, 24, 43, steel)
        c = a + d * 345 + G * z * 84
        for q in (-1, 1):
            w.plate(c + U * 26 * q, U, G, (104, 14, 124), rubber)
            w.plate(c + S * 54 * q, S, G, (38, 14, 124), leaf_)
        T.stem(w, [c - G * 74, c, c + G * 74], lambda t: 15, 6, 50, steel, thick=11)
    w.part = "clubs"                                            # going round, over his head, if he were there
    for k, (s, u, g, tilt) in enumerate(((430, 880, 330, 0.7), (-300, 940, 420, -0.5), (-640, 700, 330, 2.2))):
        c = P(s, u, g)
        d = P(math.sin(tilt), math.cos(tilt), 0.2 * math.sin(k))
        d = W.unit(d)
        prof = lambda t: (np.interp(t, [0, 0.06, 0.12, 0.45, 0.62, 0.80, 0.94, 1], [20, 24, 13, 20, 42, 50, 38, 14]), 270 * t)
        T.turned(w, c - d * 135, d, prof, 11, 9, lambda i, j, k=k: leaf_ if j in (4, 7) else (steel, rubber, steel)[k], thick=12)
    w.part = "hat"                                              # his hat, for the money, with some in it
    c = P(520, land(520, 640) + 10, 640)
    T.turned(w, c, U, lambda t: (np.interp(t, [0, 0.35, 0.8, 1], [30, 92, 104, 104]), 96 * t), 18, 6, rubber, thick=13)
    w.ring(c + U * 100, U, 138, 62, 14, 24, rubber)
    for k in range(9):
        T.turned(w, c + U * (62 + 9 * (k % 3)) + T.round_about(U, 2.4 * k) * 13 * math.sqrt(k), W.unit(U + 0.4 * T.round_about(U, k)), lambda t: (19 * math.cos(1.2 * t), 8 * t), 7, 1, steel, thick=10)
    w.part = "track"                                            # one line across the moss
    for k in range(30):
        s = -880 + 60 * k
        g = 70 * math.sin(k / 4)
        p = P(s, land(s, g) + 18, g)
        if np.linalg.norm(p) < 1140:
            for z in (-1, 1):
                w.plate(p + G * 24 * z, U, W.unit(P(1, 0, 0.7 * z)), (18, 12, 46), rubber)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (abs(foot @ G) < 360):
            tree(w, foot, 980, 48, rubber, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (abs(p @ G) < 360):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(480, 200, 990).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
    "spokes": {"pos": P(-330, -120, 1060).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "edge": {"pos": P(-1000, 260, 420).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
    "saddle": {"pos": P(560, 800, -560).tolist(), "target": P(0, 90, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Nohurrying", "membrane": "Nineintheair", "cytoplasm": ("Onewheel", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
