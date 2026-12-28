"""A cauliflower, great white curds in a cup of leaves, with the front ones gone and the core in the thick of it.

Mark Twain said that it was only a cabbage that had been to college.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cauliflower"
SEED = 2663
NAME = "It Has Been to College"
DESCRIPTION = "It is a flower that thought about it for so long that it never got as far as flowering. Every lump is made of smaller lumps, and every one of those is made of smaller lumps than that, and if you ask it where this stops it will look at you kindly over its spectacles. The cabbages say that it is only one of them with a certificate. It has seven caterpillars, and it is letting them finish their chapter. Fly in where the front has been cut away, up under the lumps, round the core, and out along one of the big ribbed leaves."
ORIGIN = {
    "maker": "a kitchen garden, and a good deal of thinking",
    "today": "a flora in a cell grows by adding more of the same",
    "needs": "a flora that is made of small copies of itself, and those of smaller ones, for as far in as anybody cares to look",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([-0.72, 0.04, 0.69]) - U * (np.array([-0.72, 0.04, 0.69]) @ U))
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


def puffs(w, c, k, balls, dom, na, nb, floor_, thick):
    """Balls that have run together, with only the outside of the lot drawn, and a crease where two meet."""
    cs = [(c + p * k, r * k) for p, r in balls]
    for q, (o, r) in enumerate(cs):
        ax = W.unit(o - c + 1e-3 * U)
        x = T.round_about(ax, 0.3)
        y = np.cross(ax, x)
        def f(a, b, o=o, r=r, ax=ax, x=x, y=y, q=q):
            rr = r * (1 + (0.075 if na > 10 else 0.05) * math.cos((na // 4) * a + q) * math.sin((nb // 3 + 1) * b) + 0.03 * math.sin(5 * b + 2 * q))
            return o + (ax * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)) * rr
        def skip(i, j, f=f, q=q):
            p = f(math.tau * (i + 0.5) / na, 0.06 + (math.pi - 0.12) * (j + 0.5) / nb)
            if not floor_ < np.linalg.norm(p) < 1118 or not clear(p, 150):
                return True
            return any(m != q and np.linalg.norm(p - o2) < r2 * 0.985 for m, (o2, r2) in enumerate(cs))
        T.sheet(w, f, [math.tau * i / na for i in range(na + 1)], [0.06 + (math.pi - 0.12) * j / nb for j in range(nb + 1)], dom, thick=thick, skip=skip)


def build(w):
    leaf_, hull, white = W.TEAMS
    great = []
    for (s, u, g), R, r in (((-0.92, 0.42, 0.30), 690, 330), ((0.90, 0.52, 0.22), 700, 320), ((0.05, 0.98, 0.06), 730, 330),
                            ((-0.42, 0.10, -0.95), 670, 340), ((0.55, 0.20, -0.86), 680, 330), ((-0.86, -0.36, 0.42), 690, 270),
                            ((0.88, -0.34, 0.44), 690, 280), ((0.02, 0.70, -0.72), 740, 290), ((-0.48, 0.86, 0.40), 760, 230),
                            ((0.62, 0.92, 0.30), 790, 200), ((-0.98, 0.02, -0.30), 720, 270), ((0.98, 0.05, -0.32), 730, 260)):
        great.append((W.unit(P(s, u, g)) * R, r))
    w.part = "puffs"
    puffs(w, U * 0, 1.0, great, white, 28, 16, 440, 8)
    w.part = "leaves"                                           # with a rib up each like the mast of a ship
    for q in range(9):
        a0 = math.tau * q / 9 + 0.19
        tall = 1.0 if q % 2 else 0.84
        if math.sin(a0) > 0.72:
            tall = 0.56                                         # they are lower at the front, so as to see out
        def hf(v, t, a0=a0, q=q, tall=tall):
            half = 0.40 * math.sin(math.pi * (0.16 + 0.70 * t)) ** 0.7
            a = a0 + half * v * (1.15 - 0.3 * t)
            b = math.pi - 0.16 - 1.62 * tall * t
            r = 700 + 270 * math.sin(0.5 * math.pi * min(1, 1.25 * t)) - 40 * (1 - v * v) + 26 * math.sin(6 * t + 5 * v) * abs(v)
            r -= 60 * (q % 2)
            return (U * math.cos(b) + (S * math.cos(a) + G * math.sin(a)) * math.sin(b)) * r
        T.sheet(w, hf, np.linspace(-1, 1, 10), np.linspace(0, 1, 17), leaf_, thick=8,
                skip=lambda i, j, f=hf: not 440 < np.linalg.norm(f(-1 + 2 * (i + 0.5) / 9, (j + 0.5) / 16)) < 1112 or not clear(f(-1 + 2 * (i + 0.5) / 9, (j + 0.5) / 16), 330))
        w.part = "ribs"
        pts = [hf(0, t) * (1 - 34 / np.linalg.norm(hf(0, t))) for t in np.linspace(0.02, 0.92, 40)]
        pts = [x for x in W.resample(pts, 38) if 450 < np.linalg.norm(x) < 1100 and clear(x, 330)]
        if len(pts) > 2:
            w.rod(pts, 52, 40, 37, hull, taper=lambda t: 1 - 0.7 * t)
        for m in range(1, 6):
            for e in (-1, 1):
                ends = [hf(e * z, 0.12 * m + 0.14 + 0.13 * z) for z in (0.12, 0.5, 0.88)]
                pts = [x * (1 - 26 / np.linalg.norm(x)) for x in W.resample(ends, 36)]
                pts = [x for x in pts if 450 < np.linalg.norm(x) < 1100 and clear(x, 330)]
                if len(pts) > 1:
                    w.rod(pts, 13, 11, 35, hull, taper=lambda t: 1 - 0.4 * t)
        w.part = "leaves"
    w.part = "stump"
    b = P(0, land(0, 0), 0)
    T.stem(w, list(W.resample([-U * 640, b], 33)), lambda t: 110, 9, 32, leaf_, thick=13)
    w.part = "caterpillars"                                     # they have nearly finished the chapter
    for q, (s, g) in enumerate(((-420, 520), (470, 500), (-120, 720), (240, 700), (-690, 210), (700, 170), (-640, -240))):
        c = P(s, land(s, g) + 52, g)
        if not clear(c, 250):
            continue
        d = W.unit(P(math.cos(2.1 * q), 0, math.sin(2.1 * q)))
        for m in range(8):
            h = 26 * abs(math.sin(0.9 * m + q))                 # over a hump, and down, and over a hump
            x = c + d * (m - 3.5) * 40 + U * h
            T.turned(w, x - d * 17, d, lambda t: (24 * math.sin(math.pi * (0.14 + 0.72 * t)) + 3, 34 * t), 7, 3, hull if m % 2 else white, thick=11)
    w.part = "small ones"                                       # first year
    for q, (s, g, k) in enumerate(((-760, 420, 0.17), (800, 380, 0.16), (-820, -120, 0.17), (820, -200, 0.17), (-430, 760, 0.12), (460, 780, 0.12), (-600, -560, 0.17), (560, -600, 0.17))):
        c = P(s, land(s, g) + 640 * k, g)
        if not clear(c, 300) or np.linalg.norm(c) > 1010:
            continue
        balls = []
        for m in range(7):
            a = math.tau * m / 6 + q
            balls.append((U * 420 if m == 6 else (S * math.cos(a) + G * math.sin(a)) * 420 + U * 150, 380))
        puffs(w, c, k, balls, white, 9, 5, 560, 11)
        for m in range(6):
            a = math.tau * (m + 0.5) / 6 + q
            o = S * math.cos(a) + G * math.sin(a)
            T.leaf(w, c - U * 420 * k + o * 300 * k, W.unit(o * 0.9 + 0.75 * U), W.unit(U - o), 1150 * k, 500 * k, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, hull, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(120, 200, 1125).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "low": {"pos": P(430, -340, 1000).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1080, 240, 420).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 840, 700).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Lace", "cytoplasm": ("Harvest", "layers"), "sky": "Teapots"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
