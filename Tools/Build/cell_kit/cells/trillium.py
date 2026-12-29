"""A trillium, three petals on three sepals on three leaves, with the core for the middle of it all.

It is seven years old and this is its first one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "trillium"
SEED = 2621
NAME = "Three of Everything"
DESCRIPTION = "Three leaves. Three green sepals, laid across the gaps between the leaves. Three big white petals, laid across the gaps between the sepals. Six stamens, which is three twice. It takes seven years over the first one, counting on its fingers, and if you pick it, it will lie down and not try again for a long while. When it has seeds it puts a bit of cake on every one, and the ants carry them home to eat the cake, and that is as far as it has ever got in life, one ant's walk at a time. Fly in between two petals, down past the three pairs of stamens, round the core, and out under a leaf."
ORIGIN = {
    "maker": "an old wood that nobody has ploughed, and some patient ants",
    "today": "a flora in a cell seeds itself wherever there is room",
    "needs": "a flora whose seeds go only where a small creature carries them, so that an old wood can be told from a new one",
}
U = W.unit(np.array([0.04, 0.99, 0.04]))
G = W.unit(np.array([0.68, -0.05, 0.73]) - U * (np.array([0.68, -0.05, 0.73]) @ U))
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


FA = W.unit(G * 0.80 + U * 0.60)
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)


def blade(w, c, fa, d, r0, r1, width, dom, vein, k, back, cup, wave, nu, nt, thick=12, tip=0.62, seed=0.0, floor_=436):
    """One broad blade from the middle out along d, cupped, with a wavy edge and a few long veins."""
    sd = np.cross(fa, d)
    def f(v, t):
        wd = width * (math.sin(math.pi * min(1, t ** tip)) ** 0.72 if t < 1 else 0) + 26 * (1 - t)
        x = r0 + (r1 - r0) * t
        h = back + cup * t * t + 60 * v * v * (1 - 0.5 * t) + wave * abs(v) ** 3 * math.sin(11 * t + 2.4 * v + seed)
        return c + (d * (x - 60 * v * v * t) + sd * wd * v + fa * h) * k
    lim = lambda p: floor_ < np.linalg.norm(p) < 1118
    T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), dom, thick=thick,
            skip=lambda i, j: not lim(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 150))
    if vein is not None:
        part = w.part
        w.part = part + " veins"
        for v0 in (-0.62, -0.32, 0, 0.32, 0.62):
            for side in (1,):
                pts = [f(v0 * (1 - 0.25 * t), t) + fa * 25 for t in np.linspace(0.10, 0.90, 26)]
                pts = [p for p in W.resample(pts, 42) if lim(p) and clear(p, 160)]
                if len(pts) > 2:
                    w.rod(pts, 13, 11, 41, vein)
        w.part = part


def flower(w, c, fa, fy, k, leaf_, sepal, petal, big=True):
    fx = np.cross(fy, fa)
    at = lambda a: fx * math.sin(a) + fy * math.cos(a)
    part = w.part
    fl = 436 if big else 560
    n = 1.0 if big else 0.36
    for q in range(3):
        a = math.tau * q / 3
        w.part = part + " petals"
        blade(w, c, fa, at(a), 330, 1085, 520, petal, sepal if big else None, k, 40, 10, 34, int(21 * n) | 1, int(24 * n) + 2, 12 if big else 11, seed=1.7 * q, floor_=fl)
        w.part = part + " sepals"
        blade(w, c, fa, at(a + math.pi / 3), 330, 1010, 205, sepal, leaf_ if big else None, k, -120, 60, 10, int(9 * n) | 1, int(18 * n) + 2, 11, tip=0.75, floor_=fl)
        w.part = part + " leaves"
        blade(w, c, fa, at(a + math.pi / 3 + 0.10), 150, 1010, 520, leaf_, None, k, -420, -90, 30, int(17 * n) | 1, int(20 * n) + 2, 11, tip=0.68, floor_=fl)
    w.part = part


def build(w):
    leaf_, sepal, petal = W.TEAMS
    w.part = "great"
    flower(w, U * 0, FA, FY, 1.0, leaf_, sepal, petal)
    w.part = "stamens"                                          # three, twice
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        o = FX * math.sin(a) + FY * math.cos(a)
        base = o * 440 + FA * 90
        top = o * 520 + FA * 480
        line = W.resample([base, (base + top) / 2 + o * 40, top], 32)
        w.rod([p for p in line if np.linalg.norm(p) > 455], 24, 22, 31, sepal)
        d = W.unit(line[-1] - line[len(line) // 2])
        for e in (-1, 1):
            sd = np.cross(FA, o) * e
            w.rod(list(W.resample([line[len(line) // 2] + sd * 34 + d * 20, top + sd * 34 + d * 60], 30)), 34, 32, 29, leaf_)
    w.part = "stalk"
    b0 = -FA * 520
    g0 = P(-60, land(-60, -560), -560)
    w.rod([p for p in W.resample([b0, (b0 + g0) / 2 + G * 40, g0], 34) if np.linalg.norm(p) < 1112], 52, 48, 33, leaf_)
    w.part = "drift"                                            # one ant's walk apart
    for q in range(26):
        a = 2.39996 * q + 0.7
        r = 390 + 520 * math.sqrt((q + 0.5) / 26)
        s, g = r * math.cos(a), r * math.sin(a)
        k = 0.12 + 0.03 * math.sin(3 * q)
        b = P(s, land(s, g), g)
        c = b + U * 150
        if not clear(c, 290) or not 740 < np.linalg.norm(c) < 985:
            continue
        fa = W.unit(U * 0.9 + G * 0.35 + S * 0.3 * math.sin(2 * q))
        fy = W.unit(P(math.cos(q), 0, math.sin(q)))
        fy = W.unit(fy - fa * (fy @ fa))
        w.rod([b + U * 8, b + U * 50, c - fa * 60], 15, 14, 40, leaf_)
        flower(w, c, fa, fy, k, leaf_, sepal, petal, big=False)
    w.part = "ants"                                             # with the cake
    for q in range(9):
        t = q / 8
        s, g = -330 + 700 * t, 560 + 90 * math.sin(4 * t)
        c = P(s, land(s, g) + 42, g)
        if not clear(c, 220):
            continue
        d = W.unit(P(1, 0.0, 0.4 * math.cos(4 * t)))
        n = np.cross(U, d)
        for h, z in ((-40, 34), (0, 22), (34, 28)):
            w.plate(c + d * h, U, d, (z * 0.8, z * 0.8, z * 1.1), sepal)
        for m in range(6):
            e = 1 if m % 2 else -1
            p = c + d * (m // 2 - 1) * 18
            w.rod([p + n * e * 14, p + n * e * 34 + U * 12, p + n * e * 52 - U * 30], 9, 9, 27, sepal)
        w.plate(c + d * 66 + U * 26, U, d, (36, 30, 44), petal)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, sepal, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(120, 420, 1060).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(-330, 960, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1090, 160, 360).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-460, -330, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Strongman", "membrane": "Butterflies", "cytoplasm": ("Butterfly", "layers"), "sky": "Settled"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
