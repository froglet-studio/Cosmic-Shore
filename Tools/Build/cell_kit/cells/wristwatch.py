"""A wristwatch that came off in a wood, with the strap still done up round a wrist that is not there.

It has stopped. It is right twice a day, and very smug about it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "wristwatch"
SEED = 1753
NAME = "Ten to Two"
DESCRIPTION = "Somebody reached into a bramble for the last blackberry, and has been late ever since. The glass has gone. Fly in between the hands, which have stopped looking pleased, and round the core inside the strap, then out past the buckle and along the stitching. It still winds, if you can find something big enough to turn the knob."
ORIGIN = {
    "maker": "a very small factory in a very clean valley",
    "today": "every form in a cell lives on the time of its own element",
    "needs": "a dead flora that holds the hour at which it was dropped, and a living one that does not care",
}
U = W.unit(np.array([0.1, 0.97, -0.2]))
G = W.unit(np.array([0.7, 0.07, 0.7]) - U * (np.array([0.7, 0.07, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 800.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


CASE = 430.0


def strap(t):
    """The strap's line in the plane of the wrist: from the lugs over the watch (0), round the back, to those under it (1)."""
    a = 0.86 + (math.tau - 1.72) * t
    r = 575 + 55 * math.sin(math.pi * t) ** 2
    return U * r * math.sin(a) * 1.02 + G * r * math.cos(a)


def build(w):
    green, hide, steel = W.TEAMS
    x_, y_ = S, U
    o_ = lambda a: S * math.sin(a) + U * math.cos(a)            # as a clock counts
    def ring(r, g, wide, deep, m, dom, lean=0.0):
        for k in range(m):
            o = o_(math.tau * (k + 0.5) / m)
            w.plate(o * r + G * g, W.unit(G + o * lean), np.cross(G, o), (wide, deep, math.tau * r / m * 0.95), dom(k) if callable(dom) else dom)
    w.part = "case"
    for g in (468, 522, 576):
        for k in range(48):
            o = o_(math.tau * (k + 0.5) / 48)
            w.plate(o * (CASE + 16 * (g == 522)) + G * g, o, np.cross(G, o), (52, 34, math.tau * CASE / 48 * 0.95), steel)
    ring(CASE - 14, 616, 52, 24, 48, steel, 0.5)
    ring(CASE - 56, 600, 26, 18, 44, hide)
    w.part = "dial"                                             # the outer part of it, which is all the light has left
    for r, m in ((352, 60),):
        for k in range(m):
            o = o_(math.tau * k / m)
            w.plate(o * r + G * 560, G, o, (13, 14, 44 if k % 5 else 20), hide)
    for k in range(12):
        o = o_(math.tau * k / 12)
        L = 104 if k % 3 == 0 else 66
        for z in ((-1, 1) if k == 0 else (0,)):
            w.plate(o * (326 - L / 2) + np.cross(G, o) * 22 * z + G * 566, G, o, (26, 22, L), steel)
    ring(306, 552, 17, 12, 40, green)
    w.part = "hands"
    for a, L, wd in ((math.tau * 50 / 60, 330, 30), (math.tau * (1.0 + 50 / 60) / 12, 230, 44)):
        o = o_(a)
        for i in range(8):
            t = (i + 0.5) / 8
            w.plate(o * (L * t) + G * (604 if wd == 30 else 586), G, o, (wd * (1.15 - 0.75 * t), 16, L / 8 * 0.95), steel)
        w.plate(o * -46 + G * (604 if wd == 30 else 586), G, o, (wd, 16, 60), steel)
    a = math.tau * 33 / 60
    w.rod([o_(a) * t + G * 622 for t in np.linspace(-90, 340, 11)], 10, 10, 40, hide)
    T.turned(w, G * 600, G, lambda t: (36 - 10 * t, 46 * t), 12, 2, steel, thick=13)
    w.part = "crown"
    c = S * (CASE + 24) + G * 522
    T.turned(w, c, S, lambda t: (34, 40 * t), 9, 1, steel, thick=13)
    T.turned(w, c + S * 40, S, lambda t: (74, 84 * t), 22, 2, steel, thick=16)
    for k in range(22):
        o = T.round_about(S, math.tau * k / 22)
        w.plate(c + S * 82 + o * 88, o, S, (12, 15, 74), hide)
    w.part = "lugs"
    for z in (-1, 1):
        for s in (-1, 1):
            p, q = P(s * 205, z * 390, 520), P(s * 205, z * 505, 390)
            w.rod([p + (q - p) * t + (U * z + G) * 22 * math.sin(math.pi * t) for t in np.linspace(0, 1, 5)], 56, 50, 46, steel)
    w.part = "strap"
    n = 46
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a, b = strap(t0), strap(t1)
        d = W.unit(b - a)
        nn = W.unit(np.cross(S, d))
        nn = nn if nn @ (a + b) > 0 else -nn
        wd = 330 - 70 * math.sin(math.pi * (t0 + t1) / 2)
        holes = 0.60 < t0 < 0.80 and i % 2
        for k in range(6):
            s = wd * ((k + 0.5) / 6 - 0.5)
            if holes and k in (2, 3):
                continue
            w.plate((a + b) / 2 + S * s, nn, d, (wd / 6 * 0.94, 24, np.linalg.norm(b - a) * 0.95), hide)
        for z in (-1, 1):                                       # stitched down both edges
            w.plate((a + b) / 2 + S * z * (wd / 2 - 24) + nn * 22, nn, d, (11, 12, np.linalg.norm(b - a) * 0.55), green)
    w.part = "buckle"
    p, d = strap(0.47), W.unit(strap(0.48) - strap(0.46))
    nn = W.unit(p - S * (p @ S))
    for z in (-1, 1):
        w.rod([p + nn * 44 + S * z * 176 + d * v for v in np.linspace(-90, 90, 5)], 36, 30, 43, steel)
        w.rod([p + nn * 44 + d * z * 98 + S * v for v in np.linspace(-190, 190, 8)], 36, 30, 52, steel)
    w.rod([p + nn * 66 + d * v for v in np.linspace(-90, 96, 5)], 22, 20, 44, steel)
    for t in (0.55, 0.60):                                      # two keepers, and the end of the strap through them
        q = strap(t)
        k_ = W.unit(q)
        for i in range(6):
            w.plate(q + k_ * 54 + S * 330 * ((i + 0.5) / 6 - 0.5), k_, S, (44, 18, 52), hide)
    end = [strap(t) + W.unit(strap(t)) * 40 for t in np.linspace(0.49, 0.66, 9)]
    for a, b in zip(end, end[1:]):
        for k in range(4):
            w.plate((a + b) / 2 + S * 236 * ((k + 0.5) / 4 - 0.5), W.unit(a + b), W.unit(b - a), (54, 14, np.linalg.norm(b - a) * 0.94), hide)
    # the bramble it was lost in, and the last blackberry
    w.part = "bramble"
    for q in range(13):
        a0 = math.tau * q / 13 + 0.2
        f = lambda t: P(math.cos(a0 + 0.9 * t), 0, math.sin(a0 + 0.9 * t)) * (840 + 90 * math.sin(math.pi * t + q)) + U * (-780 + (520 + 260 * math.sin(2 * q)) * math.sin(math.pi * t))
        path = [v for v in (f(t) for t in np.linspace(0, 1, 24)) if np.linalg.norm(v) < 1130 and clear(v, 290)]
        if len(path) < 5:
            continue
        w.rod(path, 27, 24, 50, green)
        for k, v in enumerate(path[1:]):
            o = T.round_about(W.unit(v), 2.4 * k)
            w.plate(v + o * 32, np.cross(o, W.unit(v)), o, (13, 12, 46), hide)
            if k % 2:
                for z in (-1, 0, 1):
                    h = W.unit(-o + np.cross(W.unit(v), o) * 0.9 * z)
                    T.leaf(w, v - o * 14, h, W.unit(v), 84, 54, green, fold=0.3, thick=11)
    w.part = "berries"
    for k in range(9):
        d = W.unit(P(math.cos(0.7 * k + 2.6), 0.10 + 0.25 * math.sin(2 * k), math.sin(0.7 * k + 2.6)))
        c = d * (880 + 40 * math.sin(k))
        if not clear(c, 420):
            continue
        R = 62 if k == 4 else 40
        for j in range(20):
            z = 1 - 2 * (j + 0.5) / 20
            o = W.unit(P(math.sqrt(1 - z * z) * math.cos(j * W.GOLDEN), z * 1.15, math.sqrt(1 - z * z) * math.sin(j * W.GOLDEN)))
            w.plate(c + o * R, o, T.round_about(o, j), (R * 0.56, R * 0.4, R * 0.56), hide if k % 2 == 0 else steel)
        for j in range(5):
            h = W.unit(T.round_about(U, math.tau * j / 5) + U * 0.4)
            T.leaf(w, c + U * R * 1.25, h, U, 50, 26, green, thick=11)
        w.rod([c + U * (R * 1.3 + v) for v in (0, 40, 80)], 12, 12, 38, green)
    w.part = "ground"
    floor(w, green, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 60 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, green)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(430, 230, 1030).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "strap": {"pos": P(1080, 200, 130).tolist(), "target": P(0, 0, 0).tolist(), "fov": 110},
    "buckle": {"pos": P(-430, 330, -980).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "under": {"pos": P(-560, -520, 820).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Armillary", "membrane": "Orbits", "cytoplasm": ("Leaf", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Gecko", "Time"))]
HIVES = []
