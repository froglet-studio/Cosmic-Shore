"""A burr, all hooks, with the core for its seeds, holding on to a jersey as hard as it can.

It has been invited nowhere and it has been everywhere.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "burdock"
SEED = 2579
NAME = "It Would Like to Come Too"
DESCRIPTION = "Nobody asked where you were going. It does not mind. It has two hundred arms and there is a little hook at the end of every one of them, and it has got hold of your jersey, and it is coming. A man in Switzerland once pulled one off his dog and looked at it for a long time, and that is why your shoes do that. Its brothers are still on the stalk, leaning out over the path with their arms open, waiting for somebody else. Fly in between the hooks, round the core, and out through the wool."
ORIGIN = {
    "maker": "the side of a path, and a dog",
    "today": "a flora in a cell stays where it grew",
    "needs": "a flora with a seed ball that hooks on to a pilot who brushes past, and drops off a good way further on",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.67, -0.05, -0.74]) - U * (np.array([0.67, -0.05, -0.74]) @ U))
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


F0 = W.unit(G * 0.94 + U * 0.22 + S * 0.16)


def hook(w, c, d, r0, r1, dom, thick, step, turn, curl):
    """One arm of a burr, straight out along d and then over at the tip."""
    o = T.round_about(d, turn)
    pts = [c + d * r0, c + d * (r0 * 0.45 + r1 * 0.55), c + d * (r1 - curl * 0.9)]
    for m in range(1, 6):
        a = math.pi * 0.90 * m / 5
        pts.append(c + d * (r1 - curl * 0.9 + curl * math.sin(a)) + o * curl * (1 - math.cos(a)))
    pts = [p for p in W.resample(pts, step) if 432 < np.linalg.norm(p) < 1112]
    if len(pts) > 2:
        w.rod(pts, thick, thick * 0.8, step - 1, dom, taper=lambda t: 1 - 0.62 * t)


def build(w):
    leaf_, wool, burr = W.TEAMS
    n = 176
    w.part = "hooks"
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = W.GOLDEN * i
        d = S * math.cos(a) * math.sqrt(1 - z * z) + G * math.sin(a) * math.sqrt(1 - z * z) + U * z
        L = 890 + 60 * math.sin(5.1 * i)
        tip = d * L
        if not clear(tip, 250) or not clear(d * 700, 200) or d @ F0 > 0.93:
            continue
        hook(w, U * 0, d, 560, L, burr, 30, 38, 2.1 * i, 58)
    w.part = "scales"                                           # what the arms grow out of, a hundred little green shingles
    m = 210
    for i in range(m):
        z = 1 - 2 * (i + 0.5) / m
        a = W.GOLDEN * i + 1.1
        d = S * math.cos(a) * math.sqrt(1 - z * z) + G * math.sin(a) * math.sqrt(1 - z * z) + U * z
        v = W.unit(U - d * (U @ d) + 1e-3 * S)
        if d @ F0 > 0.66:
            continue                                            # and a way in
        w.plate(d * 545, W.unit(d + 0.22 * v), v, (66, 11, 92), leaf_)
    w.part = "jersey"                                           # what it has got hold of: a wall of knitting behind it
    bz = -700
    def knit(s, u):
        q = 60 * math.sin(s / 210) + 46 * math.cos(u / 170 + 0.6) + 330 * (math.hypot(s, u) / 900) ** 2
        return P(s, u, bz + q)
    dx, dy = 92, 74
    for i in range(-10, 11):
        for j in range(-6, 13):
            s, u = i * dx, j * dy
            c = knit(s, u)
            if not 560 < np.linalg.norm(c) < 1100 or u < -470 or not clear(c, 230):
                continue
            nrm = W.unit(np.cross(knit(s + 9, u) - knit(s - 9, u), knit(s, u + 9) - knit(s, u - 9)))
            nrm = nrm if nrm @ G > 0 else -nrm
            for e in (-1, 1):                                   # a stitch is a V
                a0, a1 = knit(s + e * 4, u - 32) + nrm * 6, knit(s + e * 38, u + 44) + nrm * 6
                along = W.unit(a1 - a0)
                w.plate((a0 + a1) / 2, nrm, along, (32, 17, 84), wool)
    w.part = "pulled"                                           # and the threads that it has pulled out
    for q in range(16):
        a = math.tau * q / 16
        r = 300 + 130 * math.sin(2.9 * q)
        c = knit(r * math.cos(a), 80 + r * math.sin(a))
        d = W.unit(c)
        pts = [c, c * 0.93 + T.round_about(d, q) * 70, d * 780 + T.round_about(d, q + 1) * 50, d * 850]
        w.rod([p for p in W.resample(pts, 34) if 500 < np.linalg.norm(p) < 1110], 13, 12, 33, wool)
    w.part = "stalk"                                            # the ones who are still waiting
    for q, (s, g, H, ls, lg) in enumerate(((-660, 150, 900, 120, 120), (690, 60, 980, -150, 170), (-560, 560, 480, 60, -40), (610, 560, 430, -40, -60))):
        b = P(s, land(s, g), g)
        e = b + U * H + S * ls + G * lg
        e = e * min(1, 960 / np.linalg.norm(e))
        line = W.resample([b, (b + e) / 2 - S * ls * 0.25, e], 40)
        if not clear(line[len(line) // 2], 280) or not clear(e, 300):
            continue
        w.rod([p for p in line if 620 < np.linalg.norm(p) < 1112], 30, 26, 39, leaf_, taper=lambda t: 1 - 0.4 * t)
        for m2 in range(4):
            c0 = line[int((0.40 + 0.19 * m2) * (len(line) - 1))]
            o = W.unit(S * math.cos(2.3 * m2 + q) + G * math.sin(2.3 * m2 + q) + 0.5 * U)
            c = c0 + o * (96 if m2 < 3 else 40)
            if not 690 < np.linalg.norm(c) < 1040 or not clear(c, 240):
                continue
            w.rod([c0, c0 + o * 34, c0 + o * 62], 17, 15, 31, leaf_)
            T.turned(w, c - U * 38, U, lambda t: (40 * math.sin(math.pi * (0.06 + 0.88 * t)) + 3, 76 * t), 9, 6, burr, thick=11)
            for h in range(26):
                z = 1 - 2 * (h + 0.5) / 26
                a = W.GOLDEN * h
                d = S * math.cos(a) * math.sqrt(1 - z * z) + G * math.sin(a) * math.sqrt(1 - z * z) + U * z
                w.rod([c + d * 50, c + d * 72, c + d * 94], 10, 10, 21, burr)
    w.part = "leaves"                                           # like a rhubarb that has given up
    for q in range(9):
        a = 0.3 + math.tau * q / 9
        s, g = 520 * math.cos(a), 520 * math.sin(a)
        b = P(s, land(s, g) + 18, g)
        d = W.unit(P(math.cos(a), 0.34, math.sin(a)))
        sd = W.unit(np.cross(U, d))
        L = 330 + 40 * math.sin(2 * q)
        def lf(v, t, d=d, sd=sd, b=b, L=L):
            wd = L * 0.40 * math.sin(math.pi * min(1, 0.16 + 0.84 * t)) ** 0.6
            return b + d * L * t + sd * wd * v + U * (46 * v * v - 120 * t * t + 14 * math.sin(9 * t + 4 * v))
        T.sheet(w, lf, np.linspace(-1, 1, 7), np.linspace(0, 1, 9), leaf_, thick=11,
                skip=lambda i, j, f=lf: not 560 < np.linalg.norm(f(-1 + (i + 0.5) / 3, (j + 0.5) / 8)) < 1112 or not clear(f(0, (j + 0.5) / 8), 230))
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 120 or foot @ G < -520):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 120 or p @ G < -520):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(170, 210, 1115).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(1085, 200, 330).tolist(), "target": P(0, 40, -60).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 560).tolist(), "target": P(0, 20, -40).tolist(), "fov": 120},
    "low": {"pos": P(-520, -240, 960).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Foam", "cytoplasm": ("Burr", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
