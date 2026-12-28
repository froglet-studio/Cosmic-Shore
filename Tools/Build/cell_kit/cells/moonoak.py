"""The moon, on a night when it came down too low over a wood.

It happens most evenings, to anybody standing in the right place. This is the one time it stuck.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "moonoak"
SEED = 1433
NAME = "The Moon in the Oak"
DESCRIPTION = "The new moon came down behind the wood as it always does, and this time an oak had it. It hangs in the boughs with the core in its arms, quite unhurt. It is hollow, so go in by a crater, slide round the inside from horn to horn, and come out over the leaves. Somebody has already brought a ladder."
ORIGIN = {
    "maker": "an oak that had been reaching for three hundred years",
    "today": "a flora reaches for light, and light has never been caught",
    "needs": "a plant whose boughs close round whatever shines above it, and hold on until morning",
}
U = W.unit(np.array([0.1, 0.99, 0.08]))
G = W.unit(np.array([0.16, 0.0, 0.98]) - U * (np.array([0.16, 0.0, 0.98]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



TILT = 0.50
A = S * math.cos(TILT) + U * math.sin(TILT)                      # the way the horns open
B = -S * math.sin(TILT) + U * math.cos(TILT)
END = 2.18


def moon(q, a, r=0.0):
    """q from -1 to 1, horn to horn round the back; `a` round the section, 0 on the outer edge."""
    th = END * q
    fat = max(0.0, math.cos(math.pi / 2 * abs(q))) ** 0.72
    mid = 668 - 30 * abs(q) ** 2 + 34 * fat
    half = 196 * fat + 6 + r
    o = -A * math.cos(th) + B * math.sin(th)
    return o * (mid + half * math.cos(a)) + G * half * 1.18 * math.sin(a)


def build(w):
    leafy, bark, silver = W.TEAMS
    N, M = 78, 22
    qs, an = np.linspace(-1, 1, N + 1), np.linspace(0, math.tau, M + 1)
    craters = [(-0.42, 1.25, 1.0), (0.10, 1.75, 1.35), (0.46, 1.05, 0.8), (-0.16, 0.75, 0.55), (0.30, 2.30, 0.6), (-0.62, 2.0, 0.5),
               (-0.30, 4.6, 1.2), (0.22, 5.2, 0.9), (0.52, 4.3, 0.7), (-0.05, 4.05, 0.6), (0.02, 0.05, 0.9)]

    def pit(i, j):
        q, a = (qs[i] + qs[i + 1]) / 2, (an[j] + an[j + 1]) / 2
        return min(math.hypot((q - c) / 0.088, (((a - b) + math.pi) % math.tau - math.pi) / 0.56) / s for c, b, s in craters)
    w.part = "moon"
    T.sheet(w, lambda a, q: moon(q, a), an, qs, lambda j, i: bark if pit(i, j) < 1.42 else silver, thick=13, fill=0.95, skip=lambda j, i: pit(i, j) < 0.95 or abs(qs[i] + qs[i + 1]) / 2 > 0.992)
    # the oak: a trunk from below, boughs that go up both sides of the moon and close over it
    w.part = "oak"
    rng = np.random.default_rng(SEED)
    foot = P(60, -1090, -20)
    fork = P(30, -840, 0)
    goals = []
    for k, d in enumerate(T.spread(620, 21, jitter=0.35)):
        s, v, g = d @ S, d @ U, d @ G
        r = 930 + 150 * ((k * 0.618) % 1)
        p = d * r
        if v < -0.60 or abs(g) < 0.30 or v > 0.66 or g > 0.55 and s > -0.35 and v > -0.25:   # leave the face open
            continue
        if any(d @ W.unit(np.array(z["pos"])) > 0.93 for z in SHOTS.values()):   # leave the ways in open
            continue
        goals.append(p)
    start = W.resample([foot, fork], 60)
    tree = T.reach(rng, start, goals, 50, kill=1.0, hold=0.32, turns=90, shy=0.8)
    T.limbs(w, tree, lambda n: min(150, 14 * n ** 0.44), bark, flat=0.85, fill=0.92, least=10)
    for k in range(9):                                          # the foot of it, spreading
        o = T.round_about(U, k * math.tau / 9)
        w.rod(inside([foot + U * (170 - 190 * t ** 0.6) + o * (60 + 240 * t) for t in np.linspace(0, 1, 6)], 1150), 50, 42, 50, bark, taper=lambda t: 1.3 - 0.8 * t)
    w.part = "leaf"
    for k, (p, d) in enumerate(T.ends(tree)):
        if any(np.linalg.norm(p - np.array(s["pos"])) < 270 for s in SHOTS.values()):
            continue
        for m in range(5):
            h = W.unit(d * 0.5 + T.round_about(d, m * W.GOLDEN + k))
            n = W.unit(np.cross(h, d))
            T.leaf(w, p + h * 14 - d * 9 * m, h, W.unit(np.cross(n, h)), 66, 42, leafy, fold=0.3, thick=11)
    # the ladder, from a bough to the lower horn, and a rope over it with a lamp on the end
    w.part = "ladder"
    b = moon(-0.55, 1.45, 46)
    a = b - U * 620 + G * 200 + S * 60
    x = W.unit(np.cross(U, G))
    for z in (-1, 1):
        w.rod(inside([a + (b - a) * t + x * z * 42 for t in np.linspace(0, 1.08, 16)], 1150), 17, 17, 46, leafy)
    for q in range(1, 14):
        w.plate(a + (b - a) * q / 13.2, G, x, (14, 14, 70), leafy)
    w.part = "rope"
    c = moon(0.55, 0.3, 26)
    pts = inside([c + S * (150 * t) - U * (20 + 520 * t ** 1.2) + G * 90 * t for t in np.linspace(0, 1, 20)], 1140)
    w.rod(W.resample(pts, 38), 11, 11, 38, leafy)
    e = pts[-1] - U * 70
    T.turned(w, e, U, lambda v: (50 * math.sin(math.pi * (0.16 + 0.68 * v)) ** 0.5, 120 * (v - 0.5)), 10, 5, lambda i, j: bark if j in (0, 4) else silver, thick=9, skip=lambda i, j: i % 2 and 1 <= j <= 3)
    # stars it brought down with it
    w.part = "star"
    for k, d in enumerate(T.spread(34, 23, jitter=0.5)):
        p = d * (560 + 420 * ((k * 0.618) % 1))
        if d @ U < -0.35 or np.linalg.norm(p - moon(max(-1, min(1, math.atan2(p @ B, -(p @ A)) / END)), 0)) < 260 or any(np.linalg.norm(p - np.array(s["pos"])) < 240 for s in SHOTS.values()):
            continue
        n = W.unit(G + d * 0.4)
        for q in range(4):
            h = T.round_about(n, q * math.pi / 2 + k)
            w.plate(p + h * 27, n, h, (15, 11, 46 if q % 2 else 34), silver)
    w.part = "owl"
    c = moon(0.80, 0.25, 0) + U * 112
    T.turned(w, c, U, lambda v: (62 * math.sin(math.pi * (0.12 + 0.80 * v)) ** 0.6, 170 * (v - 0.5)), 11, 8, lambda i, j: bark if (i + j) % 3 else leafy, thick=10)
    for z in (-1, 1):
        w.ring(c + G * 62 + U * 44 + S * z * 26, G, 19, 10, 9, 8, silver, face="axis")
        w.plate(c + U * 96 + S * z * 34, G, W.unit(U + S * z * 0.5), (22, 11, 36), bark)
    w.part = "ground"
    for k in range(120):
        q = k * W.GOLDEN
        r = 420 * math.sqrt((k + 0.5) / 120)
        p = P(r * math.cos(q) + 60, -1075 + 0.00036 * r * r, r * math.sin(q))
        if np.linalg.norm(p) < 1135:
            w.plate(p, W.unit(U + T.round_about(U, q) * 0.25 * math.sin(k)), T.round_about(U, 2 * q), (56, 16, 66), leafy)
            if k % 12 == 0:
                w.sow(p + U * 14, U, W.BED)
    for d in T.spread(14, 121, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(230, 130, 1120).tolist(), "target": P(-10, -40, 0).tolist(), "fov": 96},
    "horn": {"pos": P(830, 330, 560).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 104},
    "crater": {"pos": P(-640, -160, 860).tolist(), "target": P(-330, -60, 60).tolist(), "fov": 96},
    "under": {"pos": P(560, -720, 640).tolist(), "target": P(-60, -120, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Moonshot", "cytoplasm": ("Roost", "layers"), "sky": "Moonring"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Space"), ("Wisp", "Charge"), ("Beetle", "Time"), ("LeafInsect", "Mass"), ("Butterfly", "Mass"), ("Gecko", "Space"))]
HIVES = []
