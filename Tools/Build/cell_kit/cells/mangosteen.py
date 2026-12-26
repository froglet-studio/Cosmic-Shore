"""A mangosteen with the top half of its shell lifted off, white segments in a thick purple bowl, the core among them.

The queen wanted one very much. They do not travel.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "mangosteen"
SEED = 2593
NAME = "They Do Not Travel"
DESCRIPTION = "They say that a queen on the other side of the world offered a hundred pounds to anybody who would bring her one of these that was still good to eat, and that nobody ever did. So here it is, where it lives. The shell is as thick as a wall and as purple as a bishop, and it has been twisted round once and the top lifted off, and in the bowl there is a ring of fat white pieces, soft as snow, and one of them is always bigger than the rest. If you want to know how many before you open it, look underneath and count the petals. Fly in under the lid, between two of the pieces, round the core, and out over the wall."
ORIGIN = {
    "maker": "a very hot afternoon under a very slow tree",
    "today": "the things in a cell can be counted only by going in",
    "needs": "a flora fruit that has a mark on the outside for every chamber that it has inside",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([-0.7, 0.05, -0.71]) - U * (np.array([-0.7, 0.05, -0.71]) @ U))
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


RX = W.unit(U * 0.93 + G * 0.36)
RS = S
RG = W.unit(np.cross(RS, RX))
RG = RG if RG @ G > 0 else -RG
SEVEN = 7


def cap(w, c, ax, x, y, k, b0, b1, na, nb, rind, flesh, lip=True, r=770.0, t0=0.80, thick=12):
    """Half a thick shell about ax from the angle b0 to b1, an outer skin, an inner one, and the cut edge between."""
    ok = lambda p: 430 < np.linalg.norm(p) < 1116
    f = lambda a, b, s=1.0: c + (ax * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)) * r * s * k
    A = [math.tau * i / na for i in range(na + 1)]
    B = np.linspace(b0, b1, nb)
    part = w.part
    w.part = part + " rind"
    T.sheet(w, f, A, B, rind, thick=thick, skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2)) or not clear(f(A[i], B[j]), 150))
    w.part = part + " inside"
    g = lambda a, b: f(a, b, t0)
    T.sheet(w, g, A[::1], B, flesh, thick=thick, skip=lambda i, j: not ok(g((A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2)))
    if lip:
        w.part = part + " edge"
        e = b1 if abs(b1 - math.pi / 2) < abs(b0 - math.pi / 2) else b0
        h = lambda a, t: f(a, e, t0 + 0.035 + (1 - t0 - 0.07) * t)
        T.sheet(w, h, A, np.linspace(0, 1, 3), flesh, thick=thick, skip=lambda i, j: not ok(h((A[i] + A[i + 1]) / 2, 0.5)))
    w.part = part


def build(w):
    leaf_, rind, white = W.TEAMS
    w.part = "bowl"
    cap(w, U * 0, RX, RS, RG, 1.0, 1.50, math.pi - 0.04, 54, 17, rind, leaf_)
    w.part = "pieces"                                           # one of them is always bigger than the rest
    wide = [1.0] * SEVEN
    wide[1] = 1.55
    tot = sum(wide)
    a = 0.35
    for q in range(SEVEN):
        half = math.pi * wide[q] / tot * 0.80
        mid = a + math.pi * wide[q] / tot
        a += math.tau * wide[q] / tot
        def seg(u, t, mid=mid, half=half):                      # a fat orange segment that leans on the core
            b = 0.62 + 1.92 * t
            v = math.sin(u)
            aa = mid + half * v
            r = 446 + 142 * (0.5 + 0.5 * math.cos(u)) * math.sin(math.pi * (0.05 + 0.9 * t)) ** 0.5
            return (RX * math.cos(b) + (RS * math.cos(aa) + RG * math.sin(aa)) * math.sin(b)) * r
        n = 9 if wide[q] == 1 else 13
        T.sheet(w, seg, np.linspace(-math.pi / 2, math.pi / 2, n), np.linspace(0, 1, 13), white, thick=13)
    w.part = "lid"                                              # lifted, and held up to one side, as a waiter would
    lc = RX * 500 - G * 330 - S * 190
    lx = W.unit(U * 0.72 - G * 0.62 - S * 0.30)
    l1 = W.unit(np.cross(lx, G))
    cap(w, lc, lx, l1, np.cross(lx, l1), 0.72, 0.05, 1.44, 40, 10, rind, leaf_, thick=11)
    w.part = "leaves on top"                                    # four stiff green ones, like a bow tie
    tp = lc + lx * 770 * 0.72
    for q in range(4):
        o = l1 * math.cos(math.tau * q / 4 + 0.4) + np.cross(lx, l1) * math.sin(math.tau * q / 4 + 0.4)
        T.leaf(w, tp + lx * 26 + o * 30, W.unit(o + 0.12 * lx), lx, 230, 180, leaf_, fold=0.16, thick=11)
    pts = [p for p in W.resample([tp + lx * 24, tp + lx * 90, tp + lx * 170 + S * 40], 30) if np.linalg.norm(p) < 1108]
    if len(pts) > 1:
        w.rod(pts, 40, 36, 29, leaf_)
    w.part = "count"                                            # look underneath
    un = -RX
    for q in range(SEVEN):
        aa = math.tau * q / SEVEN
        o = RS * math.cos(aa) + RG * math.sin(aa)
        base = un * 800
        T.leaf(w, base + o * 40, W.unit(o + 0.05 * un), un, 170, 120, white, fold=0.1, thick=12)
    w.part = "whole ones"
    for q, (s, g, k) in enumerate(((-600, 420, 0.17), (640, 330, 0.19), (-790, -20, 0.16), (380, 690, 0.12), (790, -160, 0.16))):
        c = P(s, land(s, g) + 790 * k, g)
        if not clear(c, 300):
            continue
        cap(w, c, U, S, G, k, 0.05, math.pi - 0.05, 16, 9, rind, rind, lip=False, t0=0.90, thick=11)
        for m in range(4):
            o = S * math.cos(math.tau * m / 4 + q) + G * math.sin(math.tau * m / 4 + q)
            T.leaf(w, c + U * (800 * k) + o * 8, W.unit(o + 0.2 * U), U, 340 * k, 230 * k, leaf_, fold=0.16, thick=11)
    w.part = "fallen leaves"                                    # thick, and shiny, and they take a year to go
    for q in range(26):
        a = 2.39996 * q
        r = 400 + 440 * math.sqrt((q + 0.5) / 26)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 26, g)
        if clear(c, 260) and np.linalg.norm(c) < 1080:
            d = W.unit(P(math.cos(5 * q), 0.16, math.sin(5 * q)))
            T.leaf(w, c, d, U, 170, 74, leaf_ if q % 3 else white, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, rind, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-190, 640, 910).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "low": {"pos": P(360, -430, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "side": {"pos": P(1080, 280, 220).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "front": {"pos": P(330, 240, 1060).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Husk", "membrane": "Swirl", "cytoplasm": ("Spoon", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
