"""An orange with its peel taken off in one piece, and the core among the segments.

It is quite hard to do. There is a knack, and it goes in families.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "orangepeel"
SEED = 2389
NAME = "All in One Piece"
DESCRIPTION = "The trick is not to look at it. You start at the button on the top and go round, and you keep talking, and you do not let anybody hurry you, and if you are lucky it all comes away in one long curl and somebody says well I never. After that you have an orange, which is nice as well. Fly down through the middle of the curl, round the bottom where the peel still holds, in where three pieces have gone, round the core, and out. One of them is on the moss. That one is yours."
ORIGIN = {
    "maker": "a grandfather, on a walk, with a very small knife",
    "today": "the outside of a flora falls away in pieces",
    "needs": "a flora that sheds its skin in one long strip, which hangs on by the end and goes on turning",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.04, 0.71]) - U * (np.array([0.7, -0.04, 0.71]) @ U))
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



def piece(w, c, k, d, up, fruit, pith, R=572, wide=172, deep=112, bow=1.28, m=12, nt=19, thick=11):
    """One segment of a round fruit whose middle is c: d the way it faces, up the fruit's own top."""
    s = W.unit(np.cross(up, d))
    def f(b, t):
        el = bow * (2 * t - 1)
        n = d * math.cos(el) + up * math.sin(el)
        e = math.sin(math.pi * (0.05 + 0.90 * t)) ** 0.62
        return c + (n * (R + deep * math.cos(b) * (0.55 + 0.45 * e)) + s * wide * math.sin(b) * e * (1 + 0.16 * math.cos(b))) * k
    T.sheet(w, f, [math.tau * i / m for i in range(m + 1)], np.linspace(0, 1, nt), fruit, thick=thick,
            skip=lambda i, j: not 424 < np.linalg.norm(f(math.tau * (i + 0.5) / m, (j + 0.5) / (nt - 1))) < 1122)
    for q in (-1, 0, 1):                                        # and the white strings that some people pick off
        pts = [f(0.55 * q + 0.16 * math.sin(9 * t + q), t) + W.unit(f(0.5 * q, t) - (c + (d * math.cos(bow * (2 * t - 1)) + up * math.sin(bow * (2 * t - 1))) * R * k)) * 17 for t in np.linspace(0.10, 0.90, 26)]
        w.rod(list(W.resample([p for p in pts if np.linalg.norm(p) > 430], 40)), 13, 12, 38, pith)


def build(w):
    leaf_, pith, fruit = W.TEAMS
    up = W.unit(U + 0.12 * G)
    ex = W.unit(np.cross(up, G))
    ez = np.cross(ex, up)
    ez = ez if ez @ G > 0 else -ez
    w.part = "pieces"                                           # ten, less three
    for q in range(10):
        a = math.tau * q / 10 + 0.16
        if q in (2, 3, 1):
            continue
        d = ex * math.cos(a) + ez * math.sin(a)
        piece(w, U * 0, 1.0, d, up, fruit, pith)
    w.part = "peel"
    # the bottom of the orange is still in it; then it leaves, and winds up the side
    path, nor = [], []
    for t in np.linspace(0, 1, 74):
        el = -1.36 + 0.98 * t
        a = 0.30 + math.tau * 1.72 * (t - 1)
        n = (S * math.cos(a) + G * math.sin(a)) * math.cos(el) + U * math.sin(el)
        path.append(n * 716)
        nor.append(n)
    a_end = 0.30
    c0 = path[-1]
    out = W.unit(S * math.cos(a_end) + G * math.sin(a_end))
    tan = W.unit(-S * math.sin(a_end) + G * math.cos(a_end))
    ctr0 = c0 + out * 0
    for t in np.linspace(0.02, 1, 92):
        b = math.tau * 2.9 * t
        r = 190 - 40 * t
        mid = c0 + out * (130 * min(1, 3 * t)) + tan * 210 * min(1, 2 * t) + U * (40 + 980 * t) - out * 230 * t
        o = -out * math.cos(b) + tan * math.sin(b)
        path.append(mid + o * r * min(1, 4 * t) + (1 - min(1, 4 * t)) * (tan * 60 * t))
        nor.append(W.unit(o * min(1, 4 * t) + out * (1 - min(1, 4 * t))))
    path, nor = np.array(path), np.array(nor)
    # even steps along it, so that the strip is one tidy ladder of plates
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    M = int(L[-1] / 46)
    at = np.linspace(0, L[-1], M)
    path = np.stack([np.interp(at, L, path[:, i]) for i in range(3)], 1)
    nor = np.stack([np.interp(at, L, nor[:, i]) for i in range(3)], 1)
    def strip(lay):
        def f(u, j):
            j = int(j)
            d = W.unit(path[min(M - 1, j + 1)] - path[max(0, j - 1)])
            n = W.unit(nor[j] - d * (nor[j] @ d))
            sd = np.cross(d, n)
            wd = 118 * min(1.0, 0.25 + 3.2 * j / M, 0.35 + 5 * (M - 1 - j) / M)
            return path[j] + sd * u * wd - n * lay - n * 12 * u * u
        return f
    ok = lambda f: (lambda i, j: not 440 < np.linalg.norm(f(-0.75 + 0.5 * i, j)) < 1118 or not clear(f(0, j), 210))
    f0, f1 = strip(0), strip(27)
    T.sheet(w, f0, [-1, -0.5, 0, 0.5, 1], range(M), fruit, thick=12, skip=ok(f0))
    T.sheet(w, f1, [-0.96, -0.48, 0, 0.48, 0.96], range(M), pith, thick=12, skip=ok(f1))
    w.part = "button"
    e = path[-1]
    if np.linalg.norm(e) < 1080:
        w.ring(e + U * 24, U, 34, 26, 20, 9, leaf_)
    w.part = "yours"
    c = P(330, land(330, 640) + 90, 640)
    piece(w, c - P(-0.2, 0.75, 0.62) / np.linalg.norm(P(-0.2, 0.75, 0.62)) * 240, 0.46, W.unit(P(-0.2, 0.75, 0.62)), W.unit(P(1, 0.1, 0.2)), fruit, pith, m=10, nt=11)
    w.part = "tree"                                             # the ones still on it
    for q, (s, u, g, r) in enumerate(((-620, 640, -420, 118), (-330, 860, -300, 104), (-800, 330, -440, 110), (330, 830, -560, 112), (-30, 900, -520, 92), (-860, 540, -60, 90))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 1000:
            c = c * 1000 / np.linalg.norm(c)
        T.turned(w, c - U * r, U, lambda t: (r * math.sin(math.pi * (0.05 + 0.90 * t)), r * (1 - math.cos(math.pi * (0.05 + 0.90 * t)))), 15, 9, fruit, thick=11)
        w.rod([c + U * (r + 12), c + U * (r + 60) - G * 14], 18, 16, 34, leaf_)
        for m in range(4):
            a = 1.57 * m + q
            d = W.unit(S * math.cos(a) + G * math.sin(a) + 0.25 * U)
            p = c + U * (r + 40) + d * 34
            if np.linalg.norm(p + d * 180) < 1112:
                T.leaf(w, p, d, W.unit(U + 0.2 * d), 180, 78, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 920 or foot @ G > 280):
            tree(w, foot, 980, 48, pith, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 920 or p @ G > 280):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(190, 200, 1105).tolist(), "target": P(-20, 20, 0).tolist(), "fov": 122},
    "curl": {"pos": P(-330, 480, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 118},
    "above": {"pos": P(330, 930, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(230, 60, -1110).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Slicing", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Gecko", "Time"), ("Hornet", "Charge"))]
HIVES = []
