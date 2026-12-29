"""An armchair, carried out to the edge of a wood because there was no room for it in the new house.

It was somebody's for forty years. The wood sat down in it the first night, and has not got up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "armchair"
SEED = 1549
NAME = "Whose Chair It Was"
DESCRIPTION = "There was no room for it in the new house, so they left it under the birches facing the good view. The core has sat down in it and will not be moved. Go over the arm and round behind the core, out where the stuffing is coming through the back, then down and under, among the springs. The slippers are where they always were."
ORIGIN = {
    "maker": "an upholsterer, a pound of brass nails, and forty years of the same person",
    "today": "a flora has no lap",
    "needs": "a dead flora with a hollow worn into it, and a living one that comes to sit there",
}
U = W.unit(np.array([0.04, 0.99, 0.1]))
G = W.unit(np.array([0.8, 0.0, 0.6]) - U * (np.array([0.8, 0.0, 0.6]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


SEAT, FLOOR_ = -448.0, -872.0


def back(s, v, r=0.0):
    """The back of the chair, buttoned: `r` is how far out from the stuffing, toward the sitter."""
    t = (v - SEAT) / 1290
    tuft = 17 * math.cos(s / 145 * math.pi) * math.cos((v - SEAT) / 170 * math.pi)
    return P(s, v, -468 - 105 * t + 40 * (s / 460) ** 2 + (tuft if r == 0 else 0) - r)


def crest(s):
    return 780 + 66 * math.cos(s / 470 * math.pi / 1.15)


def land(s, g):
    r = math.hypot(s, g)
    return -min(-FLOOR_ + 12 * math.sin(s / 80) * math.cos(g / 90), math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def build(w):
    green, cloth, brass = W.TEAMS
    rng = np.random.default_rng(SEED)
    hole = lambda s, v: math.hypot((s - 205) / 150, (v - 330) / 190) < 1
    w.part = "back"
    ss = np.linspace(-462, 462, 15)
    n = 21
    for side in (0, 1):
        f = lambda t, s: back(s, SEAT + (crest(s) - SEAT) * t, 118 * side)
        T.sheet(w, f, np.linspace(0, 1, n + 1), ss, cloth, thick=15, fill=0.93,
                skip=lambda i, j: hole((ss[j] + ss[j + 1]) / 2, SEAT + (crest(ss[j]) - SEAT) * (i + 0.5) / n))
    f = lambda t, s: back(s, crest(s) + 30 * math.sin(t * math.pi), 118 * t)
    T.sheet(w, f, np.linspace(0, 1, 4), np.linspace(-470, 470, 17), cloth, thick=15)
    w.part = "buttons"
    for j in range(8):
        for i in range(-3, 4):
            s, v = 145 * (i + 0.5 * (j % 2)), SEAT + 170 * (j + 0.5 * 0) + 85
            if abs(s) < 450 and v < crest(s) - 60 and not hole(s, v):
                w.plate(back(s, v) + G * 22, G, U, (34, 22, 34), brass)
    # the wings, that kept the draught off
    w.part = "wings"
    for z in (-1, 1):
        for q in (0, 1):
            f = lambda t, x: P(z * (478 + 62 * q + 34 * math.sin(math.pi * x)), -60 + (crest(462) + 60 + 20 * math.sin(math.pi * x)) * t, -540 + x * (90 + 270 * math.sin(0.35 + 2.3 * t) ** 1.2))
            T.sheet(w, f, np.linspace(0, 1, 14), np.linspace(0, 1, 5), cloth, thick=15)
        g = lambda t, x: P(z * (478 + 62 * x), -60 + (crest(462) + 60) * t, -540 + (90 + 270 * math.sin(0.35 + 2.3 * t) ** 1.2) + 26 * math.sin(math.pi * x))
        T.sheet(w, g, np.linspace(0, 1, 16), np.linspace(0, 1, 3), brass, thick=14)
    # the arms: a roll along the top, a scroll at the front, and a side below
    w.part = "arms"
    for z in (-1, 1):
        c = lambda g: P(z * 590, -96, g)
        for q, dom in ((0, cloth),):
            f = lambda t, a: c(-470 + 900 * t) + S * z * 104 * math.cos(a) + U * 92 * math.sin(a)
            T.sheet(w, f, np.linspace(0, 1, 15), np.linspace(-0.75, math.pi + 0.55, 11), dom, thick=18)
        for x, r in ((z * 496, 0), (z * 660, 1)):
            f = lambda t, v: P(x + z * 10 * math.sin(math.pi * v), -690 + 530 * v, -470 + 890 * t)
            T.sheet(w, f, np.linspace(0, 1, 14), np.linspace(0, 1, 9), cloth, thick=15, skip=lambda i, j: r and z > 0 and 4 <= i <= 7 and 2 <= j <= 5)
        path = [c(446) + (S * z * math.cos(a) + U * math.sin(a)) * (100 - 11.5 * a) for a in np.linspace(-0.6, 7.6, 34)]
        w.rod(path, 22, 24, 30, brass, normal=lambda p: G)
        for k in range(9):                                      # brass nails down the front of the arm
            w.plate(P(z * (510 + 136 * (k % 2)), -200 - 58 * k, 438), G, U, (24, 22, 24), brass)
        T.sheet(w, lambda t, x: P(z * (506 + 146 * x), -690 + 500 * t, 428), np.linspace(0, 1, 9), np.linspace(0, 1, 4), cloth, thick=15)
    # the cushion, sat in
    w.part = "cushion"
    dip = lambda s, g: SEAT - 14 - 16 * math.cos(s / 480 * math.pi / 2) * math.cos(g / 480 * math.pi / 2)
    split = lambda s, g: math.hypot((s + 250) / 120, (g - 270) / 60) < 1
    gs, xs = np.linspace(-450, 490, 16), np.linspace(-482, 482, 16)
    T.sheet(w, lambda g, s: P(s, dip(s, g), g), gs, xs, cloth, thick=15, skip=lambda i, j: split((xs[j] + xs[j + 1]) / 2, (gs[i] + gs[i + 1]) / 2))
    T.sheet(w, lambda t, s: P(s, SEAT - 10 - 118 * t, 494 + 46 * math.sin(math.pi * t)), np.linspace(0, 1, 5), xs, cloth, thick=15)
    for k in range(24):
        w.plate(P(-466 + 40.5 * k, SEAT - 4, 512), G, S, (14, 14, 36), brass)
        w.plate(P(-466 + 40.5 * k, SEAT - 134, 512), G, S, (14, 14, 36), brass)
    T.sheet(w, lambda t, s: P(s, -604 - 92 * t, 470), np.linspace(0, 1, 3), np.linspace(-500, 500, 17), cloth, thick=15)
    # the springs, most of which are still trying
    w.part = "springs"
    for i, s in enumerate((-330, 0, 330)):
        for j, g in enumerate((-310, 20, 330)):
            down = 210 + 70 * math.sin(3 * i + 5 * j)
            path = [P(s + 62 * math.cos(a), SEAT - 60 - down * a / (4 * math.tau), g + 62 * math.sin(a)) for a in np.linspace(0, 4 * math.tau, 46)]
            w.rod([p for p in path if np.linalg.norm(p) < 1120], 13, 13, 42, brass)
    for q, (a0, d) in enumerate(((P(205, 330, -640), W.unit(P(0.3, 0.1, -1))), (P(-250, SEAT, 270), W.unit(P(-0.1, 1, 0.5))))):
        h = T.round_about(d, 0)
        k = np.cross(d, h)
        path = [a0 + d * (26 * a / 2) + (h * math.cos(a) + k * math.sin(a)) * 46 for a in np.linspace(0, 3 * math.tau, 32)]
        w.rod([p for p in path if np.linalg.norm(p) > 440], 13, 13, 36, brass)
    w.part = "stuffing"                                         # horsehair and moss, coming out of the back
    for m in range(90):
        a, r = m * W.GOLDEN, 1.0 * math.sqrt((m + 0.5) / 90)
        p = P(205 + 165 * r * math.cos(a), 330 + 200 * r * math.sin(a), -640 - 90 * abs(math.sin(m * 1.9)))
        if r > 0.62:
            h = W.unit(T.round_about(-G, m) - G * 0.8 - U * 0.3)
            w.plate(p, T.round_about(h, m), h, (15, 12, 84), green)
    # four turned legs
    w.part = "legs"
    for s, g in ((-575, 400), (575, 400), (-520, -430), (520, -430)):
        prof = [(58, -692), (58, -720), (34, -738), (56, -764), (62, -790), (40, -824), (30, -852), (44, -866)]
        T.turned(w, P(s, 0, g), U, lambda t: prof[min(7, int(round(t * 7)))], 9, 7, brass, thick=16)
    # the floor of the wood, and what has come to sit down
    w.part = "floor"
    for m in range(520):
        a, r = m * W.GOLDEN, 1120 * math.sqrt((m + 0.5) / 520)
        s, g = r * math.cos(a), r * math.sin(a)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 720 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (70, 20, 76), green)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)
        if m % 3 == 0 and r > 640 and clear(p + up * 80, 220):
            for q in range(5):
                h = W.unit(up * (0.9 + 0.2 * q) + T.round_about(up, 1.26 * q + m))
                w.rod([p + h * t - up * 0.0016 * t * t * (3 - q * 0.4) for t in (0, 50, 100, 150)], 24, 10, 52, green, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "moss"
    for m in range(210):                                        # moss, over the left arm and down
        t, a = (m * 0.618) % 1, -0.6 + 3.6 * ((m * 0.414) % 1)
        if t < 0.30 + 0.5 * math.sin(a * 0.9) ** 2:
            c = P(-590, -96, -470 + 900 * t)
            o = -S * math.cos(a) + U * math.sin(a)
            w.plate(c + o * 122, o, T.round_about(o, m), (40, 18, 46), green)
    w.part = "ivy"
    for z, x0 in ((1, 640), (1, 520), (-1, 610)):
        path = [P(z * (x0 - 150 * t * (x0 < 600)), -860 + 1560 * t, -640 - 50 * math.sin(3 * t) - 26 * math.sin(11 * t + x0)) for t in np.linspace(0, 1, 34)]
        w.rod(path, 15, 13, 48, green)
        for k, p in enumerate(path[2:]):
            h = W.unit(S * math.cos(2.4 * k) + U * math.sin(2.4 * k) - G * 0.5)
            T.leaf(w, p + h * 14, h, W.unit(-G + 0.4 * U), 88, 62, green, fold=0.3, thick=13)
    def cap(foot, up, h, r, dom, stalk):
        w.rod([foot + up * h * t for t in (0, 0.34, 0.67, 1)], r * 0.32, r * 0.32, h / 2.8, stalk)
        T.turned(w, foot + up * h, up, lambda t: (r * math.cos(t * 1.48), r * 0.62 * math.sin(t * 1.48)), 11, 4, dom, thick=13)
    w.part = "toadstools"
    for k, (s, g, h, r) in enumerate(((330, 380, 96, 62), (410, 330, 62, 40), (250, 420, 58, 36), (415, 430, 48, 32))):
        cap(P(s, SEAT - 6, g), W.unit(U + S * 0.06 * k), h, r, brass, green)
    for k in range(9):
        a = 0.5 + 0.21 * k
        s, g = 820 * math.cos(a) * (1 + 0.1 * math.sin(3 * k)), 820 * math.sin(a)
        p = P(s, land(s, g) + 10, g)
        if clear(p, 260):
            cap(p, W.unit(U - p * U.dot(U) * 0.0001), 100 + 50 * abs(math.sin(2 * k)), 58 + 26 * abs(math.sin(2 * k)), brass, green)
    # the slippers
    w.part = "slippers"
    for z in (-1, 1):
        c = P(108 * z, -838, 650 + 26 * z)
        out = lambda a: (62 + 10 * math.cos(2 * a)) * (1 if math.sin(a) > 0 else 0.86)
        T.sheet(w, lambda q, a: c + S * out(a) * q * math.cos(a) + G * 138 * q * math.sin(a), np.linspace(0.05, 1, 3), np.linspace(0, math.tau, 15), brass, thick=16)
        T.sheet(w, lambda t, a: c + S * 66 * math.cos(a) * (1 - 0.25 * t) + U * (14 + 66 * math.sin(a)) + G * (134 - 122 * t), np.linspace(0, 1, 5), np.linspace(0.1, math.pi - 0.1, 7), brass, thick=14)
    # three birches behind
    w.part = "birches"
    for k, (s, g, lean) in enumerate(((-800, -430, -0.12), (780, -480, 0.14), (-250, -900, 0.05))):
        foot = P(s, land(s, g), g)
        H = 1180 if k < 2 else 1050
        path = [foot + U * H * t + P(s, 0, g) * (-0.10 * t) + S * 700 * lean * t * t * 0.4 for t in np.linspace(0, 1, 15)]
        path = [p for p in path if np.linalg.norm(p) < 1110]
        T.stem(w, path, lambda t: 46 - 22 * t, 7, 66, lambda k_, i: brass if (k_ * 5 + i * 3) % 11 == 0 else green, thick=14)
        m = len(path)
        for q in range(26):
            p = path[int(m * (0.50 + 0.48 * q / 26))]
            o = T.round_about(U, q * W.GOLDEN + k)
            h = W.unit(o + U * 0.5)
            L = 250 - 5 * q
            tw = [p + h * L * t - U * 190 * t * t for t in np.linspace(0, 1, 5)]
            if any(np.linalg.norm(x) > 1140 or np.linalg.norm(x) < 700 or not clear(x, 260) for x in tw):
                continue
            w.rod(tw, 13, 11, L / 4.2, green)
            for j, x in enumerate(tw[1:]):
                for y in (-1, 1):
                    d = W.unit(np.cross(U, o) * y + o * 0.4 - U * 0.5)
                    T.leaf(w, x + d * 10, d, W.unit(U + o * 0.5), 74, 50, brass, fold=0.3, thick=12)
    for d in T.spread(14, 191, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(360, 250, 1050).tolist(), "target": P(0, 20, -60).tolist(), "fov": 112},
    "arm": {"pos": P(-1010, 220, 420).tolist(), "target": P(0, 0, -40).tolist(), "fov": 106},
    "behind": {"pos": P(330, 420, -990).tolist(), "target": P(60, 60, 0).tolist(), "fov": 108},
    "under": {"pos": P(-250, -800, 590).tolist(), "target": P(80, -560, -120).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Hermitcrab", "membrane": "Spillikins", "cytoplasm": ("Button", "layers"), "sky": "Backbackhesaid"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Beetle", "Charge"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Butterfly", "Space"))]
HIVES = []
