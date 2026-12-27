"""Half a papaya stood on its end, orange inside, with a long hollow full of black seeds all down it, and the core where the spoon goes.

The other half is behind you.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "papaya"
SEED = 3389
NAME = "Somebody Will Want a Lime"
DESCRIPTION = "Somebody has cut it in half, longways, and that is a good moment. Because from the outside it is nothing much, a papaya, it is a sort of green rugby ball. And then the knife goes through and it comes open and it is bright orange, right to the edge, like a door opening on a party. And down the middle there is a long hollow, and it is absolutely packed with black seeds. Hundreds. All wet. They look like caviar, they look like something that ought to have been declared at the airport. You are supposed to scoop them out. Nobody has ever got all of them. There is always one. And if you do bite it, it is pepper. It was sitting in there the whole time being pepper. Fly in over the orange, along the seeds, round the light, and over the top edge. Somebody will want a lime."
ORIGIN = {
    "maker": "a tree with no branches, a hot wet garden, and one stroke of a big knife",
    "today": "a flora keeps its seeds to itself",
    "needs": "a flora that is opened like a book, and has its seeds all down the middle page",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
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


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    H = 1880.0
    wide = lambda v: math.sin(math.pi * (0.075 + 0.86 * v ** 0.86)) ** 0.72                                 # a pear, neck uppermost
    y_ = lambda v: -900 + H * v
    def hull(a, v, R_, B):                                      # a from one edge round the back to the other
        return P(R_ * wide(v) * math.cos(a), y_(v), 60 - B * wide(v) * math.sin(a))
    def seat(p, far=446):
        return far < np.linalg.norm(p) < 1108 and clear(p, 190)
    A, V = np.linspace(0, math.pi, 27), np.linspace(0.0, 1, 34)
    w.part = "great skin"
    f = lambda a, v: hull(a, v, 850, 830)
    T.sheet(w, f, A, V, leaf_, thick=12, skip=lambda i, j: not seat(f(mid(A, i), mid(V, j))) or (i in (6, 7, 18, 19) and 9 < j < 24))
    w.part = "great hollow"                                     # the lining of it, where they sit
    B_, V2 = np.linspace(0, math.pi, 21), np.linspace(0.10, 0.90, 26)
    h_ = lambda a, v: hull(a, v, 590, 640)
    T.sheet(w, h_, B_, V2, subject, thick=12, skip=lambda i, j: not seat(h_(mid(B_, i), mid(V2, j))) or (i in (4, 5, 14, 15) and 6 < j < 19))
    w.part = "great flesh"                                      # the flat of the cut, right to the edge
    for z in (-1, 1):
        us, vs = np.linspace(0, 1, 6), np.linspace(0.005, 0.995, 46)
        inn = lambda v: 590 * wide(v) if 0.10 < v < 0.90 else 0.0
        g = lambda u, v: P(z * (inn(v) + (826 * wide(v) - inn(v)) * u), y_(v), 84)
        T.sheet(w, g, us, vs, subject, thick=14, skip=lambda i, j: not seat(g(mid(us, i), mid(vs, j))))
        w.part = "great rind"
        run = [P(z * 868 * wide(v), y_(v), 92) for v in np.linspace(0, 1, 90)]
        w.rod([p for p in W.resample(run, 40) if seat(p)], 34, 24, 38, leaf_, normal=G)
        w.part = "great flesh"
    w.part = "great seeds"                                      # there is always one
    for i in range(16):
        for j in range(26):
            a, v = math.pi * (i + 0.5 + 0.5 * (j % 2)) / 16.5, 0.12 + 0.76 * (j + 0.5) / 26
            p = hull(a, v, 545, 590)
            if (i + 2 * j) % 9 == 0 or not seat(p, 462):
                continue
            n_ = W.unit(-p + P(0, p @ U, 0))
            w.plate(p, n_, W.unit(U + 0.5 * T.round_about(U, i + 3 * j)), (50, 40, 56), second)
    w.part = "seeds"                                            # and the ones that got away
    for i in range(70):
        a, r = i * W.GOLDEN, 300 + 700 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 66, g_)
        if ok(p) and clear(p, 240):
            w.plate(p, W.unit(U + 0.4 * T.round_about(U, i)), T.round_about(U, 2 * i), (48, 38, 54), second)
    for q, (s, g_) in enumerate(((-640, 560), (650, 540), (-860, 80), (870, 60))):
        c = P(s, land(s, g_) + 150, g_)                         # the lime, in wedges
        if not clear(c, 300):
            continue
        o = W.unit(T.round_about(U, 1.4 * q + 0.4)); nn = W.unit(np.cross(o, U) + 0.35 * U)
        w.part = "lime"
        for k in range(9):
            b = math.pi * (k + 0.5) / 9
            e = o * math.cos(b) - W.unit(U - nn * (U @ nn)) * math.sin(b)
            w.plate(c + e * 128, nn, np.cross(nn, e), (30, 60, 44), leaf_)
            if k % 2 == 0:
                w.plate(c + e * 62, nn, e, (30, 24, 72), leaf_)
    w.part = "great leaves"                                     # seven fingers each, at the top of the tree
    for q in range(5):
        a = -math.pi / 2 + (q - 2) * 0.62
        c = P(900 * math.cos(a), 300 + 60 * math.cos(2 * q), 900 * math.sin(a) - 40)
        c = c * min(1, 985 / np.linalg.norm(c))
        o = W.unit(c - P(0, c @ U, 0))
        for z in range(7):
            b = (z - 3) * 0.62
            h = W.unit(np.cross(U, o) * math.sin(b) + U * math.cos(b) - o * 0.12)
            if ok(c + h * 60) and ok(c + h * 270):
                T.leaf(w, c + h * 40, h, W.unit(-o), 270 - 16 * abs(z - 3), 84, leaf_, fold=0.2, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great flesh", "great rind", "great seeds")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 40, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(820, 160, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-360, 860, 580).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -480, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Insideflower", "cytoplasm": ("Slicing", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "Heliconia", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Gecko", "Space"), ("Ant", "Mass"), ("Butterfly", "Charge"), ("TreeFrog", "Space"), ("Wisp", "Time"))]
HIVES = []
