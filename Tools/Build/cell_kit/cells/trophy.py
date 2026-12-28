"""A silver cup with two handles on a plinth in a wood, filled to the brim with the core.

It is for coming second. There was only the one entry.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "trophy"
SEED = 2003
NAME = "Highly Commended"
DESCRIPTION = "There was a show in the wood, for the biggest of anything, and the judges walked round it twice and took a long time over their tea. They gave this for second place. Nobody was first. Fly in through the dent, up round the core, over the brim, and out through one of the handles. All of the names on the plinth are the same name. It has been polished every Sunday since, by somebody who still thinks that there has been a mistake."
ORIGIN = {
    "maker": "a silversmith, for the Society",
    "today": "whoever holds the cell holds the core, and nothing is written down",
    "needs": "a dead flora shaped like a cup, that keeps a plate on its plinth for every team that has held the cell",
}
U = W.unit(np.array([-0.05, 0.99, 0.06]))
G = W.unit(np.array([0.71, 0.08, 0.7]) - U * (np.array([0.71, 0.08, 0.7]) @ U))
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
    leaf_, ribbon, silver = W.TEAMS
    ring_ = lambda a: S * math.cos(a) + G * math.sin(a)
    n = 64
    A = [math.tau * i / n for i in range(n + 1)]
    prof = [(592, 176), (566, 140), (548, 90), (538, 30), (530, -40), (522, -110), (506, -180), (478, -250), (436, -318), (376, -382), (300, -440), (214, -488), (134, -526), (82, -566), (62, -610), (70, -648), (112, -676)]
    f = lambda a, j: ring_(a) * prof[int(j)][0] + U * prof[int(j)][1]
    dent = lambda i, j: math.hypot((((i - 22 + 32) % 64) - 32) * 0.95, (j - 5.6) * 1.05) < 3.7 + 0.7 * math.sin(1.9 * i + 2 * j)
    w.part = "cup"
    T.sheet(w, f, A, list(range(len(prof))), lambda i, j: ribbon if j in (2, 14) else silver, skip=lambda i, j: dent(i, j), thick=15)
    w.ring(U * 186, U, 596, 30, 24, 74, silver)
    w.part = "flutes"                                           # petals beaten up from the foot of the bowl
    for k in range(16):
        a = math.tau * (k + 0.5) / 16
        if dent(int(a / math.tau * n), 8):
            continue
        pts = [ring_(a) * (r + 22) + U * (u - 12) for r, u in ((230, -484), (330, -424), (420, -346), (482, -262))]
        w.rod(W.resample(pts, 36), 58, 15, 33, silver, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * (0.15 + 0.7 * t)))
    w.part = "knop"
    T.turned(w, U * -652, U, lambda t: (92 * math.sin(math.pi * (0.10 + 0.80 * t)), 76 * t), 18, 5, ribbon, thick=14)
    T.turned(w, U * -672, -U, lambda t: (104 + 190 * t ** 1.7, 84 * t), 30, 4, silver, thick=14)
    w.part = "plinth"                                           # three steps, and a plate for each year
    for u, r, h in ((-800, 330, 72), (-880, 420, 76)):
        for k in range(8):
            a = math.tau * k / 8 + math.tau / 16
            o = ring_(a)
            x = np.cross(U, o)
            wd = 2 * r * math.tan(math.pi / 8)
            for i in range(5):
                w.plate(o * r + x * wd * ((i + 0.5) / 5 - 0.5) + U * u, o, x, (h, 16, wd / 5 * 0.94), ribbon)
            for i in range(4):
                w.plate(o * (r - 34) + x * (wd - 26) * ((i + 0.5) / 4 - 0.5) + U * (u + h / 2 + 2), U, x, (62, 15, (wd - 26) / 4 * 0.94), ribbon)
            if u > -850 or True:
                w.plate(o * (r + 19) + U * u, o, x, (44, 13, 108), silver)
                for j in (-1, 1):
                    w.plate(o * (r + 34) + U * (u + 9 * j), o, x, (7, 11, 78 - 14 * j), leaf_)
    w.part = "handles"
    for z in (-1, 1):
        pts = [P(z * 548, 60, 0), P(z * 660, 200, 0), P(z * 800, 270, 0), P(z * 925, 200, 0), P(z * 960, 30, 0), P(z * 890, -140, 0), P(z * 740, -250, 0), P(z * 590, -300, 0), P(z * 480, -290, 0)]
        T.stem(w, W.resample(pts, 38), lambda t: 38 + 14 * math.sin(math.pi * t), 11, 38, silver, thick=14)
        curl = [P(z * (925 + 62 * math.cos(v)), 230 + 62 * math.sin(v), 0) for v in np.linspace(-0.6, 3.6, 10)]
        w.rod([p for p in curl if np.linalg.norm(p) < 1140], 40, 26, 28, silver, taper=lambda t: 1.1 - 0.6 * t)
        T.turned(w, P(z * 800, 306, 0), U, lambda t: (34 * math.sin(math.pi * (0.1 + 0.85 * t)), 66 * t), 10, 4, silver, thick=12)
        w.part = "ribbons"                                      # tied on with a bow, second place's colours
        c = P(z * 960, 20, 0)
        for q in (-1, 1):
            loop = [c + G * q * (30 + 110 * math.sin(v)) + U * (70 * math.sin(2 * v)) + S * z * 40 for v in np.linspace(0.1, math.pi - 0.1, 13)]
            w.rod([p for p in loop if np.linalg.norm(p) < 1145], 52, 13, 27, ribbon)
            end = [c + G * q * (30 + 90 * t + 30 * math.sin(7 * t)) - U * 560 * t + S * z * (40 - 170 * t + 26 * math.sin(9 * t + q)) for t in np.linspace(0.03, 1, 18)]
            w.rod([p for p in end if np.linalg.norm(p) < 1145 and p @ U > land(p @ S, p @ G) + 14], 56, 13, 33, ribbon)
        w.part = "handles"
    w.part = "laurels"                                          # a wreath on the front of it, round a very small 2
    fr = lambda x, y: ring_(math.pi / 2 - x / 530) * (np.interp(-y, [-90, 40, 110, 180, 250, 318], [548, 530, 522, 506, 478, 436]) + 24) + U * y
    for z in (-1, 1):
        for k in range(9):
            a = -math.pi / 2 + z * (0.22 + 0.29 * k)
            p = fr(170 * math.cos(a), -60 + 170 * math.sin(a))
            q = fr(170 * math.cos(a + z * 0.25), -60 + 170 * math.sin(a + z * 0.25))
            o = W.unit(P(p @ S, 0, p @ G))
            d = W.unit(q - p)
            side = np.cross(o, d)
            w.plate(p, o, d, (13, 13, 42), leaf_)
            for s_ in (-1, 1):
                w.plate(p + side * s_ * 26 + d * 14 + o * 8, W.unit(o + side * s_ * 0.3), W.unit(d + side * s_ * 0.8), (24, 13, 56), leaf_)
    two = [(-52, 30), (-34, 66), (4, 78), (42, 60), (48, 22), (16, -18), (-24, -56), (-56, -92), (-10, -92), (56, -92)]
    pts = W.resample([fr(-x, -56 + y) for x, y in two], 24)
    for p, q in zip(pts, pts[1:]):
        o = W.unit(P(p @ S, 0, p @ G))
        w.plate((p + q) / 2 + o * 6, o, q - p, (26, 15, np.linalg.norm(q - p) * 0.9), ribbon)
    w.part = "lid"                                              # leaned against the plinth, with a little marrow on it
    c = P(410, -660, 430)
    ax = W.unit(P(0.45, 0.55, 0.62))
    T.turned(w, c, ax, lambda t: (206 * math.cos(1.35 * t) + 6, 120 * math.sin(1.35 * t)), 26, 6, silver, thick=14)
    x = W.unit(np.cross(ax, U))
    T.turned(w, c + ax * 158 - x * 76, x, lambda t: (36 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.6, 152 * t), 10, 7, leaf_, thick=13)
    w.part = "marrow"                                           # and the entry itself, behind, looking hurt
    c = P(-330, land(-330, -560) + 128, -560)
    d = W.unit(P(0.93, 0.05, 0.36))
    T.turned(w, c - d * 235, d, lambda t: (104 * math.sin(math.pi * (0.05 + 0.90 * t)) ** 0.55, 470 * t), 24, 12, lambda i, j: leaf_ if i % 4 < 2 else silver, thick=14, flute=lambda a: 1 + 0.05 * math.cos(12 * a))
    w.rod([c + d * (240 + 90 * t) + U * 70 * t * t for t in np.linspace(0, 1, 5)], 26, 26, 28, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (foot @ G > -200 and abs(foot @ S) < 700 or foot @ G < 0 and foot @ S < 0 and foot @ G > -900):
            tree(w, foot, 980, 48, ribbon, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (p @ G > -200 and abs(p @ S) < 700 or p @ G < 0 and p @ S < 0 and p @ G > -900):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(200, 240, 1090).tolist(), "target": P(0, -20, 0).tolist(), "fov": 118},
    "dent": {"pos": P(-880, 90, 720).tolist(), "target": P(0, -20, 0).tolist(), "fov": 112},
    "brim": {"pos": P(300, 960, 450).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "marrow": {"pos": P(-240, -150, -1100).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Teapot", "membrane": "Teacupstorm", "cytoplasm": ("Star", "layers"), "sky": "Woodland"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
