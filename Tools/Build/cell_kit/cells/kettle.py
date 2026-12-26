"""An old kettle left in a wood, rusted through at the side, with the core in it coming to the boil.

Everybody knows what happens if you watch one. So nobody is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "kettle"
SEED = 2179
NAME = "Nobody Is Watching"
DESCRIPTION = "It was put on in the spring, and somebody was told not to look at it, and they have been very good. Fly in where the side has rusted through, round the core, up under the lid, which has begun to lift, and out along the spout with the steam. The mice have warmed the pot. The mice have had the pot warm since April. Any time now, they say, but they say it with their backs turned."
ORIGIN = {
    "maker": "a tinsmith, and a good many wet afternoons",
    "today": "a cell does the same whether or not it is looked at",
    "needs": "a dead flora that gets on with it only while no pilot is facing it",
}
U = W.unit(np.array([0.04, 0.99, 0.05]))
G = W.unit(np.array([0.69, -0.05, 0.72]) - U * (np.array([0.69, -0.05, 0.72]) @ U))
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
    leaf_, trim, tin = W.TEAMS
    n = 72
    A = [math.tau * i / n for i in range(n + 1)]
    pr = lambda t: (np.interp(t, [0, 0.07, 0.20, 0.45, 0.72, 0.9, 1], [560, 640, 690, 668, 590, 470, 400]), np.interp(t, [0, 0.07, 0.20, 0.45, 0.72, 0.9, 1], [-560, -540, -380, -40, 290, 440, 486]))
    skin = lambda a, t: (S * math.cos(a) + G * math.sin(a)) * pr(t)[0] + U * pr(t)[1]
    def rust(a, t):                                             # the hole, with an edge like a coast
        x, y = (((a - 1.42 + math.pi) % math.tau) - math.pi) / 0.80, (t - 0.43) / 0.31
        return math.hypot(x, y) < 1 + 0.10 * math.sin(5 * math.atan2(y, x)) + 0.07 * math.sin(9 * math.atan2(y, x) + 1)
    Tt = np.linspace(0, 1, 27)
    w.part = "kettle"
    T.sheet(w, skin, A, Tt, tin, skip=lambda i, j: rust((A[i] + A[i + 1]) / 2, (Tt[j] + Tt[j + 1]) / 2), thick=12)
    for r in (150, 260, 370, 480):
        w.ring(U * -566, U, r, 100, 12, int(r / 9), tin)
    w.part = "bands"
    for t, wd in ((0.07, 34), (0.99, 36)):
        w.ring(U * pr(t)[1], U, pr(t)[0] + 22, wd, 26, int(pr(t)[0] / 7.4), trim)
    w.part = "spout"                                            # up, over and out, with a lip on it
    pts = [P(620, -230, 0), P(770, -130, 0), P(840, 90, 0), P(880, 330, 0), P(970, 440, 0)]
    path = W.resample(pts, 42)
    T.stem(w, path, lambda t: 168 - 98 * t, 18, 42, tin, thick=12)
    e, d = path[-1], W.unit(path[-1] - path[-2])
    w.ring(e, d, 82, 26, 24, 13, trim)
    w.part = "steam"
    for k in range(3):
        pts = [P(950 - 70 * v + 60 * math.sin(4.5 * v + 2 * k), 500 + 330 * v, 70 * (k - 1) * (0.4 + v) + 40 * math.cos(4 * v + k)) for v in np.linspace(0, 1, 14)]
        w.rod([p for p in W.resample(pts, 36) if np.linalg.norm(p) < 1120], 40, 14, 36, leaf_, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * t))
    w.part = "handle"                                           # over the top, with a wooden grip
    arc = [P(560 * math.cos(a), 380 + 560 * math.sin(a), 0) for a in np.linspace(0.02, math.pi - 0.02, 40)]
    arc = W.resample(arc, 42)
    m = len(arc)
    T.stem(w, arc[:m // 3], lambda t: 34, 8, 42, trim, thick=12)
    T.stem(w, arc[2 * m // 3:], lambda t: 34, 8, 42, trim, thick=12)
    T.stem(w, arc[m // 3 - 1:2 * m // 3 + 1], lambda t: 44 + 18 * math.sin(math.pi * t), 11, 42, leaf_, thick=12)
    w.part = "lid"                                              # on the way up at one side
    o = W.unit(U + S * 0.30)
    x = W.unit(np.cross(o, G))
    c = U * 520
    prof = lambda t: (np.interp(t, [0, 0.5, 0.85, 1], [380, 270, 120, 44]), np.interp(t, [0, 0.5, 0.85, 1], [0, 74, 118, 126]))
    T.sheet(w, lambda a, t: c + o * prof(t)[1] + (x * math.cos(a) + G * math.sin(a)) * prof(t)[0], A[::2], np.linspace(0, 1, 10), tin, thick=12)
    w.ring(c - o * 6, o, 392, 28, 28, 56, trim)
    T.turned(w, c + o * 122, o, lambda t: (58 * math.sin(math.pi * (0.12 + 0.80 * t)), 104 * t), 12, 5, trim, thick=12)
    w.part = "fire"                                             # what is left of one, and it is enough
    for k in range(15):
        a = 2.39996 * k
        r = 560 + 70 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 40, g)
        T.turned(w, c - U * 40, W.unit(U + 0.4 * W.unit(P(math.sin(k), 0, math.cos(k)))), lambda t: ((46 + 5 * (k % 3)) * math.sin(math.pi * (0.12 + 0.76 * t)), 84 * t), 9, 4, trim, thick=12)
    for k in range(9):
        a = math.tau * k / 9 + 0.2
        d = S * math.cos(a) + G * math.sin(a)
        base = d * 330 + U * -800
        for h in (-1, 0, 1):
            w.rod([base + d * (34 * h) + U * v + np.cross(U, d) * 26 * math.sin(v / 46 + k + h) for v in (0, 38, 76, 114, 152)], 40, 13, 38, leaf_, normal=d, taper=lambda t: 1.1 - 0.9 * t)
    w.part = "cups"                                             # three, and a very small one
    for k in range(4):
        s, g = -480 + 108 * k, 500 + 26 * k
        z = 1.0 if k < 3 else 0.55
        c = P(s, land(s, g) + 22, g)
        if np.linalg.norm(c) > 1100:
            continue
        T.turned(w, c, U, lambda t: (np.interp(t, [0, 0.2, 1], [26, 38, 50]) * z, 86 * t * z), 12, 4, (trim, leaf_)[k % 2], thick=11)
        w.rod([c + S * (-54 - 30 * math.sin(v)) * z + U * (44 + 28 * math.cos(v)) * z for v in np.linspace(0.1, math.pi - 0.1, 6)], 14, 13, 20 * z, (trim, leaf_)[k % 2])
        w.ring(c - U * 8, U, 66 * z, 34 * z, 11, 14, tin)
    w.part = "mice"                                             # with their backs turned
    for k in range(3):
        s, g = 230 + 120 * k, 600 - 40 * abs(k - 1)
        c = P(s, land(s, g) + 14, g)
        if np.linalg.norm(c) > 1110:
            continue
        T.turned(w, c, U, lambda t: (44 * math.sin(math.pi * (0.16 + 0.76 * t)), 100 * t), 10, 5, trim, thick=11)
        T.turned(w, c + U * 104 + G * 2, W.unit(G + U * 0.2), lambda t: (31 * math.cos(1.4 * t), 62 * t), 9, 3, trim, thick=11)
        for z in (-1, 1):
            w.plate(c + U * 150 + S * z * 30 - G * 6, G, U, (34, 11, 36), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 360):
            tree(w, foot, 980, 48, trim, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(120, 260, 1090).tolist(), "target": P(60, 60, 0).tolist(), "fov": 122},
    "spout": {"pos": P(700, 330, 840).tolist(), "target": P(60, 0, 0).tolist(), "fov": 116},
    "lid": {"pos": P(-560, 900, 430).tolist(), "target": P(0, 60, 0).tolist(), "fov": 114},
    "behind": {"pos": P(-420, 240, -1000).tolist(), "target": P(60, 0, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Feast", "membrane": "Steam", "cytoplasm": ("Bubbles", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Ant", "Time"), ("Hornet", "Charge"))]
HIVES = []
