"""An arum lily, one white sheet wrapped once round the core and turned back at the edge.

It has one petal, and strictly speaking the petal is a leaf.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "arumlily"
SEED = 2381
NAME = "One Sheet of Paper"
DESCRIPTION = "Take one sheet. Do not cut it, and do not fold it. Roll it round once, let the edge fall over, pull one corner out to a point, and stop, because it is finished, and there are painters who gave up their whole lives trying to say how. It grows in a ditch. Fly in over the low side, round the core and round again as the sheet goes round, up along the high back to the very tip, and off it. If you look for the place where it joins you will find that it does not."
ORIGIN = {
    "maker": "a ditch, showing off",
    "today": "a flora in a cell is made of many leaves",
    "needs": "a flora that is all one leaf, grown from a single edge that winds round as it goes",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.71, -0.02, 0.7]) - U * (np.array([0.71, -0.02, 0.7]) @ U))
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


AXIS = W.unit(U * 0.90 + G * 0.36)


def wrap(w, c, k, ax, front, sheet_, spike, na=84, nt=24, thick=11, inner=None):
    """An arum about c, k its size, standing along ax, its low side towards front."""
    y = W.unit(front - ax * (front @ ax))
    x = np.cross(y, ax)
    part = w.part
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    zz, rr = [-830, -700, -520, -300, 0, 300, 600, 950], [70, 130, 300, 480, 575, 610, 640, 660]
    a0, a1 = -0.62, math.tau + 0.62
    def f(a, t, lay=0.0):
        h = 0.5 - 0.5 * math.cos(a)                             # 0 at the low side, 1 at the back
        zr = 190 + 600 * h ** 1.3 + 130 * math.exp(-((a - math.pi) / 0.22) ** 2)
        z = -830 + (zr + 830) * t
        roll = max(0.0, (t - 0.72) / 0.28)
        r = np.interp(z, zz, rr) + 62 * (a - a0) / math.tau * min(1, 2 * t) + (290 - 90 * h) * roll ** 2 - lay
        z -= (150 - 90 * h) * roll ** 3
        return c + ((y * math.cos(a) + x * math.sin(a)) * r + ax * z) * k
    A = np.linspace(a0, a1, na + 1)
    w.part = part + " sheet"
    T.sheet(w, f, A, np.linspace(0, 1, nt), sheet_, thick=thick, skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, (j + 0.5) / (nt - 1))))
    if inner is not None:                                       # green at the bottom, as they are
        w.part = part + " throat"
        T.sheet(w, lambda a, t: f(a, 0.16 + 0.50 * t, 46), np.linspace(0, math.tau, na - 11), np.linspace(0, 1, nt // 2 + 1), inner, thick=thick, skip=lambda i, j: not ok(f(math.tau * (i + 0.5) / (na - 12), 0.16 + 0.5 * (j + 0.5) / (nt // 2), 46)))
    w.part = part + " spike"
    z0 = 440 if k == 1 else -300
    T.turned(w, c + ax * z0 * k, ax, lambda t: ((74 if k == 1 else 110) * k * math.sin(math.pi * (0.32 + 0.60 * t)) ** 0.7, (420 if k == 1 else 900) * k * t), 14 if k == 1 else 8, 11 if k == 1 else 8, spike, thick=12)
    w.part = part


def arrow(w, p, d, n, L, dom, rib):
    """An arrow-shaped leaf with its barbs behind."""
    sd = W.unit(np.cross(n, d))
    f = lambda u, t: p + d * L * (t - 0.26 * abs(u) ** 1.2 * (1 - t) ** 0.7) + sd * u * L * 0.42 * math.sin(math.pi * (0.40 + 0.58 * t)) ** 0.9 + n * (26 * abs(u) - 60 * t * t)
    m = max(6, int(L / 34))
    T.sheet(w, f, np.linspace(-1, 1, 8), np.linspace(0, 1, m), lambda i, j: rib if i == 3 else dom, thick=11,
            skip=lambda i, j: not 440 < np.linalg.norm(f(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / (m - 1))) < 1112)


def build(w):
    leaf_, spike, white = W.TEAMS
    w.part = "lily"
    wrap(w, U * 0, 1.0, AXIS, G, white, spike, inner=spike)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 820, -AXIS * 940, P(-30, land(-30, -330), -330)], 40) if np.linalg.norm(p) < 1115]
    T.stem(w, line, lambda t: 74, 10, 40, leaf_, thick=13)
    w.part = "others"
    for q, (s, g, u, k, a) in enumerate(((-720, -330, 330, 0.24, 0.5), (690, -420, 460, 0.22, -0.7), (-300, -720, 610, 0.19, 0.2), (360, -760, 700, 0.17, -0.3), (860, 120, 0, 0.18, -1.2), (-880, 160, -30, 0.17, 1.2))):
        c = P(s, u, g)
        ax = W.unit(U + 0.35 * G * math.cos(a) + 0.3 * S * math.sin(a))
        wrap(w, c, k, ax, G * math.cos(a) + S * math.sin(a), white, spike, na=26, nt=9, thick=11)
        e = c - ax * 830 * k
        b = P(s * 0.95, land(s * 0.95, g * 0.95), g * 0.95)
        w.rod([p for p in W.resample([e, e - ax * 60, (e + b) / 2 + S * 26 * math.sin(3 * q), b], 38) if 440 < np.linalg.norm(p) < 1112], 38, 36, 37, leaf_)
    w.part = "leaves"
    for q in range(17):
        a = 2.39996 * q + 0.9
        r = 430 + 430 * math.sqrt((q + 0.5) / 17)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g), g)
        H = 110 + 250 * ((q * 0.618) % 1)
        p = b + U * H
        if not 600 < np.linalg.norm(p) < 1020 or not clear(p, 380):
            continue
        d = W.unit(P(math.cos(a), 0.55, math.sin(a)))
        w.rod(W.resample([b, p - U * 6], 37), 28, 26, 36, leaf_)
        n = W.unit(U - d * (U @ d))
        arrow(w, p, d, n, 270, leaf_, spike)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 920 or foot @ G > 300):
            tree(w, foot, 980, 48, spike, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 920 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(190, 420, 1030).tolist(), "target": P(0, 80, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, 420, 480).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 980, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "low": {"pos": P(-560, -300, 920).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Parasols", "membrane": "Nolongertired", "cytoplasm": ("Drop", "layers"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Space"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Dragonfly", "Time"), ("Hornet", "Charge"))]
HIVES = []
