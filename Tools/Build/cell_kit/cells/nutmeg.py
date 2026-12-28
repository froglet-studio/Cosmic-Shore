"""A nutmeg fruit split open on the branch, with the core for its nut and red mace laced over it.

Two spices, one wrapped round the other, inside something that looks like an apricot.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "nutmeg"
SEED = 2281
NAME = "Just a Little on Top"
DESCRIPTION = "From outside it is an apricot, and not a very interesting one. Then it splits, all by itself, and there in the middle is something wrapped up in red lace, as if for a party. People once fought a war over this, and swapped a whole island for a bigger one so as not to have to share. Fly in where it has split, along the inside of the skin, round the core between the laces, and out by the other half. You only ever need a little."
ORIGIN = {
    "maker": "one very small island, for a very long time",
    "today": "the core of a cell is bare",
    "needs": "a flora that laces itself over the core, close enough to touch it, and lets a pilot see through",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.71, -0.03, 0.7]) - U * (np.array([0.71, -0.03, 0.7]) @ U))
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



def half(w, c, k, m, x, y, z, turn, skin_, flesh, na, nb, hollow=0.80, thick=8):
    """One half of a split fruit, hinged down its back. m the side it is on, z the way it opens."""
    R = 625.0 * k
    ct, st = math.cos(turn), math.sin(turn)
    def put(p):                                                 # p is (across, up, forward) in the shut fruit
        a, b, f = p[0], p[1], p[2] + R
        return c + x * m * (a * ct + f * st) + y * b + z * (f * ct - a * st - R)
    def f_(q, s, r):
        # q runs round the seam, s from the seam out to the cheek
        neck = 1 + 0.10 * max(0.0, math.cos(q)) ** 6
        return put((R * r * math.sin(s), R * r * neck * 1.04 * math.cos(q) * math.cos(s), R * r * math.sin(q) * math.cos(s)))
    Q = np.linspace(0, math.tau, na + 1)
    part = w.part
    w.part = part + " skin"
    T.sheet(w, lambda q, s: f_(q, s, 1.0), Q, np.linspace(0.0, 1.45, nb), skin_, thick=thick)
    w.part = part + " flesh"
    T.sheet(w, lambda q, s: f_(q, s, hollow), Q, np.linspace(0.03, 1.40, nb - 2), flesh, thick=thick)
    T.sheet(w, lambda q, t: f_(q, 0.0, hollow + 0.02 + (0.96 - hollow) * t), Q, np.linspace(0, 1, 3), flesh, thick=thick)
    w.part = part


def build(w):
    leaf_, flesh, mace = W.TEAMS
    dirn = lambda a, b: (S * math.cos(a) + G * math.sin(a)) * math.cos(b) + U * math.sin(b)
    w.part = "mace"                                             # laced on, and never the same twice
    for k in range(11):
        a0 = math.tau * k / 11
        def f(u, t, a0=a0, k=k):
            b = 1.36 - 2.55 * t
            wide = 0.115 + 0.055 * math.sin(7 * t + 2 * k)
            a = a0 + 0.20 * math.sin(5.2 * t + 1.9 * k) + 0.10 * math.sin(11 * t + k) + u * wide / max(0.30, math.cos(b))
            return dirn(a, b) * (458 + 12 * math.sin(6 * t + k))
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 34), mace, thick=26)
    for k in range(26):                                         # and tied across, here and there
        b = 1.0 - 2.0 * ((k * 0.618) % 1)
        a = 2.39996 * k
        pts = [dirn(a + 0.42 * t / max(0.4, math.cos(b)), b + 0.26 * t * (1 if k % 2 else -1)) * 484 for t in np.linspace(0, 1, 7)]
        w.rod(pts, 30, 24, 34, mace, normal=W.unit(pts[3]))
    w.part = "fruit"
    for m in (-1, 1):
        half(w, U * 0, 1.0, m, S, U, G, 0.66, leaf_, flesh, 60, 13)
    w.part = "stalk"
    pts = [U * 672 - G * 560, U * 800 - G * 540, P(-90, 930, -470), P(-430, 960, -300), P(-800, 700, -300)]
    T.stem(w, [p for p in W.resample(pts, 40) if 430 < np.linalg.norm(p) < 1115], lambda t: 40 + 16 * t, 9, 40, flesh, thick=13)
    w.part = "others"                                           # shut, half shut, and not telling
    for q, (s, u, g, k, turn) in enumerate(((-640, 400, -470, 0.24, 0.26), (600, 560, -480, 0.22, 0.0), (330, 850, -430, 0.18, 0.40), (-330, 700, -700, 0.20, 0.0))):
        c = P(s, u, g)
        z = W.unit(-c + 700 * G)
        y = W.unit(U - z * (U @ z))
        x = np.cross(y, z)
        for m in (-1, 1):
            half(w, c, k, m, x, y, z, turn, leaf_, flesh, 18, 5, hollow=0.74, thick=11)
        if turn:
            T.turned(w, c - y * 78 * k * 4, y, lambda t: (300 * k * math.sin(math.pi * (0.06 + 0.88 * t)), 620 * k * t), 12, 7, mace, thick=11)
        w.rod([p for p in W.resample([c + y * 660 * k, c + y * 800 * k + U * 30, W.unit(c + U * 330) * 1090], 34) if 430 < np.linalg.norm(p) < 1115], 22, 20, 33, flesh)
    w.part = "leaves"
    for k in range(26):
        a = 2.39996 * k
        r = 430 + 520 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), 900 - 330 * ((k * 0.37) % 1), r * math.sin(a) - 120)
        if not 740 < np.linalg.norm(c) < 1040 or not clear(c, 400) or c @ G > 160:
            continue
        d = W.unit(P(math.cos(a), -0.5, math.sin(a)))
        T.leaf(w, c, d, W.unit(U + 0.3 * P(math.cos(a), 0, math.sin(a))), 230, 96, leaf_, fold=0.22, thick=11)
    w.part = "dropped"
    for k in range(7):                                          # nuts on the ground, still dressed
        a = 2.39996 * k + 1.2
        r = 330 + 300 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a) + 160
        c = P(s, land(s, g) + 56, g)
        if not 660 < np.linalg.norm(c) < 1060:
            continue
        d = W.unit(P(math.cos(3 * k), 0.15, math.sin(3 * k)))
        T.turned(w, c - d * 76, d, lambda t: (54 * math.sin(math.pi * (0.07 + 0.86 * t)), 152 * t), 12, 7, lambda i, j: mace if i % 3 else flesh, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 880 or foot @ G > 330):
            tree(w, foot, 980, 48, flesh, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 880 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 180, 1110).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "low": {"pos": P(-560, -330, 880).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "above": {"pos": P(330, 830, 660).tolist(), "target": P(0, 10, 0).tolist(), "fov": 116},
    "side": {"pos": P(660, 330, 900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Winepress", "membrane": "Insidethefridge", "cytoplasm": ("Acorn", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Gecko", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
