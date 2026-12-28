"""A birthday cake on a stand in a clearing, with one slice gone and the core in the middle, where the coin goes.

The candles are lit. Nobody remembers whose it is, and nobody likes to ask.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "forestcake"
SEED = 1889
NAME = "Make a Wish"
DESCRIPTION = "Somebody is a hundred today, or possibly three. The candles were lit, everybody took a breath, and it went very quiet and has stayed like that. Fly in where the first slice has gone, past the jam, round the core, and up through the hole in the icing among the candles. Do not breathe out. You could have a wish, but it is not your cake."
ORIGIN = {
    "maker": "an aunt, with a hired mixer and something to prove",
    "today": "a cell keeps no count of how old it is",
    "needs": "a dead flora that grows one more candle every time the cell is won",
}
U = W.unit(np.array([-0.06, 0.99, -0.04]))
G = W.unit(np.array([0.69, 0.02, 0.72]) - U * (np.array([0.69, 0.02, 0.72]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 905.0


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


SLICE = 0.60                                                    # half the angle of what has been eaten


def build(w):
    leaf_, jam, icing = W.TEAMS
    R, LO, HI = 668, -560, 400
    o_ = lambda a: P(math.sin(a), 0, math.cos(a))               # 0 in front
    n = 56
    A = lambda j, k=n: SLICE + (math.tau - 2 * SLICE) * j / k
    w.part = "side"                                             # iced, with a band of piping half way
    hs = np.linspace(LO, HI, 12)
    T.sheet(w, lambda h, a: o_(a) * R + U * h, hs, [A(j) for j in range(n + 1)], lambda i, j: leaf_ if i == 5 else icing, thick=12)
    for k in range(n):                                          # swags hung from it
        a = A(k + 0.5)
        w.plate(o_(a) * (R + 24) + U * (150 - 74 * abs(math.sin(a * 5))), o_(a), W.unit(np.cross(U, o_(a)) + U * -0.5 * math.cos(a * 5) * np.sign(math.sin(a * 5))), (24, 17, 60), jam)
    w.part = "cut"                                              # sponge, cream, jam, sponge
    layers = [(-560, -440, icing), (-440, -400, leaf_), (-400, -350, jam), (-350, -225, icing), (-225, -185, leaf_), (-185, -135, jam), (-135, -10, icing), (-10, 30, leaf_), (30, 80, jam), (80, 205, icing), (205, 245, leaf_), (245, 290, jam), (290, 390, icing)]
    for z in (-1, 1):
        a = z * SLICE
        o, x = o_(a), np.cross(U, o_(a)) * -z
        for lo, hi, dom in layers:
            h = (lo + hi) / 2
            r0 = max(30, math.sqrt(max(0, 446 ** 2 - min(abs(lo), abs(hi)) ** 2 * (lo * hi > 0))))
            m = max(1, int((R - 16 - r0) / 58))
            for i in range(m):
                r = r0 + (R - 16 - r0) * (i + 0.5) / m
                w.plate(o * r + U * h, x, o, ((hi - lo) * 0.92, 15 if dom is icing else 26, (R - 16 - r0) / m * 0.94), dom)
    w.part = "icing"                                            # the top, with a hole for the wish to go in by
    for r in np.arange(215, R, 62):
        k_ = int(math.tau * r / 66)
        for k in range(k_):
            a = math.tau * (k + 0.5) / k_
            if abs((a + math.pi) % math.tau - math.pi) > SLICE + 16 / r:
                w.plate(o_(a) * r + U * (HI + 12), U, np.cross(U, o_(a)), (57, 13, math.tau * r / k_ * 0.94), icing)
    w.part = "drips"                                            # run over the edge, and thought better of it
    for k in range(38):
        a = A(k + 0.5, 38)
        L = 70 + 62 * math.sin(3.7 * k) ** 2
        w.rod([o_(a) * (R - 26) + U * (HI + 34), o_(a) * (R + 14) + U * (HI + 26), o_(a) * (R + 30) + U * (HI - 14)] + [o_(a) * (R + 30) + U * (HI - v) for v in np.linspace(40, 24 + L, 3)], 42, 19, 34, jam)
    w.part = "rosettes"
    for r, u, k_ in ((R - 78, HI + 40, 22), (R + 46, LO + 24, 34)):
        for k in range(k_):
            a = A(k + 0.5, k_)
            c = o_(a) * r + U * u
            for j in range(3):
                for q in range(7 - 2 * j):
                    v = T.round_about(U, math.tau * q / (7 - 2 * j) + 0.5 * j)
                    w.plate(c + U * 19 * j + v * (31 - 10 * j), W.unit(v + U * 0.8), np.cross(U, v), (24, 14, 27), leaf_)
    w.part = "candles"
    for k in range(11):
        a = SLICE + 0.24 + (math.tau - 2 * SLICE - 0.48) * k / 10
        r = 420 if k % 2 else 480
        c = o_(a) * r + U * (HI + 20)
        h = 250 + 26 * math.sin(4 * k)
        T.stem(w, [c + U * v for v in np.linspace(0, h, 6)], lambda t: 22, 8, 36, lambda i, j: icing if (i + j) % 4 < 2 else jam, thick=13)
        w.rod([c + U * (h + v) for v in (2, 16, 30)], 10, 10, 13, jam)
        T.turned(w, c + U * (h + 22), U, lambda t: (27 * math.sin(math.pi * t ** 0.7) + 3, 96 * t), 8, 5, leaf_, thick=14)
    w.part = "cherries"
    for k in range(10):
        a = SLICE + 0.40 + (math.tau - 2 * SLICE - 0.80) * k / 9
        c = o_(a) * 300 + U * (HI + 52)
        T.turned(w, c - U * 32, U, lambda t: (38 * math.sin(math.pi * (0.10 + 0.80 * t)), 70 * t), 10, 4, jam, thick=13)
        w.rod([c + U * (34 + v) + o_(a) * v * v / 160 for v in (0, 32, 64, 96)], 10, 10, 28, leaf_)
    w.part = "stand"
    for r in (560, 625, 690, 755, 820):
        k_ = int(math.tau * r / 72)
        for k in range(k_):
            a = math.tau * (k + 0.5) / k_
            w.plate(o_(a) * r + U * (LO - 26 + (14 if r > 800 else 0)), U, np.cross(U, o_(a)), (60, 14, math.tau * r / k_ * 0.94), leaf_ if r in (690,) or (r > 800 and k % 2) else jam)
    for k in range(52):                                         # a paper frill
        a = math.tau * (k + 0.5) / 52
        w.plate(o_(a) * 862 + U * (LO - 52), W.unit(o_(a) + U * 0.3), U, (64, 12, 62), icing if k % 2 else leaf_)
    T.turned(w, U * (LO - 40), -U, lambda t: (150 - 90 * math.sin(math.pi * min(1, 1.25 * t)) + 330 * max(0, t - 0.62) ** 1.2, 300 * t), 26, 7, jam, thick=14)
    w.part = "slice"                                            # on a leaf, for whoever is late
    c = P(730, land(730, 560) + 30, 560)
    f, x = W.unit(P(-0.2, 0, 1)), W.unit(P(1, 0, 0.2))
    if np.linalg.norm(c) < 1130:
        for i in range(5):
            for z in (-1, 1):
                for j in range(6):
                    t = (i + 0.5) / 5
                    w.plate(c + f * (150 * t - 75) + x * z * 66 * t + U * (22 + 30 * j), W.unit(x * z * 150 - f * 66), f + x * z * 0.44, (27, 13, 31), [icing, leaf_, jam, icing, jam, icing][j])
        for z in (-1, 1):
            T.leaf(w, c - f * 150 - U * 6, W.unit(f + x * 0.3 * z), U, 330, 170, leaf_, fold=0.1, thick=12)
    w.part = "bunting"                                          # from tree to tree
    m = 9
    for q in range(m):
        a0, a1 = math.tau * (q + 0.5) / m, math.tau * (q + 1.5) / m
        p, r_ = o_(a0) * 960 + U * 420, o_(a1) * 960 + U * 420
        if not clear((p + r_) / 2, 330) or not clear(p, 300) or not clear(r_, 300):
            continue
        line = [p + (r_ - p) * t - U * 110 * math.sin(math.pi * t) for t in np.linspace(0, 1, 13)]
        w.rod(line, 10, 10, 50, icing)
        for i, v in enumerate(line[1:-1]):
            e = W.unit(r_ - p)
            for j in range(3):
                w.plate(v - U * (22 + 27 * j), np.cross(e, U), e, (25, 11, 46 - 15 * j), [jam, leaf_, icing][i % 3])
    w.part = "wood"
    for q in range(m):
        a = math.tau * (q + 0.5) / m
        foot = o_(a) * 1000
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 380) for v in (0, 250, 500)):
            fir(w, foot, 1000, 165, leaf_, 9, 9, None)
    w.part = "ground"
    floor(w, leaf_, 480, 0.4, 420)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(140, 300, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "candles": {"pos": P(-420, 880, 560).tolist(), "target": P(0, 80, 0).tolist(), "fov": 110},
    "side": {"pos": P(1010, 190, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": P(-930, -520, 260).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Cucumberslices", "membrane": "Streetparty", "cytoplasm": ("Kitchen", "layers"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"))]
HIVES = []
