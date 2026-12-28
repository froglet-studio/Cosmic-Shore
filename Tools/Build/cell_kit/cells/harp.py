"""A willow bent when it was green, and strung with its own bark.

If you leave a harp out, the wind plays it. That is either a use for the wind or a use for the harp.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "harp"
SEED = 1423
NAME = "The Harp"
DESCRIPTION = "Somebody asked a willow to be a harp and it said yes, but it did not stop being a willow. The strings part to let the core through, half to each side, and they are still humming. Slip between two of them, go round the core, and climb the neck to where the new shoots come down like hair."
ORIGIN = {
    "maker": "a harper who could not carry one so far",
    "today": "the HyperSea has rhythm, and nothing that grows in it can be played",
    "needs": "a plant with strings: threads grown tight between two limbs, that sound when anything flies between them",
}
U = W.unit(np.array([0.1, 0.98, 0.16]))
G = W.unit(np.array([0.22, 0.0, 0.97]) - U * (np.array([0.22, 0.0, 0.97]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



BASE, SHOULDER, HEADP = P(-180, -1010, 0), P(1000, 330, 0), P(-560, 830, 0)


def neck(t):
    """From the shoulder, down in a long curve and up to the head of the pillar."""
    return P(1000 - 1560 * t, 330 + 500 * t + 190 * math.sin(math.pi * 1.05 * t) * (1 - t) ** 0.4 - 120 * math.sin(math.tau * t) * (t > 0.5) * 0.5 + 150 * math.sin(math.pi * t), 0)


def box(t):
    return BASE + (SHOULDER - BASE) * t


def build(w):
    leafy, wood, gut = W.TEAMS
    d = W.unit(SHOULDER - BASE)
    n = np.cross(G, d)
    n = n if n @ (-BASE) > 0 else -n                            # toward the strings
    # the soundbox: a long rounded trough, wider at the foot, with a pierced belly
    w.part = "box"
    L = np.linalg.norm(SHOULDER - BASE)

    def trough(a, t):
        r = 170 - 78 * t
        return box(t) - n * (r * 0.95 * math.sin(a) + 14) + G * r * math.cos(a)
    T.sheet(w, trough, np.linspace(0, math.pi, 12), np.linspace(0, 1, 31), lambda i, j: gut if j in (0, 10, 20, 29) else wood, thick=15, fill=0.95)
    T.sheet(w, lambda q, t: box(t) - n * 6 + G * q * (166 - 78 * t), np.linspace(-1, 1, 8), np.linspace(0, 1, 31), lambda i, j: gut if i in (0, 6) else wood, thick=14, fill=0.95,
            skip=lambda i, j: i in (1, 5) and j in (5, 6, 12, 13, 19, 20, 25))
    # the pillar: three stems plaited, growing out of the foot
    w.part = "pillar"
    for q in range(3):
        f = lambda t: P(-560 - 110 * math.sin(math.pi * t) + 380 * max(0, 0.12 - t) / 0.12 + 46 * math.cos(11 * t + q * 2.094), -960 + 1790 * t, 46 * math.sin(11 * t + q * 2.094))
        pts = [p for p in (f(t) for t in np.linspace(0, 1, 90)) if np.linalg.norm(p) < 1130]
        w.rod(W.resample(pts, 50), 58, 46, 50, wood if q else gut)
    w.part = "neck"
    line = W.resample([neck(t) for t in np.linspace(0, 1, 60)], 48)
    line = [p for p in line if np.linalg.norm(p) < 1125]
    w.rod(line, 78, 104, 48, wood, normal=lambda p: G)
    for z in (-1, 1):
        w.rod([p + G * z * 56 for p in line], 36, 14, 48, gut, normal=lambda p: G)
    # the head: a curled fern, which is where scrolls come from
    w.part = "scroll"
    for z in (-1, 0, 1):
        c = P(-600, 890, 0)
        pts = [c + (S * math.cos(a) + U * math.sin(a)) * (150 * math.exp(-0.26 * a)) + G * z * 34 for a in np.linspace(-0.6, 7.2, 60)]
        w.rod(W.resample([p for p in pts if np.linalg.norm(p) < 1140], 34), 36, 28, 34, gut if z else wood)
    # the strings, bowed apart by the core, each one a line of beads of light
    w.part = "string"
    ss = np.linspace(-480, 900, 36)
    for k, s in enumerate(ss):
        lo = -1010 + (s + 180) * 1340 / 1180
        t = (1000 - s) / 1560
        hi = neck(t) @ U - 50
        if s < -180:
            lo = -1010 + (-180 - s) * 0.35 + 60
        lo += 12
        A = math.sqrt(max(0.0, 462 ** 2 - s * s))
        z = 1 if k % 2 else -1
        pts = []
        for q in np.linspace(0, 1, 70):
            v = lo + (hi - lo) * q
            V = hi if v > 0 else -lo
            pts.append(P(s, v, z * A * math.sqrt(max(0, 1 - (v / V) ** 2)) if V > 1 and lo < 0 < hi else 0))
        pts = [p for p in pts if 430 < np.linalg.norm(p) < 1130]
        run = W.resample(pts, 50)
        w.rod(run, 15 - 0.10 * k, 15 - 0.10 * k, 50, wood if k % 7 == 3 else gut, fill=0.90)
        w.plate(P(s, hi + 46, 72 * z), G, U, (20, 34, 44), gut)
    # ripples: rings leaving three strings
    w.part = "sound"
    for k, (s, v) in enumerate(((620, 260), (-420, 330), (300, -560))):
        for r in (90, 150, 215):
            for z in (-1, 1):
                c = P(s, v, z * (120 + r * 1.35))
                if np.linalg.norm(c) - r > 440 and np.linalg.norm(c) < 960:
                    w.ring(c, G, r, 13, 10, int(r / 7), leafy if k % 2 else gut, face="axis", fill=0.62)
    # it did not stop being a willow
    w.part = "frond"
    for k in range(42):
        t = 0.03 + 0.94 * k / 41
        z = 1 if k % 2 else -1
        p = neck(t) + U * 50 + G * z * 40
        reach = 130 + 90 * math.sin(k * 1.9) ** 2
        drop = 360 + 330 * abs(math.sin(k * 1.27))
        f = lambda q: p + G * z * (reach * math.sin(math.pi / 2 * min(1, q * 1.6)) + 40 * q) + U * (120 * math.sin(math.pi * min(1, q * 1.4)) - drop * q * q * 1.15) + S * 34 * math.sin(4 * q + k)
        pts = [x for x in (f(q) for q in np.linspace(0, 1, 40)) if 450 < np.linalg.norm(x) < 1125]
        if len(pts) < 14 or any(np.linalg.norm(x - np.array(s_["pos"])) < 250 for s_ in SHOTS.values() for x in pts):
            continue
        pts = W.resample(pts, 40)
        w.rod(pts, 12, 12, 40, leafy)
        for q in range(2, len(pts)):
            e = W.unit(pts[q] - pts[q - 1])
            for m in (-1, 1):
                h = W.unit(e * 0.9 + S * m * 0.8 - U * 0.2)
                w.plate(pts[q] + h * 36, W.unit(np.cross(h, S)) if abs(h @ S) < 0.95 else G, h, (19, 9, 66), leafy)
    # the bank it stands on, bluebells, roots, a stool
    w.part = "bank"
    for k in range(210):
        a = k * W.GOLDEN
        r = 660 * math.sqrt((k + 0.5) / 210)
        s, g = r * math.cos(a) + 40, r * math.sin(a)
        v = -935 + 90 * math.exp(-((s + 380) / 260) ** 2) * math.exp(-(g / 260) ** 2) - 40
        if np.linalg.norm(P(s, v, g)) > 1125 or abs(g) < 190 and -200 < s < 120:
            continue
        w.plate(P(s, v, g), W.unit(U + T.round_about(U, a) * 0.25 * math.sin(k * 1.7)), T.round_about(U, a * 2), (62, 18, 72), leafy if k % 6 else wood)
    w.part = "bell"
    for k in range(46):
        a = k * W.GOLDEN + 0.6
        r = 280 + 350 * ((k * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(g) < 180:
            continue
        foot = P(s, -935, g)
        H = 190 + 60 * math.sin(k * 1.7)
        go = T.round_about(U, k * 1.1)
        pts = [foot + U * H * t + go * 70 * t ** 3 for t in np.linspace(0, 1, 7)]
        w.rod(pts, 12, 12, H / 6, leafy)
        for q in range(3, 7):
            c = pts[q] + go * 26 - U * 12
            T.turned(w, c, -U, lambda v: (float(np.interp(v, [0, .3, .8, 1], [8, 20, 21, 30])), 44 * v), 6, 2, wood if k % 3 else gut, thick=8)
        for q in range(3):
            h = W.unit(U + T.round_about(U, k + q * 2.1) * 0.7)
            w.plate(foot + h * 70, T.round_about(U, k + q * 2.1), h, (17, 9, 130), leafy)
        if k % 6 == 0:
            w.sow(foot + go * 40, U, W.BED)
    w.part = "bird"
    for k, t in enumerate((0.16, 0.24, 0.62)):
        bird(w, neck(t) + U * (108 + 0 * k), W.unit(S * (-1) ** k + G * 0.5), U, 120, gut, wood, -0.5)
    for d_ in T.spread(14, 117, jitter=0.4):
        w.sow(d_ * (T.FLOOR + 2), d_, W.WATER)


SHOTS = {
    "whole": {"pos": P(150, 40, 1140).tolist(), "target": P(100, -30, 0).tolist(), "fov": 114},
    "strings": {"pos": P(700, -470, 760).tolist(), "target": P(200, 0, 0).tolist(), "fov": 100},
    "neck": {"pos": P(-620, 700, 640).tolist(), "target": P(160, 330, 0).tolist(), "fov": 104},
    "along": {"pos": P(-1050, 60, -330).tolist(), "target": P(0, -40, 30).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Liontamer", "membrane": "Northwind", "cytoplasm": ("Millers", "fountain"), "sky": "Windmills"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Dragonfly", "Mass"), ("LeafInsect", "Mass"))]
HIVES = []
