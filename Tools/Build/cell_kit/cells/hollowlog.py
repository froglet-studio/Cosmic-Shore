"""A hollow log lying down with the core in the middle of it, and six dormice in a row along the bottom, each with half a leaf for a blanket.

It is October. Sh.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hollowlog"
SEED = 4337
NAME = "Do Not Wake the One on the End"
DESCRIPTION = "There were six in the bed. And they are all the same way up, and they have all got their tails over their noses, and they have had such a lot of supper that they are nearly round. And you go to sleep in October, and you wake up and it is May, and somebody has done all the winter for you. And the first one is snoring. And the second one is snoring, but politely. And the third one is dreaming about a hazelnut, you can see its feet going. And it is very quiet in here, and it smells of mushrooms, and there is a hole in the roof where a branch was, and you can see one star through it, and the star goes over, and then it is another star. And the one on the end is only pretending. If you wake that one, it will want a story. It will want all of them awake, and it will want a story. Fly in at the big end, round the light, along over their backs, and out of the hole in the roof. On tiptoe. Do not say sh. Sh is the loudest thing there is."
ORIGIN = {
    "maker": "a tree that had finished being a tree, and somebody who moved in",
    "today": "a flora is a bedroom",
    "needs": "a flora that has gone to bed, and is not really asleep",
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
    X = -S; R = 640; o_ = lambda a: X * math.cos(a) + U * math.sin(a); t_ = lambda a: -X * math.sin(a) + U * math.cos(a)
    end = lambda a, s: s * (590 + 86 * math.sin(3 * a + s) + 52 * math.sin(7 * a + 2 * s) + 22 * math.sin(17 * a)); hole = lambda a, z: math.hypot((a - 1.95) * R, (z - 60) * 0.8) < 190; knot = lambda a, z: math.hypot((a - 5.6) * R, z + 160) < 96
    na = 86; nz = 30
    for shell, r0, dm, th in (("great bark", R + 44, second, 12), ("great wood", R - 14, subject, 8)):
        for i in range(na):
            a = math.tau * (i + 0.5) / na; o, t = o_(a), t_(a)
            for j in range(nz):
                z = -720 + 1440 * (j + 0.5 + (0.35 * (i % 2) if r0 > R else 0)) / nz
                if not (end(a, -1) < z < end(a, 1)) or hole(a, z) or knot(a, z):
                    continue
                r = r0 + ((13 if i % 3 == 0 else -5) + 8 * math.sin(z / 70 + 2 * i) if r0 > R else 0)
                if r0 > R and (i * 0.7549 + 0.13 * (j // 4)) % 1 < 0.07:
                    continue                                    # a bit of the bark has come off
                w.part = shell; w.plate(o * r + G * z, o, G, (math.tau * r / na * (0.92 if r0 > R else 0.94), th, 1440 / nz * 0.92), dm)
    for s in (-1, 1):                                           # you can see how old it was
        for k in range(2):
            for i in range(80 + 6 * k):
                a = math.tau * (i + 0.5) / (80 + 6 * k); r = R - 2 + 34 * k; w.part = "great rings"; w.plate(o_(a) * r + G * (end(a, s) + s * 24), G, t_(a), (24, 14, math.tau * r / (80 + 6 * k) * 0.92), subject if k else second)
    for (ca, cz, rr, sg) in ((1.95, 60, 208, 1), (5.6, -160, 110, 1)):          # a hole where a branch was
        n = int(math.tau * rr / 40)
        for i in range(n):
            v = math.tau * i / n; a = ca + rr * math.cos(v) / R; z = cz + rr * math.sin(v) / (0.8 if rr > 150 else 1); w.part = "great rings"; w.plate(o_(a) * (R + 22) + G * z, W.unit(t_(a) * math.cos(v) + G * math.sin(v)), W.unit(-t_(a) * math.sin(v) + G * math.cos(v)), (74, 20, 37), subject)
    for i in range(36):                                         # moss along the top of it
        for j in range(22):
            a = 0.50 + 2.14 * (i + 0.5) / 36; z = -560 + 1120 * (j + 0.5 * (i % 2)) / 21.5; th = 0.9 * math.sin(5 * a + z / 130) + 0.6 * math.sin(3.1 * a - z / 70) + 0.35 * math.sin(i * 2.3 + j)
            if th > -0.15 and math.hypot((a - 1.95) * R, (z - 60) * 0.8) > 250 and end(a, -1) + 30 < z < end(a, 1) - 30:
                w.part = "moss"; w.plate(o_(a) * (R + 86 + 8 * th) + G * z, W.unit(o_(a) + 0.10 * T.round_about(o_(a), i + 2 * j)), G, (40, 22, 47), leaf_)
    for k in range(13):                                         # shelves of mushrooms going up the side
        a = 0.62 - 0.115 * k if k < 7 else 2.62 + 0.13 * (k - 7); z = 470 - 74 * k if k < 7 else -420 + 130 * (k - 7); o, t = o_(a), t_(a); c = o * (R + 74) + G * z; rr = 74 + 22 * (k % 3)
        for m in range(9):
            v = -math.pi / 2 + math.pi * (m + 0.5) / 9; e = o * math.cos(v) + G * math.sin(v); up = W.unit(U - o * (U @ o)) if abs(o @ U) < 0.9 else t
            for q in range(2):
                w.part = "shelf mushrooms"; w.plate(c + e * rr * (0.32 + 0.46 * q), W.unit(up + 0.3 * e * q), e, (math.pi * rr / 9 * (0.36 + 0.56 * q), 15, rr * 0.42), leaf_ if q else subject)
    for k in range(6):                                          # and six dormice in a row
        z = -405 + 158 * k; a = -math.pi / 2 + 0.05 * math.sin(3 * k); o, t = o_(a), t_(a); up = -o; b = o * (R - 88) + G * z; f = t if k != 5 else W.unit(t + 0.2 * up)
        solid(b, (G, up, f), (56, 50, 74), 62, (27, 12, 27), second, "dormice"); hd = b + f * 74 - up * 4; solid(hd, (G, up, f), (35, 33, 36), 28, (21, 11, 21), second, "dormice")
        for s in (-1, 1):
            w.part = "dormouse ears"; w.plate(hd + G * 26 * s + up * 40 - f * 6, f, up, (32, 11, 34), subject); w.part = "dormouse eyes"
            if k == 5 and s == 1:                               # the one on the end is only pretending
                w.plate(hd + G * 17 * s + f * 42 + up * 10, W.unit(f + 0.3 * s * G), up, (18, 9, 18), leaf_)
            else:
                w.plate(hd + G * 17 * s + f * 42 + up * 8, W.unit(f + 0.3 * s * G), G, (8, 9, 22), leaf_)
        for m in range(8):                                      # with its tail over its nose
            v = 2.9 - 0.42 * m; p = b + (f * math.cos(v) * 98 + G * math.sin(v) * 82) - up * 22
            w.part = "dormouse tails"; w.plate(p, up, W.unit(f * math.sin(v) - G * math.cos(v)), (28, 22, 36), subject if m > 5 else second)
        w.part = "blankets"; T.sheet(w, lambda u, v, b=b, up=up, f=f: b - f * 22 + (G * math.sin(u) * 78 + up * math.cos(u) * 74) - f * v * 0.95, np.linspace(-1.25, 1.25, 7), np.linspace(-34, 62, 4), leaf_, thick=10)
    for i in range(70):                                         # leaves that have blown in
        z = 560 * (2 * ((i * 0.7549) % 1) - 1); a = -math.pi / 2 + 0.95 * (2 * ((i * 0.5698) % 1) - 1); o = o_(a)
        if abs(a + math.pi / 2) > 0.24 and end(a, -1) < z < end(a, 1):
            w.part = "leaves"; w.plate(o * (R - 46 - 8 * (i % 3)) + G * z, W.unit(-o + 0.3 * T.round_about(o, i)), T.round_about(o, 2 * i), (30, 10, 42), leaf_)
    for i in range(9):
        z = -440 + 110 * i; a = math.pi / 2 - 0.75 + 0.1 * (i % 2); w.sow(o_(a) * (R + 78) + G * z, o_(a), W.BED)
    first(w, "dormouse eyes", "dormouse ears", "dormouse tails", "dormice", "blankets", "great rings", "shelf mushrooms", "moss", "leaves", "great wood", "great bark")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 120, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 240, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-60, 1000, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -260, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nest", "membrane": "Constellation", "cytoplasm": ("Foragers", "clumps"), "sky": "Hollowtree"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Beetle", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Flittermouse", "Time"))]
HIVES = []
