"""A sifaka going over the core sideways, with its arms in the air.

It is a serious animal. This is how it crosses a road.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sifaka"
SEED = 1148
NAME = "This Is Just How It Walks"
DESCRIPTION = "In the trees there is nothing better at going from one to the next. Then the trees stop, and there is some open ground, and it has to get across on legs that are made for something else. So it stands up, and puts its arms out, and goes over sideways in great big jumps. It does not think that this is funny. There are eleven of them waiting behind it to do the same. Go under it while it is up, between its feet and round the core, and follow the marks to the far trees."
PARTS = {"nucleus": "Safarijeep", "membrane": "Canopy", "cytoplasm": ("Sunworship", "even"), "sky": "Tentacles"}
ORIGIN = {
    "maker": "a living sifaka in a thorn forest",
    "today": "a creature is at home on the ground, and climbs if it has to",
    "needs": "a creature that lives between trees, and has to dance across wherever there are none",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
THORN, MASK, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def ground(x, z):
    return -770 + 24 * math.sin(x * 0.006) - 0.00022 * (x * x + z * z)


def earth(w):
    for i in range(-15, 16):
        for q in range(-12, 13):
            x, z = i * 74 + 37 * (q % 2), q * 82
            y = ground(x, z)
            if math.sqrt(x * x + y * y + z * z) > 1100:
                continue
            w.part = "earth"
            w.plate(at(x, y, z), W.unit(at(0.00044 * x, 1, 0.00044 * z)), Z, (62, 8, 70), W.BLUE if (i + 2 * q) % 5 == 0 else THORN)
    for k in range(6):                                                     # both feet, then both feet again
        x = -790 + 300 * k
        for m in (-1, 1):
            for j in range(3):
                p = at(x + m * 62, ground(x, 250) + 34, 330 - 48 * j + 20 * m)
                if np.linalg.norm(p) < 1110:
                    w.part = "mark"
                    w.plate(p, Y, Z, (66 - 12 * j, 36, 44), MASK)


LIMB = [(0, 1.25), (0.35, 1.0), (0.55, 0.78), (0.8, 0.74), (1, 0.6)]


def limb(w, P, r, band):
    C = []                                                                 # straight bones, and a joint you can see
    for a, c in zip(P, P[1:]):
        C += [a + (c - a) * t for t in np.linspace(0, 1, 14, endpoint=False)]
    C.append(P[-1])
    R = W.resample(np.array([hold(p, 500, 1090) for p in C]), 40)
    k = [(s, r * v) for s, v in LIMB]
    b = B.Body(B.path(R), k, k, back=Z)
    skin(w, b, len(R), 42, 9, lambda s, f, i, q: ("limb", MASK if s > band else W.BLUE if (i * 3 + q * 2) % 11 == 0 else FUR))
    return R


def digits(w, R, n, L, spread):
    g = W.unit(R[-1] - R[-3]); sd = W.unit(np.cross(g, Z))
    for k in range(n):
        d = W.unit(g + sd * (k - (n - 1) / 2) * spread)
        w.part = "digit"
        w.rod([hold(R[-1] + sd * (k - (n - 1) / 2) * 26 + d * (24 + 30 * j), 480, 1138) for j in range(L)], 36, 40, 29, lambda j, *_: W.BLUE if j == L - 1 else MASK, normal=Z)


def sifaka(w):
    b = B.Body(B.path([hold(p, 560, 900) for p in B.bezier([at(-40, 545, 40), at(-60, 640, 60), at(0, 720, 80), at(40, 790, 110)], 40)]), [(0, 150), (0.4, 172), (0.8, 150), (1, 96)], [(0, 130), (0.4, 140), (0.8, 124), (1, 90)], back=-Z)
    skin(w, b, 9, 42, 10, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else FUR))
    for P, r, n in (([at(-130, 580, 70), at(-690, 470, 240), at(-560, -200, 300), at(-640, -330, 380)], 80, 5), ([at(70, 570, 70), at(640, 590, 200), at(800, -60, 240), at(930, -130, 300)], 80, 5)):
        digits(w, limb(w, P, r, 0.93), n, 4, 0.30)
    for P in ([at(-90, 760, 100), at(-480, 690, 160), at(-660, 860, 170)], [at(130, 760, 110), at(470, 790, 160), at(540, 950, 170)]):
        digits(w, limb(w, P, 50, 0.90), 5, 4, 0.34)
    P = [at(-40, 560, -100), at(-170, 600, -420), at(-430, 520, -640), at(-720, 340, -680), at(-920, 90, -520), at(-1000, -140, -280), at(-960, -300, 0)]
    limb(w, P, 62, 2.0)
    h = at(60, 905, 190)
    F = W.unit(at(0.10, -0.40, 0.90)); V = W.unit(Y - F * (Y @ F) + X * 0.16); V = W.unit(V - F * (V @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (172, 148, 128), 160, (42, 22, 42), lambda q, d: MASK if d[1] > 0.80 else W.BLUE if q % 8 == 0 else FUR)
    for u, v, sz, lift in ((0, 8, (92, 30, 130), 20), (0, -50, (120, 30, 58), 46), (-76, 18, (60, 28, 116), 14), (76, 18, (60, 28, 116), 14), (0, -58, (76, 28, 48), 80)):
        w.part = "face"                                                    # a black face, and no expression on it
        w.plate(hold(h + S_ * u + V * v + F * (128 * math.sqrt(max(0.1, 1 - (u / 196) ** 2 - (v / 170) ** 2)) + lift), 480, 1138), W.unit(F + S_ * u / 260), V, sz, MASK)
    for m in (-1, 1):
        c = h + S_ * m * 82 + V * 42 + F * 144; o = W.unit(F + S_ * m * 0.3)
        w.part = "eye"
        w.plate(hold(c + o * 12, 480, 1138), o, V, (84, 26, 84), W.BLUE)
        w.plate(hold(c + o * 34, 480, 1140), o, V, (40, 22, 40), MASK)
        for j in range(2):
            w.part = "ear"
            w.plate(hold(h + S_ * m * (176 + 36 * j) + V * (76 + 28 * j) + F * 10, 480, 1138), F, W.unit(S_ * m + V * 0.6), (96 - 30 * j, 28, 40), MASK if j == 0 else W.BLUE)


def thorns(w):
    """Octopus trees. All thorn, with a leaf between each and the next."""
    for k, (x, z, top, lean) in enumerate(((-820, -480, 620, 0.10), (-560, -760, 760, -0.06), (-150, -900, 560, 0.05), (330, -850, 720, 0.08), (690, -620, 640, -0.08), (930, -260, 420, 0.06), (930, 330, 60, 0.06))):
        y0 = ground(x, z)
        P = [at(x, y0, z), at(x * 0.96, y0 * 0.4, z), at(x * (1 - lean), top * 0.4, z * 0.96), at(x * (1 - 2 * lean), top, z * (0.92 + lean))]
        R = W.resample(np.array([hold(p, 640, 1085) for p in B.bezier(P, 80)]), 44)
        w.part = "stem"
        for m in range(4):
            d0 = at(math.cos(m * math.pi / 2), 0, math.sin(m * math.pi / 2))
            w.rod([p + d0 * 32 * (1 - 0.5 * i / len(R)) for i, p in enumerate(R)], 44, 11, 40, lambda i, *_, m=m: W.BLUE if (i + m) % 6 == 0 else THORN, normal=d0, taper=lambda t: 1.1 - 0.5 * t)
        for i in range(2, len(R)):
            a = i * W.GOLDEN + k
            d = W.unit(at(math.cos(a), 0.35, math.sin(a)))
            w.part = "thorn"
            w.rod([hold(R[i] + d * (62 + 30 * j), 480, 1134) for j in range(2)], 26, 26, 29, W.BLUE if i % 3 == 0 else MASK, normal=Y)


def build(w):
    sifaka(w)
    thorns(w)
    earth(w)
    B.first(w, "eye", "face", "ear", "digit", "head", "limb", "body", "mark", "stem", "thorn", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 820, 1080).tolist(), "target": at(20, 820, 150).tolist(), "fov": 84},
    "under": {"pos": at(-520, -560, 860).tolist(), "target": at(60, 260, 60).tolist(), "fov": 112},
    "back": {"pos": at(640, 520, -860).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lemur", "Mass"), ("Grasshopper", "Charge"), ("Chameleon", "Time"), ("Moth", "Space"))]
HIVES = []
