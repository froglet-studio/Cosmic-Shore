"""The largest flower there is, open on a forest floor, with the core in its bowl.

It has no leaves and no stem, and it is only here for the week.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "rafflesia"
SEED = 2267
NAME = "An Acquired Taste"
DESCRIPTION = "There is nothing here for years, and then a cabbage, and then one night this. It has no leaves. It has no stem. It has put everything it had into being enormous and spotted and smelling very strongly of old boots, and the flies think that it is wonderful. Fly in low over the five great lobes, over the rim, round the core, and down among the spikes in the bottom of the bowl. It will all be gone by Friday, so please be nice about it."
ORIGIN = {
    "maker": "a thread living inside somebody else's vine",
    "today": "every flora in a cell has a stem of its own",
    "needs": "a flora with no stem, that lives unseen in another plant and shows only as one flower",
}
U = W.unit(np.array([0.04, 0.99, 0.06]))
G = W.unit(np.array([0.71, -0.04, 0.7]) - U * (np.array([0.71, -0.04, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 910.0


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
    leaf_, spot, flesh = W.TEAMS
    o_ = lambda a: S * math.cos(a) + G * math.sin(a)
    n = 70
    A = [math.tau * i / n for i in range(n + 1)]
    spots = lambda i, j: spot if (i * 7 + j * 11) % 13 in (0, 1) and j % 3 else flesh
    w.part = "bowl"
    br = lambda t: np.interp(t, [0, 0.15, 0.4, 0.7, 0.88, 1], [130, 380, 575, 630, 620, 560])
    bu = lambda t: np.interp(t, [0, 0.15, 0.4, 0.7, 0.88, 1], [-600, -560, -370, -60, 90, 140])
    T.sheet(w, lambda a, t: o_(a) * br(t) + U * bu(t), A, np.linspace(0, 1, 20), spots, thick=14)
    w.ring(U * 148, U, 552, 40, 28, 66, spot)
    w.part = "lobes"                                            # five of them, as thick as mattresses
    for q in range(5):
        a0 = math.tau * q / 5 + math.pi / 2 + 0.628
        d, side = o_(a0), W.unit(np.cross(U, o_(a0)))
        def f(u, t):
            wide = 440 * math.sin(math.pi * (0.24 + 0.70 * t)) ** 0.62
            r = 600 + 470 * t - 70 * u * u * (1 - t)
            h = -130 + 90 * math.sin(math.pi * (0.10 + 0.72 * t)) + 50 * u * u - 60 * t * t + 16 * math.sin(5 * u + 9 * t + q)
            p = d * r + side * u * wide + U * h
            m = np.linalg.norm(p)
            return p * min(1.0, 1120 / m)
        warts = lambda i, j, q=q: spot if ((i * 5 + j * 8 + q) % 11 in (0, 1)) and 0 < i < 13 and j < 11 else flesh
        T.sheet(w, f, np.linspace(-1, 1, 15), np.linspace(0, 1, 13), warts, thick=16)
        T.sheet(w, lambda u, t: f(u, 1.0) + U * (-20 - 60 * t) - d * 30 * t, np.linspace(-0.96, 0.96, 13), [0, 1], spot, thick=13)
    w.part = "spikes"                                           # nobody knows what these are for
    for k in range(26):
        a = W.GOLDEN * k
        r = 330 * math.sqrt((k + 0.5) / 26)
        base = o_(a) * r - U * 545
        top = o_(a) * r * 1.12 - U * (math.sqrt(max(0, 470 ** 2 - (r * 1.12) ** 2)) if r < 400 else 260)
        if np.linalg.norm(top) > 440 and (top - base) @ U > 40:
            w.rod([base, (base + top) / 2, top], 28, 26, 34, spot, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "cabbages"                                         # next week's, shut
    for s, g, r in ((-640, 520, 150), (700, -430, 170), (-520, -640, 130), (120, 890, 84)):
        if math.hypot(s, g) > 900:
            continue
        c = P(s, land(s, g) - 10, g)
        for layer in range(5):
            a0 = 1.3 * layer
            rr = r * (1 - 0.10 * layer)
            f = lambda a, b: c + (o_(a0 + a) * math.cos(b) + U * (0.15 + math.sin(b))) * rr
            T.sheet(w, f, np.linspace(-1.15, 1.15, 9), np.linspace(-0.2, 1.25, 7), flesh if layer % 2 else spot, thick=12)
    w.part = "vine"                                             # who is paying for all this
    for k, (a, r) in enumerate(((0.9, 760), (2.6, 700), (4.4, 780))):
        pts = []
        for t in np.linspace(0, 1, 9):
            s, g = r * math.cos(a + 1.5 * t), r * math.sin(a + 1.5 * t)
            pts.append(P(s, land(s, g) + 40 + 70 * abs(math.sin(4 * t + k)), g))
        pts = [p for p in W.resample(pts, 42) if 430 < np.linalg.norm(p) < 1110]
        if len(pts) > 3:
            T.stem(w, pts, lambda t: 40 - 10 * t, 8, 42, leaf_, thick=12)
    w.part = "flies"                                            # they think it is wonderful
    for k in range(16):
        a = 2.39996 * k
        r = 560 + 260 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), 330 + 260 * ((k * 0.37) % 1), r * math.sin(a))
        if not clear(c, 260):
            continue
        d = W.unit(P(math.sin(3 * k), 0.3, math.cos(5 * k)))
        x = W.unit(np.cross(d, U))
        w.plate(c, U, d, (26, 24, 58), spot)
        for m in (-1, 1):
            w.plate(c + x * m * 42 - d * 14 + U * 16, W.unit(U + x * m * 0.4), W.unit(x * m - 0.5 * d), (24, 7, 58), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 330):
            tree(w, foot, 980, 48, spot, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 860, 700).tolist(), "target": P(0, -60, 0).tolist(), "fov": 122},
    "low": {"pos": P(90, 330, 1070).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "above": {"pos": P(200, 1080, 130).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "far side": {"pos": P(760, 700, -330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Shields", "membrane": "Toadstools", "cytoplasm": ("Sprig", "layers"), "sky": "Stagline"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Hornet", "Charge"), ("Wisp", "Charge"), ("Beetle", "Time"), ("TreeFrog", "Space"), ("Butterfly", "Time"))]
HIVES = []
