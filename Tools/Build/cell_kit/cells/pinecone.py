"""One pine cone, open, as big as a tower, with the core in it where the spine should be.

It opens when the air is dry and shuts when it is going to rain. It is hardly ever wrong.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "pinecone"
SEED = 2213
NAME = "Fine Until Thursday"
DESCRIPTION = "Eight rows one way and thirteen the other, and every scale of it a shelf you could land on. It is open, so it will be dry for a while. Fly in on the side where a squirrel has been at it, round the core, up the stair that goes round behind the scales, and out at the tip. The seeds are going, two from under each scale, on one wing apiece. When it hears rain it will shut, quite slowly and all at once, and it will not check who is in."
ORIGIN = {
    "maker": "a pine, two summers ago",
    "today": "a cell is as open on one day as on any other",
    "needs": "a dead flora that still moves, whose scales stand out when the cell is quiet and close when it fills",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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
    leaf_, tip_, wood = W.TEAMS
    n = 118
    lost = 0
    w.part = "scales"
    for k in range(n):
        t = (k + 0.5) / n
        u = -640 + 1270 * t
        a = W.GOLDEN * k
        o = S * math.cos(a) + G * math.sin(a)
        base = math.sqrt(max(452 ** 2 - u * u, 96 ** 2))
        lift = 0.42 + 0.78 * t                                  # flat at the bottom and steep at the top
        d = o * math.cos(lift) + U * math.sin(lift)
        L = 380 * np.interp(t, [0, 0.15, 0.42, 0.70, 1], [0.66, 1.0, 0.96, 0.66, 0.30])
        if o @ W.unit(P(0.18, 0, 1)) > 0.62 and abs(u + 90) < 300:  # the squirrel's side
            lost += 1
            stub = U * u + o * (base + 14)
            w.plate(stub + d * 26, W.unit(np.cross(d, np.cross(U, o))), d, (74, 26, 50), tip_)
            continue
        side = np.cross(U, o)
        up = np.cross(d, side)
        up = up if up @ U > 0 else -up
        wide = 132 * (0.62 + 0.38 * math.sin(math.pi * min(1, 0.25 + 0.6 * t)))
        f = lambda x, v: U * u + o * (base + 8) + d * L * v + side * wide * x * (0.50 + 0.62 * v) + up * (34 * v * v - 20 * x * x * v)
        T.sheet(w, f, np.linspace(-1, 1, 5), np.linspace(0, 1, max(4, int(L / 44)) + 1), wood, thick=13)
        for x in (-0.62, 0, 0.62):                              # the thick end, with a thorn on it
            w.plate(f(x, 1.0) + d * 20 + up * 4, d, side, (46 - 10 * abs(x), 30, wide * 0.62), tip_)
        w.plate(f(0, 1.0) + d * 48 + up * 10, up, d, (22, 18, 34), tip_)
        if k % 3 == 0:                                          # a seed that has not gone yet, on its wing
            c = f(0.4, 0.45) + up * 30
            w.plate(c, up, d, (30, 16, 40), leaf_)
            w.plate(c + d * 62, up, d, (44, 10, 70), leaf_)
    w.part = "crown"                                            # shut tight at the very end
    for k in range(13):
        a = W.GOLDEN * k
        o = S * math.cos(a) + G * math.sin(a)
        r = 26 + 13 * math.sqrt(k) * 2.2
        c = U * (760 - 9 * k) + o * r
        w.plate(c, W.unit(o + U * 0.5), W.unit(U - o * 0.25), (54, 22, 86), wood if k % 2 else tip_)
    w.part = "stalk"                                            # it is still on its twig, and the twig is on the ground
    pts = [U * -690, U * -760 + S * 60, P(260, land(260, -60) + 70, -60), P(520, land(520, -160) + 60, -160), P(760, land(760, -260) + 60, -260)]
    path = [p for p in W.resample(pts, 42) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: 78 - 30 * t, 13, 42, tip_, thick=13, furrow=0.1)
    for k in range(5):                                          # with five long needles to a bunch
        c = path[min(len(path) - 1, 5 + 3 * k)]
        for h in range(5):
            b = 0.5 * (h - 2)
            d = W.unit(U * 0.9 + S * math.sin(b) + G * (0.5 * math.cos(b) + 0.25 * (k % 3 - 1)))
            pts = [c + d * v - U * 0.0009 * v * v for v in np.linspace(50, 330, 8)]
            w.rod([p for p in pts if np.linalg.norm(p) < 1120], 15, 12, 40, leaf_)
    w.part = "seeds"                                            # off on the wind, turning
    for k in range(26):
        a = 0.7 + 0.21 * k
        r = 860 + 90 * math.sin(2.3 * k)
        c = P(r * math.cos(a), -260 + 34 * k + 50 * math.sin(3 * k), r * math.sin(a) * 0.9)
        if not 700 < np.linalg.norm(c) < 1110 or not clear(c, 360):
            continue
        d = W.unit(P(math.sin(2.7 * k), 0.35 * math.cos(k), math.cos(2.7 * k)))
        q = W.unit(U + 0.5 * np.cross(U, d))
        w.plate(c, q, d, (30, 20, 38), tip_)
        for i in range(3):
            w.plate(c + d * (44 + 38 * i) + np.cross(q, d) * 8 * i, q, d, (36 + 8 * i - 14 * (i == 2), 10, 36), leaf_)
    w.part = "crumbs"                                           # the squirrel is not a tidy eater
    for k in range(46):
        a = 2.39996 * k
        r = 330 * math.sqrt((k + 1) / 46)
        s, g = 80 + r * math.cos(a), 560 + 0.6 * r * math.sin(a)
        p = P(s, land(s, g) + 22, g)
        if np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(P(0.5 * math.sin(3 * k), 1, 0.5 * math.cos(2 * k))), W.unit(P(math.cos(5 * k), 0, math.sin(5 * k))), (40, 13, 58), wood if k % 3 else tip_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 360):
            tree(w, foot, 980, 48, tip_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800 or p @ G > 360):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, -60, 1120).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1010, -120, 430).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "above": {"pos": P(470, 960, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "below": {"pos": P(640, -430, 780).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Brambles", "cytoplasm": ("Treeline", "layers"), "sky": "Notyetthought"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Ant", "Time"), ("Hornet", "Charge"))]
HIVES = []
