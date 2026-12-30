"""A leatherback turtle coming down on the core with her mouth open.

She has crossed an ocean on nothing but jellyfish, and there is not much in a jellyfish.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leatherback"
SEED = 1126
NAME = "She Thinks It Is Dinner"
DESCRIPTION = "She is the size of a small car and she is made of jellyfish. She has to eat a great many, because they are mostly water, and she cries the salt out as she goes. If it is round and pale and has bits hanging off it she shuts her eyes and swallows. The core is round and pale. Fly along the ridges on her back, under a flipper as it comes down, and out through the bits hanging off."
PARTS = {"nucleus": "Turtlereef", "membrane": "Krakenattack", "cytoplasm": ("Hatchery", "layers"), "sky": "Stillgoing"}
ORIGIN = {
    "maker": "a living leatherback far out over deep water",
    "today": "a creature eats whatever it touches",
    "needs": "a creature that goes by the look of a thing, and can be wrong about it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TURTLE, SKIN, STING = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


G = W.unit(at(0.90, -0.34, 0.16))                                         # the way she is going
U = W.unit(at(0.34, 0.90, 0.30) - G * (at(0.34, 0.90, 0.30) @ G))
S_ = np.cross(U, G)
C = at(-60, 760, 20)


def back(s, f):
    """Her shell. s runs from the neck, 0, to a point at the tail, 1. f goes over it from side to side."""
    wide = 330 * math.sin(math.pi * min(1, 0.16 + 0.84 * s) ** 0.62) ** 0.75 + 12
    tall = 150 * math.sin(math.pi * min(1, 0.20 + 0.79 * s) ** 0.75) ** 0.8 + 14
    return C + G * (430 - 900 * s) + S_ * wide * math.sin(f) + U * tall * math.cos(f)


def shell(w):
    n = 19
    for i in range(n):
        s = (i + 0.5) / n
        for q in range(12):
            f = (q - 5.5) / 5.5 * 1.45
            p = back(s, f)
            c = back(s, f + 0.05) - back(s, f - 0.05); g = back(s - 0.02, f) - back(s + 0.02, f)
            pitch = np.linalg.norm(c) / 0.1 * 0.2636
            w.part = "shell"
            w.plate(hold(p, 480, 1130), W.unit(np.cross(c, g)) * (1 if np.cross(c, g) @ U > 0 else -1), W.unit(g), (pitch * 0.88, 16, 42), W.BLUE if i % 6 == 5 else TURTLE)
        for q in range(6):                                                 # and the belly
            f = math.pi + (q - 2.5) / 2.5 * 1.35
            w.part = "belly"
            w.plate(hold(back(s, f) + U * 50, 480, 1130), -U, G, (74 * math.sin(math.pi * (0.1 + 0.85 * s)) + 8, 14, 42), W.BLUE if q in (1, 4) else SKIN)
    for k in range(7):                                                     # seven ridges
        f = (k - 3) / 3 * 1.35
        R = W.resample(np.array([hold(back(s, f) + W.unit(S_ * math.sin(f) + U * math.cos(f)) * 26, 480, 1138) for s in np.linspace(0.03, 0.98, 50)]), 38)
        w.part = "ridge"
        w.rod(R, 26, 34, 37, lambda i, *_: W.BLUE if i % 5 == 4 else SKIN, normal=U, taper=lambda t: 1.2 - 0.6 * t)


def flipper(w, P, wide, part):
    R = W.resample(np.array([hold(p, 500, 1118) for p in B.bezier(P, 60)]), 44)
    for i in range(len(R)):
        g = W.unit(R[min(len(R) - 1, i + 1)] - R[max(0, i - 1)])
        t = i / (len(R) - 1)
        aft = W.unit(-G - g * (-G @ g)); n_ = np.cross(g, aft)
        half = wide * (0.62 + 0.5 * math.sin(math.pi * min(1, t * 1.15))) * (1 - 0.75 * t ** 3)
        for q in range(4):
            v = (q + 0.5) / 4
            w.part = part
            w.plate(hold(R[i] + aft * (v - 0.3) * half * 2 - g * 40 * v * t, 490, 1132), W.unit(n_ + aft * (v - 0.5) * 0.3), g, (half / 2 * 0.88, 34 - 16 * v, 41), W.BLUE if q == 3 and i % 3 == 0 or i % 8 == 7 else SKIN)


def limbs(w):
    r = C + G * 300
    flipper(w, [r + S_ * 270, r + S_ * 520 + U * 120, at(420, 560, 0) * 0 + r + S_ * 760 + U * 60 - G * 160, r + S_ * 900 - U * 260 - G * 420], 105, "flipper")
    flipper(w, [r - S_ * 270, r - S_ * 500 - U * 40, r - S_ * 760 - U * 260 - G * 200, r - S_ * 900 - U * 560 - G * 480], 105, "flipper")
    for m in (-1, 1):
        r2 = C - G * 330
        flipper(w, [r2 + S_ * m * 130, r2 + S_ * m * 260 - G * 110, r2 + S_ * m * 330 - G * 260 - U * 60], 70, "paddle")


def head(w):
    b = B.Body(B.path([hold(p, 520, 1120) for p in (C + G * 400, C + G * 520 - U * 20, C + G * 620 - U * 80)]), [(0, 150), (1, 116)], [(0, 116), (1, 100)], back=U)
    skin(w, b, 5, 40, 22, lambda s, f, i, q: ("neck", W.BLUE if i % 3 == 1 else TURTLE))
    h = hold(C + G * 730 - U * 150, 520, 1000)
    F = W.unit(G * 0.55 - U * 0.75 - h * 0.0005); V = W.unit(U + G * 0.6); V = W.unit(V - F * (V @ F)); S2 = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S2, V, F), (124, 118, 150), 130, (38, 24, 38), lambda q, d: W.BLUE if q % 8 == 0 else TURTLE)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S2 * m * 104 + V * 34 + F * 44, (S2, V, F), (42, 42, 42), 20, (26, 18, 26), STING)
    for up, tilt, L in ((1, 0.35, 5), (-1, -0.75, 4)):                     # wide open
        d = W.unit(F + V * tilt)
        for q in range(5):
            f = (q - 2) / 2
            for j in range(L):
                w.part = "beak"
                w.plate(hold(h + V * 40 * up + d * (120 + 34 * j) + S2 * f * (92 - 14 * j) - V * up * 12 * f * f, 480, 1130), V, d, (34 - 5 * j, 24, 32), W.BLUE if j == L - 1 else TURTLE)


def jelly(w):
    """The bits hanging off."""
    for q in range(34):                                                    # a frill
        a = q / 34 * math.tau
        for j in range(3):
            r = 452 + 34 * j + 12 * (q % 2)
            w.part = "frill"
            w.plate(hold(X * math.cos(a) * r + Z * math.sin(a) * r - Y * (120 + 58 * j), 478, 1100), W.unit(X * math.cos(a) + Z * math.sin(a) + Y * 0.3), W.unit(Y + (X * math.cos(a) + Z * math.sin(a)) * -0.5), (78, 14, 54), W.BLUE if (q + j) % 4 == 0 else STING)
    for q in range(24):
        a = (q + 0.5) / 24 * math.tau
        o = X * math.cos(a) + Z * math.sin(a)
        L = 760 + 120 * math.sin(q * 2.4)
        P = []
        for s in np.linspace(0, 1, 26):
            p = o * (500 - 150 * s) - Y * (270 + L * s) - G * 150 * s * s + X * 40 * math.sin(s * 9 + q) + Z * 40 * math.cos(s * 8 + q * 2)
            if np.linalg.norm(p) < 1120:
                P.append(hold(p, 500, 1120))
        w.part = "string"
        w.rod(W.resample(np.array(P), 38), 34 if q % 3 == 0 else 18, 20, 36, lambda i, *_: W.BLUE if i % 7 == 6 else STING, normal=Z, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    head(w)
    shell(w)
    limbs(w)
    jelly(w)
    B.first(w, "eye", "beak", "head", "neck", "ridge", "shell", "flipper", "paddle", "belly", "frill", "string")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(900, 560, 760).tolist(), "target": at(560, 440, 100).tolist(), "fov": 102},
    "above": {"pos": at(-300, 1080, 420).tolist(), "target": at(-60, 500, 0).tolist(), "fov": 112},
    "strings": {"pos": at(-520, -620, 820).tolist(), "target": at(0, -300, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 1.0},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Turtle", "Mass"), ("CombJelly", "Charge"), ("Minnow", "Time"), ("Remora", "Space"))]
HIVES = []
