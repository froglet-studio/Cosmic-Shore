"""A tyre on a rope, over the place where the river is deep enough.

It has been going round on its own since everybody went in for their tea.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "tyreswing"
SEED = 1471
NAME = "The Tyre Swing"
DESCRIPTION = "The oak has had this rope round it for so long that it has grown over the knot. The core sits in the middle of the tyre and is never going to take its turn. Go in by the open inside of the rim and ride the tread all the way round over the top, or go straight through the hole and out over the water, as intended."
ORIGIN = {
    "maker": "somebody's father, with a borrowed ladder",
    "today": "flora holds up what grows on it and nothing else",
    "needs": "a living flora with one long level bough, and the patience to have things tied to it",
}
U = W.unit(np.array([0.05, 0.99, 0.08]))
G = W.unit(np.array([0.62, 0.0, 0.78]) - U * (np.array([0.62, 0.0, 0.78]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


R, TUBE = 645.0, 166.0
C = U * -10


def tyre(a, b, r=0.0):
    """`a` round the wheel from the top; `b` round the section, 0 at the tread."""
    o = U * math.cos(a) + S * math.sin(a)
    q = lambda x, p: math.copysign(abs(x) ** p, x)
    return C + o * (R + (TUBE + r) * q(math.cos(b), 0.72)) + G * (TUBE * 1.12 + r) * q(math.sin(b), 0.72)


def build(w):
    leafy, rubber, rope = W.TEAMS
    N, M = 84, 18
    an, bn = np.linspace(0, math.tau, N + 1), np.linspace(-2.30, 2.30, M + 1)
    w.part = "tyre"

    def paint(j, i):
        band = abs(j - (M - 1) / 2)
        return rope if 5.4 < band < 6.6 and i % 21 < 9 or band > 8 else rubber   # the bead, and a name long worn off
    patch = lambda j, i: 30 <= i <= 33 and 13 <= j <= 15 or 57 <= i <= 60 and 1 <= j <= 3
    T.sheet(w, lambda b, a: tyre(a, b), bn, an, paint, thick=17, fill=0.94, skip=patch)
    w.part = "tread"                                            # blocks standing out of it, slanted, two rows and a rib
    for i in range(56):
        a = math.tau * i / 56
        for z in (-1, 1):
            p = tyre(a + 0.02 * z, z * 0.62, 26)
            o = W.unit(tyre(a, z * 0.62, 60) - tyre(a, z * 0.62, 0))
            t = U * -math.sin(a) + S * math.cos(a)
            w.plate(p, o, W.unit(G + t * 0.5 * z), (42, 30, 104), rubber if i % 2 else leafy)
        w.plate(tyre(a, 0, 26), U * math.cos(a) + S * math.sin(a), U * -math.sin(a) + S * math.cos(a), (44, 28, 68), rope)
    # the tree: up one side and out over the top
    w.part = "oak"
    rng = np.random.default_rng(SEED)
    spine = W.resample([P(-985, -470, 60), P(-1010, -120, 60), P(-1000, 170, 60), P(-930, 480, 50), P(-770, 740, 40), P(-520, 930, 20), P(-200, 1040, -20), P(150, 1055, 0), P(470, 985, 30), P(720, 830, 60), P(860, 640, 90)], 62)
    goals = []
    for d in T.spread(520, 27, jitter=0.35):
        p = d * (900 + 210 * rng.random())
        s, v, g = p @ S, p @ U, p @ G
        if v > 330 and abs(g) > 260 and clear(p, 380) and abs(p @ S) < 1100 or v > 100 and s < -780 and clear(p, 380):
            goals.append(p)
    w.rod(spine, 128, 100, 62, rubber, normal=lambda p: G, taper=lambda t: 1.08 - 0.62 * t, fill=0.95)
    tree = T.reach(rng, spine, goals, 54, kill=1.0, hold=0.35, turns=80, shy=0.8)
    T.limbs(w, tree, lambda n: min(126, 13 * n ** 0.44), rubber, flat=0.85, fill=0.92, least=10)
    w.part = "root"
    for k in range(8):
        a = k * math.tau / 8
        o = P(math.cos(a), 0, math.sin(a))
        pts = [P(-960, -500, 60) + o * (40 + 260 * t) - U * (190 * t ** 0.7) for t in np.linspace(0, 1, 7)]
        pts = [p for p in pts if np.linalg.norm(p) < 1150]
        if len(pts) > 2:
            w.rod(W.resample(pts, 48), 52, 44, 48, rubber, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "leaf"
    for k, (p, d) in enumerate(T.ends(tree)):
        if not clear(p, 300):
            continue
        for m in range(5):
            h = W.unit(d * 0.5 + T.round_about(d, m * W.GOLDEN + k) - U * 0.15)
            n = W.unit(np.cross(h, d))
            T.leaf(w, p + h * 14 - d * 9 * m, h, W.unit(np.cross(n, h)), 72, 46, leafy, fold=0.3, thick=11)
    # the rope: three turns over the bough, down, and round the tyre
    w.part = "rope"
    for z in (-1, 0, 1):
        w.ring(P(38 * z, 1052, 0), W.unit(S + U * 0.1 * z), 74, 24, 22, 11, rope, face="axis")
    for z in (-1, 1):
        pts = [P(z * 26, 1000 - t * 150, 0) for t in np.linspace(0, 1, 3)]
        w.rod(W.resample(pts, 30), 26, 26, 30, rope)
    w.part = "knot"
    for i in range(20):                                         # a loop through the hole and over the tread
        b = math.tau * i / 20
        w.plate(tyre(0.0, b, 34) + S * 26, W.unit(tyre(0.0, b, 80) - tyre(0.0, b, 0)), W.unit(tyre(0, b + 0.05, 34) - tyre(0, b - 0.05, 34)), (30, 24, 64), rope)
        w.plate(tyre(0.0, b, 34) - S * 26, W.unit(tyre(0.0, b, 80) - tyre(0.0, b, 0)), W.unit(tyre(0, b + 0.05, 34) - tyre(0, b - 0.05, 34)), (30, 24, 64), rope)
    # the river under it: long rows of water bending round the stones, and rings where somebody let go
    w.part = "river"
    for r in range(13):
        g = -540 + 90 * r
        half = math.sqrt(max(0, 1140 ** 2 - g * g - 985 ** 2))
        if half < 90:
            continue
        pts = [P(s, -985 + 16 * math.sin(s / 95 + r), g + 26 * math.sin(s / 150 + r * 0.6)) for s in np.linspace(-half, half, 24)]
        w.rod(W.resample(pts, 74), 62, 14, 74, leafy, normal=lambda p: U, fill=0.92)
    for k, r in enumerate((120, 200, 290)):
        w.ring(P(120, -948 + 6 * k, 40), U, r, 22, 14, int(r / 9), rope, face="axis", fill=0.8)
    # reeds and flags on both banks, and three small birds waiting for a push
    w.part = "reed"
    for k in range(120):
        a = k * W.GOLDEN
        r = 640 + 330 * ((k * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(s) < 420:
            continue
        lo = -math.sqrt(1130 ** 2 - r * r) + 10
        H = min(170 + 190 * abs(math.sin(k * 1.9)), 420)
        o = W.unit(P(s, 0, g)) * -0.18 + T.round_about(U, k) * 0.12
        pts = [P(s, lo, g) + U * H * t + o * H * t * t for t in np.linspace(0, 1, 5)]
        if not clear(pts[2], 260) or min(np.linalg.norm(p - C - G * (p @ G)) for p in pts) < 900 and abs(g) < 280:
            continue
        w.rod(pts, 17, 9, H / 4.4, leafy, taper=lambda t: 1.2 - 0.7 * t)
        if k % 4 == 0:
            w.plate(pts[-1] + U * 34, o, U, (24, 24, 74), rope)
        if k % 15 == 0:
            w.sow(pts[0] + U * 8, U, W.BED)
    w.part = "bird"
    for k, a in enumerate((-0.42, 0.38, 0.56)):
        bird(w, tyre(a, 0.0, 74) + U * 14, W.unit(G * (1 if k != 1 else -1) + S * 0.2), U, 88, rope, leafy, -0.7)
    for d in T.spread(14, 143, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(130, -90, 1120).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 104},
    "side": {"pos": P(860, 60, 680).tolist(), "target": P(-40, -10, 0).tolist(), "fov": 108},
    "inside": {"pos": tyre(2.25, 0.0, -150).tolist(), "target": tyre(1.45, 0.2, -90).tolist(), "fov": 104},
    "under": {"pos": P(-420, -780, 640).tolist(), "target": P(20, 30, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Welldeep", "cytoplasm": ("Samara", "layers"), "sky": "Swinging"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("TreeFrog", "Mass"), ("Heron", "Space"), ("Beetle", "Mass"), ("Butterfly", "Time"))]
HIVES = []
