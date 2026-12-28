"""A wood in the middle of the night with somebody's eyes in every gap between the trees, all sizes, and every one of them turned the same way.

They were here first and it was quiet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "nighteyes"
SEED = 4073
NAME = "Those Are Two Holes in a Tree"
DESCRIPTION = "There is nobody here. It is only a wood. It is only the wood that was here this afternoon, with the lights off. And that is a tree, and that is a tree, and those are two holes in a tree. And they went out. And they came on again. And that is not anybody. And if you say hello, very politely, there is a little bit of shuffling, and then there is nobody here. There are some great big ones over there, low down, that have not blinked since you came in. And there are some tiny ones, a whole row of them, like buttons, all along that branch, and one pair on the end that is late. And they are not cross. They would just like to know what you are doing up. And if you are going to be long. And whether that is a sandwich. Fly in between the two big trees, round the light, along in front of everybody, and out over the top. Do not run. It is only that they will all want to come."
ORIGIN = {
    "maker": "the dark, and somebody who thought they heard something",
    "today": "a flora stands there",
    "needs": "a flora that was asked, and said it had not seen anybody",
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
    big = []
    for i in range(20):                                         # it is only a wood
        a = i * W.GOLDEN + 0.2; r = 520 + 330 * math.sqrt((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r)
        if (b @ G > 380 and abs(b @ S) < 330) or any(np.linalg.norm(b - q) < 215 for q in big):
            continue
        big.append(b); g0 = land(b @ S, b @ G); R = 29 + 19 * ((i * 0.5698) % 1); e = T.round_about(U, i); tp = math.sqrt(max(0, 1060 ** 2 - r * r)); pts = [b + U * y + e * 34 * math.sin((y + 560) / 230 + i) for y in np.arange(g0 + 24, tp, 60)]; pts = [p for p in pts if ok(p)]; w.part = "great trunks"
        T.stem(w, pts, lambda t: R * (1.5 - 0.95 * t), 7, 60, second, thick=8); n = len(pts)
        for m in range(4):
            v = math.tau * m / 4 + i; o = P(math.cos(v), 0, math.sin(v)); rod_([b + U * (g0 + 90) + o * R * 1.3, b + U * (g0 + 26) + o * (R + 96)], 26, 24, leaf_, "great roots", 44)
        for m in range(7):                                      # and fingers on everything
            k = min(n - 2, int(n * (0.42 + 0.085 * m))); v = 2.4 * m + i; o = P(math.cos(v), 0, math.sin(v)); L = 200 - 14 * m; p0 = pts[k] + o * R * 0.8; q = [p0, p0 + o * L * 0.45 + U * 46, p0 + o * L * 0.8 + U * 22, p0 + o * L + U * 84]; rod_(q, 18, 17, leaf_, "great boughs", 40)
            for s in (-1, 1):
                x = np.cross(U, o); rod_([q[2], q[2] + x * s * 46 + o * 30 + U * 14, q[2] + x * s * 66 + o * 74 - U * 20], 12, 12, leaf_, "great boughs", 34)
    look = P(0, -40, 1090)
    def eyes(c, r, gap, lid, tag, slit):                        # and that is not anybody
        f = W.unit(look - c); f = W.unit(f + 0.15 * U); x = W.unit(np.cross(U, f)); u = np.cross(f, x)
        for s in (-1, 1):
            o = c + x * s * gap
            for j in range(12):
                b = math.tau * (j + 0.5) / 12; d = x * math.cos(b) + u * math.sin(b)
                if d @ u < lid:
                    w.part = tag; w.plate(o + d * r * 0.70, W.unit(f + 0.35 * d), d, (math.tau * r / 12 * 0.94, max(14, r * 0.38), r * 0.62), subject)
            w.part = tag + " pupils"; pw, ph = (r * 0.26, r * 0.92) if slit else (r * 0.56, r * 0.56); w.plate(o + f * r * 0.38, f, u, (max(10, pw), max(12, r * 0.22), max(12, ph)), leaf_)
            if lid < 0.9:
                rod_([o + x * (-r * 0.95) + u * r * lid + f * 8, o + u * r * (lid + 0.24) + f * 12, o + x * r * 0.95 + u * r * lid + f * 8], max(12, r * 0.24), max(14, r * 0.3), second, tag + " lids", max(24, r * 0.6))
    seen = []
    for c, r, gap, lid, slit in ((c, 1.4 * r, 1.4 * gap, lid, slit) for c, r, gap, lid, slit in ((P(-610, -330, 420), 96, 128, 0.62, False), (P(640, 60, 330), 78, 104, 1.1, True), (P(-560, 330, 300), 62, 84, 1.1, False), (P(330, -390, 560), 50, 66, 0.55, True), (P(470, 480, 250), 52, 70, 0.7, False), (P(-300, 640, 210), 66, 88, 0.45, False), (P(-760, 40, 120), 58, 76, 0.7, True), (P(760, -250, 120), 66, 88, 1.1, False), (P(110, 690, -60), 58, 78, 1.1, True), (P(-350, -440, 560), 34, 46, 1.1, False))):
        eyes(c, r, gap, lid, "great eyes", slit); seen.append((c, r + gap))
    for i in range(150):                                        # a whole row of them, like buttons
        a = i * W.GOLDEN; r = 500 + 420 * math.sqrt((i * 0.7549) % 1); c = P(math.cos(a) * r, -440 + 1000 * ((i * 0.5698) % 1), math.sin(a) * r); k = 24 + 20 * ((i * 0.31) % 1)
        if ok(c) and np.linalg.norm(c) < 1040 and not (c @ G > 560 and abs(c @ S) < 330) and all(np.linalg.norm(c - q) > z + 60 for q, z in seen) and min(np.linalg.norm(P(c @ S - b @ S, 0, c @ G - b @ G)) for b in big) > 80:
            f = W.unit(look - c); x = W.unit(np.cross(U, f)); u = np.cross(f, x); seen.append((c, k * 2)); w.part = "little eyes"
            for s in (-1, 1):
                w.plate(c + x * s * k * 0.92, f, u, (k * 1.25, 18, k * (1.25 if i % 3 else 0.6)), subject); w.part = "little eyes pupils"; w.plate(c + x * s * k * 0.92 + f * 18, f, u, (max(9, k * 0.42), 10, max(9, k * 0.5)), leaf_); w.part = "little eyes"
    for i in range(110):
        a = i * W.GOLDEN; r = 330 + 640 * math.sqrt((i * 0.7549) % 1); p = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(p @ S, p @ G)
        for m in range(4):
            v = a + 1.57 * m; e = W.unit(U + 0.75 * P(math.cos(v), 0, math.sin(v))); q = p + U * (g0 + 26) + e * 44
            if ok(q):
                w.part = "ferns"; w.plate(q, W.unit(U * 0.6 - P(math.cos(v), 0, math.sin(v))), e, (22, 10, 84), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes pupils", "great eyes lids", "great eyes", "little eyes pupils", "little eyes")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-30, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, -60, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 640, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(190, -330, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Thelastcleanone", "cytoplasm": ("Nightwatch", "layers"), "sky": "Hadathought"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
