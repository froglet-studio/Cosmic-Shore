"""A sleigh in a clearing with the shafts down, and the snow not yet in it.

The team has been let off to find something green. They know the way back, and what day it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir as _fir

KEY = "sleigh"
SEED = 1451
NAME = "The Sleigh"
DESCRIPTION = "It has stopped in the wood so that somebody can check a list. The core is on the seat under a rug, keeping warm, with the parcels stacked behind it. Drop in over the side, go round the core and out past the lantern, then slide along a runner to the end and loop the curl. The harness is empty, and there are tracks."
ORIGIN = {
    "maker": "a wheelwright, in a winter with no use for wheels",
    "today": "whatever a creature needs in the HyperSea it takes from another",
    "needs": "a dead flora that a whole herd will pull for nothing, because of what is in it",
}
U = W.unit(np.array([0.07, 0.99, 0.1]))
G = W.unit(np.array([0.8, 0.0, 0.6]) - U * (np.array([0.8, 0.0, 0.6]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



FLOOR_ = -500.0


def rail(g):
    """The top edge: high and curled at the back, low where you step in, up again to the dash."""
    return float(np.interp(g, [-760, -640, -480, -280, -60, 160, 340, 480, 600, 700], [640, 600, 420, 150, 10, -20, 60, 220, 400, 470]))


def hull(u, g, r=0.0):
    """u from -1 (left rail) to 1 (right rail): down the side, under the floor and up the other."""
    wide = 520 - 60 * max(0, g - 250) / 450 + 40 * max(0, (-g - 300)) / 460 + r
    low = FLOOR_ + 260 * max(0, (g - 330) / 370) ** 1.6 + 210 * max(0, (-g - 420) / 340) ** 1.6 - r
    q = abs(u)
    if q < 0.42:
        s, v = wide * 0.86 * q / 0.42, low
    else:
        t = (q - 0.42) / 0.58
        s = wide * (0.86 + 0.14 * math.sin(math.pi / 2 * min(1, t * 2.4)) + 0.10 * t * t)
        v = low + (rail(g) - low) * t ** 1.05
    return P(math.copysign(s, u) if u else 0, v, g)


def curl(w, c, r, start, turns, z, width, dom, step=40, shrink=0.23):
    """A scroll in the plane of the runner: from angle `start`, tightening."""
    pts = [c + (G * math.cos(a) + U * math.sin(a)) * r * math.exp(-shrink * abs(a - start)) for a in np.linspace(start, start + turns, 60)]
    w.rod(W.resample(inside(pts, 1150), step), width, width * 0.8, step, dom, normal=lambda p: S)


def parcel(w, c, x, y, n, size, dom, tie):
    """A box with a ribbon round it both ways and a bow."""
    a, b, h = size
    for z in (-1, 1):
        for d, l, e, p, q in ((x, a, y, b, h), (y, b, x, a, h)):
            for m in (-1, 1):
                w.plate(c + d * z * l / 2 + e * m * p * 0.27, d, n, (p * 0.40, 13, q * 0.96), dom)
            w.plate(c + d * z * (l / 2 + 5), d, n, (p * 0.13, 13, q), tie)
    for m in (-1, 1):
        for k in (-1, 1):
            w.plate(c + n * h / 2 + x * m * a * 0.27 + y * k * b * 0.27, n, x, (b * 0.40, 13, a * 0.40), dom)
    w.plate(c + n * (h / 2 + 5), n, x, (b * 0.13, 13, a * 0.96), tie)
    for m in (-1, 1):
        w.plate(c + n * (h / 2 + 28) + x * m * 28, y, W.unit(x * m + n * 0.7), (30, 12, 52), tie)


def build(w):
    pine, red, gold = W.TEAMS
    us, gs = np.linspace(-1, 1, 33), np.linspace(-760, 700, 33)
    w.part = "hull"

    def paint(i, j):
        u, g = abs(us[i] + us[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2
        panel = 0.60 < u < 0.86 and (-560 < g < -330 or -250 < g < 330 or 400 < g < 600)
        rim = 0.55 < u < 0.90 and (-600 < g < -290 or -290 < g < 370 or 370 < g < 640)
        return red if panel or not rim else gold
    T.sheet(w, hull, us, gs, paint, thick=14, fill=0.95)
    w.part = "rail"
    for z in (-1, 1):
        w.rod(W.resample([hull(z, g, 12) + U * 16 for g in np.linspace(-760, 700, 90)], 46), 40, 34, 46, gold, normal=lambda p: S)
        curl(w, hull(z, -760, 12) + G * 92 + U * 40, 116, math.pi * 1.1, -5.4, z, 32, gold)
        curl(w, hull(z, 700, 12) - G * 84 + U * 36, 104, -0.2, 5.4, z, 30, gold)
    w.part = "end"                                              # the back of the seat and the dash
    T.sheet(w, lambda s, t: P(s * (560 - 40 * t), -330 + 980 * t - 40 * abs(s) ** 3 + 60 * math.cos(3 * s) * t, -770 + 60 * (1 - t)), np.linspace(-1, 1, 17), np.linspace(0, 1, 17), lambda i, j: gold if i in (0, 15) or j in (0, 15) or (i - 7.5) ** 2 + (j - 9) ** 2 < 5 else red, thick=14)
    T.sheet(w, lambda s, t: P(s * 480, -240 + 720 * t, 700 + 50 * math.sin(math.pi * t)), np.linspace(-1, 1, 15), np.linspace(0, 1, 12), lambda i, j: gold if i in (0, 13) or j in (0, 10) else red, thick=14, skip=lambda i, j: 4 <= i <= 9 and 4 <= j <= 8)
    # runners, struts
    w.part = "runner"
    for z in (-1, 1):
        s = z * 430
        line = [P(s, -760 + 26 * (g / 700) ** 2, g) for g in np.linspace(-800, 560, 40)]
        w.rod(W.resample(inside(line, 1150), 50), 40, 34, 50, gold, normal=lambda p: S)
        c = P(s, -560, 590)
        curl(w, c, 178, -math.pi / 2, 6.6, z, 38, gold, shrink=0.16)
        for g in (-560, -190, 200):
            for q in (-1, 1):
                a, b = P(s, -735, g + q * 74), P(s, FLOOR_ - 24 + (130 if g == -560 else 0) * 0.35, g + q * 26)
                w.rod([a + (b - a) * t for t in np.linspace(0, 1, 6)], 30, 26, 44, red)
        w.rod([P(s, -640, g) for g in np.linspace(-640, 420, 22)], 24, 20, 48, red)
    # the rug over the side, the parcels, a little fir tied on behind
    w.part = "rug"
    T.sheet(w, lambda g, t: hull(1 - 0.0 * t, g, 34) + U * (44 * (1 - t)) - U * 330 * t ** 1.0 + S * (16 * math.sin(g / 34 + 2 * t) + 10), np.linspace(-190, 190, 11), np.linspace(0, 1, 10), lambda i, j: gold if j == 8 or (i + j) % 4 == 0 else pine, thick=11)
    w.part = "parcel"
    for k, (s, v, g, a, b, h, turn) in enumerate(((-300, 300, -560, 250, 210, 210, 0.2), (20, 330, -580, 270, 220, 260, -0.1), (330, 290, -540, 220, 220, 190, 0.3),
                                                   (-170, 560, -570, 220, 190, 170, 0.5), (170, 590, -590, 210, 190, 190, -0.4), (0, 780, -580, 180, 170, 150, 0.2),
                                                   (-560, -770, 660, 210, 190, 170, 0.4), (700, -800, -120, 190, 190, 150, 0.7))):
        x = S * math.cos(turn) + G * math.sin(turn)
        parcel(w, P(s, v, g), x, np.cross(x, U), U, (a, b, h), (pine, gold, red)[k % 3], (gold, red, gold)[k % 3])
    # the lantern on its crook
    w.part = "lantern"
    z0 = P(400, 470, 640)
    hook = lambda t: z0 + U * 260 * t + (G * 60 - S * 40) * t * t - U * 90 * max(0, t - 0.75) * 4
    w.rod(W.resample([hook(t) for t in np.linspace(0, 1, 30)], 42), 22, 22, 42, gold)
    c = hook(1) - U * 84
    T.turned(w, c, U, lambda v: (float(np.interp(v, [0, .1, .85, 1], [30, 54, 54, 14])), 130 * (v - 0.5)), 8, 6, lambda i, j: red if j in (0, 5) else gold, thick=10, skip=lambda i, j: 1 <= j <= 4 and i % 2)
    # shafts down in the snow, straps, bells, and the tracks going away
    w.part = "harness"
    for z in (-1, 1):
        pts = inside([P(z * (380 - 60 * t), -560 - 250 * t, 640 + 270 * t) for t in np.linspace(0, 1, 8)], 1160)
        w.rod(pts, 34, 28, 46, red)
    pts = [P(320 * math.cos(a), -810 + 26 * math.sin(3 * a), 760 + 120 * math.sin(a)) for a in np.linspace(math.pi, 2.6 * math.pi, 60)]
    pts = W.resample(inside(pts, 1155), 40)
    w.rod(pts, 24, 11, 40, red, normal=lambda p: U)
    for k in range(1, len(pts), 2):
        T.turned(w, pts[k] + U * 10, U, lambda v: (22 * math.sin(math.pi * (0.12 + 0.78 * v)), 40 * v), 7, 3, gold, thick=8)
    # snow and trees, each bough carrying its share
    snowy = lambda s, g: -850 + 26 * math.sin(s / 170 + 1) + 20 * math.cos(g / 140)
    w.part = "snow"
    for k in range(300):
        a = k * W.GOLDEN
        r = 760 * math.sqrt((k + 0.5) / 300)
        s, g = r * math.cos(a), r * math.sin(a)
        rut = min(abs(s - 430), abs(s + 430)) < 40 and g < 0
        w.plate(P(s, snowy(s, g) - 20 * rut, g), W.unit(U + T.round_about(U, a) * 0.16 * math.sin(k)), T.round_about(U, 2 * a), (66, 17, 76), gold if rut else pine)
    w.part = "track"
    for k in range(18):
        s, g = 520 + 22 * k, 560 - 46 * k
        p = P(s + 26 * (-1) ** k, snowy(s, g) + 22, g)
        if np.linalg.norm(p) < 1150:
            for z in (-1, 1):
                w.plate(p + S * z * 13, U, W.unit(S * 0.4 - G), (17, 10, 42), gold)
    w.part = "fir"
    placed = []
    k = m = 0
    while m < 30 and k < 700:
        a = k * W.GOLDEN
        r = 830 + 210 * ((k * 0.7549) % 1)
        k += 1
        p = P(r * math.cos(a), 0, r * math.sin(a))
        if any(np.linalg.norm(p - q) < 165 for q in placed) or any(np.linalg.norm(p - np.array(s["pos"]) + U * (np.array(s["pos"]) @ U)) < 310 for s in SHOTS.values()) or p @ S > 330 and p @ G > 0 or p @ G > 700 or p @ G < -640 and abs(p @ S) < 560:
            continue
        placed.append(p)
        m += 1
        half = math.sqrt(max(0, 1130 ** 2 - (r + 40) ** 2))
        lo = max(-half, -830)
        _fir(w, p + U * lo, min(half - lo, 760 + 160 * math.sin(m * 1.9)), 140, pine, 8, 8, snow=gold)
        if m % 4 == 0:
            w.sow(p * 0.9 + U * lo, U, W.BED)
    for d in T.spread(14, 131, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(1060, -130, 330).tolist(), "target": P(0, -110, 0).tolist(), "fov": 112},
    "front": {"pos": P(520, 620, 800).tolist(), "target": P(40, -40, 60).tolist(), "fov": 108},
    "seat": {"pos": P(-330, 830, 560).tolist(), "target": P(0, 60, -100).tolist(), "fov": 104},
    "runner": {"pos": P(930, -640, -260).tolist(), "target": P(300, -520, 200).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Sleigh", "membrane": "Snowdome", "cytoplasm": ("Snowday", "layers"), "sky": "Moosemorning"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Mass"), ("Butterfly", "Space"))]
HIVES = []
