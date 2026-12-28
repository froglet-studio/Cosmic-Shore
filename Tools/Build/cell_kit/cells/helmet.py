"""A helmet in a bramble. The man walked home without it, and lived to be old.

The slit is one finger wide in life. Everything he saw of that day, he saw through it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "helmet"
SEED = 1399
NAME = "The Helmet"
DESCRIPTION = "He took it off to drink from the stream and never put it on again. Moss has the comb, brambles have the collar, and the core looks out through the slit. Go in under the chin, round the core in the dark, and out by the eyes. The sword is close by, with a tree growing up beside it, and neither has been touched."
ORIGIN = {
    "maker": "an armourer who hoped it would only be worn for show",
    "today": "a shield is something a prism has, and it is used up by being hit",
    "needs": "a dead flora with a shield that outlasts the thing it was grown for, and shelters whatever comes next",
}
U = W.unit(np.array([0.22, 0.96, -0.14]))
G = W.unit(np.array([0.5, 0.1, 0.86]) - U * (np.array([0.5, 0.1, 0.86]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



VS = [-700, -640, -560, -440, -200, 60, 260, 440, 580, 680, 730]
RS = [640, 600, 520, 470, 495, 535, 525, 455, 330, 190, 40]


def shell(a, v, r=0.0):
    """`a` from the front (G): an egg of steel, longer front to back, with a ridge from brow to nape."""
    k = float(np.interp(v, VS, RS)) + r
    return P(k * 0.98 * math.sin(a), v, k * 1.06 * math.cos(a))


def beak(a, v, r=0.0):
    """The visor: from ear to ear, drawn out to a point in front."""
    q = abs(a) / 1.35
    out = 250 * max(0.0, 1 - q) ** 1.25 * math.exp(-((v + 70) / 190) ** 2)
    p = shell(a, v, 26 + r)
    return p + G * out


def build(w):
    leafy, steel, brass = W.TEAMS
    an = np.linspace(0, math.tau, 53)
    vs = np.r_[np.linspace(-700, -480, 4), np.linspace(-420, 730, 21)]
    fr = lambda a: min(a, math.tau - a)
    w.part = "skull"
    dent = lambda a, v: ((a - 4.3) / 0.22) ** 2 + ((v - 300) / 105) ** 2 < 1 + 0.3 * math.sin(5 * a + v / 40)
    mid = lambda i, j: (fr((an[i] + an[i + 1]) / 2), (vs[j] + vs[j + 1]) / 2)
    T.sheet(w, shell, an, vs, lambda i, j: brass if j == 0 or j == 3 else steel, thick=13, fill=0.96,
            skip=lambda i, j: (mid(i, j)[0] < 1.36 and -430 < mid(i, j)[1] < 330) or dent((an[i] + an[i + 1]) / 2, mid(i, j)[1]))
    w.part = "visor"
    bn, bv = np.linspace(-1.42, 1.42, 35), np.linspace(-440, 350, 17)
    slit = lambda a, v: abs(a) < 1.02 and abs(a) > 0.055 and 88 < v < 205

    def breath(i, j):
        a, v = (bn[i] + bn[i + 1]) / 2, (bv[j] + bv[j + 1]) / 2
        return slit(a, v) or (0.16 < abs(a) < 0.95 and -260 < v < 20 and i % 2 == 0 and j % 2 == 0)
    T.sheet(w, beak, bn, bv, lambda i, j: brass if j in (0, 15) or i in (0, 33) else steel, thick=13, fill=0.95, skip=breath)
    w.part = "brow"
    for v in (84, 208):
        w.rod(W.resample([beak(a, v, 16) for a in np.linspace(-1.05, 1.05, 50)], 46), 26, 26, 46, brass)
    w.rod(W.resample([beak(0, v, 18) for v in np.linspace(-430, 340, 40)], 46), 34, 20, 46, brass, normal=lambda p: G)
    for z in (-1, 1):                                           # the pivot, a brass flower
        c = shell(z * 1.52, 40, 44)
        o = W.unit(c - U * (c @ U))
        T.turned(w, c, o, lambda v: (float(np.interp(v, [0, .5, 1], [78, 60, 16])), 40 * v), 10, 3, brass, thick=11)
        for q in range(8):
            h = T.round_about(o, q * math.pi / 4)
            w.plate(c + h * 104 + o * 4, o, h, (40, 11, 56), brass)
    w.part = "comb"
    ridge = [P(0, float(v), g) for v, g in ((300, 580), (440, 505), (560, 390), (660, 240), (720, 60), (715, -130), (640, -290), (520, -420), (360, -520))]
    pts = W.resample(ridge, 44)
    for k in range(len(pts) - 1):
        c, d = (pts[k] + pts[k + 1]) / 2, pts[k + 1] - pts[k]
        n = W.unit(np.cross(S, d))
        n = n if n @ c > 0 else -n
        h = 92 * math.sin(math.pi * (k + 1) / len(pts)) ** 0.6
        w.plate(c + n * (h / 2 + 8), S, d, (h, 20, 42), steel)
        w.plate(c + n * (h + 20), n, d, (30, 15, 42), brass)
    w.part = "rivet"
    for k in range(40):
        a = k * math.tau / 40
        c = shell(a, -600, 34)
        w.plate(c, W.unit(c - U * (c @ U)), U, (24, 18, 24), brass)
    # the plume, from the nape: long feathers thrown up and back
    w.part = "plume"
    root = P(0, 690, -190)
    for k in range(13):
        z = (k - 6) / 6
        L = 1.0 - 0.25 * abs(z)
        f = lambda t: root + U * (300 * math.sin(2.1 * t) * L) - G * (760 * t * L) + S * z * (330 * t ** 1.3) - U * 620 * t ** 2.6 * L
        pts = W.resample(inside([f(t) for t in np.linspace(0, 1, 50)], 1135), 46)
        if len(pts) < 5:
            continue
        w.rod(pts, 14, 12, 46, brass)
        for q in range(1, len(pts) - 1):
            d = W.unit(pts[q + 1] - pts[q - 1])
            n = W.unit(np.cross(S, d))
            for m in (-1, 1):
                h = W.unit(d * 0.8 + W.unit(np.cross(n, d)) * m)
                w.plate(pts[q] + h * 32, n, h, (22, 9, 56), brass if (k + q) % 5 else steel)
    # the gorget: three loose lames under the chin
    w.part = "lame"
    for q in range(3):
        r, v = 640 + 36 * q, -742 - 46 * q
        T.sheet(w, lambda a, t: P(r * 1.0 * math.sin(a) * (1 + 0.05 * t), v - 44 * t, r * 1.02 * math.cos(a) * (1 + 0.05 * t)), np.linspace(0.7, math.tau - 0.7, 34), (0, 1), steel if q % 2 else brass, thick=13)
    # the sword, standing where it was put, and ivy up it
    w.part = "sword"
    top, tip = P(-800, 520, 420), P(-860, -560, 380)
    d = W.unit(tip - top)
    x = W.unit(np.cross(d, G))
    w.rod([top + d * t for t in np.linspace(250, 1040, 18)], 74, 17, 47, steel, normal=lambda p: G, taper=lambda t: 1.0 - 0.25 * t)
    w.rod([top + d * t for t in np.linspace(50, 230, 5)], 30, 30, 45, brass)
    w.rod([top + d * (240 + 26 * (s / 190) ** 2) + x * s for s in np.linspace(-190, 190, 9)], 36, 30, 44, brass)
    T.turned(w, top - d * 14, d, lambda v: (44 * math.sin(math.pi * (0.1 + 0.8 * v)), 66 * v), 9, 4, brass, thick=10)
    w.part = "ivy"
    for z in (0, math.pi):
        pts = [top + d * (1040 - 800 * t) + (x * math.cos(9 * t + z) * 66 + G * math.sin(9 * t + z) * 40) for t in np.linspace(0, 1, 60)]
        pts = W.resample(pts, 40)
        w.rod(pts, 13, 13, 40, leafy)
        for k in range(1, len(pts), 2):
            o = W.unit(pts[k] - (top + d * ((pts[k] - top) @ d)))
            T.leaf(w, pts[k] + o * 10, W.unit(o - U * 0.4), G * (1 if o @ G >= 0 else -1), 64, 54, leafy, fold=0.25, thick=10)
    # brambles: long arching canes, thorned, with flowers, over the collar and one through the slit
    w.part = "bramble"
    for k in range(17):
        a = k * W.GOLDEN + 1.1
        s0 = P(700 * math.sin(a), -790, 700 * math.cos(a))
        tw = 1.2 * (-1) ** k
        top_ = 260 + 260 * abs(math.sin(k * 1.7))
        f = lambda t: P((700 + 160 * math.sin(math.pi * t)) * math.sin(a + tw * t), -790 + (top_ + 300) * math.sin(math.pi * 0.80 * t), (700 + 160 * math.sin(math.pi * t)) * math.cos(a + tw * t))
        pts = inside([f(t) for t in np.linspace(0, 1, 50)], 1120)
        if any(np.linalg.norm(p - np.array(s["pos"])) < 220 for s in SHOTS.values() for p in pts):
            continue
        pts = W.resample(pts, 46)
        w.rod(pts, 19, 19, 46, leafy, taper=lambda t: 1.3 - 0.8 * t)
        for q in range(1, len(pts) - 1):
            dd = W.unit(pts[q + 1] - pts[q - 1])
            o = T.round_about(dd, q * W.GOLDEN)
            if q % 3 == 0:
                for m in (-1, 0, 1):
                    h = W.unit(o + np.cross(dd, o) * 0.75 * m)
                    T.leaf(w, pts[q] + h * 16, h, dd, 78, 50, leafy, fold=0.25, thick=10)
            elif q % 7 == 1:
                for m in range(5):
                    h = T.round_about(o, m * math.tau / 5)
                    w.plate(pts[q] + o * 24 + h * 24, o, h, (24, 8, 32), brass)
            else:
                h = W.unit(o - dd * 0.4)
                w.plate(pts[q] + h * 24, dd, h, (9, 9, 26), leafy)
    # moss along the comb, turf below
    w.part = "moss"
    ma, mv = np.linspace(math.pi * 0.55, math.pi * 1.45, 24), np.linspace(180, 690, 10)
    T.sheet(w, lambda a, v: shell(a, v, 24), ma, mv, leafy, thick=16, skip=lambda i, j: math.sin(ma[i] * 6) + math.sin(mv[j] / 60 + ma[i] * 3) + 0.4 * math.sin(i * 2.3 + j) < 0.35 or dent((ma[i] + ma[i + 1]) / 2, (mv[j] + mv[j + 1]) / 2) or abs(ma[i] - math.pi) < 0.2)
    w.part = "turf"
    for k in range(210):
        a = k * W.GOLDEN
        r = 690 * math.sqrt((k + 0.5) / 210)
        p = P(r * math.sin(a), -900 + 24 * math.sin(k * 1.3), r * math.cos(a))
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.3 * math.sin(k * 1.7)), T.round_about(U, a * 2), (58, 16, 72), leafy)
        if k % 3 == 0:
            for q in range(3):
                h = W.unit(U + T.round_about(U, a + q * 2.1) * 0.35)
                w.plate(p + h * 62, T.round_about(U, a + q * 2.1), h, (14, 9, 108), leafy)
        if k % 22 == 0:
            w.sow(p + U * 14, U, W.BED)
    w.part = "bird"
    c = beak(0, 340) + U * 96 + G * 10
    bird(w, c, W.unit(S + G * 0.3), U, 140, brass, steel, -0.5)
    for d_ in T.spread(14, 111, jitter=0.4):
        w.sow(d_ * (T.FLOOR + 2), d_, W.WATER)


SHOTS = {
    "whole": {"pos": P(560, 190, 980).tolist(), "target": P(-40, 40, 0).tolist(), "fov": 114},
    "eyes": {"pos": P(-190, 130, 1130).tolist(), "target": P(0, 60, 0).tolist(), "fov": 92},
    "plume": {"pos": P(960, 470, -330).tolist(), "target": P(0, 230, -200).tolist(), "fov": 106},
    "chin": {"pos": P(330, -790, 620).tolist(), "target": P(-60, -200, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Antlers", "membrane": "Tracery", "cytoplasm": ("Longshipweather", "layers"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("Butterfly", "Time"), ("Wisp", "Space"), ("Gecko", "Space"), ("Hornet", "Charge"))]
HIVES = []
