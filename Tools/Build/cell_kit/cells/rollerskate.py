"""One roller skate at the bottom of a hill in a wood, with the core where the foot goes.

The other one went on.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "rollerskate"
SEED = 2113
NAME = "The Other One Went On"
DESCRIPTION = "There is a hill up behind here, and it is steeper than it looks from the top. This one stopped. Fly in over the tongue, round the core, down to where the toes go, and out between the laces, or go underneath, where all four of the wheels are still turning. They have been turning for some time. The other skate has not been found, but there have been postcards."
ORIGIN = {
    "maker": "a cobbler and a man who had some wheels",
    "today": "nothing dead in a cell goes anywhere",
    "needs": "a dead flora on four wheels, that rolls away from the last pilot who touched it",
}
U = W.unit(np.array([-0.04, 0.99, 0.06]))
G = W.unit(np.array([0.7, -0.04, 0.71]) - U * (np.array([0.7, -0.04, 0.71]) @ U))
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
    leaf_, trim, boot = W.TEAMS
    # the boot stands side-on, its toe toward +S. Each ring of it is an oval, from the sole up round the ankle to the top.
    ang = [math.tau * i / 40 for i in range(41)]
    SOLE = -500.0
    def ring(u):                                                # middle, half length, half width at height u
        s0 = np.interp(u, [SOLE, -330, -120, 90, 330, 620], [150, 140, 60, 0, 0, -10])
        a = np.interp(u, [SOLE, -330, -120, 90, 330, 620], [690, 690, 590, 500, 486, 520])
        b = np.interp(u, [SOLE, -330, -120, 90, 330, 620], [330, 400, 455, 476, 470, 500])
        return s0, a, b
    def skin(a, u):
        s0, h, b = ring(u)
        c, s = math.cos(a), math.sin(a)
        return P(s0 + h * abs(c) ** 0.86 * (1 if c > 0 else -1), u, b * abs(s) ** 0.86 * (1 if s > 0 else -1))
    us = np.linspace(SOLE, 620, 26)
    w.part = "boot"
    gap = lambda i, j: (i < 2 or i > 37) and j > 11              # open down the front, for the laces
    star = lambda p: math.hypot(p @ S + 40, p @ U - 210) < 0
    T.sheet(w, skin, ang, us, lambda i, j: trim if j < 2 or j > 23 or 17 <= i <= 22 and j < 13 else boot, skip=gap, thick=12)
    w.part = "tongue"                                           # hanging out, as they do
    T.sheet(w, lambda x, t: P(np.interp(t, [0, 0.5, 0.8, 1], [560, 560, 640, 800]), np.interp(t, [0, 0.5, 0.8, 1], [40, 420, 700, 770]), 150 * x), np.linspace(-1, 1, 8), np.linspace(0, 1, 20), leaf_, thick=11)
    w.part = "laces"
    for k in range(6):
        u = 20 + 104 * k
        s0, h, b = ring(u)
        for z in (-1, 1):
            a, c = P(s0 + h - 40, u, 190 * z), P(s0 + h - 40, u + 92, -190 * z)
            w.rod([a + (c - a) * v + S * (74 + 28 * math.sin(math.pi * v) + 16 * z) for v in np.linspace(0, 1, 11)], 24, 16, 36, trim)
    for z in (-1, 1):                                           # a bow, and the ends
        c = P(640, 650, 0)
        loop = [c + G * z * 150 * math.sin(v) * 1.0 + U * (-60 + 60 * math.cos(2 * v)) + S * (60 + 60 * math.sin(v)) for v in np.linspace(0, math.pi, 12)]
        w.rod(W.resample(loop, 32), 22, 15, 30, trim)
        w.rod([c + S * (90 + v * 0.35) + G * z * (30 + v * 0.7) - U * v for v in np.linspace(20, 260, 8)], 22, 15, 32, trim)
    w.part = "star"                                             # everyone had one on the side
    for z in (-1, 1):
        for k in range(5):
            a = math.tau * k / 5 + math.pi / 2
            for r, wd in ((52, 58), (100, 42), (146, 24)):
                p = P(-20 + r * math.cos(a), 170 + r * math.sin(a), z * 530)
                w.plate(p, G, S * math.cos(a) + U * math.sin(a), (wd, 13, 43), leaf_)
        T.turned(w, P(-20, 170, z * 522), G * z, lambda t: (30 * math.cos(1.45 * t), 12 * t), 10, 2, leaf_, thick=11)
    w.part = "sole"
    for i in range(27):
        for j in range(11):
            s, g = -540 + 52 * i, 60 * (j - 5)
            if ((s - 150) / 690) ** 4 + (g / 330) ** 4 < 1:
                w.plate(P(s, SOLE - 26, g), U, S, (54, 13, 48), trim)
    w.part = "wheels"                                           # four, and still going round
    for s in (-330, 560):
        w.rod([P(s, -650, g) for g in np.linspace(-330, 330, 16)], 30, 30, 42, trim)
        for i in range(4):
            w.plate(P(s, -560 - 22 * i, 0), G, S, (21, 150 - 20 * i, 150 - 24 * i), trim)
        for z in (-1, 1):
            T.turned(w, P(s, -650, z * 236), G * z, lambda t: (np.interp(t, [0, 0.12, 0.88, 1], [136, 165, 165, 136]), 150 * t), 22, 4, boot, thick=13)
            for r, dom in ((122, leaf_), (80, trim), (34, leaf_)):
                w.ring(P(s, -650, z * 392), G, r, 30, 13, max(4, int(r / 5.4)), dom)
    w.part = "stopper"                                          # it had one. You can see how much use it was
    T.turned(w, P(790, -540, 0), W.unit(P(0.5, -1, 0)), lambda t: (70 + 18 * t, 120 * t), 14, 4, leaf_, thick=13)
    w.part = "tracks"                                           # where it came from
    for z in (-1, 1):
        for k in range(16):
            s = -420 - 42 * k
            p = P(s, land(s, 310 * z) + 26, 310 * z + 30 * math.sin(k / 3))
            if np.linalg.norm(p) < 1130 and np.linalg.norm(p) > 440:
                w.plate(p, U, S, (54, 12, 36), trim)
    w.part = "sign"                                             # it says so, quite clearly, a little too late
    c = P(-700, land(-700, 500), 500)
    T.stem(w, [c + U * v for v in np.linspace(0, 330, 8)], lambda t: 20, 7, 46, trim, thick=12)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) + abs(j) < 4:
                a, b = (S + U) * 0.7071, (U - S) * 0.7071
                w.plate(c + U * 440 + a * 34 * (i + j) * 0.7071 + b * 34 * (i - j) * 0.7071 + G * 26, G, a, (22, 13, 22), leaf_)
    for i in range(5):
        w.plate(c + U * (478 - 20 * i) + S * (-46 + 23 * i) + G * 44, G, W.unit(S - 0.85 * U), (17, 12, 29), trim)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 780 or foot @ G > 420):
            tree(w, foot, 980, 48, trim, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 780 or p @ G > 420):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(640, 60, 930).tolist(), "target": P(70, -70, 0).tolist(), "fov": 120},
    "laces": {"pos": P(1030, 200, 440).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "above": {"pos": P(300, 1050, 340).tolist(), "target": P(60, 0, 0).tolist(), "fov": 116},
    "wheels": {"pos": P(-740, -360, 800).tolist(), "target": P(80, -200, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Railway", "membrane": "Bigdipper", "cytoplasm": ("Bolt", "layers"), "sky": "Toedancers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Ant", "Time"), ("Butterfly", "Space"), ("Dragonfly", "Mass"))]
HIVES = []
