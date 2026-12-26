"""One birch, unrolled. Cedar for the ribs, spruce root for the thread, spruce gum for the seams.

It weighs less than the person it carries, and it can be mended with what is growing where it broke.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "canoe"
SEED = 1307
NAME = "The Canoe"
DESCRIPTION = "A birchbark canoe on a still lake, with the core riding amidships where the traveller would sit. The bark is off a single tree, sewn with roots, and you can see the ribs through a hole that wants mending. Run the length of it under the thwarts, roll out over the side, and go round again beneath, in among the lily stems."
ORIGIN = {
    "maker": "a builder who asked the birch first",
    "today": "a dead flora stays where it fell",
    "needs": "a dead flora light enough to be carried off, and to carry something in its turn",
}
U = W.unit(np.array([0.10, 0.98, -0.16]))
G = W.unit(np.array([0.88, 0.0, 0.48]) - U * (np.array([0.88, 0.0, 0.48]) @ U))
S = np.cross(U, G)
END = 1010.0


def P(s, v, g):
    return S * s + U * v + G * g


def beam(g):
    return 545 * max(0.0, 1 - (abs(g) / END) ** 2.3) ** 0.85


def keel(g):
    return -505 + 330 * (abs(g) / END) ** 4.5


def rail(g):
    return 60 + 330 * (abs(g) / END) ** 3.2


def hull(a, g, r=0.0):
    """`a` from -1 (one rail) over 0 (the keel) to 1."""
    b = beam(g) + 8 + r
    q = abs(a)
    s = b * math.sin(math.pi / 2 * min(1, q * 1.28)) ** 0.9 * (1 - 0.05 * max(0, q - 0.75) / 0.25)
    h = (rail(g) - keel(g) + r) * max(0, (q - 0.10) / 0.90) ** 1.75
    return P(math.copysign(s, a) if a else 0, keel(g) - r + h, g)


def build(w):
    leafy, lash, bark = W.TEAMS
    us = np.linspace(-1, 1, 25)
    gs = np.linspace(-END + 14, END - 14, 37)
    hole = lambda a, g: ((a - 0.52) / 0.17) ** 2 + ((g - 330) / 120) ** 2 < 1 + 0.25 * math.sin(6 * a + g / 25)
    w.part = "bark"
    seam = lambda j: j in (8, 18, 27)
    T.sheet(w, hull, us, gs, lambda i, j: lash if seam(j) or (i in (0, 23)) else bark, thick=9, fill=0.95,
            skip=lambda i, j: hole((us[i] + us[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2))
    w.part = "mark"                                             # the dark lines a birch has, outside
    for k in range(150):
        a = 0.93 * math.sin(k * 2.4)
        g = -930 + 1860 * ((k * 0.618) % 1)
        if hole(a, g) or abs(a) < 0.12:
            continue
        p = hull(a, g, 13)
        q = hull(a, g + 6, 13) - p
        n = np.cross(q, hull(a + 0.02, g, 13) - p)
        w.plate(p, W.unit(n), hull(a + 0.02, g, 13) - p, (11, 6, 58 + 34 * math.sin(k)), lash)
    w.part = "rib"
    for g in np.linspace(-840, 840, 17):
        pts = [hull(a, g, -26) for a in np.linspace(-0.97, 0.97, 60)]
        pts = [p for p in pts if np.linalg.norm(p) > 440]
        run = [[]]
        for p in pts:
            if run[-1] and np.linalg.norm(p - run[-1][-1]) > 120:
                run.append([])
            run[-1].append(p)
        for r in run:
            if len(r) > 3:
                w.rod(W.resample(r, 48), 44, 14, 48, leafy, normal=lambda p: W.unit(p - P(0, 60, p @ G)))
    w.part = "gunwale"
    for z in (-1, 1):
        for r, t in ((22, 34), (-20, 26)):
            line = [P(z * (beam(g) * 0.95 + r), rail(g) + 22, g) for g in np.linspace(-985, 985, 80)]
            line = [p for p in line if np.linalg.norm(p) < 1140]
            w.rod(W.resample(line, 52), t, 34, 52, leafy, normal=lambda p: U)
        for g in np.linspace(-900, 900, 27):                    # root lashings, in groups
            for q in (-1, 0, 1):
                w.plate(P(z * beam(g) * 0.95, rail(g) + 48, g + 14 * q), U, S, (9, 11, 86), lash)
    w.part = "prow"                                             # the curled ends
    for z in (-1, 1):
        f = lambda t: P(0, keel(END) - 60 + 560 * t, z * (END - 40 - 90 * (1 - t) ** 2 + 70 * math.sin(math.pi * t) - 170 * t ** 6))
        pts = [p for p in (f(t) for t in np.linspace(0, 1, 40)) if np.linalg.norm(p) < 1140]
        w.rod(W.resample(pts, 44), 52, 34, 44, lash, normal=lambda p: G)
    w.part = "thwart"
    for g in (-800, -545, 545, 800):
        b = beam(g) * 0.95 - 34
        w.rod([P(s, rail(g) - 4, g) for s in np.linspace(-b, b, max(3, int(2 * b / 56)))], 66, 24, 56, leafy, normal=lambda p: U, taper=lambda t: 0.75 + 0.5 * abs(2 * t - 1))
    # what is on board: two paddles, a roll of bark, a lantern, a basket
    w.part = "paddle"
    for z, g0, tilt in ((1, -80, 0.35), (-1, 260, -0.30)):
        a = P(z * 610, 390, g0)
        d = W.unit(-U * 0.86 + S * z * 0.40 + G * tilt)
        w.rod([a - d * 60 + d * t for t in np.linspace(0, 560, 12)], 26, 26, 47, leafy)
        n = W.unit(np.cross(d, G))
        x = np.cross(n, d)
        T.sheet(w, lambda u, v: a + d * (500 + 380 * v) + x * u * 78 * math.sin(math.pi * (0.14 + 0.74 * v)) ** 0.6, np.linspace(-1, 1, 5), np.linspace(0, 1, 8), bark, thick=20)
        w.plate(a - d * 78, n, x, (28, 26, 92), lash)
    w.part = "basket"
    T.turned(w, P(-40, -140, 690), U, lambda v: (118 + 46 * v ** 0.7, 190 * v), 14, 6, lambda i, j: lash if (i + j) % 2 else bark, thick=12)
    w.part = "roll"
    for q in range(6):
        c = P(-150 + 60 * q, -70, -690)
        pts = [c + (U * math.cos(b) + G * math.sin(b)) * (96 - 8.5 * b) for b in np.linspace(0, 9.5, 50)]
        w.rod(W.resample(pts, 34), 56, 8, 34, bark if q % 5 else lash, normal=lambda p: p - c)
    w.part = "lantern"
    hook = lambda t: P(0, 330 + 330 * t, 830 + 60 * math.sin(math.pi * t) - 230 * t ** 3)
    w.rod(W.resample([hook(t) for t in np.linspace(0, 1, 30)], 40), 20, 20, 40, lash)
    c = hook(1) - U * 110
    T.turned(w, c, U, lambda v: (62 * math.sin(math.pi * (0.15 + 0.70 * v)) ** 0.5, -70 + 140 * v), 10, 5, bark, thick=9, skip=lambda i, j: i % 2 and 1 <= j <= 3)
    # the lake: pads and lilies at the waterline, their stems going down, reeds behind
    WL = -290.0
    w.part = "pad"
    k = m = 0
    pads = []
    while m < 34 and k < 400:
        a = k * W.GOLDEN
        r = 1060 * math.sqrt((k % 97 + 0.5) / 97)
        k += 1
        s, g = r * math.cos(a), r * math.sin(a)
        R = 74 + 44 * ((k * 0.377) % 1)
        if abs(s) < beam(g) + R + 50 and abs(g) < END + 20 or math.hypot(r, WL) + R > 1130 or any(math.hypot(s - x, g - y) < R + q + 14 for x, y, q in pads):
            continue
        pads.append((s, g, R))
        m += 1
        cut = (m * 2.3) % math.tau
        c = P(s, WL + 10 * math.sin(m), g)
        T.sheet(w, lambda b, q: c + (S * math.cos(b) + G * math.sin(b)) * q + U * 12 * (q / R) ** 3, np.linspace(cut + 0.24, cut + math.tau - 0.24, 15), np.linspace(10, R, 4), leafy, thick=12)
        w.part = "stem"
        pts = [c - U * (16 + 430 * t) + S * 50 * math.sin(3 * t + m) * t + G * 40 * math.cos(2 * t + m) * t for t in np.linspace(0, 1, 10)]
        pts = [p for p in pts if np.linalg.norm(p) < 1140]
        w.rod(pts, 14, 14, 48, lash)
        if m % 3 == 0:
            w.part = "lily"
            for ring_, (n, tip, L) in enumerate(((8, 0.45, 104), (7, 0.95, 88), (5, 1.8, 66))):
                for q in range(n):
                    o = S * math.cos(q * math.tau / n + ring_ * 0.4) + G * math.sin(q * math.tau / n + ring_ * 0.4)
                    d = W.unit(o + U * tip)
                    w.plate(c + U * 30 + o * 14 + d * L * 0.55, W.unit(U - d * (U @ d)), d, (32, 9, L), bark if ring_ < 2 else lash)
        w.part = "pad"
        if m % 2:
            w.sow(c + U * 12, U, W.BED)
    w.part = "reed"
    for q in range(74):
        a = 0.35 + 2.4 * ((q * 0.618) % 1) + (math.pi if q % 2 else 0)
        r = 980 + 70 * math.sin(q * 1.9)
        s, g = r * math.sin(a), r * math.cos(a)
        foot = P(s, WL - 120, g)
        H = 430 + 150 * math.sin(q * 2.7)
        pts = [p for p in (foot + U * H * t + S * 70 * math.sin(q) * t * t for t in np.linspace(0, 1, 9)) if np.linalg.norm(p) < 1140]
        if len(pts) > 3:
            w.rod(pts, 15, 10, H / 8, leafy)
            if q % 3 == 0:
                w.rod([pts[-1] - U * 10, pts[-1] - U * 90], 32, 32, 76, lash)
    for d in T.spread(18, 90, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(860, 640, 420).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "bow": {"pos": P(330, 420, 1000).tolist(), "target": P(-20, -100, 300).tolist(), "fov": 100},
    "under": {"pos": P(700, -760, -380).tolist(), "target": P(0, -330, 100).tolist(), "fov": 104},
    "inside": {"pos": P(0, 130, -880).tolist(), "target": P(0, -40, 0).tolist(), "fov": 100},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Rigging", "cytoplasm": ("Puddle", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("TreeFrog", "Mass"), ("Heron", "Space"), ("Beetle", "Mass"), ("Wisp", "Space"))]
HIVES = []
