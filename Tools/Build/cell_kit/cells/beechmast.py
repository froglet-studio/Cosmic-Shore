"""A beech husk split four ways round the core, with its two nuts dropped and the whole floor copper.

The beeches do not do this every year. They talk it over first, and nobody knows how.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "beechmast"
SEED = 2237
NAME = "Nobody Knows How They Decide"
DESCRIPTION = "Most years there is nothing. Then there is a year when every beech for two hundred miles does it at once, and the floor is ankle deep, and the jays go slightly mad. Fly in between two of the four doors, round the core, down where the nuts were sitting back to back, and out past the bristles, which are softer than they look. There was no signal that anybody saw. It has been looked into. The beeches have been asked, and have said that it was just a feeling."
ORIGIN = {
    "maker": "every beech at once",
    "today": "each flora in a cell seeds when it happens to be ready",
    "needs": "a flora that holds back for many rounds, and then seeds everywhere in the same one",
}
U = W.unit(np.array([-0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.04, -0.71]) - U * (np.array([0.7, -0.04, -0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
    leaf_, silk, husk = W.TEAMS
    T_ = [0, 0.15, 0.4, 0.7, 0.88, 1.0]
    R_ = [90, 330, 560, 640, 730, 850]
    H_ = [-690, -600, -330, 120, 330, 430]
    W_ = [0.78, 0.76, 0.66, 0.46, 0.26, 0.04]
    base = 0.36
    def valve(q):
        a0 = base + math.tau * q / 4
        droop = (0, 60, -30, 40)[q]
        def f(x, t, out=0.0):
            a = a0 + x * np.interp(t, T_, W_)
            r = np.interp(t, T_, R_) + out - 34 * x * x * t
            return (S * math.cos(a) + G * math.sin(a)) * r + U * (np.interp(t, T_, H_) - droop * t ** 3)
        return f
    for q in range(4):
        f = valve(q)
        X, Tt = np.linspace(-1, 1, 15), np.linspace(0, 1, 27)
        w.part = "husk"
        T.sheet(w, f, X, Tt, husk, thick=13)
        w.part = "silk"                                         # they are lined, like a box for a watch
        T.sheet(w, lambda x, t: f(x, t, -34), np.linspace(-0.9, 0.9, 13), np.linspace(0.20, 0.94, 19), silk, thick=11)
        w.part = "bristles"                                     # and not lined on the outside at all
        for k in range(74):
            x, t = -0.86 + 1.72 * ((k * 0.7548777) % 1), 0.10 + 0.84 * ((k * 0.5698403) % 1)
            p = f(x, t, 14)
            o = W.unit(f(x, t, 60) - f(x, t, 0) - U * 24 * (1 - t) + U * 26 * t)
            c = W.unit(np.cross(o, U + 0.1 * S))
            L = 118 * (0.7 + 0.5 * ((k * 0.37) % 1))
            pts = [p + o * L * v + (U * 0.5 + c * math.sin(k)) * 46 * v * v for v in np.linspace(0.06, 1, 5)]
            if all(np.linalg.norm(y) < 1130 for y in pts):
                w.rod(pts, 19, 15, L / 3.4, leaf_ if k % 4 == 0 else husk, taper=lambda t: 1.1 - 0.75 * t)
    w.part = "stalk"
    pts = [U * -700, U * -770, P(-60, -840, -90), P(-200, land(-200, -330) + 50, -330), P(-330, land(-330, -620) + 50, -620)]
    T.stem(w, [p for p in W.resample(pts, 42) if np.linalg.norm(p) < 1120], lambda t: 74 - 22 * t, 13, 42, leaf_, thick=13)
    def nut(c, d, L, dom, edge):                                # three sides, and as sharp along the edges as a boat
        x = W.unit(np.cross(d, U + 0.2 * S))
        y = np.cross(d, x)
        n = 24
        def f(a, t):
            s = math.sin(math.pi * (0.10 + 0.88 * t)) ** 0.85 * L * 0.40
            r = s / max(0.56, math.cos(((a + math.pi / 3) % (math.tau / 3)) - math.pi / 3)) * 0.60
            return c + d * L * (t - 0.5) + (x * math.cos(a) + y * math.sin(a)) * r
        T.sheet(w, f, [math.tau * i / n for i in range(n + 1)], np.linspace(0, 1, 9), dom, thick=12)
        for k in range(3):
            a = math.pi / 3 + math.tau * k / 3
            w.rod([f(a, t) + (x * math.cos(a) + y * math.sin(a)) * 16 for t in np.linspace(0.08, 0.95, 9)], 20, 20, L / 9, edge)
        w.rod([c + d * (L * 0.5 + v) for v in (6, 34, 62)], 18, 15, 27, edge)
    w.part = "nuts"
    for s, g, dx, dz in ((560, 540, 0.8, 0.5), (-500, 600, -0.6, 0.75)):
        c = P(s, land(s, g) + 120, g)
        if np.linalg.norm(c) < 1010:
            nut(c, W.unit(P(dx, 0.22, dz)), 300, husk, silk)
    for k in range(13):
        a = 2.39996 * k + 0.4
        r = 480 + 250 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 46, r * math.sin(a))
        if np.linalg.norm(c) < 1080:
            nut(c, W.unit(P(math.cos(3 * k), 0.2, math.sin(3 * k))), 108, silk if k % 2 else husk, leaf_)
    w.part = "leaves"                                           # last year's, still on, as a young beech will keep them
    for k in range(34):
        a = 2.39996 * k
        r = 660 + 330 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 24, g)
        if np.linalg.norm(c) < 1100:
            d = W.unit(P(math.cos(5 * k), 0.12, math.sin(5 * k)))
            T.leaf(w, c, d, U, 176, 98, (silk, leaf_, husk)[(k // 2) % 3], fold=0.25, thick=10)
    w.part = "jay"                                              # burying them, and forgetting where
    c = P(-760, land(-760, 330) + 64, 330)
    d = W.unit(P(0.8, -0.05, 0.55))
    if np.linalg.norm(c) < 1080:
        T.turned(w, c - d * 90, W.unit(d + U * 0.22), lambda t: (56 * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.7, 190 * t), 12, 7, silk, thick=11)
        T.turned(w, c + d * 90 + U * 72, W.unit(d * 0.5 + U), lambda t: (40 * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.8, 86 * t), 10, 4, silk, thick=11)
        w.rod([c + d * v + U * (116 - 0.15 * v) for v in (134, 164, 194)], 17, 17, 28, husk)
        w.rod([c - d * v + U * (4 - 0.12 * v) for v in (92, 130, 168, 206)], 46, 12, 37, leaf_, normal=U)
        for z in (-1, 1):
            q = np.cross(U, d) * z
            for i in range(4):
                w.plate(c + q * 66 + U * (34 - 16 * i) - d * (24 * i), W.unit(q + U * 0.2), d, (22, 11, 118 - 12 * i), leaf_ if i % 2 else husk)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900 or foot @ G > 380):
            tree(w, foot, 980, 48, silk, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900 or p @ G > 380):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(330, 260, 1060).tolist(), "target": P(0, -40, 0).tolist(), "fov": 122},
    "between": {"pos": P(-860, 200, 680).tolist(), "target": P(0, -40, 0).tolist(), "fov": 118},
    "above": {"pos": P(330, 1050, 200).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "floor": {"pos": P(860, -260, 640).tolist(), "target": P(0, -100, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Chocolateworks", "cytoplasm": ("Acorn", "layers"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Time"), ("Hornet", "Charge"))]
HIVES = []
