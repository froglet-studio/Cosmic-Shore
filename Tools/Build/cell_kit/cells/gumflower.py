"""A eucalyptus flower with its cap just off, and the core in the cup among the stamens.

It has no petals. It had a lid, and behind the lid it had all this.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "gumflower"
SEED = 2239
NAME = "Hats Off"
DESCRIPTION = "It was a small green nut with a pointed lid on, and it did not look like much. This morning it pushed, and the lid went up in the air, and out came several hundred of these, all at once, and they have not stopped bouncing. Fly in under the lid while it is still going up, round the core, down inside the cup where the honey is, and out between the threads. There are no petals. It thought about petals, and then thought that this would be more of a surprise."
ORIGIN = {
    "maker": "a gum tree, after rain",
    "today": "a flora in a cell comes out a prism at a time",
    "needs": "a flora that keeps its whole flower folded under one lid, and lets it all out in a single moment",
}
U = W.unit(np.array([0.03, 0.99, 0.05]))
G = W.unit(np.array([0.72, -0.04, 0.69]) - U * (np.array([0.72, -0.04, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 920.0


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
    leaf_, thread, cup = W.TEAMS
    n = 72
    A = [math.tau * i / n for i in range(n + 1)]
    o_ = lambda a: S * math.cos(a) + G * math.sin(a)
    cr = lambda u: np.interp(u, [-800, -730, -620, -450, -280, -120, -40], [70, 120, 300, 480, 570, 600, 590])
    w.part = "cup"
    Us = np.linspace(-790, -40, 20)
    T.sheet(w, lambda a, u: o_(a) * cr(u) * (1 + 0.03 * math.cos(8 * a)) + U * u, A, Us, cup, thick=13)
    T.sheet(w, lambda a, u: o_(a) * (cr(u) - 40) + U * u, A[::2], np.linspace(-260, -50, 5), leaf_, thick=11)
    w.ring(U * -22, U, 606, 52, 26, 72, leaf_)                  # the scar where the lid came away
    w.part = "stamens"
    m = 168
    for k in range(m):
        a = W.GOLDEN * k
        row = k % 3
        L = 600 + 130 * math.sin(3.1 * k) * 0.6 + 60 * row
        fl = 0.42 + 0.30 * row + 0.10 * math.sin(5 * k)         # the outer ones lie furthest over
        pts = []
        for t in np.linspace(0.03, 1, 12):
            b = 1.25 - fl * 1.35 * t ** 1.3
            r = 560 + 14 * row + L * t * math.cos(1.45 - 0.75 * fl * t)
            u = -10 + L * t * math.sin(1.45 - 0.75 * fl * t) - 90 * fl * t ** 3
            pts.append(o_(a + 0.10 * math.sin(k) * t) * r + U * u)
        pts = [p for p in pts if np.linalg.norm(p) < 1120]
        if len(pts) < 4 or not all(clear(p, 270) for p in pts):
            continue
        w.rod(pts, 15, 13, 44, thread)
        e, d = pts[-1], W.unit(pts[-1] - pts[-2])
        if np.linalg.norm(e) < 1090:                            # and a gold crumb on the end of every one
            w.plate(e + d * 20, d, np.cross(d, U), (30, 24, 34), leaf_ if k % 2 else cup)
    w.part = "style"
    w.rod([o_(2.5) * 470 + U * v for v in np.arange(40, 420, 40)], 24, 22, 38, cup)
    w.part = "lid"                                              # it went up with a small pop
    c = P(-170, 760, -60)
    d = W.unit(P(-0.42, 1, 0.10))
    x = W.unit(np.cross(d, G))
    y = np.cross(d, x)
    pr = lambda t: (np.interp(t, [0, 0.12, 0.4, 0.75, 1], [270, 262, 196, 84, 16]), 330 * t)
    T.sheet(w, lambda a, t: c + d * pr(t)[1] + (x * math.cos(a) + y * math.sin(a)) * pr(t)[0], A[::2], np.linspace(0, 1, 9), cup, thick=13)
    w.ring(c - d * 12, d, 276, 30, 24, 40, leaf_)
    w.part = "twig"
    pts = [U * -800, U * -850 + S * -70, P(-330, land(-330, -240) + 80, -240), P(-620, land(-620, -430) + 90, -430)]
    T.stem(w, [p for p in W.resample(pts, 42) if np.linalg.norm(p) < 1120], lambda t: 62 - 16 * t, 12, 42, cup, thick=13)
    w.part = "sickles"                                          # the leaves hang edge-on, to keep out of the sun
    for k in range(15):
        a = 2.39996 * k + 0.5
        r = 730 + 200 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), 330 - 520 * ((k * 0.7548777) % 1), r * math.sin(a))
        if np.linalg.norm(c) > 1060 or not clear(c, 420) or c @ G > 420:
            continue
        side = W.unit(np.cross(U, o_(a)))
        f = lambda x, t: c - U * 300 * t + side * (110 * math.sin(math.pi * t * 0.8) + x * 46 * math.sin(math.pi * (0.06 + 0.90 * t)) ** 0.8)
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 9), leaf_, thick=11)
    w.part = "buds"                                             # and these are still thinking about it
    for k in range(7):
        s, g = -620 + 40 * k + 70 * math.sin(3 * k), -300 - 80 * k
        s, g = (430 + 60 * (k % 3), 430 + 70 * (k // 3)) if k < 5 else (-560 + 90 * (k - 5), 470)
        c = P(s, land(s, g) + 30, g)
        if np.linalg.norm(c) > 1080:
            continue
        ax = W.unit(P(0.4 * math.sin(3 * k), 1, 0.4 * math.cos(2 * k)))
        T.turned(w, c, ax, lambda t: (np.interp(t, [0, 0.35, 0.60, 0.61, 1], [14, 50, 60, 52, 6]), 190 * t), 12, 7, lambda i, j: cup if j < 4 else leaf_, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 380):
            tree(w, foot, 980, 48, cup, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 380):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(220, 370, 1060).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "low": {"pos": P(-880, -180, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "above": {"pos": P(560, 920, 330).tolist(), "target": P(0, 40, 0).tolist(), "fov": 116},
    "far side": {"pos": P(420, 300, -1000).tolist(), "target": P(0, 40, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Sunheads", "membrane": "Insideflower", "cytoplasm": ("Pappus", "layers"), "sky": "Hebroughtflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
