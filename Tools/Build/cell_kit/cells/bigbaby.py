"""A cuckoo chick four times the size of its nest, with its mouth open, and a very small warbler standing on its head to feed it.

The core is the last thing that she put down.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bigbaby"
SEED = 3995
NAME = "He Takes After His Father"
DESCRIPTION = "There were five, to begin with. And then there was just the one, and she did think that was sad, but he was such a good eater. And he has come on. He came on ever so quickly. She has had to stop sitting on him, and stand on him. And his feet are over one side, and his bottom is over the other side, and there was a nest, there is still a bit of it round the middle, like a belt. And he says MORE. He can say it with his mouth full. And he does not look like her. She did say that to her sister. And her sister said, no. And she said, he takes after his father. And there was a long sort of a pause. And his father says it too, he has been stood on a post since April and he does not know what is going on at all. And then it says MORE, and she has gone, she has gone for another caterpillar. Fly in over the rim, round the light, into the mouth and out again quickly. He did say thank you, once. She thinks that is what it was."
ORIGIN = {
    "maker": "somebody who came by for ten seconds one morning in May",
    "today": "a flora feeds a bird",
    "needs": "a flora that feeds a bird, that feeds another bird, that does not stop",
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
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    for i in range(20):                                         # reeds, where she put it
        a = i * W.GOLDEN; r = 620 + 330 * ((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r)
        if b @ G > 120 and b @ S > -480:
            continue
        gy = land(b @ S, b @ G); H = 760 + 460 * ((i * 0.5698) % 1); lean = P(0.12 * math.sin(i), 0, 0.12 * math.cos(2 * i)); pts = [b + U * (gy + 20) + (U + lean * v) * H * v for v in np.linspace(0, 1, 9)]; r_ = [p for p in W.resample(pts, 60) if ok(p) and np.linalg.norm(p) < 1085]
        if len(r_) > 3:
            rod_(r_, 18, 16, leaf_, "reeds", 60)
            for m in range(3):
                p = r_[int(len(r_) * (0.4 + 0.2 * m)) - 1]; e = W.unit(T.round_about(U, i + 2.1 * m) + 0.7 * U); rod_([p + e * 20, p + e * 130, p + e * 230 - U * 60], 24, 6, leaf_, "reed leaves", 50)
    c = P(120, -150, -60); w.part = "great nest"                # there is still a bit of it round the middle
    for i in range(9):
        v = i / 8; r = 320 + 90 * math.sin(math.pi * v) ** 0.7; y = -470 + 240 * v
        for j in range(32):
            a = math.tau * (j + 0.5 * (i % 2)) / 32; e = P(math.cos(a), 0, math.sin(a)); p = P(600, y, 50) + e * r; t = W.unit(np.cross(U, e) + U * 0.45 * (1 if (i + j) % 2 else -1))
            if ok(p) and p @ U > land(p @ S, p @ G) + 12:
                w.plate(p, e, t, (30, 24, 92), leaf_ if (i * 7 + j) % 3 else second)
    # and he has come on
    f = W.unit(P(-0.55, 0.08, 0.83)); xx = W.unit(np.cross(U, f)); w.part = "great chick"
    solid(P(640, 10, 60), (S, W.unit(U - 0.2 * S), G), (290, 330, 350), 190, (62, 24, 74), subject, "great chick", keep=lambda e: True)
    nk = W.resample([P(560, 280, 110), P(500, 420, 160), P(430, 500, 220)], 48); T.stem(w, nk, lambda t: 140 - 20 * t, 15, 48, subject, thick=22)
    hd = P(400, 540, 300); hf = W.unit(P(-0.93, 0.18, 0.34)); hu = W.unit(U - hf * (U @ hf)); hx = np.cross(hu, hf); solid(hd, (hx, hu, hf), (200, 172, 195), 120, (56, 22, 58), subject, "great chick head", keep=lambda e: e[2] < 0.72)
    for s, tilt in ((1, 0.70), (-1, -0.80)):                    # MORE
        d = W.unit(hf + hu * tilt); n = W.unit(np.cross(hx, d)) * s
        for i in range(6):
            u = (i + 0.5) / 6; ww = 150 * (1 - u ** 2) + 14
            for j in range(5):
                q = hd + hf * 130 + d * (290 * u + 20) + hx * ww * (j - 2) * 0.5 + n * 26 * (1 - ((j - 2) / 2) ** 2); w.part = "great beak"; w.plate(q, n, d, (ww * 0.46, 24, 46), leaf_ if j in (0, 4) or i == 5 else second)
    solid(hd + hf * 140, (hx, hu, hf), (108, 76, 40), 34, (36, 18, 38), second, "great throat", keep=lambda e: e[2] < 0.1)
    for s in (-1, 1):
        e = hd + hx * s * 168 + hu * 52 + hf * 56; n = W.unit(hx * s + 0.35 * hf)
        for m in range(9):
            b = math.tau * m / 9; a1 = np.cross(n, U); a1 = W.unit(a1); a2 = np.cross(n, a1); w.part = "great chick eyes"; w.plate(e + n * 16 + (a1 * math.cos(b) + a2 * math.sin(b)) * 38, n, W.unit(-a1 * math.sin(b) + a2 * math.cos(b)), (17, 20, 25), second)
        w.plate(e + n * 24, n, U, (40, 20, 40), leaf_)
        sh = P(600, 110, 30 + 360 * s); tip = P(560, 230, 30 + 560 * s)       # they do that
        for i in range(8):
            v = i / 7; a = sh * (1 - v) + tip * v; d = W.unit(P(0.1, -0.95 + 0.7 * v, s * (0.5 + 0.5 * v))); L = 160 - 60 * v; q = [a + d * 30, a + d * L]
            if np.linalg.norm(q[1]) < 1085 and np.linalg.norm(q[0]) < 1085:
                rod_(q, 50, 18, subject if i % 2 else second, "great wings", 60)
        ft = P(470 + 110 * s, -190, 330); rod_([ft, ft + P(20 * s, 40, 150), ft + P(50 * s, -20, 230)], 46, 40, second, "great feet", 40); [rod_([ft + P(50 * s, -20, 230), ft + P(50 * s + 50 * m, -100, 262)], 26, 24, second, "great feet", 36) for m in (-1, 0, 1)]
    # and stand on him
    k = 1.5; wb = hd + hu * 228 + hf * 60; d = W.unit(hf * 0.75 - hu * 0.66); u = W.unit(hu * 0.75 + hf * 0.66); solid(wb, (hx, u, d), (44 * k, 46 * k, 72 * k), 44, (30 * k, 20, 32 * k), leaf_, "great warbler"); wh = wb + d * 92 * k; solid(wh, (hx, u, d), (32 * k, 32 * k, 36 * k), 24, (26 * k, 18, 27 * k), leaf_, "great warbler")
    rod_([wh + d * 36 * k, wh + d * 84 * k], 17, 16, second, "great warbler beak", 34)
    q0 = wh + d * 88 * k; rod_([q0 + hx * (70 - 23 * m) + u * 12 * math.sin(1.6 * m) for m in range(7)], 24, 22, subject, "great caterpillar", 23)
    for s in (-1, 1):
        w.part = "great warbler eyes"; w.plate(wh + hx * s * 35 * k + d * 8 + u * 10, hx * s, d, (17, 14, 17), second); rod_([wb + hx * s * 20 * k - u * 50 * k, wb + hx * s * 24 * k - u * 74 * k], 12, 12, second, "great warbler legs", 30); a = wb + hx * s * 48 * k + u * 24
        for m in range(4):
            e = W.unit(hx * s + u * (0.75 - 0.22 * m) - d * 0.38 * m); rod_([a + e * 14, a + e * (170 - 18 * m)], 30, 12, leaf_, "great warbler wings", 48)
    rod_([wb - d * 74 * k, wb - d * 160 * k + u * 20], 44, 14, leaf_, "great warbler", 44)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great caterpillar", "great warbler beak", "great warbler eyes", "great warbler legs", "great warbler", "great warbler wings", "great chick eyes", "great throat", "great beak", "great feet")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 230, 1070).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 420, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 960, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -300, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Cuckooclock", "cytoplasm": ("Firstouting", "even"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Midge", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
