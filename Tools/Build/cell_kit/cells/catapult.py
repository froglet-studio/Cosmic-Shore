"""A boy's catapult stuck in the ground in a wood, pulled right back, with the core in the pouch.

There is a greenhouse in front of it, with one pane out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "catapult"
SEED = 1931
NAME = "It Was Like That Already"
DESCRIPTION = "It has been pulled back as far as it goes, and whoever was holding it has heard somebody coming and has gone. Fly in over the pouch, round the core, along the rubber and out between the prongs, which is what everybody is afraid of. Then look at the greenhouse. There is one pane out. That was a bird, or the wind, or it was like that already."
ORIGIN = {
    "maker": "a boy, a hazel bush, and an old bicycle tyre",
    "today": "the core of a cell is the one thing in it that cannot be moved",
    "needs": "a dead flora of stretched rubber, that trembles more the longer a pilot stays inside it",
}
U = W.unit(np.array([0.05, 0.99, 0.06]))
G = W.unit(np.array([0.7, -0.08, 0.71]) - U * (np.array([0.7, -0.08, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 830.0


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
    leaf_, hide, wood_ = W.TEAMS
    w.part = "fork"                                             # a natural Y of hazel, whittled at the grip
    Z = -520.0
    knot = P(0, -430, Z)
    T.stem(w, W.resample([P(0, -960, Z + 40), P(0, -800, Z + 26), P(0, -620, Z + 6), knot], 48), lambda t: 122 - 22 * math.sin(math.pi * t) + 14 * t, 15, 48, wood_, thick=15, furrow=0.09)
    tips = []
    for z in (-1, 1):
        path = W.resample([knot - U * 30, P(z * 200, -330, Z), P(z * 400, -140, Z), P(z * 505, 140, Z), P(z * 520, 400, Z), P(z * 510, 610, Z)], 48)
        T.stem(w, path, lambda t: 100 - 28 * t, 13, 48, wood_, thick=15, furrow=0.09)
        T.turned(w, path[-1], W.unit(path[-1] - path[-2]), lambda t: (72 * math.cos(1.45 * t), 34 * math.sin(1.45 * t)), 13, 3, wood_, thick=14)
        tips.append(P(z * 514, 500, Z))
        for u in (445, 482, 519, 556):                          # string, wound round and round where it is tied on
            w.ring(P(z * 516, u, Z), W.unit(U + S * 0.06), 92, 32, 24, 20, leaf_)
    for k in range(7):                                          # string on the grip
        w.ring(P(0, -770 + 38 * k, Z + 20 - 2 * k), W.unit(U + S * 0.05), 128, 32, 24, 27, leaf_)
    for j, s in enumerate((-1, 1)):                             # two letters cut in the bark, and something between
        w.rod([knot + P(-60, 40 + 60 * v, 104 + 10) for v in (-1, 0, 1)] if s < 0 else [knot + P(60 + 26 * math.cos(v), 40 + 60 * math.sin(v), 114) for v in np.linspace(-1.4, 1.4, 6)], 15, 15, 30, hide)
    w.part = "rubber"                                           # two flat strips a side, thinner in the middle
    hold = lambda z: P(z * 452, 0, 150)
    for z in (-1, 1):
        a, b = tips[0 if z < 0 else 1] + G * 98, hold(z)
        d = b - a
        L = np.linalg.norm(d)
        e = d / L
        x = W.unit(np.cross(e, S))
        k_ = int(L / 34)
        for i in range(k_):
            t = (i + 0.5) / k_
            wide = 46 * (1 - 0.40 * math.sin(math.pi * t))
            for q in (-1, 1):
                w.plate(a + d * t + x * q * wide / 2 + S * z * 24, S, e, (wide * 0.93, 17, L / k_ * 0.93), hide)
        T.stem(w, [a - G * 190 + U * 10 * z, a - G * 210 + U * 60], lambda t: 20, 6, 30, hide, thick=11)
    w.part = "pouch"                                            # leather, off the tongue of a shoe
    us, vs = np.linspace(-1, 1, 15), np.linspace(-1, 1, 22)
    def pouch(u, v):
        a = v * 1.36
        r = 474
        h = u * 285 * (1 - 0.52 * abs(v) ** 2.2)
        return P(math.sin(a) * r, 0, math.cos(a) * r) * math.sqrt(max(0.05, 1 - (h / 640) ** 2)) + U * h
    T.sheet(w, pouch, us, vs, lambda i, j: hide, skip=lambda i, j: abs(us[i] + 1 / 14) < 0.30 and 9 <= j <= 11, thick=14)
    for z in (-1, 1):
        for k in range(20):                                     # stitched round the edge
            v = -0.94 + 1.88 * k / 19
            p = pouch(0.90 * z, v)
            w.plate(p + W.unit(p) * 22, W.unit(p), W.unit(pouch(0.90 * z, v + 0.03) - pouch(0.90 * z, v - 0.03)), (13, 14, 40), leaf_)
        for k in range(3):                                      # and tied to the rubber
            w.ring(hold(z) + W.unit(P(-z * 0.1, 0.55, -0.75)) * (34 + 32 * k) + S * z * 24, W.unit(P(0, 0.6, -0.8)), 50, 26, 22, 12, leaf_)
    # the greenhouse, or that end of it
    w.part = "greenhouse"
    GZ = -905.0
    X_, LO, EA, RI = 560, -560, 130, 480
    roof = lambda s: EA + (RI - EA) * (1 - abs(s) / X_)
    for i in range(9):
        s = X_ * (i / 4 - 1)
        top = roof(s)
        w.rod([p for p in (P(s, u, GZ) for u in np.linspace(LO, top, 20)) if np.linalg.norm(p) < 1150], 24, 24, (top - LO) / 20 * 0.95, leaf_)
    for u in (LO, LO + 230, LO + 460, EA):
        w.rod([p for p in (P(s, u + 8, GZ + 16) for s in np.linspace(-X_, X_, 23)) if np.linalg.norm(p) < 1150], 24, 24, 48, leaf_)
    for z in (-1, 1):
        w.rod([p for p in (P(z * X_ * (1 - t), EA + (RI - EA) * t, GZ + 20) for t in np.linspace(0, 1, 15)) if np.linalg.norm(p) < 1150], 34, 28, 46, leaf_)
    for i in range(8):                                          # the panes, all but one
        s = X_ * ((i + 0.5) / 4 - 1)
        for j in range(3):
            u = LO + 230 * (j + 0.5)
            if (i, j) == (4, 2):
                for q in range(9):                              # and what is left of that
                    o = T.round_about(G, math.tau * q / 9 + 0.2)
                    p = P(s, u, GZ) + P((o @ S) * 52, (o @ U) * 92, 0)
                    w.plate(p, G, W.unit(-o), (30, 10, 46), hide)
                continue
            for h in (-1, 1):
                for l in (-1, 1):
                    p = P(s + 30 * h, u + 52 * l, GZ)
                    if np.linalg.norm(p) < 1150:
                        w.plate(p, G, U, (55, 9, 94), hide)
    w.part = "flowerpots"
    for k in range(5):
        c = P(-420 + 210 * k, land(-420 + 210 * k, -760) + 6, -760 + 24 * math.sin(3 * k))
        if abs(c @ S) < 150:
            continue
        T.turned(w, c, U if k != 3 else W.unit(U * 0.3 + S), lambda t: (46 + 24 * t + 8 * (t > 0.8), 116 * t), 12, 4, wood_, thick=13)
        for q in range(5):
            o = T.round_about(U, 1.257 * q + k)
            if k != 3:
                T.leaf(w, c + U * 116 + o * 12, W.unit(o * 0.7 + U), U, 110, 56, leaf_, thick=12)
    w.part = "stones"                                           # a good pile, chosen for roundness
    for k in range(11):
        a = 2.4 * k
        r = 46 * math.sqrt(k)
        s, g = 560 + r * math.cos(a), 420 + r * math.sin(a)
        c = P(s, land(s, g) + 40 + (46 if k < 3 else 0), g)
        T.turned(w, c - U * 30, W.unit(U + 0.3 * T.round_about(U, k)), lambda t: (40 * math.sin(math.pi * (0.12 + 0.76 * t)), 58 * t), 9, 4, wood_ if k % 2 else hide, thick=12)
    w.part = "trees"
    for q in range(13):
        a = math.tau * q / 13 + 0.24
        foot = P(980 * math.cos(a), 0, 980 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (abs(foot @ S) < 640 and foot @ G < 0):
            tree(w, foot, 980, 50, wood_, leaf_, q, n=18, L=190)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and g > -400 and math.hypot(s - 560, g - 420) > 330:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-1060, 170, -20).tolist(), "target": P(0, 20, -130).tolist(), "fov": 114},
    "pouch": {"pos": P(520, 330, 940).tolist(), "target": P(0, 0, -60).tolist(), "fov": 116},
    "aim": {"pos": P(0, 470, 990).tolist(), "target": P(0, 0, -200).tolist(), "fov": 112},
    "front": {"pos": P(560, 200, -800).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Fireengine", "membrane": "Itwaslikethat", "cytoplasm": ("Bolt", "layers"), "sky": "Joeys"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
