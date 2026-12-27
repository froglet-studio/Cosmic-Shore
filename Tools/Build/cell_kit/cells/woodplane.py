"""One long shaving of wood coming up off a plank in front of a wooden plane and curling right round the core, with leaves starting to come out on it.

He has not noticed yet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "woodplane"
SEED = 4271
NAME = "All in One Go"
DESCRIPTION = "You must not stop. If you stop, it is two. You put your weight on the front, and then you put your weight on the back, and you walk. And it goes ssssss. And it comes up out of the slot, all warm, and it is so thin you can see your hand through it, and it curls over, because that was the inside of something and it has never been out. And it smells like the day it was cut down. That is what it is remembering, it is remembering being out of doors. And there is a leaf on it. He has got his tongue out, he has not seen. There is a leaf, and there is another leaf, and there is a bird that wants to know if it is taken. He is going to have to tell them it is a shelf. Fly in at the loose end, round the light, along the curl with the grain, and out at the slot. Mind the blade. It has only just been done."
ORIGIN = {
    "maker": "one plank, one blade, and somebody holding their breath",
    "today": "a flora comes off all in one piece",
    "needs": "a flora that thought that was the end of it, and has got a leaf",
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
    X = -S; R1, R0, TN = 846, 590, 1.62; A = -1.64; Z = 214
    def at(u, v):                                               # u is 1 at the slot and 0 at the loose end
        a = A - math.tau * TN * (1 - u); r = R0 + (R1 - R0) * u; o = X * math.cos(a) + U * math.sin(a); return o * (r + 9 * math.sin(5 * a)) + G * (v * (0.72 + 0.28 * min(1, 5 * u)) + 250 * (1 - u) ** 1.3 - 60)
    knot = lambda i, j: (((i - 78) / 7.0) ** 2 + (j - 5.2) ** 2 < 7) or (((i - 33) / 6.0) ** 2 + (j - 8) ** 2 < 5)
    us = np.linspace(0, 1, 196); w.part = "great shaving"; T.sheet(w, at, us, np.linspace(-Z, Z, 15), lambda i, j: second if (((i - 78) / 7.0) ** 2 + (j - 5.2) ** 2 < 2 or ((i - 33) / 6.0) ** 2 + (j - 8) ** 2 < 1.4) or (j + round(1.3 * math.sin(i * 0.09))) % 5 == 2 and not knot(i, j) else subject, thick=8)
    for i in range(44):                                         # there is a leaf on it, and there is another leaf
        u = 0.05 + 0.86 * (i + 0.5) / 44; v = Z * (1.66 * ((i * 0.7549) % 1) - 0.83); p = at(u, v); t = W.unit(at(u + 1e-3, v) - p); n = np.cross(t, G); n = n if n @ p > 0 else -n
        if u < 0.42:                                            # the inside turn puts them out at the sides
            n = W.unit(G * (1 if i % 2 else -1) + 0.15 * W.unit(p)); p = at(u, Z * (1 if i % 2 else -1))
        H = 84 + 40 * (i % 3); q = [p + n * 12, p + n * H * 0.6 + t * 12, p + n * H + t * 34]; rod_(q, 15, 14, second, "twigs", 32)
        for z in range(3):
            c = q[1] + (q[2] - q[1]) * z / 2; o = W.unit(t * (1 if z % 2 else -1) + 0.6 * n + G * 0.5 * (z - 1)); m = W.unit(np.cross(o, np.cross(n, o)))
            if np.linalg.norm(c + o * 60) < 1090:
                w.part = "leaves"; w.plate(c + o * 34, m, o, (48, 13, 44), leaf_); w.plate(c + o * 72, m, o, (30, 13, 28), leaf_)
    for i in range(24):                                         # the plank
        for j in range(8):
            for y, th in ((-892, 18), (-966, 16)):
                p = X * 46 * (i - 11.5) + U * (y - (20 if i < 12 and y > -900 else 0)) + G * 47 * (j - 3.5) - G * 60
                if np.linalg.norm(p) < 1085:
                    w.part = "great plank"; w.plate(p, U, X, (44, th, 44), second if j % 3 else subject)
    x0, x1, yb, yt = 30, 520, -862, -764                        # and the plane: a long box with a slot in the front of it
    for i in range(13):
        for j in range(4):
            p = x0 + (x1 - x0) * (i + 0.5) / 13; w.part = "great plane"; w.plate(X * p + U * (yb + 8) + G * (50 * (j - 1.5) - 60), U, X, (47, 18, 41), leaf_)
            if i not in (3, 4) and math.hypot(p, yt) > 700:
                w.plate(X * p + U * yt + G * (50 * (j - 1.5) - 60), U, X, (47, 18, 41), leaf_)
        for s in (-1, 1):
            w.part = "great plane"; w.plate(X * p + U * (yb + 52) + G * (112 * s - 60), G, X, (62, 18, 41), leaf_)
    for j in range(4):
        w.part = "great blade"; [w.plate(X * (226 + 30 * z) + U * (-842 + 44 * z) + G * (46 * (j - 1.5) - 60), W.unit(X * 0.8 - U * 0.55), W.unit(X * 0.55 + U * 0.8), (43, 14, 46), second) for z in range(3)]
    solid(X * 330 + U * -704 - G * 60, (X, U, G), (34, 40, 34), 26, (26, 14, 26), second, "great handles")
    rod_([X * 420 + U * -742 - G * 60, X * 460 + U * -692 - G * 60, X * 516 + U * -662 - G * 60, X * 560 + U * -668 - G * 60], 44, 40, second, "great handles", 38); rod_([X * 460 + U * -692 - G * 60, X * 440 + U * -642 - G * 60, X * 468 + U * -608 - G * 60], 44, 40, second, "great handles", 38)
    j = at(0.70, 40); n = W.unit(j); t = W.unit(at(0.71, 40) - j); c = j + n * 62; solid(c, (np.cross(n, t), n, t), (28, 28, 44), 26, (21, 11, 21), leaf_, "bird"); h = c + n * 30 + t * 38; solid(h, (np.cross(n, t), n, t), (20, 20, 21), 14, (18, 10, 18), leaf_, "bird")          # a bird that wants to know if it is taken
    w.part = "bird"; w.plate(h + t * 32, n, t, (11, 11, 24), second); w.plate(c - t * 62 + n * 8, n, t, (24, 10, 48), second); [w.plate(h + np.cross(n, t) * 19 * s + t * 9 + n * 5, np.cross(n, t), n, (11, 10, 11), subject) for s in (-1, 1)]
    for i in range(9):
        u = 0.44 + 0.06 * i; p = at(u, -90 if i % 2 else 90); w.sow(p - W.unit(p) * 10, -W.unit(p), W.BED)
    first(w, "bird", "great blade", "great handles", "leaves", "twigs", "great shaving", "great plane", "great plank")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 60, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, -140, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 620, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(160, -640, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nutcracker", "membrane": "Waterpark", "cytoplasm": ("Carpentry", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
