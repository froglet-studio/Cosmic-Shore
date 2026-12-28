"""A tin robot that ran down in the middle of a wood, sitting, with the door in its chest open and the core inside.

It came to look at a flower. It has nearly finished.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "tinrobot"
SEED = 1847
NAME = "Nearly Finished Looking"
DESCRIPTION = "It walked out of a garden one summer to look at a flower, and sat down to do it properly, and ran down. It is still looking. Nothing has gone wrong. Fly in by the little door in its chest, which it left open because the evening was warm, round the core where the works would be, and out through the grille in its back. The key still turns. Nobody has liked to interrupt."
ORIGIN = {
    "maker": "a tinsmith, out of eleven biscuit tins",
    "today": "a creature in a cell hunts or is hunted",
    "needs": "a dead fauna with a key, that only watches, and that other creatures come and sit on",
}
U = W.unit(np.array([0.03, 0.99, 0.08]))
G = W.unit(np.array([0.74, -0.03, 0.67]) - U * (np.array([0.74, -0.03, 0.67]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 850.0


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



def box(w, c, a, b, h, dom, tile=80, thick=10, skip=()):
    """A hollow box about `c`: half extents a (along S), b (along U), h (along G), tiled; `skip` names faces left off."""
    ax = {"s": (S, a), "u": (U, b), "g": (G, h)}
    for k, (n, d) in ax.items():
        (p, dp), (q, dq) = [ax[j] for j in "sug" if j != k]
        for z in (-1, 1):
            if (k, z) in skip:
                continue
            i, j = max(1, round(2 * dp / tile)), max(1, round(2 * dq / tile))
            for x in range(i):
                for y in range(j):
                    w.plate(c + n * d * z + p * dp * (2 * (x + 0.5) / i - 1) + q * dq * (2 * (y + 0.5) / j - 1), n, q,
                            (2 * dp / i * 0.95, thick, 2 * dq / j * 0.95), dom(k, x, y) if callable(dom) else dom)



def build(w):
    leaf_, trim, tin = W.TEAMS
    B, H0, H1, D = 500, -520, 480, 470
    w.part = "body"                                             # a tin box, with a door in the front and a grille behind
    n, m = 14, 14
    for o, x, d, wide in ((G, S, D, B), (-G, S, D, B), (S, G, B, D), (-S, G, B, D)):
        front, back = o @ G > 0.5, o @ G < -0.5
        for i in range(n):
            for j in range(m):
                s, u = wide * (2 * (i + 0.5) / n - 1), H0 + (H1 - H0) * (j + 0.5) / m
                if front and abs(s) < 330 and abs(u + 20) < 350:
                    continue
                if back and abs(s) < 360 and abs(u + 20) < 330:
                    continue
                w.plate(o * d + x * s + U * u, o, U, (2 * wide / n * 0.95, 9, (H1 - H0) / m * 0.95), tin)
        for z in (-1, 1):                                       # riveted seams
            for k in range(16):
                w.plate(o * (d + 16) + x * z * (wide - 24) + U * (H0 + 34 + 62 * k), o, U, (17, 18, 17), trim)
    for i in range(12):                                         # the lid, and the grille
        for j in range(11):
            w.plate(P(B * (2 * (i + 0.5) / 12 - 1), H1 + 8, D * (2 * (j + 0.5) / 11 - 1)), U, G, (2 * B / 12 * 0.95, 9, 2 * D / 11 * 0.95), tin)
    for k in range(7):
        w.rod([P(s, -290 + 90 * k, -D) for s in np.linspace(-340, 340, 13)], 24, 20, 54, trim)
    w.part = "door"
    for z in (-1, 1):
        w.rod([P(z * 345, u, D + 10) for u in np.linspace(-370, 330, 15)], 26, 24, 48, trim)
        w.rod([P(s, -20 + z * 365, D + 10) for s in np.linspace(-320, 320, 14)], 26, 24, 47, trim)
    e = W.unit(G * 0.94 + S * 0.34)
    nn = np.cross(U, e)
    for i in range(8):
        for j in range(9):
            p = P(362, -20 - 340 + 680 * (j + 0.5) / 9, D + 26) + e * (30 + 74 * i)
            if np.linalg.norm(p) < 1130:
                w.plate(p, nn, U, (70, 11, 71), trim if (i - 3.5) ** 2 + (j - 4) ** 2 < 5 else tin)
    w.part = "dials"
    for q in range(3):
        c = P(-290 + 0 * q, 0, 0) * 0 + P(-420, 240 - 190 * q, D + 14)
        w.ring(c, G, 52, 20, 18, 14, trim)
        w.rod([c + G * 10 + T.round_about(G, 0.7 + 1.9 * q) * v for v in (0, 20, 40)], 12, 12, 19, leaf_)
    # the head, bent to look
    w.part = "head"
    look = W.unit(G * 0.86 - U * 0.44 - S * 0.12)
    top = W.unit(U - look * (U @ look))
    x = np.cross(top, look)
    H = P(-10, 730, 130)
    for o, a, da, b, db, hh in ((look, x, 235, top, 180, 200), (-look, x, 235, top, 180, 200), (x, look, 200, top, 180, 235), (-x, look, 200, top, 180, 235), (top, x, 235, look, 200, 180), (-top, x, 235, look, 200, 180)):
        k_, l_ = 7, 6
        for i in range(k_):
            for j in range(l_):
                p = H + o * hh + a * da * (2 * (i + 0.5) / k_ - 1) + b * db * (2 * (j + 0.5) / l_ - 1)
                if np.linalg.norm(p) < 1150:
                    w.plate(p, o, b, (2 * da / k_ * 0.95, 10, 2 * db / l_ * 0.95), tin)
    for z in (-1, 1):
        c = H + look * 224 + x * z * 104 + top * 40
        w.ring(c, look, 58, 30, 24, 15, trim, face="axis")
        T.turned(w, c - look * 4, look, lambda t: (36 * math.cos(1.4 * t), 26 * math.sin(1.4 * t)), 9, 3, leaf_, thick=15)
        T.turned(w, H + x * z * 238 + top * 10, x * z, lambda t: (74 - 22 * t, 46 * t), 14, 2, trim, thick=14)
        w.rod([H + x * z * v + top * 10 for v in (290, 318, 346)], 18, 18, 26, trim)
    for k in range(7):                                          # a mouth like a letter box
        w.plate(H + look * 216 + x * 30 * (k - 3) - top * 92, look, top, (21, 16, 46), trim)
    w.rod([H + top * (186 + v) for v in (0, 40, 80, 120)], 15, 15, 36, trim)
    T.turned(w, H + top * 300, top, lambda t: (30 * math.sin(math.pi * (0.1 + 0.8 * t)), 52 * t), 9, 4, leaf_, thick=14)
    w.part = "neck"
    for j in range(4):
        w.ring(P(0, 506 + 24 * j, 40 + 10 * j), W.unit(U + G * 0.15), 118, 26, 20, 22, trim)
    # arms and legs of ribbed hose
    w.part = "arms"
    def hose(path, r, end):
        path = W.resample(path, 46)
        T.stem(w, path, lambda t: r * (1 + 0.16 * math.cos(math.pi * (len(path) - 1) * t)), 12, 46, lambda k, i: trim if k % 2 else tin, thick=12)
        return path[-1], W.unit(path[-1] - path[-2])
    for z in (-1, 1):
        w.ring(P(z * (B + 14), 330, 0), S, 104, 34, 26, 18, trim)
        pts = [P(z * 540, 330, 0), P(z * 720, 230, 90), P(z * 770, -40, 210), P(z * 700, -260, 380), P(z * 560, -380, 560)]
        if z > 0:                                               # one hand held out, for something to sit on
            pts = [P(540, 330, 0), P(760, 270, 60), P(870, 90, 170), P(840, -20, 380), P(700, 10, 590)]
        c, d = hose(pts, 72, None)
        T.turned(w, c, d, lambda t: (94 - 10 * t, 60 * t), 15, 2, tin, thick=14)
        side = W.unit(np.cross(d, U))
        for s in (-1, 1):                                       # a claw of two fingers
            f = [c + d * (62 + 150 * t) + side * s * (84 + 26 * math.sin(math.pi * t) - 60 * t * t) for t in np.linspace(0, 1, 6)]
            w.rod(f, 48, 30, 36, tin)
    w.part = "legs"
    for z in (-1, 1):
        c, d = hose([P(z * 280, -590, 260), P(z * 300, -640, 440), P(z * 330, -650, 640)], 108, None)
        foot = c + G * 90 - U * 10
        for i in range(5):                                      # flat feet with the toes up
            for j in range(5):
                q = foot + P(56 * (i - 2), 56 * (j - 1.0), 0)
                if np.linalg.norm(q) < 1140:
                    w.plate(q, G, U, (53, 24, 53), tin if (i + j) % 2 else trim)
    box(w, P(0, -620, 0), 420, 74, 390, tin, 84, 9, skip=(("u", 1),))
    w.part = "key"                                              # still turning, a little
    c = P(-B - 20, 60, -160)
    w.rod([c - S * v for v in (0, 50, 100, 150)], 36, 36, 46, trim)
    for z in (-1, 1):
        w.ring(c - S * 260 + (U * 0.8 + G * 0.6) * z * 112, W.unit(G * 0.8 - U * 0.6), 104, 34, 34, 20, trim)
    # the flower
    w.part = "flower"
    root = P(60, land(60, 880), 880)
    stem = [root, root + U * 140 + S * 14, root + U * 270 - S * 6, root + U * 390 - G * 20]
    w.rod(W.resample(stem, 38), 22, 22, 34, leaf_)
    c, up = stem[-1], W.unit(U * 0.75 - G * 0.6)
    for ring, (k_, L, wd) in enumerate(((13, 118, 48), (9, 78, 40))):
        for k in range(k_):
            o = T.round_about(up, math.tau * (k + 0.5 * ring) / k_)
            T.leaf(w, c + up * (10 + 20 * ring) + o * 34, W.unit(o + up * (0.25 + 0.5 * ring)), up, L, wd, trim if ring == 0 else leaf_, fold=0.2, thick=13)
    T.turned(w, c + up * 24, up, lambda t: (36 * math.cos(1.4 * t), 30 * math.sin(1.4 * t)), 10, 3, tin, thick=14)
    for z in (-1, 1):
        T.leaf(w, root + U * 90, W.unit(S * z + U * 0.7), U, 150, 70, leaf_, thick=12)
    # moss and ivy that have made themselves at home
    w.part = "ivy"
    for k, (s0, g0, z) in enumerate(((-520, -200, 1), (-520, 260, -1), (300, -490, 1), (-200, -490, -1))):
        flat = abs(g0) > 480
        path = [P(s0 + (90 * math.sin(4 * t + k) if flat else -26), -600 + 1000 * t, g0 + (-26 if flat else 90 * math.sin(4 * t + k))) for t in np.linspace(0, 1, 26)]
        w.rod(path, 17, 17, 40, leaf_)
        n_ = -G if flat else -S
        for i, p in enumerate(path[1:-1]):
            h = W.unit(np.cross(n_, U) * (1 if i % 2 else -1) + U * 0.4)
            T.leaf(w, p + h * 12 + n_ * 12, h, n_, 84, 72, leaf_, fold=0.25, thick=12)
    w.part = "wood"
    for q in range(17):
        a = math.tau * q / 17 + 0.12 * math.sin(3 * q)
        foot = P(1000 * math.cos(a), 0, 1000 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)):
            fir(w, foot, 600 + 130 * math.sin(2 * q), 140, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-430, 150, 1040).tolist(), "target": P(0, 90, 0).tolist(), "fov": 116},
    "door": {"pos": P(-640, 420, 850).tolist(), "target": P(0, 80, 0).tolist(), "fov": 112},
    "key": {"pos": P(-1010, 260, -420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "back": {"pos": P(330, 130, -1080).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Rockets", "membrane": "Comicpage", "cytoplasm": ("Assemblyline", "layers"), "sky": "Presentforyou"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Butterfly", "Mass"), ("Hummingbird", "Charge"))]
HIVES = []
