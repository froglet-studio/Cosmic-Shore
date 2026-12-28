"""A mousetrap that somebody set in a wood, with the core where the mouse was to go, and the bar stopped half way.

The mice have looked into it. They use it as a swing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "mousetrap"
SEED = 1823
NAME = "Free Cheese"
DESCRIPTION = "Somebody set it, and went home, and the bar came over and stopped half way when it met what you are flying round. The mice sent a small committee. Fly in under the bar, round the core, over the spring, and out past the cheese, which has been tested thoroughly and passed. There is one mouse on the swing. The queue starts behind the toadstools."
ORIGIN = {
    "maker": "a man who promised the world a better one",
    "today": "a danger prism in a cell never moves",
    "needs": "a dead flora of wire under strain, that lets go once and can be set again by a creature",
}
U = W.unit(np.array([0.12, 0.98, 0.16]))
G = W.unit(np.array([0.66, -0.2, 0.72]) - U * (np.array([0.66, -0.2, 0.72]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 700.0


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


BOARD = -540.0


def mouse(w, c, go, up, L, fur, trim):
    """A mouse sitting up: body, head, round ears, paws and a long tail."""
    go, up = W.unit(go), W.unit(up)
    x = np.cross(up, go)
    T.turned(w, c, W.unit(up + go * 0.35), lambda t: (L * 0.30 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.7, L * 0.72 * t), 13, 6, fur, thick=12)
    h, nose = c + up * L * 0.74 + go * L * 0.20, W.unit(go - up * 0.25)
    T.turned(w, h, nose, lambda t: (L * 0.21 * (1 - t) ** 0.6 + 6, L * 0.46 * t - L * 0.1), 12, 5, fur, thick=12)
    T.turned(w, h + nose * L * 0.37, go, lambda t: (L * 0.04, L * 0.05 * t), 6, 1, trim, thick=12)
    for z in (-1, 1):
        e, n = h + up * L * 0.19 + x * z * L * 0.19 - go * L * 0.02, W.unit(go + x * z * 0.3)
        w.ring(e, n, L * 0.10, L * 0.055, 13, 11, fur, face="axis")
        w.ring(e, n, L * 0.045, L * 0.05, 13, 6, trim, face="axis")
        w.plate(h + go * L * 0.17 + x * z * L * 0.125 + up * L * 0.08, W.unit(x * z + go), up, (L * 0.05, 14, L * 0.06), trim)
        T.stem(w, [c + up * L * 0.45 + x * z * L * 0.22 + go * L * v for v in (0.12, 0.24, 0.36)], lambda t: L * 0.045, 6, L * 0.12, fur, thick=11)
        T.stem(w, [c + up * L * 0.02 + x * z * L * 0.20 + go * L * v for v in (0.02, 0.18, 0.36)], lambda t: L * 0.07, 7, L * 0.12, fur, thick=11)
    tail = [c - go * L * (0.22 + 0.75 * t) + x * L * 0.26 * math.sin(5 * t) + up * L * (0.05 + 0.25 * t * t) for t in np.linspace(0, 1, 9)]
    w.rod(tail, L * 0.05, L * 0.05, L * 0.12, trim, taper=lambda t: 1.1 - 0.5 * t)


def build(w):
    leaf_, pine, wire = W.TEAMS
    w.part = "board"
    HS, HG = 455, 860
    n, m = 9, 20
    for j in range(m):
        g = HG * (2 * (j + 0.5) / m - 1)
        for i in range(n):
            if (i, j) in ((0, 0), (1, 0), (0, 1), (8, 19)):     # gnawed at the corners
                continue
            w.plate(P(HS * (2 * (i + 0.5) / n - 1), BOARD, g), U, G, (2 * HS / n * 0.96, 16, 2 * HG / m * 0.95), pine)
        for z in (-1, 1):
            w.plate(P(z * (HS + 10), BOARD - 31, g), S, G, (50, 13, 2 * HG / m * 0.95), pine)
    w.part = "brand"                                            # printed on it in one colour, and worn
    c = P(0, BOARD + 26, -560)
    for q, r, k_ in ((c, 215, 38), (c, 160, 28), (c + P(-60, 0, -46), 38, 14), (c + P(60, 0, -46), 38, 14)):
        for k in range(k_):
            if (k * 7 + r) % 9:
                a = math.tau * k / k_
                w.plate(q + P(math.cos(a), 0, math.sin(a)) * r, U, P(-math.sin(a), 0, math.cos(a)), (20 if r > 40 else 13, 12, math.tau * r / k_ * 0.9), leaf_)
    w.part = "spring"
    axle = P(0, BOARD + 72, 0)
    for z in (-1, 1):
        f = lambda t: axle + S * z * (150 + 250 * t) + (U * math.cos(math.tau * 7 * t) + G * math.sin(math.tau * 7 * t)) * 46
        w.rod([f(t) for t in np.linspace(0, 1, 150)], 25, 25, 24, wire)
        w.rod([f(0) + (P(z * 130, BOARD + 30, -330) - f(0)) * t for t in np.linspace(0, 1, 9)], 26, 26, 42, wire)
    w.rod([axle + S * s for s in np.linspace(-430, 430, 21)], 20, 20, 40, wire)
    for s in (-440, 0, 440):                                    # staples
        w.rod([P(s, BOARD + 8, -52), P(s, BOARD + 96, -50), P(s, BOARD + 122, 0), P(s, BOARD + 96, 50), P(s, BOARD + 8, 52)], 24, 24, 44, wire)
    w.part = "bar"                                              # stopped on its way over
    tilt = W.unit(U * 0.985 - G * 0.17)
    L = 1110
    side = [S * -500 + tilt * v for v in np.linspace(20, L - 70, 18)]
    side += [S * (-500 + 70 * (1 - math.cos(a))) + tilt * (L - 70 + 70 * math.sin(a)) for a in (0.5, 1.0, 1.5)]
    pts = side + [S * s + tilt * L for s in np.linspace(-400, 400, 13)] + [v - 2 * S * (v @ S) for v in side[::-1]]
    T.stem(w, [axle + v for v in pts], lambda t: 34, 8, 50, wire, thick=13)
    w.part = "catch"                                            # the long wire that was holding it
    w.rod([P(60, BOARD + 40, -800), P(66, BOARD + 90, -700), P(110, BOARD + 260, -560), P(190, BOARD + 420, -560), P(260, BOARD + 540, -640)], 24, 24, 46, wire)
    for i in range(3):
        for j in range(4):
            w.plate(P(68 * (i - 1), BOARD + 36 + 9 * j, 150 + 62 * j), W.unit(U - G * 0.14), G, (64, 13, 58), wire)
    w.part = "cheese"
    A, B, C = P(0, BOARD + 26, 400), P(-235, BOARD + 26, 800), P(235, BOARD + 26, 800)
    H = 232
    for p, q, holes in ((A, B, ((0.42, 0.62, 48), (0.76, 0.32, 58))), (A, C, ((0.34, 0.36, 44), (0.70, 0.62, 60))), (B, C, ((0.30, 0.50, 62), (0.74, 0.60, 44)))):
        d, D = q - p, np.linalg.norm(q - p)
        nn = W.unit(np.cross(d, U))
        for i in range(13):
            for j in range(7):
                a, b = (i + 0.5) / 13, (j + 0.5) / 7
                if all(((a - x) * D) ** 2 + ((b - y) * H) ** 2 > r * r for x, y, r in holes):
                    w.plate(p + d * a + U * H * b, nn, U, (D / 13 * 0.95, 14, H / 7 * 0.95), leaf_)
        for x, y, r in holes:
            w.ring(p + d * x + U * H * y, nn, r + 3, 20, 26, 13, pine)
    for i in range(1, 9):                                       # the top, with a bite out of the corner
        g, half = 400 + 400 * (i + 0.5) / 9, 235 * (i + 0.5) / 9
        k_ = max(1, round(2 * half / 48))
        for j in range(k_):
            s = half * (2 * (j + 0.5) / k_ - 1)
            if math.hypot(s - 190, g - 790) > 110:
                w.plate(P(s, BOARD + 30 + H, g), U, G, (2 * half / k_ * 0.95, 14, 42), leaf_)
    w.part = "mice"
    mouse(w, P(-90, BOARD + 42 + H, 690), P(0.5, 0, 1), U, 250, wire, pine)
    mouse(w, axle + tilt * L + U * 40 + S * 40, P(0.2, 0, 1), U, 230, wire, pine)      # on the swing
    mouse(w, P(700, land(700, 330) + 20, 330), P(-0.9, 0, -0.2), U, 300, wire, pine)
    mouse(w, P(-720, land(-720, 160) + 20, 160), P(0.8, 0, 0.5), U, 300, wire, pine)
    w.part = "toadstools"
    for k in range(17):
        a = 2.4 * k + 0.5
        r = 860 + 110 * math.sin(2.2 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 2600)
        h = 190 + 90 * math.sin(3.1 * k)
        c = p + up * h
        if np.linalg.norm(c) > 1080 or not clear(c, 330) or abs(s) < 560 and abs(g) < 930:
            continue
        T.stem(w, [p + up * v for v in np.linspace(0, h, 5)], lambda t: 34 - 10 * t, 8, 44, leaf_, thick=12)
        T.turned(w, c - up * 26, up, lambda t: (h * 0.62 * math.cos(1.45 * t), h * 0.42 * math.sin(1.45 * t)), 17, 5, lambda i, j: leaf_ if (i * 3 + j * 5) % 7 == 0 else pine, thick=12)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 1.6
        r = 880 + 50 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 170, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-520, 330, 900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "swing": {"pos": P(330, 640, 840).tolist(), "target": P(0, 160, 0).tolist(), "fov": 110},
    "side": {"pos": P(1090, 60, 120).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "brand": {"pos": P(-330, 420, -970).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Talltale", "cytoplasm": ("Feeding", "layers"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("TreeFrog", "Time"))]
HIVES = []
