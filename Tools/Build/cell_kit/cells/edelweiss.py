"""An edelweiss on its ledge, a star cut out of blanket, with the core in the middle and small round heads about it.

A good many people have fallen off mountains for one of these.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "edelweiss"
SEED = 2671
NAME = "He Was Told Any Flower Would Do"
DESCRIPTION = "She only said that it would be nice to have some flowers. He could have got some from the garden. But he went up past the last hut, and past the last tree, and past the sign, and along a ledge as wide as a book, and here he is, holding on with one hand. And it is not even a flower. It is some leaves in a woolly vest, so as not to catch cold, with the real flowers huddled up in the middle, and they are yellow and nobody has ever noticed them. There is a rope. It is a bit short. Fly in along one of the points, over the small round heads, round the core, and out over the drop."
ORIGIN = {
    "maker": "a ledge, a north wind, and somebody trying to make an impression",
    "today": "every flora in a cell is as easy to reach as the next",
    "needs": "a flora that will grow only where it is hard to get at, and is worth more for it",
}
U = W.unit(np.array([0.02, 0.99, -0.06]))
G = W.unit(np.array([0.7, 0.04, -0.71]) - U * (np.array([0.7, 0.04, -0.71]) @ U))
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


FA = W.unit(G * 0.86 + U * 0.51)
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)
LONGS = (1.0, 0.72, 0.94, 0.66, 1.0, 0.76, 0.90, 0.68, 0.97, 0.74, 0.88, 0.70, 0.95)


def star(w, c, fa, fy, k, wool, eye, leaf_, big=True):
    fx = np.cross(fy, fa)
    fl = 442 if big else 560
    lim = lambda p: fl < np.linalg.norm(p) < 1116
    n = 13 if big else 8
    part = w.part
    for q in range(n):
        a = math.tau * q / n + 0.06 * math.sin(3 * q)
        d = fx * math.sin(a) + fy * math.cos(a)
        e = np.cross(fa, d)
        R = 1085 * LONGS[q % 13]
        lay = -60 if q % 2 else 20
        def f(v, t):
            r = 420 + (R - 420) * t
            wd = (150 if q % 2 == 0 else 128) * math.sin(math.pi * (0.24 + 0.755 * t ** 0.9)) ** 0.8
            return c + (d * r + e * wd * v + fa * (lay + 80 * t - 130 * t * t + 30 * v * v + 16 * math.sin(6 * t + q))) * k
        w.part = part + " points"
        nu, nt = (8, 17) if big else (4, 6)
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), wool, thick=14 if big else 11,
                skip=lambda i, j, f=f: not lim(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 150))
        if big:
            w.part = part + " wool"                             # the vest
            for i in range(26):
                t = 0.06 + 0.88 * ((i * 0.618) % 1)
                v = -1 + 2 * ((i * 0.7548 + 0.1 * q) % 1)
                p = f(v * 0.98, t) + fa * 25
                g = W.unit(fa + 0.8 * d * math.sin(5 * i) + 0.9 * e * v)
                if lim(p + g * 50) and clear(p, 190):
                    w.rod([p, p + g * 26, p + g * 50 + e * 10 * math.sin(i)], 11, 10, 25, eye if i % 4 == 0 else wool)
    w.part = part + " heads"                                    # these are the flowers, if anybody asks
    m = 8 if big else 1
    for q in range(m):
        a = math.tau * (q + 0.5) / m
        d = fx * math.sin(a) + fy * math.cos(a)
        p = c + ((d * 520 + fa * 175) if big else fa * 60) * k
        r = 88 if big else 200 * k
        ax = W.unit(fa + (0.35 * d if big else 0))
        T.turned(w, p, ax, lambda t: (r * math.sin(0.5 * math.pi * (0.10 + 0.90 * (1 - t))) + 2, r * 0.9 * t), 12 if big else 7, 5 if big else 3, eye, thick=12)
        if big:
            T.turned(w, p - ax * 40, ax, lambda t: (r * (0.72 + 0.40 * t), 46 * t), 12, 3, leaf_, thick=11)
    w.part = part


def build(w):
    leaf_, eye, wool = W.TEAMS
    w.part = "great"
    star(w, U * 0, FA, FY, 1.0, wool, eye, leaf_)
    w.part = "stalk"
    b0 = -FA * 470
    g0 = P(-80, land(-80, -520), -520)
    w.rod([p for p in W.resample([b0, (b0 + g0) / 2 - G * 70, g0], 34) if np.linalg.norm(p) < 1112], 46, 42, 33, leaf_)
    for q in range(5):
        c = b0 + (g0 - b0) * (0.25 + 0.15 * q)
        o = P(math.cos(2.4 * q), 0.6, math.sin(2.4 * q))
        T.leaf(w, c + W.unit(o) * 40, W.unit(o), U, 230, 46, leaf_, fold=0.2, thick=11)
    w.part = "crag"                                             # slabs on edge, going up behind, with a ledge or two
    for i in range(15):
        for j in range(9):
            s = -860 + 122 * i + 40 * math.sin(2.7 * j)
            u = -430 + 128 * j
            g = -730 - 90 * math.sin(1.9 * i + 0.7 * j) - 40 * (j % 3) + 0.00045 * s * s
            c = P(s, u, g)
            if not 640 < np.linalg.norm(c) < 1075 or not clear(c, 280):
                continue
            n = W.unit(G + 0.42 * S * math.sin(2.1 * i + j) + 0.30 * U * math.cos(1.3 * j + i))
            v = W.unit(U + 0.22 * S * math.sin(i + 2 * j))
            v = W.unit(v - n * (v @ n))
            w.plate(c, n, v, (112, 30, 118), eye)
    w.part = "others"                                           # each on a ledge that is worse than the last
    for q, (s, u, g) in enumerate(((-620, 420, -470), (560, 560, -480), (-300, 760, -440), (760, 180, -420), (-790, -60, -400), (180, 830, -460))):
        c = P(s, u, g)
        if 690 < np.linalg.norm(c) < 985 and clear(c, 290):
            fa = W.unit(G * 0.8 + U * 0.6 + S * 0.3 * math.sin(q))
            fy = W.unit(U - fa * (U @ fa))
            star(w, c, fa, fy, 0.14, wool, eye, leaf_, big=False)
            w.rod(list(W.resample([c - fa * 26, c - fa * 60 - U * 50, c - fa * 110 - U * 130], 28)), 13, 12, 27, leaf_)
    w.part = "rope"                                             # it is a bit short
    top = P(690, 720, -330)
    pts = [top, P(740, 430, -190), P(735, 160, -120), P(750, -60, -80), P(720, -150, -40), P(690, -120, 10)]
    pts = [p for p in W.resample(pts, 32) if 640 < np.linalg.norm(p) < 1105 and clear(p, 230)]
    for e in (-1, 1):
        w.rod([p + S * e * 12 * math.sin(1.1 * i) + G * e * 12 * math.cos(1.1 * i) for i, p in enumerate(pts)], 15, 14, 32, wool)
    w.part = "goat"                                             # it does not see what the difficulty is
    c = P(-560, 640, -560)
    c = c * (930 / np.linalg.norm(c))
    if clear(c, 280):
        d = W.unit(S * 0.9 + G * 0.45)
        sd = W.unit(np.cross(U, d))
        T.turned(w, c - d * 74, d, lambda t: (np.interp(t, [0, 0.2, 0.6, 0.85, 1], [18, 46, 42, 44, 16]), 150 * t), 11, 8, leaf_, thick=12)
        for e in (-1, 1):
            for h in (-52, 50):
                w.rod([c + d * h + sd * e * 24 - U * 40, c + d * h * 0.8 + sd * e * 22 - U * 74, c + d * h * 0.5 + sd * e * 18 - U * 112], 13, 13, 34, leaf_)
        hd = c + d * 104 + U * 74
        w.rod([c + d * 72 + U * 26, c + d * 88 + U * 48, hd - U * 6], 30, 26, 27, leaf_)
        w.plate(hd + d * 24, U, d, (34, 34, 66), leaf_)
        for e in (-1, 1):
            w.rod(list(W.resample([hd + sd * e * 12 + U * 22, hd + sd * e * 22 + U * 62 - d * 22, hd + sd * e * 30 + U * 80 - d * 66], 22)), 12, 12, 21, wool)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 120 or foot @ G < -480):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 120 or p @ G < -480):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-130, 370, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 260, 380).tolist(), "target": P(0, 0, -40).tolist(), "fov": 120},
    "above": {"pos": P(360, 920, 540).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-440, -320, 990).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Whitebear", "membrane": "Starbear", "cytoplasm": ("Nofootholds", "layers"), "sky": "Seehowyoulikeit"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Hornet", "Charge"))]
HIVES = []
