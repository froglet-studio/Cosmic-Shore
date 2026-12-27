"""A small helicopter set down in a clearing with the core in the bubble, and the blades still going round.

He said he would only be a minute. He took the map.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "helicopter"
SEED = 2207
NAME = "He Took the Map"
DESCRIPTION = "It came down through the only gap there was, very neatly, and a man got out and said to wait. Fly in at the open door, round the core, up past the mast between the blades, and away down the tail through all those struts. The blades are still going round, though nobody likes to say how. The leaves in the clearing have been blown into a very good circle. A pair of wagtails have been doing the radio."
ORIGIN = {
    "maker": "somebody who had watched a sycamore seed come down, and thought about it the other way up",
    "today": "a pilot leaves a cell the way that a pilot always does",
    "needs": "a dead flora whose arms go round, and hold it a little off the ground while they do",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.7, -0.03, 0.71]) - U * (np.array([0.7, -0.03, 0.71]) @ U))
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
    leaf_, metal, paint = W.TEAMS
    R = 560.0
    C = P(60, -60, 0)
    # the nose looks along +S, so it is seen from the side
    ball = lambda a, b: C + (S * math.cos(a) * math.cos(b) + G * math.sin(a) * math.cos(b)) * R + U * math.sin(b) * R
    w.part = "bubble"                                           # glass, held in seven hoops and a belt
    for k in range(9):
        a = -math.pi * 0.62 + math.pi * 1.24 * k / 8
        w.rod(W.resample([ball(a, b) for b in np.linspace(-0.5, 1.42, 26)], 42), 26, 14, 41, metal)
    for b in (0.05, 0.62):
        w.rod(W.resample([ball(a, b) for a in np.linspace(-math.pi * 0.62, math.pi * 0.62, 40)], 42), 24, 14, 41, metal)
    w.part = "cabin"                                            # painted below, and all round the back
    A = np.linspace(-math.pi, math.pi, 57)
    B = np.linspace(-1.05, -0.12, 10)
    T.sheet(w, lambda a, b: C + (S * math.cos(a) * math.cos(b) + G * math.sin(a) * math.cos(b)) * (R + 10) + U * math.sin(b) * (R + 10), A, B, paint, thick=12)
    T.sheet(w, lambda a, b: C + (S * math.cos(a) * math.cos(b) + G * math.sin(a) * math.cos(b)) * (R + 10) + U * math.sin(b) * (R + 10), np.linspace(math.pi * 0.68, math.pi * 1.32, 21), np.linspace(-0.12, 1.2, 14), paint, thick=12)
    w.rod(W.resample([C + (S * math.cos(a) + G * math.sin(a)) * (R + 26) * 0.99 + U * -52 for a in np.linspace(-math.pi, math.pi, 60)], 42), 22, 40, 41, leaf_)
    w.part = "door"                                             # left open
    h = ball(math.pi * 0.30, 0) + G * 40
    d = W.unit(P(0.50, 0, 0.86))
    for u in (-250, -40, 170, 330):
        w.rod([h + d * v + U * u for v in np.linspace(0, 270 - 60 * (u == 330), 7)], 26, 14, 40, metal)
    for v in (0, 270):
        w.rod([h + d * v * (1 if u < 300 else 0.8) + U * u for u in np.linspace(-250, 330, 15)], 26, 14, 39, metal)
    w.part = "mast"
    T.stem(w, [C + U * v + S * -40 for v in np.arange(560, 800, 40)], lambda t: 62 - 26 * t, 12, 40, paint, thick=12)
    hub = C + S * -40 + U * 790
    T.turned(w, hub - U * 22, U, lambda t: (np.interp(t, [0, 0.5, 1], [84, 92, 40]), 70 * t), 16, 4, metal, thick=12)
    w.part = "blades"                                           # three of them, that droop when they are tired
    for k in range(3):
        a = 0.35 + math.tau * k / 3
        o = S * math.cos(a) + G * math.sin(a)
        q = np.cross(U, o)
        T.sheet(w, lambda v, y: hub + o * v - U * (0.00030 * v * v) + q * y, np.arange(100, 830, 41), [-62, -20, 20, 62], lambda i, j: leaf_ if i > 14 else metal, thick=12)
        for g in range(1, 5):                                   # and where each has just been
            b = a - 0.13 * g
            o2 = S * math.cos(b) + G * math.sin(b)
            w.rod([hub + o2 * v - U * (0.00030 * v * v) for v in np.arange(560, 800, 42)], 18 - 3 * g, 11, 38, metal, normal=U)
    w.part = "tail"                                             # nothing but struts, and you can fly through it
    n = 9
    st = [C + S * (-470 - 66 * k) + U * (120 + 20 * k) for k in range(n)]
    wd = [170 - 15 * k for k in range(n)]
    cor = [[st[k] + U * wd[k] * 0.8, st[k] - U * wd[k] * 0.7 + G * wd[k], st[k] - U * wd[k] * 0.7 - G * wd[k]] for k in range(n)]
    ok = lambda p: 450 < np.linalg.norm(p) < 1140
    def strut(pts, a, b, dom):
        pts = [p for p in pts if ok(p)]
        if len(pts) > 1:
            w.rod(pts, a, b, 39, dom)
    for c in range(3):
        strut(W.resample([cor[k][c] for k in range(n)], 40), 26, 22, paint)
        for k in range(n):
            a, b = cor[k][c], cor[k][(c + 1) % 3]
            strut(W.resample([a + (b - a) * 0.12, a + (b - a) * 0.88], 40), 17, 15, metal)
            if k < n - 1:
                b = cor[k + 1][(c + 1) % 3]
                strut(W.resample([a + (b - a) * 0.16, a + (b - a) * 0.84], 40), 14, 13, metal)
    e = st[-1] + S * -10
    w.ring(e + G * 70, G, 126, 22, 20, 24, leaf_)
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        o = S * math.cos(a) + U * math.sin(a)
        w.rod([e + G * 70 + o * v for v in (16, 50, 84, 110)], 36, 12, 34, metal, normal=G)
    for i in range(3):
        for j in range(5 - i):
            p = e + U * (70 + 42 * j) + S * (-34 * i + 10 * j)
            if ok(p):
                w.plate(p, G, U, (32, 13, 40), paint)
    w.part = "skids"
    for z in (-1, 1):
        g = z * 390
        pts = [P(660, -690, g), P(560, -790, g), P(200, -810, g), P(-240, -810, g), P(-420, -800, g)]
        T.stem(w, W.resample(pts, 42), lambda t: 30, 7, 42, metal, thick=12)
        for s in (-190, 330):
            w.rod([P(s, -500, z * 300), P(s, -790, g)], 34, 28, 41, metal)
    w.part = "engine"
    for k in range(3):
        for z in (-1, 1):
            T.turned(w, P(-590 - 30 * k, 160 - 130 * k, z * 160), W.unit(P(-0.3, 0.3, z)), lambda t: (52 - 14 * (int(t * 8) % 2), 130 * t), 11, 5, leaf_, thick=12)
    w.part = "circle"                                           # the leaves, blown out into a ring
    for k in range(66):
        a = 2.39996 * k
        r = 700 + 80 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24 + 26 * ((k * 0.37) % 1), g)
        if np.linalg.norm(p) < 1120:
            w.plate(p, W.unit(P(0.4 * math.sin(3 * k), 1, 0.4 * math.cos(5 * k))), W.unit(P(-math.sin(a), 0.1, math.cos(a))), (34, 11, 62), paint if k % 4 == 0 else leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 830 or foot @ G > 340):
            tree(w, foot, 980, 48, metal, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 830 or p @ G > 340):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-420, 260, 1010).tolist(), "target": P(-120, 60, 0).tolist(), "fov": 124},
    "nose": {"pos": P(1000, 60, 480).tolist(), "target": P(0, 40, 0).tolist(), "fov": 116},
    "tail": {"pos": P(-800, 560, 560).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 118},
    "blades": {"pos": P(500, 960, -330).tolist(), "target": P(0, 80, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Turbine", "membrane": "Telegraph", "cytoplasm": ("Samara", "layers"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Dragonfly", "Mass"), ("Butterfly", "Space"), ("Hummingbird", "Time"), ("Beetle", "Mass"))]
HIVES = []
