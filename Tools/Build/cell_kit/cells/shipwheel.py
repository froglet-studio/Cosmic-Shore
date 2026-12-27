"""A ship's wheel in a wood, a long way from any ship, with the core for a hub.

The wood is on course. It has been on the same course for two hundred years, and has not hit anything.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "shipwheel"
SEED = 1777
NAME = "Steady As She Goes"
DESCRIPTION = "The ship was built from this wood, and when it was finished with, the wood came and took the pieces back. The wheel is still up. Fly in between two spokes, round the core that they all meet at, and out by the handle with the rope round it, which is the one that means straight on. Mind the bindweed, which is steering."
ORIGIN = {
    "maker": "a shipwright, and then a tide",
    "today": "a cell holds still and everything in it goes round",
    "needs": "a dead flora with a hub, that turns the whole cell a little when a pilot flies into one of its handles",
}
U = W.unit(np.array([0.07, 0.98, -0.17]))
G = W.unit(np.array([0.75, 0.06, 0.66]) - U * (np.array([0.75, 0.06, 0.66]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 820.0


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



def box(w, c, a, b, h, dom, tile=80, thick=10, skip=()):
    """A hollow box about `c`: half extents a (along S), b (along U), h (along G), tiled; `skip` names faces left off."""
    ax = {"s": (S, a), "u": (U, b), "g": (G, h)}
    for k, (n, d) in ax.items():
        (p, dp), (q, dq) = [ax[j] for j in "sug" if j != k]
        for z in (-1, 1):
            if (k, z) in skip:
                continue
            i, j = max(1, round(2 * dp / tile)), max(1, round(2 * dq / tile))
            for x in range(i):
                for y in range(j):
                    w.plate(c + n * d * z + p * dp * (2 * (x + 0.5) / i - 1) + q * dq * (2 * (y + 0.5) / j - 1), n, q,
                            (2 * dp / i * 0.95, thick, 2 * dq / j * 0.95), dom(k, x, y) if callable(dom) else dom)


RIM, N = 660.0, 10


def build(w):
    leaf_, brass, wood_ = W.TEAMS                         # the wheel alone in its own colour
    o_ = lambda a: S * math.sin(a) + U * math.cos(a)
    w.part = "rim"
    n = 60
    def rim(v, a):                                              # a square tube, bent round
        x, y = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)][int(round(v * 4))]
        return o_(a) * (RIM + 62 * x) + G * 62 * y
    T.sheet(w, rim, np.linspace(0, 1, 5), np.linspace(0, math.tau, n + 1), wood_, thick=15)
    for z in (-1, 1):                                           # brass let into both faces, and pegs
        for r, wd in ((RIM + 44, 14),):
            for k in range(n):
                a = math.tau * (k + 0.5) / n
                w.plate(o_(a) * r + G * z * 80, G, np.cross(G, o_(a)), (wd, 15, math.tau * r / n * 0.95), brass)
        for k in range(N * 3):
            a = math.tau * (k + 0.5) / (N * 3)
            w.plate(o_(a) * RIM + G * z * 82, G, o_(a), (26, 18, 26), brass)
    w.part = "spokes"
    def turned_(t):                                             # belly, bead and grip, as they came off the lathe
        r = 430 + 560 * t
        if r < RIM - 62:
            v = (r - 430) / (RIM - 62 - 430)
            return 24 + 30 * math.sin(math.pi * v) ** 2 + 8 * math.cos(9 * v)
        v = (r - RIM - 62) / (990 - RIM - 62)
        return 26 + 22 * math.sin(math.pi * min(1, max(0, v)) ** 0.8) if v > 0 else 26
    for k in range(N):
        o = o_(math.tau * k / N)
        for lo, hi in ((432, RIM - 72), (RIM + 72, 985)):
            T.stem(w, [o * r for r in np.linspace(lo, hi, 8)], lambda t, lo=lo, hi=hi: turned_((lo + (hi - lo) * t - 430) / 560), 9, 30, wood_, thick=12)
        w.ring(o * (RIM - 84), o, 50, 20, 24, 12, brass)
        w.ring(o * (RIM + 84), o, 46, 20, 24, 12, brass)
        T.turned(w, o * 985, o, lambda t: (28 * math.cos(1.4 * t), 22 * math.sin(1.4 * t)), 8, 2, brass, thick=13)
    for j in range(5):                                          # the king spoke has a rope round it
        w.ring(o_(0) * (800 + 30 * j), W.unit(U + S * 0.25), 66, 24, 24, 15, leaf_)
    w.part = "hub"
    for z in (-1, 1):
        for r, k_ in ((452, 40),):
            for k in range(k_):
                o = o_(math.tau * (k + 0.5) / k_)
                w.plate(o * r + G * z * 74, W.unit(G * z + o * 0.4), np.cross(G, o), (44, 20, math.tau * r / k_ * 0.95), brass)
    w.part = "stand"                                            # two posts, and the barrel the ropes went round
    for z in (-1, 1):
        T.stem(w, [P(z * 300, u, -560 + 0 * u) for u in np.linspace(-800, 120, 12)], lambda t: 66 - 14 * t, 9, 74, wood_, thick=13)
        T.turned(w, P(z * 300, 120, -560), U, lambda t: (52 + 20 * math.sin(math.pi * t), 70 * t), 10, 3, brass, thick=14)
    T.stem(w, [P(s, -30, -600) for s in np.linspace(-240, 240, 7)], lambda t: 118, 16, 66, wood_, thick=13)
    for j in range(9):
        w.ring(P(-190 + 47 * j, -30, -600), W.unit(S + U * 0.06), 142, 26, 24, 22, leaf_)
    w.part = "ropes"
    for z in (-1, 1):
        a, b = P(z * 200, -160, -640), P(z * 760, -640, -440)
        w.rod([a + (b - a) * t - U * 70 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)], 24, 24, 48, leaf_)
    # what is left of the deck
    w.part = "deck"
    for i in range(-8, 9):
        s = i * 88
        g0, g1 = -760 + 60 * math.sin(3 * i), 640 + 130 * math.sin(2.2 * i + 1)
        m = 9
        for j in range(m):
            g = g0 + (g1 - g0) * (j + 0.5) / m
            if (i * 7 + j * 3) % 11 == 0:
                continue
            p = P(s, -700 + 22 * math.sin(1.7 * i) * math.sin(j) + 0.05 * s, g)
            if np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(U + 0.05 * S * math.sin(i)), G, (82, 13, (g1 - g0) / m * 0.95), brass)
    w.part = "bindweed"
    for k in range(2):
        a0 = [2.3, 5.05][k]
        path = [o_(a0 + 1.35 * t) * (RIM + 96 * math.cos(24 * t)) + G * 104 * math.sin(24 * t) for t in np.linspace(0, 1, 70)]
        w.rod(path, 17, 17, 34, leaf_)
        for i in range(3, 68, 4):
            p, o = path[i], W.unit(path[i] - o_(a0 + 1.35 * i / 69) * RIM)
            h = W.unit(o + np.cross(G, o) * math.sin(i) * 0.6)
            if i % 12 == 3:                                     # a white trumpet
                T.turned(w, p + o * 20, h, lambda t: (10 + 62 * t ** 2.2, 88 * t), 12, 3, brass if i % 24 == 3 else wood_, thick=14)
            else:
                T.leaf(w, p + h * 12, h, W.unit(G * (1 if p @ G > 0 else -1) + o * 0.4), 96, 76, leaf_, fold=0.25, thick=12)
        w.part = "bindweed"
    w.part = "trees"
    for q in range(11):
        a = math.tau * q / 11 + 0.35
        r = 960
        foot = P(r * math.cos(a), 0, r * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if clear(foot, 640) and clear(foot + U * 500, 640):
            tree(w, foot, 900, 60, brass, leaf_, q, n=18, L=200)
    w.part = "ground"
    floor(w, leaf_, 480, 0.2, 560)
    w.part = "ferns"
    for k in range(22):
        a_ = 2.4 * k + 0.3
        r = 840 + 70 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1118 and clear(p, 240):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 140, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "helm": {"pos": P(-880, 160, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 110},
    "behind": {"pos": P(760, 430, -720).tolist(), "target": P(0, 0, 0).tolist(), "fov": 110},
    "under": {"pos": P(-420, -470, 820).tolist(), "target": P(0, 60, 0).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Lightship", "membrane": "Towpath", "cytoplasm": ("Cartload", "layers"), "sky": "Portholes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Hummingbird", "Charge"))]
HIVES = []
