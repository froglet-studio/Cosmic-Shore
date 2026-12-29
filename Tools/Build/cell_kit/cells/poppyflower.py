"""One field poppy just out, still creased, with the core for the seed head in the middle of it.

It was packed in a case the size of a bean. Nobody folded it. It was simply put in.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "poppyflower"
SEED = 2399
NAME = "Slept in Its Clothes"
DESCRIPTION = "It has been screwed up in a hairy little case since April, all four petals of it, not folded, just pushed in, and this morning the case fell off in two halves and it shook itself out, and anybody can see that it has slept in its clothes. By noon it will be smooth. By tomorrow it will be on the ground. Fly in over the silk, through the ring of dark stamens, round the core, and out where two petals do not quite meet. It has one day. It is not going to spend it on ironing."
ORIGIN = {
    "maker": "a field that somebody dug, a long time ago, for the wrong reason",
    "today": "a petal in a cell grows out flat, one prism after another",
    "needs": "a flora that comes out crumpled and smooths itself as the pilot watches",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


AXIS = W.unit(U * 0.74 + G * 0.67)


def poppy(w, c, k, ax, silk, dark, leaf_, nu=25, nt=17, thick=9, stamens=60, seed=0.0):
    """A poppy about c, k its size, opening along ax."""
    x = W.unit(np.cross(ax, G + 0.02 * S))
    y = np.cross(ax, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    part = w.part
    w.part = part + " silk"
    for q in range(4):
        a = math.tau * q / 4 + 0.78
        outer = q % 2
        o, s = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        def f(u, t):
            sp = 0.80 if outer else 0.70
            b = u * sp * (0.72 + 0.28 * t)
            r = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [230, 500, 740, 960, 1060]) * (1 - 0.26 * abs(u) ** 2.6 * t) - 34 * outer * (1 - t)
            z = np.interp(t, [0, 0.2, 0.5, 0.8, 1], [-450, -400, -230, 90, 390]) - 46 * outer
            crease = 44 * t * math.sin(11 * u + 5 * t + 2 * q + seed) + 36 * t * math.sin(17 * u - 9 * t + q) + 20 * t * math.sin(13 * t + 7 * u)
            return c + ((o * math.cos(b) + s * math.sin(b)) * r + ax * (z + crease)) * k
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), lambda i, j: dark if 0.12 * nt < j < 0.42 * nt and abs(-1 + 2 * (i + 0.5) / (nu - 1)) < 0.52 else silk, thick=thick,
                skip=lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))))
    if stamens:
        w.part = part + " stamens"
        for q in range(stamens):
            a = W.GOLDEN * q
            o = x * math.cos(a) + y * math.sin(a)
            r1 = 520 + 120 * ((q * 0.7549) % 1)
            z1 = 60 + 190 * ((q * 0.37) % 1)
            pts = [c + (o * r + ax * z) * k for r, z in ((330, -350), (460, -190), (r1, z1))]
            pts = [p for p in W.resample(pts, 38) if np.linalg.norm(p) > 440]
            if len(pts) > 2:
                w.rod(pts, 14, 13, 37, dark)
                w.plate(pts[-1] + W.unit(pts[-1] - pts[-2]) * 28, o, np.cross(ax, o), (34, 24, 52), leaf_)
    w.part = part


def build(w):
    leaf_, dark, silk = W.TEAMS
    w.part = "poppy"
    poppy(w, U * 0, 1.0, AXIS, silk, dark, leaf_)
    x = W.unit(np.cross(AXIS, G))
    y = np.cross(AXIS, x)
    w.part = "lid"                                              # the star on top of the seed head
    n = 24
    f = lambda a, t: AXIS * (455 - 26 * t * t + 14 * math.cos(12 * a) * t) + (x * math.cos(a) + y * math.sin(a)) * (30 + 250 * t * (1 + 0.10 * math.cos(12 * a)))
    T.sheet(w, f, [math.tau * i / 48 for i in range(49)], np.linspace(0, 1, 6), lambda i, j: dark if (i // 2) % 2 else leaf_, thick=13)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 480, -AXIS * 640, P(-30, -720, -480), P(-40, land(-40, -560), -560)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 38, 8, 38, leaf_, thick=12)
    hairs = lambda pts, r, m: [w.rod([p + q * (r + 10), p + q * (r + 44), p + q * (r + 76) - U * 8], 12, 11, 32, leaf_) for i, p in enumerate(pts) for q in [T.round_about(W.unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]), 2.4 * i)] if i % m == 0 and np.linalg.norm(p + q * (r + 80)) < 1112]
    hairs(line, 38, 1)
    w.part = "case"                                             # in two halves, on the moss
    for m in (-1, 1):
        c = P(330 * m + 60, land(330 * m + 60, 600) + 50, 600 + 60 * m)
        d = W.unit(P(0.8 * m, 0.1, 0.5))
        sd = W.unit(np.cross(U, d))
        g_ = lambda b, t: c + d * (230 * t - 115) + (sd * math.sin(b) - U * (math.cos(b) - 0.5)) * 88 * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.7
        T.sheet(w, g_, np.linspace(-1.5, 1.5, 9), np.linspace(0, 1, 9), leaf_, thick=12)
    w.part = "field"
    for q, (s, g, u, k, st) in enumerate(((-700, -330, 380, 0.22, 0), (690, -400, 460, 0.21, 0), (-300, -720, 640, 0.18, 0), (330, -760, 600, 0.17, 0), (-880, 100, 60, 0.17, 0), (880, 60, 90, 0.18, 0), (560, -200, 760, 0.0, 1), (-520, -160, 800, 0.0, 1), (0, -560, 860, 0.0, 1))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 1010:
            c = c * 1010 / np.linalg.norm(c)
        b = P(s * 0.95, land(s * 0.95, g * 0.95), g * 0.95)
        if st == 0:
            ax = W.unit(U + 0.6 * G + 0.3 * S * math.sin(2 * q))
            poppy(w, c, k, ax, silk, dark, leaf_, nu=8, nt=8, thick=10, stamens=0, seed=q)
            T.turned(w, c - ax * 60 * k, ax, lambda t: (np.interp(t, [0, 0.3, 0.8, 0.82, 1], [120, 190, 210, 260, 200]) * k, 420 * k * t), 10, 6, leaf_, thick=11)
            e = c - ax * 470 * k
            pts = [e, e - ax * 40 - U * 30, (e + b) / 2 + S * 30 * math.sin(q), b]
        else:                                                   # still in its case, looking at the ground
            T.turned(w, c, -U, lambda t: (74 * math.sin(math.pi * (0.08 + 0.86 * t)) ** 0.8, 190 * t), 12, 9, lambda i, j: silk if i == 3 else leaf_, thick=11)
            pts = [c + U * 10, c + U * 70 - G * 20, c + U * 60 - G * 80, c - U * 60 - G * 105, b - G * 60]
        pts = [p for p in W.resample(pts, 38) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 22, 20, 37, leaf_)
        hairs(pts, 11, 2)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 280):
            tree(w, foot, 980, 48, dark, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 280):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(330, 470, 980).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1010, 430, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 960, 430).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "below": {"pos": P(-420, -560, 860).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Popcorncart", "membrane": "Insideflower", "cytoplasm": ("Butterfly", "layers"), "sky": "Hebroughtflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
