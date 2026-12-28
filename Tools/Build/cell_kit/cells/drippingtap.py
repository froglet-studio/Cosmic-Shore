"""A brass tap in the side of an old tree, a bucket under it, and the core for the drip.

It has been about to fall for a very long time.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "drippingtap"
SEED = 1867
NAME = "Somebody Ought to See to It"
DESCRIPTION = "There was a house, and then there was a tree in the house, and then there was only the tree, and the tree had kept the tap. It drips. You would not call it urgent. Fly along the pipe and down past the handle, round the core, which is the next drop, and out of the bucket where a stave has gone. A person was sent for in the spring of 1904."
ORIGIN = {
    "maker": "a plumber, and then an oak, who had never got on",
    "today": "the core hangs in the middle of a cell because nothing pulls it",
    "needs": "a dead flora of pipe, that lets one crystal go at a time, and always looks as if it will be soon",
}
U = W.unit(np.array([-0.04, 0.99, 0.09]))
G = W.unit(np.array([0.73, 0.09, 0.68]) - U * (np.array([0.73, 0.09, 0.68]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 905.0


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
    leaf_, wood_, brass = W.TEAMS
    w.part = "trunk"                                            # the tree that has the pipe in it
    line = [P(60 * math.sin(0.004 * u), u, -905 + 0.10 * abs(u)) for u in np.linspace(-690, 690, 17)]
    line = [p for p in line if np.linalg.norm(p) < 1090]
    T.stem(w, line, lambda t: 215 + 60 * (1 - t) ** 3, 19, 70, wood_, thick=15, furrow=0.10)
    w.part = "tap"
    y = 640
    pipe = W.resample([P(0, y, -690), P(0, y, -500), P(0, y, -260), P(0, y, -90), P(0, y - 22, -18), P(0, y - 74, 0), P(0, 505, 0)], 40)
    def bore(t):                                                # swells where the valve is, flares at the lip
        g = pipe[min(len(pipe) - 1, int(t * (len(pipe) - 1)))] @ G
        return 66 + 58 * math.exp(-((g + 420) / 95) ** 2) + 22 * max(0, t - 0.90) / 0.10
    T.stem(w, pipe, bore, 14, 40, brass, thick=14)
    for g, r, k_ in ((-690, 150, 22), (-566, 104, 16), (-262, 92, 15)):
        w.ring(P(0, y, g), G, r, 34, 26, k_, brass)
    w.ring(P(0, 508, 0), U, 104, 28, 24, 16, brass)
    w.part = "handle"
    T.turned(w, P(0, y + 96, -420), U, lambda t: (92 - 34 * t, 78 * t), 13, 2, brass, thick=15)
    T.turned(w, P(0, y + 176, -420), U, lambda t: (34, 92 * t), 9, 2, brass, thick=14)
    c = P(0, y + 284, -420)
    for k in range(4):
        o = T.round_about(U, math.tau * k / 4 + 0.5)
        T.stem(w, [c + o * v for v in np.linspace(34, 190, 6)], lambda t: 22 + 16 * t ** 2, 8, 34, brass, thick=13)
        T.turned(w, c + o * 192, o, lambda t: (40 * math.cos(1.4 * t), 30 * math.sin(1.4 * t)), 9, 3, brass, thick=13)
    T.turned(w, c + U * 26, U, lambda t: (50 * math.cos(1.35 * t), 22 * math.sin(1.35 * t)), 12, 3, leaf_, thick=15)
    w.part = "drip"                                             # the neck of the drop, drawn out from the lip
    for k in range(14):
        a = math.tau * k / 14
        o = P(math.cos(a), 0, math.sin(a))
        pts = [o * r + U * u for r, u in ((78, 500), (62, 484), (66, 466), (104, 446), (158, 418))]
        w.rod(pts, 12, 12, 24, leaf_)
    w.part = "bucket"
    n, m = 40, 6
    top, low = -430, -885
    f = lambda t: 645 - 165 * t
    gone = (11, 12, 13)                                         # a stave has rotted through at the front
    T.sheet(w, lambda t, a: P(f(t) * math.cos(a), top + (low - top) * t, f(t) * math.sin(a)), np.linspace(0, 1, m + 1), np.linspace(0, math.tau, n + 1), wood_, thick=17, skip=lambda i, j: j in gone or (j == 27 and i < 3))
    for t in (0.10, 0.80):
        for k in range(50):
            a = math.tau * (k + 0.5) / 50
            if not 1.70 < a < 2.22:
                w.plate(P((f(t) + 24) * math.cos(a), top + (low - top) * t, (f(t) + 24) * math.sin(a)), P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (44, 16, math.tau * (f(t) + 24) / 50 * 0.95), brass)
    for z in (-1, 1):
        T.turned(w, P(z * 668, top - 40, 0), S * z, lambda t: (46 - 10 * t, 40 * t), 10, 2, brass, thick=14)
    T.stem(w, [P(716 * math.cos(a), top - 40 - 0 * a + 90 * math.sin(a), 716 * math.sin(a) * -1) for a in np.linspace(0.04, math.pi - 0.04, 34)], lambda t: 15, 6, 54, brass, thick=12)
    w.part = "water"                                            # with the last drop still going out across it
    for r, h in ((110, 26), (190, 10), (280, 16), (370, 4), (460, 8), (540, 0)):
        k_ = max(10, int(math.tau * r / 48))
        for k in range(k_):
            o = T.round_about(U, math.tau * (k + 0.5) / k_)
            w.plate(o * r + U * (-640 + h), W.unit(U + o * 0.35 * (1 if h > 9 else -1)), np.cross(U, o), (40, 12, math.tau * r / k_ * 0.93), leaf_)
    w.part = "leak"                                             # out through the gap, and off into the ferns
    for q in range(5):
        a = 1.80 + 0.07 * q
        pts = [P(math.cos(a) * r, u, math.sin(a) * r) for r, u in ((500, -650), (590, -668), (650, -735), (690, -820), (740, -858), (800, -835))]
        pts = [p for p in pts if np.linalg.norm(p) < 1168]
        w.rod(W.resample(pts, 34), 28, 12, 31, leaf_)
    # and a good damp corner it has made
    w.part = "marigolds"
    for k in range(15):
        a = 0.35 + 2.45 * k / 14 + 0.1 * math.sin(3 * k)
        r = 800 + 60 * math.sin(2.3 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        if not clear(p + U * 100, 250) or np.linalg.norm(p) > 1140:
            continue
        up = W.unit(U - P(s, 0, g) / 2400)
        h = 100 + 40 * math.sin(4 * k)
        w.rod([p + up * v for v in np.linspace(6, h, 4)], 14, 14, h * 0.26, leaf_)
        for q in range(5):
            o = T.round_about(up, 1.2566 * q + k)
            T.leaf(w, p + up * h + o * 12, W.unit(o + up * 0.45), up, 54, 42, brass, fold=0.2, thick=12)
        for q in range(3):
            o = T.round_about(up, 2.1 * q + k)
            T.leaf(w, p + up * h * 0.3 + o * 10, W.unit(o + up * 0.3), up, 92, 78, leaf_, fold=0.2, thick=12)
    w.part = "ivy"
    for z in (-1, 1):
        path = [P(z * (150 + 60 * math.sin(5 * t)), -560 + 1160 * t, -700 - 0.0 * t - 20) for t in np.linspace(0, 1, 28)]
        path = [p for p in path if np.linalg.norm(p) < 1120]
        w.rod(path, 17, 17, 42, leaf_)
        for i, p in enumerate(path[1:-1]):
            h = W.unit(S * (1 if i % 2 else -1) + U * 0.4)
            T.leaf(w, p + h * 12 + G * 12, h, G, 88, 74, leaf_, fold=0.25, thick=12)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        foot = P(1000 * math.cos(a), 0, 1000 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)) and not (abs(foot @ S) < 420 and foot @ G < 0):
            fir(w, foot, 600 + 130 * math.sin(2 * q), 140, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 480, 0.4, 520)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(690, 230, 850).tolist(), "target": P(0, 90, -60).tolist(), "fov": 114},
    "tap": {"pos": P(-930, 540, 160).tolist(), "target": P(0, 230, -140).tolist(), "fov": 110},
    "leak": {"pos": P(-330, -440, 960).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "above": {"pos": P(430, 900, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Giantskitchen", "cytoplasm": ("Bailing", "layers"), "sky": "Culvert"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Dragonfly", "Charge"))]
HIVES = []
