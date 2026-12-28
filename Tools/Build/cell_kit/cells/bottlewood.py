"""A wood growing inside a corked glass jar with the core for its weather, and a cat looking in.

Nobody has watered it for sixty years and it has not said a word.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bottlewood"
SEED = 4111
NAME = "It Makes Its Own Weather"
DESCRIPTION = "It has not been opened since it was put there. It is just some moss, and some ferns, and a handful of dirt off the garden, and a cork. And that was sixty years ago. And it has been getting on with it. It breathes out, and then it breathes that in again. And in the afternoon there is a cloud, up at the top, by the cork. And at tea time it rains. It is always the same rain. It is the same rain that it was in the first week, it has been round thousands of times, and they all know it by name. And there is a wood in there now. It has got a path. And they think that this is the whole of it, and who is to say. And every so often there is an enormous eye. And they have got a hymn about that. Fly in through the glass, round the light, up into the neck, and out past the cork. Do put it back. They will only feel the draught."
ORIGIN = {
    "maker": "one handful of the garden, and a good cork",
    "today": "a flora breathes in",
    "needs": "a flora that breathes in what it breathed out, and calls that weather",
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
    PR = [(-640, 590), (-600, 665), (-450, 690), (-200, 695), (60, 690), (260, 655), (420, 560), (540, 430), (620, 345), (700, 325), (780, 330), (812, 372)]
    ys = [q[0] for q in PR]; prof = lambda y: float(np.interp(y, ys, [q[1] for q in PR])); run = [P(p @ S, p @ U, 0) for p in W.resample([P(q[1], q[0], 0) for q in PR], 46)]
    for i in range(26):                                         # and a good cork
        a = math.tau * i / 26; e = P(math.cos(a), 0, math.sin(a))
        for k in range(len(run) - 1):
            if (i % 2 and (run[k] @ S) < 420) or (abs(math.sin(a) - 1) < 0.02 and -300 < run[k] @ U < 250):
                continue
            p, q = run[k], run[k + 1]; A = e * (p @ S) + U * (p @ U); B = e * (q @ S) + U * (q @ U); d = W.unit(B - A); m = (A + B) / 2
            if np.linalg.norm(m) < 1090:
                w.part = "great glass"; w.plate(m, np.cross(d, np.cross(e, U)), d, (15, 15, 43), subject)
    for y in (-600, -440, -215, 40, 262, 430, 560, 690, 800):   # it is just glass
        r = prof(y); n = int(math.tau * r / 48)
        for j in range(n):
            a = math.tau * (j + 0.5) / n; e = P(math.cos(a), 0, math.sin(a)); w.part = "great hoops"; w.plate(e * (r + 20) + U * y, e, np.cross(U, e), (17 if y < 780 else 34, 16, math.tau * r / n * 0.94), subject)
    for k in range(6):
        r = 300 - 5 * k; y = 752 + 40 * k
        for q in ((r - 24,) if k < 5 else (r - 24, r - 74, r - 124, r - 174, r - 224)):
            n = max(5, int(math.tau * q / 50))
            for j in range(n):
                a = math.tau * (j + 0.5 * (k % 2)) / n; e = P(math.cos(a), 0, math.sin(a)); w.part = "great cork"; w.plate(e * q + U * y, e if k < 5 else U, np.cross(U, e), (36 if k < 5 else 44, 30 if k < 5 else 20, math.tau * q / n * 0.9), second)
    for i in range(16):                                         # and there is a wood in there now
        a = math.tau * (i + 0.3 * math.sin(3 * i)) / 16 + 0.2; r = 575 - 22 * (i % 2); b = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(b @ S, b @ G); H = 330 + 230 * ((i * 0.5698) % 1); e = W.unit(b); hh = H * 0.62 if i % 2 else H
        if b @ G > 440 and abs(b @ S) < 190:
            hh *= 0.5
        pts = [b + U * (g0 + 20 + v) + T.round_about(U, i) * 14 * math.sin(v / 60) for v in np.arange(0, hh * 0.8, 42)]; w.part = "great trunks"; T.stem(w, pts, lambda t: 25 - 9 * t, 7, 42, second, thick=15)
        if i % 2:                                               # a tree fern
            for m in range(9):
                v = math.tau * m / 9 + i; o = P(math.cos(v), 0, math.sin(v)); t0 = pts[-1] + U * 24; q = [t0, t0 + o * 60 + U * 40, t0 + o * 120 + U * 26, t0 + o * 165 - U * 26]
                for z, p in enumerate(W.resample(q, 34)[1:]):
                    if ok(p) and math.hypot(p @ S, p @ G) < prof(p @ U) - 26:
                        w.part = "great fronds"; w.plate(p, W.unit(U * 0.9 + o * 0.3 * (z - 1.5)), np.cross(U, o), (28, 11, 78 - 11 * z), leaf_)
        else:
            c = pts[-1] + U * 44
            for j in range(44):
                v = j * W.GOLDEN; h = 1 - 2 * (j + 0.5) / 44; q = math.sqrt(1 - h * h); d = P(math.cos(v) * q, h, math.sin(v) * q); p = c + d * (88 + 14 * math.sin(3 * v)) + U * 30 * h
                if ok(p) and math.hypot(p @ S, p @ G) < prof(p @ U) - 26:
                    w.part = "great crowns"; w.plate(p, W.unit(d), T.round_about(W.unit(d), j), (44, 12, 50), leaf_)
    for i in range(70):                                         # by the cork, in the afternoon
        a = i * W.GOLDEN; r = 250 * math.sqrt((i + 0.5) / 70); p = P(math.cos(a) * r, 560 + 34 * math.sin(2.1 * a) + 46 * (1 - (r / 250) ** 2), math.sin(a) * r); w.part = "great cloud"; w.plate(p, W.unit(U + 0.4 * T.round_about(U, a)), T.round_about(U, 2 * a), (56, 34, 56), second)
    for i in range(80):                                         # it is always the same rain
        a = i * W.GOLDEN; r = 90 + 500 * math.sqrt((i * 0.7549) % 1); y = 470 - 880 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, y, math.sin(a) * r)
        if ok(p) and r < prof(y) - 40:
            w.part = "great rain"; w.plate(p, T.round_about(U, a), U, (12, 12, 46), subject)
    c = P(-790, -20, -400); f = W.unit(P(0.62, 0, 0.80)); x = np.cross(U, f); k = 1.55     # an enormous eye
    solid(c, (x, U, f), (104 * k, 88 * k, 72 * k), 120, (32 * k * 0.8, 20, 34 * k * 0.8), second, "great cat", keep=lambda e: e[2] > -0.75)
    for s in (-1, 1):
        for m in range(4):
            q = c + x * s * (62 + 5 * m) * k + U * (78 + 21 * m) * k; w.part = "great cat ears"; w.plate(q + f * 6, f, x, (20 * k, 26, (62 - 15 * m) * k), second)
        o = c + f * 70 * k + x * s * 40 * k + U * 14 * k; ff = W.unit(f + 0.35 * s * x)
        for j in range(10):
            v = math.tau * j / 10; d = x * math.cos(v) + U * math.sin(v); w.part = "great cat eyes"; w.plate(o + d * 21 * k + ff * 16, ff, d, (13 * k, 18, 22 * k), subject)
        w.part = "great cat pupils"; w.plate(o + ff * 34, ff, U, (11 * k, 16, 46 * k), leaf_)
        for m in (-1, 0, 1):
            q = c + f * 86 * k + x * s * 24 * k - U * 26 * k; rod_([q, q + x * s * 66 * k + U * (18 * m) * k + f * 10, q + x * s * 124 * k + U * (34 * m - 8) * k], 10, 10, leaf_, "great whiskers", 46)
    w.part = "great cat nose"; w.plate(c + f * 88 * k - U * 14 * k, f, x, (17 * k, 22, 25 * k), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great cat pupils", "great cat eyes", "great cat nose", "great cat ears", "great whiskers", "great cat", "great cork", "great hoops", "great glass")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(180, 60, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(560, 30, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 700, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Popped", "cytoplasm": ("Glowflies", "layers"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
