"""Half an avocado leaned up in a wood, with the core for the stone.

It is ready. It was not ready this morning, and by tonight it will be too late.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

import room

KEY = "avocado"
SEED = 2087
NAME = "Ready for About an Hour"
DESCRIPTION = "Everybody in the wood has given it a squeeze at one time or another, and gone away again, shaking their heads. Then today it was ready, and nobody was in. Fly in over the edge where the spoon has been, round the stone, down behind it where the skin is, and out at the narrow end. Do hurry. It has already started to go a little brown at the top, and it is looking at the clock."
ORIGIN = {
    "maker": "a tree a long way south, and a great deal of patience",
    "today": "a cell is the same at whatever time you come to it",
    "needs": "a dead flora that is hard for a long time, and then soft for a very short one, and then gone",
}
U = W.unit(np.array([0.05, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.03, 0.71]) - U * (np.array([0.7, -0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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
    leaf_, skin, butter = W.TEAMS
    N_ = W.unit(P(0.16, 0.34, 0.93))                            # the way the cut face looks
    V_ = W.unit(P(-0.34, 1, 0) - N_ * (P(-0.34, 1, 0) @ N_))    # and the way the narrow end points
    H_ = np.cross(V_, N_)
    n = 78
    A = [math.tau * i / n for i in range(n + 1)]
    def edge(a):                                                # a pear, measured from the stone
        c = math.cos(a)
        return 706 + 300 * max(0, c) ** 3.4 - 40 * math.exp(-((abs(((a + math.pi) % math.tau) - math.pi) - 0.85) / 0.3) ** 2)
    out = lambda a: V_ * math.cos(a) + H_ * math.sin(a)
    SP = 2.35                                                   # where the spoon went in
    scoop = lambda p: math.hypot((p - out(SP) * 640) @ out(SP), (p - out(SP) * 640) @ np.cross(N_, out(SP))) < 168
    w.part = "flesh"
    rows = 8
    face = lambda a, t: out(a) * (446 + (edge(a) - 446) * t) + N_ * (6 + 14 * math.sin(math.pi * t))
    def shade(i, j):
        return butter if j < 5 else leaf_
    T.sheet(w, face, A, [j / rows for j in range(rows + 1)], shade, skip=lambda i, j: scoop(face((A[i] + A[i + 1]) / 2, (j + 0.5) / rows)), thick=16)
    w.part = "cup"                                              # the hollow that the stone sits in
    T.sheet(w, lambda a, b: (out(a) * math.cos(b) - N_ * math.sin(b)) * 446, A, np.linspace(0.05, 0.86, 7), butter, thick=13)
    w.part = "skin"                                             # dark, and knobbly, and thicker than you would think
    def hide(a, b):
        r = edge(a)
        back = 610 + 40 * math.cos(a)
        return out(a) * (r + 20) * math.cos(b) ** 0.82 - N_ * back * math.sin(b)
    B = np.linspace(0.0, 1.50, 13)
    T.sheet(w, hide, A, B, skin, thick=15)
    for k in range(190):
        a, b = 2.39996 * k, 0.10 + 1.25 * ((k * 0.618) % 1)
        p = hide(a, b)
        o = W.unit(hide(a, b) + N_ * 80)
        if np.linalg.norm(p) < 1120:
            w.plate(p + o * 21, o, W.unit(np.cross(o, N_) + 0.6 * N_), (34, 18, 34), skin if k % 6 else leaf_)
    w.part = "rim"
    for k in range(n * 1):
        a = (A[k] + A[k + 1]) / 2
        p = out(a) * (edge(a) + 22)
        q0, q1 = out(A[k]) * (edge(A[k]) + 22), out(A[k + 1]) * (edge(A[k + 1]) + 22)
        w.plate(p + N_ * 8, N_, q1 - q0, (30, 24, np.linalg.norm(q1 - q0) * 0.93), skin)
    w.part = "scoop"                                            # the smooth side of where the spoon has been
    c = out(SP) * 640
    x, y = out(SP), np.cross(N_, out(SP))
    for i in range(6):
        b = 0.12 + 0.24 * i
        m = max(5, int(22 * math.cos(b)))
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            p = c + (x * math.cos(a) + y * math.sin(a)) * 166 * math.cos(b) - N_ * 166 * math.sin(b)
            if 446 < np.linalg.norm(p):
                w.plate(p, W.unit(c - p), W.unit(np.cross(N_, p - c)), (38, 13, math.tau * 166 * math.cos(b) / m * 0.93), butter if i < 5 else leaf_)
    w.part = "spoon"
    d = W.unit(P(0.93, 0.10, -0.34))
    c = P(-250, land(-250, 640) + 70, 640)
    T.sheet(w, lambda a, r: c + (d * 96 * math.cos(a) + np.cross(U, d) * 62 * math.sin(a)) * r + U * 34 * r * r, [math.tau * i / 16 for i in range(17)], [0.15, 0.45, 0.72, 1.0], skin, thick=12)
    w.rod([c + d * (100 + v) + U * (36 + 24 * math.sin(v / 110)) for v in np.linspace(0, 340, 10)], 30, 14, 37, skin, taper=lambda t: 0.7 + 0.6 * t)
    w.part = "stalk"                                            # and the bit that it hung by
    p = out(0.0) * (edge(0.0) + 40)
    w.rod([q for q in (p + V_ * v + S * 0.0010 * v * v for v in np.linspace(0, 130, 5)) if np.linalg.norm(q) < 1140], 34, 34, 30, butter)
    w.part = "leaves"                                           # it leans on these, that came with it
    for k in range(9):
        a = math.pi + 0.34 * (k - 4)
        foot = out(a) * 640 - N_ * 300
        s, g = foot @ S, foot @ G
        c = P(s, max(land(s, g) + 26, -860), g)
        o = W.unit(P(math.cos(2.4 * k), 0.16, math.sin(2.4 * k)))
        T.leaf(w, c, o, U, 330, 150, leaf_, fold=0.2, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 700):
            tree(w, foot, 980, 48, skin, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 700):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(330, 270, 1060).tolist(), "target": P(-60, 50, 0).tolist(), "fov": 118},
    "spoon": {"pos": P(-760, -260, 800).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": P(620, 800, 430).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "skin": {"pos": P(640, 160, -900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Pirate", "membrane": "Hourglasses", "cytoplasm": ("Spoon", "layers"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Ant", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
