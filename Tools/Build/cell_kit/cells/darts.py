"""The lesson was about rivers.

By the window somebody had got as far as the third fold. It is a good dart, this one, it has a proper keel, and it is going to go the whole length of the room
and hit Mr Aldous on the ear, and for the four seconds before that it is the finest thing anybody has ever made.
"""
import math

import numpy as np

import land
import world as W

KEY = "darts"
SEED = 1511
NAME = "Eyes on the Board"
DESCRIPTION = "Paper darts as long as ferries are looping over a world of ruled paper, and every one has left a dotted line to show where it has been. Chase a line round its loops until you catch the dart. Down on the page one sheet is shown being folded, step by step, from flat to flying."
ORIGIN = {
    "maker": "a flat thing that folded itself until it could leave",
    "today": "folded paper here is birds, and they hang still (Paper Cranes)",
    "needs": "a shape made of nothing but creases, and the road it flew",
}
H = W.frame([0.48, 0.66, 0.57], [0.86, -0.1, -0.5])
G0 = 456.0
UP = H[:, 1]


def tri(w, A, B, C, hue, step=25.0, thick=4.0):
    """Fill a triangle with strips lying along AB, getting shorter toward C."""
    A, B, C = (np.array(v, float) for v in (A, B, C))
    g = W.unit(B - A)
    h = C - A
    h = h - g * (h @ g)
    H_ = np.linalg.norm(h)
    if H_ < 5:
        return
    u = h / H_
    n = np.cross(g, u)
    m = max(1, round(H_ / step))
    for i in range(m):
        t = (i + 0.5) / m
        p, q = A + (C - A) * t, B + (C - B) * t
        L = np.linalg.norm(q - p)
        k = max(1, round(L / 40))
        for j in range(k):
            w.plate(p + (q - p) * (j + 0.5) / k, n, g, (H_ / m * 0.93, thick, L / k * 0.94), hue(i, j) if callable(hue) else hue)


def dart(w, c, g, up, size, k, kind):
    """`g` is where it is going. Three patterns of the same idea."""
    up = W.unit(up - g * (up @ g))
    s = np.cross(up, g)
    P = lambda x, y, z: c + (g * x + s * y + up * z) * size
    body, wing = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "dart"
    line = lambda i, j: W.BLUE if i == 1 else body
    for z in (1, -1):
        if kind == 0:                                            # the long thin one
            tri(w, P(108, 1.5 * z, 0), P(-100, 6 * z, 0), P(-100, 66 * z, 20), line)
            tri(w, P(108, 1.0 * z, -2), P(-100, 3 * z, -4), P(-100, 2 * z, -46), wing)
        elif kind == 1:                                          # the wide one with its nose folded in, and its tips turned up
            tri(w, P(70, 2 * z, 0), P(-74, 5 * z, 0), P(-60, 104 * z, 15), line)
            tri(w, P(70, 6 * z, 1), P(40, 36 * z, 6), P(-60, 104 * z, 15), body)
            tri(w, P(-6, 104 * z, 16), P(-60, 104 * z, 16), P(-60, 108 * z, 48), wing)
            tri(w, P(70, 1.5 * z, -2), P(-74, 3 * z, -4), P(-54, 2 * z, -38), wing)
        else:                                                    # the one with a tail cut in it
            tri(w, P(92, 2 * z, 0), P(-50, 5 * z, 0), P(-34, 80 * z, 26), line)
            tri(w, P(-54, 5 * z, 0), P(-104, 5 * z, 0), P(-100, 44 * z, 13), wing)
            tri(w, P(92, 1.5 * z, -2), P(-104, 3 * z, -4), P(-88, 2 * z, -40), wing)


def flights():
    """Where each one has been: right round the world, with loops in it."""
    out = []
    for k in range(9):
        z = W.unit(H @ W.fibonacci(9)[k])
        a, b = W.tangent_pair(z)
        out.append((z, a, b, k))
    return out


def path(z, a, b, k, t):
    """t from 0 to 1. A loop is a loop: up, over on its back, and down through its own line."""
    turn = 1.15 + 0.12 * (k % 4)                                 # how much of the way round it goes, in half turns
    loops = 1 + k % 3
    e = math.pi * turn * t
    lift = 0.0
    slide = 0.0
    R = 92 + 14 * (k % 3)
    for m in range(loops):
        t0 = (m + 0.6) / (loops + 0.4)
        x = (t - t0) / 0.085
        q = math.tau * min(1, max(0, x + 0.5))
        lift += R * (1 - math.cos(q))
        slide += R * math.sin(q) / 900
    r = 640 + 46 * (k % 5) + 60 * math.sin(math.pi * t) + lift
    side = 0.20 * math.sin(math.tau * t + k)
    d = W.unit(a * math.cos(e + slide) + b * math.sin(e + slide) + z * side)
    return d * min(r, 1130)


def fly(w):
    for z, a, b, k in flights():
        T = np.linspace(0, 1, 1500)
        P = np.array([path(z, a, b, k, t) for t in T])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        at = lambda s: np.array([np.interp(s, L, P[:, j]) for j in range(3)])
        size = 1.30 - 0.10 * (k % 3)
        end = L[-1] - 150
        hue = W.TEAMS[k % 3]
        w.part = "trail"
        s = 20.0
        while s < end:                                           # dashes, and a little fatter toward the dart
            p, q = at(s), at(s + 21)
            g = W.unit(q - p)
            up = W.unit((p + q) / 2)
            wide = 7 + 6 * s / end
            if abs(up @ g) > 0.95:
                up = W.tangent_pair(g)[0]
            w.plate((p + q) / 2, W.unit(up - g * (up @ g)), g, (wide, wide, 21), hue)
            s += 41
        p, q = at(L[-1] - 40), at(L[-1])
        g = W.unit(q - p)
        d = W.unit(p)
        bank = 0.5 * math.sin(2.1 * k)
        dart(w, p, g, d * math.cos(bank) + np.cross(d, g) * math.sin(bank), size, k, k % 3)


STEPS = [math.tau * i / 6 for i in range(6)]


def page(e, q):
    d = UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)
    g = -H[:, 0] * math.sin(e) + H[:, 2] * math.cos(e)
    return d, g, np.cross(d, g)


def folding(w):
    """Six of them round the middle, each a fold further on. The sheet is 1 to root 2, as it should be."""
    for k, e in enumerate(STEPS):
        d, g, s = page(e, 0.0)
        c = d * (G0 + 92)
        A, B = 124.0, 88.0                                       # half long, half wide; the nose points along g
        P = lambda x, y, h=0.0: c + g * x + s * y + d * h
        hue, back = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        rule = lambda i, j: W.BLUE if i % 3 == 1 else hue
        w.part = "sheet"
        for z in (1, -1):
            bend = 16.0
            if k == 0:                                           # flat, with the middle just creased
                tri(w, P(A, 1 * z), P(-A, 1 * z), P(-A, B * z, bend), rule)
                tri(w, P(-A, B * z, bend), P(A, B * z, bend), P(A, 1 * z), rule)
            elif k == 1:                                         # the corners coming in
                tri(w, P(A, 1 * z), P(-A, 1 * z), P(-A, B * z, bend), rule)
                tri(w, P(-A, B * z, bend), P(A - B, B * z, bend), P(A, 1 * z), rule)
                tri(w, P(A, 1 * z, 2), P(A - B, B * z, bend + 2), P(A - 30, 40 * z, 72), back)
            elif k == 2:                                         # corners down
                tri(w, P(A, 1 * z), P(-A, 1 * z), P(-A, B * z, bend), rule)
                tri(w, P(-A, B * z, bend), P(A - B, B * z, bend), P(A, 1 * z), rule)
                tri(w, P(A, 1 * z, 9), P(A - B, 2 * z, 9), P(A - B, B * z, bend + 9), back)
            elif k == 3:                                         # in again, long and thin
                tri(w, P(A, 1 * z), P(-A, 1 * z), P(-A, 42 * z, 12), rule)
                tri(w, P(A, 1 * z, 9), P(-A, 42 * z, 20), P(-A + 40, 8 * z, 22), back)
            elif k == 4:                                         # shut along the middle, like a book
                tri(w, P(A, 5 * z, -30), P(-A, 5 * z, -30), P(-A, 15 * z, 46), rule)
                tri(w, P(A, 8 * z, -28), P(-A, 18 * z, 48), P(-A + 60, 14 * z, 0), back)
            else:                                                # and the wings let down. That is all it is
                tri(w, P(A, 2 * z), P(-A, 6 * z), P(-A, 80 * z, 26), rule)
                tri(w, P(A, 1.5 * z, -3), P(-A, 3 * z, -4), P(-A, 2 * z, -56), back)
        w.part = "number"                                        # one dot, two dots, three
        for i in range(k + 1):
            p = P(-(A + 40), (i - k / 2) * 27, 0)
            w.plate(p, d, W.unit(g + s), (17, 10, 17), back)
        d2, g2, s2 = page(e + math.tau / 12, 0.0)                # an arrow to the next one
        for i in range(2):
            w.plate(d2 * (G0 + 60) + g2 * (i * 34 - 40), d2, g2, (12, 8, 31), W.BLUE)
        for z in (1, -1):
            w.plate(d2 * (G0 + 60) + g2 * 22 + s2 * z * 13, d2, W.unit(g2 - s2 * z), (12, 8, 38), W.BLUE)


def balls(w):
    """The ones that went wrong, and the bin they missed."""
    rng = np.random.default_rng(SEED)
    for z in (1, -1):
        pole = UP * z
        a, b = W.tangent_pair(pole)
        w.part = "bin"
        for j in range(7):
            r = 62 + 5.0 * j
            n = 20
            for i in range(n):
                q = math.tau * (i + 0.5 * (j % 2)) / n
                o = a * math.cos(q) + b * math.sin(q)
                w.plate(pole * (G0 + 8 + 27 * j) + o * r, W.unit(o - pole * 0.18), W.unit(pole + o * 0.18 + np.cross(pole, o) * (0.6 if j % 2 else -0.6)), (8, 5, 31), W.TEAMS[0])
        for i in range(20):
            q = math.tau * i / 20
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(pole * (G0 + 202) + o * 97, o, np.cross(pole, o), (13, 8, 28), W.TEAMS[1])
        w.part = "scrap"
        for i in range(9):
            q = math.tau * i / 9 + 0.4 * z
            t = 0.36 + 0.10 * rng.uniform(-1, 1)
            d = W.unit(pole * math.cos(t) + (a * math.cos(q) + b * math.sin(q)) * math.sin(t)) if i < 8 else pole
            r = 26 + 9 * rng.uniform()
            c = d * (G0 + r - 6) if i < 8 else pole * (G0 + 176)
            for n in W.fibonacci(26):
                m = W.unit(n + 0.45 * rng.normal(size=3))
                w.plate(c + n * r, m, W.tangent_pair(m)[0], (17, 4, 19), W.BLUE if rng.uniform() < 0.6 else W.TEAMS[i % 3])


def ground(w):
    """A page of an exercise book: feint lines, and one margin that goes over the top."""
    margin = W.unit(H[:, 0] * 0.96 + H[:, 2] * 0.28)
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        q = math.asin(max(-1, min(1, d @ UP))) * G0
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        line = abs((q / 74 + 0.5) % 1 - 0.5) * 74 < 13
        edge = abs(math.asin(max(-1, min(1, d @ margin))) * G0 - 60) < 13
        w.part = "page"
        if edge:
            v = W.unit(np.cross(margin, d))
            w.plate(d * (G0 - 12), d, v, (25, 6, 30), W.TEAMS[2])
        else:
            w.plate(d * (G0 - (13 if line else 17)), d, t, (25, 5, 30), W.TEAMS[1] if line else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    folding(w)
    fly(w)
    balls(w)
    ground(w)
    land.first(w, "dart", "sheet", "number", "trail", "bin", "scrap", "page")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


_F = flights()
_e = [path(*_F[k], 0.985) for k in range(9)]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "dart": look(_e[0] * 1.12 + W.unit(np.cross(_e[0], UP)) * 260, _e[0], 80),
    "loops": look(path(*_F[2], 0.5) * 0.86 + _F[2][0] * 470, path(*_F[2], 0.5) * 1.02, 92),
    "folds": look(page(0.5, 0.42)[0] * 860, page(0.62, 0.0)[0] * 530, 88),
    "corners": look(page(STEPS[2] + 0.2, 0.40)[0] * 760, page(STEPS[2], 0.0)[0] * 540, 84),
    "bin": look(-UP * 790 + H[:, 2] * 300, -UP * 570, 84),
}
PARTS = {"nucleus": "Meander", "membrane": "Spillikins", "cytoplasm": ("Bullseye", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Crane", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
