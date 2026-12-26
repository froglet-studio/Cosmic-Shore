"""A great heap of autumn leaves raked up round the core, with a rake leaning on it and a pair of boots sticking out of the top.

It took all morning to rake.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "leafpile"
SEED = 3739
NAME = "Three Two One"
DESCRIPTION = "It took all morning. He did the lawn and he did the path and he did round the back of the shed, and he got it all in one heap, and it was as high as he was. And he went in to get the bags. He was gone for the time it takes to get some bags. And there was a sort of a rustle. And when he came out it was not a heap any more, it was more of an area. And there were two boots sticking out of it, and they were laughing. And he stood there with the bags. And he looked at the area. And he put the bags down, quite carefully, and he put his glasses in his top pocket, and he went back as far as the fence. Fly in where somebody else has, round the light, up between the boots, and down with the ones that are still coming down. They smell of tea. Do it again."
ORIGIN = {
    "maker": "a chestnut, a maple, a windy week, and a man with a rake",
    "today": "a flora drops its leaves one at a time and does not look back",
    "needs": "a flora with everything it ever dropped put back together, for about a minute",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    front = W.unit(G * 0.96 + S * 0.20 + U * 0.08)
    def leaf(p, n_, h, L, k):
        """Five fingers and a stalk."""
        n_ = W.unit(n_); h = W.unit(h - n_ * (h @ n_)); x = np.cross(n_, h); dm = subject if k % 5 < 3 else second
        if not ok(p) or np.linalg.norm(p) > 1080:
            return
        w.plate(p + h * L * 0.10, n_, h, (L * 0.30, 9, L * 0.88), dm)
        for z in (-1, 1):
            d = W.unit(h * 0.35 + x * z); w.plate(p + d * L * 0.36, W.unit(n_ + 0.25 * x * z), d, (L * 0.25, 9, L * 0.40), dm)
        if k % 2:
            w.plate(p - h * L * 0.52, n_, h, (8, 8, L * 0.30), leaf_)
    w.part = "great heap"
    n = 470
    for i, d in enumerate(W.fibonacci(n)):
        d = np.asarray(d); sp = 1 + 0.55 * max(0, -(d @ U)) ** 1.0
        if d @ front > 0.70 + 0.07 * math.sin(5 * math.atan2(d @ U, d @ S)):
            continue
        for lay in (0, 1):
            if lay and i % 2:
                continue
            r = (560 + 96 * lay + 70 * ((i * 0.7549) % 1)) * (1 + 0.24 * max(0, -(d @ U)) * (1 - abs(d @ U)) * 2)
            leaf(d * r, d + 0.55 * T.round_about(d, 2.1 * i + lay), T.round_about(d, 1.3 * i + 2 * lay), 124, i + 3 * lay)
    w.part = "great spill"                                      # more of an area
    for i in range(170):
        a, r = i * W.GOLDEN, 470 + 520 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); p = P(s, land(s, g_) + 34, g_)
        if clear(p, 220):
            leaf(p, U + 0.35 * T.round_about(U, i), T.round_about(U, 2 * i), 104, i)
    w.part = "falling"                                          # the ones that are still coming down
    for i in range(80):
        a, r = i * W.GOLDEN + 1, 300 + 600 * ((i * 0.7549) % 1); y = 120 + 830 * ((i * 0.5698) % 1); p = P(r * math.cos(a), y, r * math.sin(a))
        if 800 < np.linalg.norm(p) < 1060 and clear(p, 240):
            leaf(p, T.round_about(U, i) + 0.6 * U, T.round_about(U, 2.3 * i), 104, i)
    for z in (-1, 1):                                           # and they were laughing
        b = P(z * 105 + 10, 640, -20 + 30 * z); d = W.unit(P(0.26 * z + 0.10, 1, 0.12)); run = [b + d * t for t in np.linspace(0, 280, 9)]
        w.part = "great boots"; T.stem(w, run, lambda t: 62 - 12 * t, 12, 34, lambda k, i: second if k == 1 else leaf_, thick=17)
        f = W.unit(P(0.75 * z, 0.15, 0.62)); f = W.unit(f - d * (f @ d)); x = np.cross(d, f); c = b + d * 312
        for m in range(8):
            q = c + f * (-44 + 27 * m); wd = 50 + 12 * math.sin(math.pi * m / 7); hi = 30 - 2.4 * m
            w.part = "great boots"
            for s in (-1, 1):
                w.plate(q + x * s * wd * 0.86, x * s, f, (72 - 4 * m, 16, 25), leaf_)
            w.plate(q - d * hi, -d + 0.3 * f, f, (wd * 1.6, 15, 25), leaf_); w.part = "great soles"; w.plate(q + d * 40, d, f, (wd * 1.95, 18, 20 if m % 2 else 25), second)
    b = P(-560, land(-560, 600) + 30, 600); e = P(-330, 700, 330); w.part = "great rake"; h = W.unit(e - b)
    run = [p for p in W.resample([b + (e - b) * t for t in np.linspace(0.08, 1.12, 30)], 36) if ok(p)]
    T.stem(w, run, lambda t: 19, 6, 36, leaf_, thick=12)
    tp = run[-1]; f = W.unit(P(0.55, 0.62, 0.55) - h * 0.2); x = W.unit(np.cross(h, G)); y = np.cross(h, x)
    for m in range(15):
        a = (m - 7) * 0.105; d = W.unit(h * math.cos(a) + x * math.sin(a)); pts = [tp + d * r for r in np.linspace(20, 215, 7)] + [tp + d * 235 + y * 34]
        w.part = "great rake tines"
        for a_, b_ in zip(pts, pts[1:]):
            if ok((a_ + b_) / 2) and np.linalg.norm(b_) < 1095:
                w.plate((a_ + b_) / 2, y, W.unit(b_ - a_), (9, 11, np.linalg.norm(b_ - a_) * 0.92), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great soles", "great boots", "great rake tines", "great rake")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(90, 170, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 330, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Meander", "membrane": "Wicker", "cytoplasm": ("Oakfall", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Ladybird", "Charge"), ("Beetle", "Mass"), ("Moth", "Space"), ("Wisp", "Time"), ("Grasshopper", "Mass"))]
HIVES = []
