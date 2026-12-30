"""What a spruce and a maple became, and the bit of them that has not agreed to it.

The front is spruce, because spruce is quick to answer. The back is maple, because maple throws it out again. Between them is
a room that nobody ever sees, with one post in it, which the French call the soul.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "cello"
SEED = 1201
NAME = "The Cello"
DESCRIPTION = "Two trees, cut down and carved into one voice. Go in by a sound hole and you are in the room behind the music, where the core hums and one thin post holds up everything. Fly out along the strings, under the bow and up to the scroll. It has started to grow leaves."
ORIGIN = {
    "maker": "a maker of instruments, and two trees that have not quite finished",
    "today": "a dead flora is a shape and nothing more",
    "needs": "a dead flora that rings when it is flown past, each prism its own note, and that can come into leaf again",
}
U = W.unit(np.array([0.16, 0.97, 0.18]))
G = W.unit(np.array([0.52, -0.05, 0.85]) - U * (np.array([0.52, -0.05, 0.85]) @ U))
S = np.cross(U, G)
LO, HI = -810.0, 590.0
_T = np.linspace(0, 1, 201)
_W = np.interp(_T, [0, 0.03, 0.08, 0.16, 0.28, 0.40, 0.475, 0.50, 0.60, 0.645, 0.67, 0.78, 0.88, 0.95, 0.985, 1], [150, 290, 440, 570, 640, 600, 560, 500, 462, 478, 520, 535, 500, 390, 260, 130])
_W = np.convolve(np.pad(_W, 4, mode="edge"), np.ones(9) / 9, mode="valid")


def half(v):
    return float(np.interp((v - LO) / (HI - LO), _T, _W))


def P(s, v, g):
    return S * s + U * v + G * g


def face(s, v, z):
    """The arched front (z 1) and back (z -1)."""
    u = min(1.0, abs(s) / half(v))
    e = min(1.0, (v - LO) / 160, (HI - v) / 160)
    return P(s, v, z * (440 + 74 * (1 - u ** 2.4) * max(0.0, e) ** 0.6))


def fhole(v):
    """The middle line of a sound hole: an f, leaning in at the top."""
    t = (v + 20) / 215
    return 330 - 62 * t - 40 * math.sin(math.pi * t) if abs(t) <= 1 else None


def twig(w, p, g, L, dom, leaf, k):
    b = T.round_about(g, k)
    e = lambda t: p + g * L * t + b * L * 0.30 * t * t
    w.part = "twig"
    w.rod([e(t) for t in np.linspace(0, 1, 6)], 12, 11, L / 5, dom, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "leaf"
    for j in range(9):
        t = 0.24 + 0.095 * j
        o = T.round_about(g, j * W.GOLDEN + k)
        h = W.unit(o + g * 0.6)
        T.leaf(w, e(t) + h * 9, h, W.unit(g - h * (g @ h)), 66, 40, leaf, fold=0.3, thick=5)


def build(w):
    trim, side, plate = W.TEAMS
    vs = np.linspace(LO + 6, HI - 6, 31)
    us = np.linspace(-1, 1, 25)
    for z in (1, -1):
        def cut(i, j, z=z):
            v = (vs[j] + vs[j + 1]) / 2
            s = (us[i] + us[i + 1]) / 2 * half(v)
            if z > 0:
                c = fhole(v)
                return c is not None and abs(abs(s) - c) < 34 + 26 * (abs(v + 20) > 165)
            return abs(s) < 120 and -640 < v < -430              # the back has come unglued, low down
        w.part = "front" if z > 0 else "back"
        T.sheet(w, lambda u, v, z=z: face(u * half(v), v, z), us, vs, (lambda i, j: trim if i in (0, 23) or j in (0, 29) else plate) if z > 0 else (lambda i, j: trim if i in (0, 23) else plate if (i + (j if i < 12 else -j)) % 7 else side), thick=6, skip=cut)
    # the sides, bent over a hot iron
    w.part = "rib"
    line = [(half(v), v) for v in np.linspace(LO, HI, 200)]
    run = W.resample([P(s, v, 0) for s, v in line], 44)
    for z in (-1, 1):
        for a, b in zip(run[:-1], run[1:]):
            a_, b_ = (np.array([z * (p @ S), p @ U]) for p in (a, b))
            for q in range(9):
                g = -392 + 98 * q
                p0, p1 = P(a_[0], a_[1], g), P(b_[0], b_[1], g)
                n = np.cross(p1 - p0, G)
                w.plate((p0 + p1) / 2, n, G, (np.linalg.norm(p1 - p0) * 0.93, 5, 90), side)
    for v in (LO, HI):                                          # the end blocks close it
        for i in range(5):
            for q in range(9):
                w.plate(P((i - 2) * 56, v, -392 + 98 * q), U, G, (50, 9, 90), side)
    w.part = "soul"
    w.rod([P(250, -470, g) for g in np.linspace(-430, 430, 17)], 34, 34, 52, trim)
    # the bridge, pierced, on two feet
    w.part = "bridge"
    top = lambda s: 690 - 0.0011 * s * s
    for i in range(12):
        s = -165 + 30 * i
        for q in range(5):
            g = 534 + (top(s) - 534) * (q + 0.5) / 5
            if (q == 0 and 2 <= i <= 9) or (q == 2 and i in (2, 3, 8, 9)) or (q == 1 and i in (5, 6)):
                continue
            w.plate(P(s, -20, g), U, G, (27, 24, (top(s) - 534) / 5 * 0.93), trim)
    # strings: tail to bridge, bridge to nut, and on to the pegs
    w.part = "string"
    for i in range(4):
        s = -102 + 68 * i
        a, b, c = P(s * 0.62, -470, 610), P(s, -20, top(s) + 16), P(s * 0.34, 930, 560)
        for p, q in ((a, b), (b, c)):
            n = round(np.linalg.norm(q - p) / 46)
            w.rod([p + (q - p) * t for t in np.linspace(0.01, 0.99, n)], 9 + 2.5 * (3 - i), 9 + 2.5 * (3 - i), 46, trim)
    w.part = "tail"
    f = lambda u, v: P((u - 0.5) * (95 + 110 * v), -770 + 300 * v, 560 + 30 * v - 40 * (2 * u - 1) ** 2)
    T.sheet(w, f, np.linspace(0, 1, 6), np.linspace(0, 1, 8), trim, thick=16)
    w.part = "board"
    f = lambda u, v: P((u - 0.5) * (178 - 74 * v), 170 + 750 * v, 530 - 4 * v - 26 * (2 * u - 1) ** 2)
    T.sheet(w, f, np.linspace(0, 1, 6), np.linspace(0, 1, 18), side, thick=16)
    w.part = "neck"
    T.stem(w, [P(0, 600 + 330 * t, 445 + 20 * t) for t in np.linspace(0, 1, 9)], lambda t: 52 - 8 * t, 9, 40, plate, thick=10)
    c = P(0, 1010, 395)                                         # the scroll
    path = [P(0, 925 + 70 * t, 468 - 12 * t) for t in np.linspace(0, 1, 3)]
    path += [c + (G * math.cos(b) + U * math.sin(b)) * (76 - 5.6 * (b - 0.0)) for b in np.linspace(0.1, 11.5, 60)]
    w.part = "scroll"
    for z in (-1, 0, 1):
        w.rod(W.resample([p + S * z * (31 + 0.0 * k) for k, p in enumerate(path)], 24), 28, 17, 24, plate if z else trim, normal=lambda p: p - c)
    for i in range(4):
        z = 1 if i % 2 else -1
        p = P(0, 905 + 24 * i, 462)
        w.part = "peg"
        w.rod([p + S * z * (40 + 38 * t) for t in range(4)], 17, 17, 38, side)
        w.plate(p + S * z * 176, U, S, (46, 14, 34), side)
        twig(w, p + S * z * 196, W.unit(S * z + U * 0.30 + G * 0.2 * (i - 1)), 135, side, trim, i)
    twig(w, c + U * 60 - G * 40, W.unit(U * 0.35 - G), 150, side, trim, 5)
    for i, (s, v) in enumerate(((610, -330), (-625, -420), (520, 330), (-505, 380), (-470, 60))):
        g = W.unit(S * math.copysign(1, s) + U * 0.5)
        twig(w, P(math.copysign(half(v) + 12, s), v, 120 - 90 * i % 200), g, 165, side, trim, i)
    # the bow, lying where it was last drawn
    w.part = "bow"
    ax = W.unit(S + U * 0.10)
    m = P(20, 85, 735)
    stick = lambda t: m + ax * 770 * t + G * (92 - 44 * (1 - t * t))
    w.rod(W.resample([stick(t) for t in np.linspace(-1, 1, 40)], 42), 22, 20, 42, side)
    hair = lambda t: m + ax * 730 * t + G * 2
    for q in (-1, 0, 1):
        w.rod([hair(t) + U * 14 * q for t in np.linspace(-1, 1, 32)], 9, 6, 47, plate, normal=lambda p: G)
    for t in (-0.97, 0.97):
        w.plate(m + ax * 750 * t + G * 40, ax, G, (40, 36, 62), trim)
    for i in range(26):
        s, v = 460 * math.sin(i * 2.4), LO + 90 + (HI - LO - 180) * (i + 0.5) / 26
        p = P(s * half(v) / 640, v, -418)
        if np.linalg.norm(p) > 470:
            w.sow(p, G, W.BED)
    for i, d in enumerate(T.spread(16, 12, jitter=0.4)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": P(-150, -120, 1140).tolist(), "target": P(10, 30, 0).tolist(), "fov": 108},
    "strings": {"pos": P(250, -470, 830).tolist(), "target": P(0, 480, 560).tolist(), "fov": 98},
    "inside": {"pos": P(-330, -620, 60).tolist(), "target": P(330, -330, 120).tolist(), "fov": 108},
    "scroll": {"pos": P(-430, 860, 620).tolist(), "target": P(0, 960, 420).tolist(), "fov": 78},
}
PARTS = {"nucleus": "Band", "membrane": "Pagodatower", "cytoplasm": ("Treeline", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Space"), ("LeafInsect", "Time"), ("Gecko", "Charge"))]
HIVES = []
