"""Fir planks over oak ribs, forty men's worth, left on a beach.

Everybody remembers the men. Nobody remembers the hill it came from, which had been a wood in the spring.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "gift"
SEED = 1237
NAME = "The Gift"
DESCRIPTION = "A horse as big as a hill, built of ship's planks in one night and left outside the gates. The hatch in the belly is open and the ladder is down, so whoever was in there has gone. Climb in past the core, look out by the eyes, and leave before anyone wakes. The planks were cut green, and some have come into leaf."
ORIGIN = {
    "maker": "a carpenter with a bad idea, and a wood that is no longer there",
    "today": "a dead flora is a shape and nothing more",
    "needs": "a dead flora that things can hide in, and that puts out leaves when it is forgotten",
}
U = W.unit(np.array([-0.12, 0.98, 0.10]))
G = W.unit(np.array([0.93, 0.05, 0.36]) - U * (np.array([0.93, 0.05, 0.36]) @ U))
S = np.cross(U, G)
G0, G1 = -720.0, 660.0


def P(s, v, g):
    return S * s + U * v + G * g


def girth(g):
    t = abs(g + 30) / 745
    waist = 1 - 0.05 * math.exp(-((g + 120) / 170) ** 2)
    return 520 * max(0.05, 1 - t ** 3.0) ** 0.55 * waist


def hide(a, g, r=0.0):
    k = girth(g) + r
    return P(0.93 * k * math.sin(a), 20 + 50 * (g / 600) ** 2 * (1 if g > 0 else 0.6) + k * math.cos(a), g)


NECK = [P(0, v, g) for g, v in ((395, 350), (465, 480), (520, 595), (565, 690), (610, 755), (662, 772))]


def twig(w, p, g, L, dom, leaf, k):
    b = T.round_about(g, k)
    e = lambda t: p + g * L * t + b * L * 0.30 * t * t
    w.part = "twig"
    w.rod([e(t) for t in np.linspace(0, 1, 6)], 13, 12, L / 5, dom, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "leaf"
    for j in range(11):
        t = 0.20 + 0.08 * j
        o = T.round_about(g, j * W.GOLDEN + k)
        h = W.unit(o + g * 0.6)
        T.leaf(w, e(t) + h * 9, h, W.unit(g - h * (g @ h)), 84, 38, leaf, fold=0.3, thick=10)


def wheel(w, c, ax, r, dom, hub):
    w.ring(c, ax, r, 26, 30, 20, dom)
    x, y = W.tangent_pair(ax)
    for k in range(8):
        a = k * math.tau / 8
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([c + o * t for t in np.linspace(24, r - 16, 3)], 16, 16, (r - 40) / 2, dom, normal=lambda p: ax)
    w.plate(c, ax, x, (36, 44, 36), hub)


def build(w):
    leafy, band, plank = W.TEAMS
    N = 34
    ang = [math.tau * i / N for i in range(N + 1)]
    gs = np.linspace(G0, G1, 27)
    neck_in = lambda a, g: g > 300 and math.cos(a) > 0.80 and g < 560

    def cut(i, j):
        a, g = (ang[i] + ang[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2
        if math.cos(a) < -0.86 and abs(g - 20) < 160:           # the hatch
            return True
        if neck_in(a, g):
            return True
        # sprung planks: long thin gaps along the flank, to see in and to slip by
        return abs(math.sin(a)) > 0.75 and (i * 5) % 11 in (0, 4) and (j + 3 * i) % 13 < 6
    w.part = "plank"
    T.sheet(w, lambda a, g: hide(a, g), ang, gs, lambda i, j: band if (i + 3) % 17 == 0 else plank, skip=cut, thick=14, fill=0.94)
    for z, g in ((-1, G0), (1, G1)):                            # rump and chest, closed
        w.part = "cap"
        r = girth(g) * 0.92
        for i in range(-3, 4):
            h = math.sqrt(max(0, r * r - (i * 62) ** 2))
            if h > 40:
                base = P(0, 20 + 50 * (g / 600) ** 2 * (1 if g > 0 else 0.6), g + z * 8)
                for q in (-0.5, 0.5):
                    w.plate(base + S * i * 62 + U * q * h, G, U, (56, 14, h * 0.94), plank)
    w.part = "rib"                                              # hoops of oak outside the planks
    for g in (-560, -330, -110, 150, 350, 545):
        for i in range(40):
            a = (i + 0.5) * math.tau / 40
            if neck_in(a, g) or (math.cos(a) < -0.80 and abs(g - 20) < 190):
                continue
            p, q = hide(a - 0.075, g, 22), hide(a + 0.075, g, 22)
            w.plate((p + q) / 2, np.cross(q - p, G), q - p, (40, 20, np.linalg.norm(q - p) * 0.95), band)
    # neck and head
    w.part = "neck"
    rad = lambda t: 250 - 150 * t ** 0.8
    T.stem(w, NECK, rad, 16, 62, plank, thick=13, fill=0.93)
    pts, tan, _x, _y = T.frames(W.resample(NECK, 46))
    w.part = "mane"                                             # a stiff crest, like a helmet's
    m = len(pts) - 1
    for k in range(m + 1):
        o = W.unit(np.cross(tan[k], S))
        o = o if o @ (U * 0.5 - G) > 0 else -o
        L = 118
        for z in (-1, 1):
            q = pts[k] + o * (rad(k / m) + 14 + L / 2) + S * z * 13
            if np.linalg.norm(q) + L / 2 < 1160:
                w.plate(q, S, o, (38, 16, L), band)
    top = P(0, 765, 668)
    go = W.unit(P(0, -262, 172))
    face = np.cross(S, go)
    face = face if face @ (U + G) > 0 else -face
    prof = lambda v: float(np.interp(v, [0, 0.12, 0.35, 0.7, 0.9, 1], [74, 122, 116, 78, 82, 52]))
    w.part = "head"
    T.turned(w, top - go * 40, go, lambda v: (prof(v), 400 * v), 14, 9, plank, thick=13, k=0.0,
             skip=lambda i, j: False)
    for z in (-1, 1):
        w.part = "eye"
        c = top + go * 95 + S * z * 124 + face * 26
        w.ring(c, S, 38, 16, 22, 12, band, face="axis")
        w.plate(c, S, go, (26, 14, 26), leafy)
        w.part = "ear"
        T.leaf(w, top - go * 52 + S * z * 62, W.unit(-go * 0.5 + face * 0.25 + S * z * 0.45), W.unit(G), 100, 62, plank, fold=0.5, thick=14)
        w.part = "nostril"
        w.ring(top + go * 318 + S * z * 84, S, 18, 10, 14, 8, band, face="axis")
    w.part = "bridle"
    for v, r in ((0.27, 134), (0.66, 98)):
        c = top - go * 40 + go * 400 * v
        w.ring(c, go, r, 26, 14, 18, band)
    for z in (-1, 1):
        a, b = top + go * 224 + S * z * 104, hide(0.62 * z, 330, 60)
        n = 16
        w.rod([a + (b - a) * t - U * 90 * math.sin(math.pi * t) + S * z * 120 * math.sin(math.pi * t) for t in np.linspace(0.03, 0.97, n)], 18, 10, 50, band)
    # tail
    w.part = "tail"
    for i in range(9):
        q = (i - 4) / 4
        f = lambda t: P(q * (40 + 70 * t), 330 - 830 * t ** 1.4, -700 - 230 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 - 14 * (i % 2))
        w.rod(W.resample([f(t) for t in np.linspace(0, 1, 20)], 58), 28, 18, 58, band, normal=lambda p: G, taper=lambda t: 1.1 - 0.5 * t)
    # legs, and the cart it stands on
    for s in (-1, 1):
        for g in (-1, 1):
            w.part = "leg"
            path = [P(s * x, v, g * 1.0 * y) for x, v, y in ((262, -300, 440), (268, -480, 430 + 25 * g), (262, -640, 400), (258, -790, 405), (258, -868, 405))]
            T.stem(w, path, lambda t: float(np.interp(t, [0, 0.3, 0.6, 0.9, 1], [150, 112, 66, 56, 88])), 10, 52, plank, thick=14, fill=0.92)
            w.part = "knee"
            w.ring(P(s * 262, -650, g * 401), U, 82, 26, 16, 14, band)
            w.part = "wheel"
            wheel(w, P(s * 408, -915, g * 330), S, 104, band, plank)
    w.part = "deck"
    T.sheet(w, lambda s, g: P(s, -896, g), np.linspace(-350, 350, 11), np.linspace(-500, 500, 9), leafy, thick=20)
    w.part = "ladder"
    a, b = P(0, -505, 40), P(0, -880, 190)
    for z in (-1, 1):
        w.rod([a + (b - a) * t + S * z * 44 for t in np.linspace(0, 1, 10)], 13, 13, 44, band)
    for k in range(11):
        w.plate(a + (b - a) * (k + 0.5) / 11, W.unit(b - a), S, (12, 12, 70), plank)
    w.part = "hatch"
    T.sheet(w, lambda s, h: P(s, -500 - h * 0.96, -150 - h * 0.25), np.linspace(-200, 200, 7), np.linspace(20, 260, 5), plank, thick=13)
    k = 0
    for a, g in ((0.3, -420), (-0.5, -200), (0.55, 20), (-0.25, 160), (0.9, -560), (-1.1, -470), (1.35, 210), (-1.45, 330), (0.05, -620), (1.75, -260), (-1.8, -60), (-0.9, 480)):
        p = hide(a, g, 12)
        up = W.unit(p - P(0, 0, g))
        twig(w, p, W.unit(up + U * 0.5), 215 + 30 * math.sin(k * 2.2), leafy, leafy, k)
        k += 1
    for i in range(22):
        a, g = 1.0 * math.sin(i * 1.9), -600 + 900 * (i + 0.5) / 22
        p = hide(a, g, 9)
        w.sow(p, W.unit(p - P(0, 0, g)), W.BED)
    for d in T.spread(16, 78, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": P(1060, 60, 190).tolist(), "target": P(0, 0, 40).tolist(), "fov": 108},
    "head": {"pos": P(560, 480, 850).tolist(), "target": P(0, 620, 590).tolist(), "fov": 88},
    "hatch": {"pos": P(60, -770, 700).tolist(), "target": P(-10, -540, 0).tolist(), "fov": 100},
    "inside": {"pos": P(0, 300, -610).tolist(), "target": P(210, 420, 300).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Bud", "membrane": "Spillikins", "cytoplasm": ("Parade", "layers"), "sky": "Pulledrightback"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Ant", "Mass"), ("Ant", "Charge"), ("Wisp", "Space"), ("Gecko", "Time"), ("LeafInsect", "Mass"))]
HIVES = []
