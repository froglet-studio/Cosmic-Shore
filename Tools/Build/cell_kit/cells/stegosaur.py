"""A stegosaur side on, with the core for the round middle of it and its plates standing up all along its back.

No two of the plates are the same, and none of them has another one opposite.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stegosaur"
SEED = 1104
NAME = "Nobody Knows What the Plates Are For"
DESCRIPTION = "It has seventeen plates and four spikes. Everybody is sure about the spikes. The plates might be for keeping warm, or for keeping cool, or for looking twice as big from the side, and it has never said, because the part of it that would have to say so is very small and a long way down at the front. The core is its middle. Fly in at the ribs, or go up and slalom through the plates."
PARTS = {"nucleus": "Dinohall", "membrane": "Museum", "cytoplasm": ("Cretaceous", "streams"), "sky": "Sunburst"}
ORIGIN = {
    "maker": "a living stegosaur, and the ferns it is getting through",
    "today": "a creature shows what each part of it is for",
    "needs": "a creature that opens a row of plates along its back when it is looked at, and shuts them when it is not",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEAST, PLATE, SPIKE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


RX, RY, RZ = 590.0, 500.0, 480.0


def middle(w):
    def look(q, d):
        return W.BLUE if q % 17 == 0 else BEAST
    w.part = "side"
    ball(w, at(0, 0, 0), (X, Y, Z), (RX, RY, RZ), 760, (62, 11, 62), look, keep=lambda d: d[2] < 0.42 or d[1] > 0.80)
    for i in range(-5, 6):                                                 # ribs, across the way in
        x = 82 * i
        k = math.sqrt(1 - (x / RX) ** 2)
        L = np.array([at(x, RY * k * 1.02 * math.cos(e), RZ * k * 1.02 * math.sin(e)) for e in np.linspace(0.62, 1.16 + 0.1 * (i % 2), 14)])
        w.part = "rib"
        w.rod(W.resample(np.array([hold(p, 470, 1100) for p in L]), 38), 30, 20, 34, W.BLUE if i % 3 == 0 else BEAST, normal=Z)


NECK = np.array([hold(p, 480, 1100) for p in B.bezier([at(500, 90, 0), at(660, 60, 60), at(790, -200, 190), at(850, -300, 300)], 40)])
TAIL = np.array([hold(p, 480, 1090) for p in B.bezier([at(-490, 110, 0), at(-700, 120, 0), at(-880, -160, 90), at(-960, 160, 330)], 50)])


def ends(w):
    b = B.Body(B.path(NECK), [(0, 190), (0.4, 122), (1, 72)], [(0, 200), (0.4, 128), (1, 76)], back=Y)
    skin(w, b, 13, 44, 11, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 1 else BEAST))
    b = B.Body(B.path(TAIL), [(0, 200), (0.4, 112), (1, 34)], [(0, 210), (0.4, 118), (1, 36)], back=Y)
    skin(w, b, 19, 42, 11, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 1 else BEAST))
    for k, (s, m) in enumerate(((0.78, 1), (0.80, -1), (0.92, 1), (0.94, -1))):   # everybody is sure about these
        c = b.path(s)
        d = W.unit(at(-0.35, 0.72, 0.85 * m))
        w.part = "spike"
        w.rod([hold(c + d * q, 480, 1138) for q in np.arange(56, 330, 33)], 46, 40, 32, SPIKE, normal=X, taper=lambda t: 1.1 - 0.85 * t)
    c = NECK[-1]
    F = W.unit(at(0.10, -0.34, 0.94)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "head"
    ball(w, c + F * 60, (S_, U, F), (136, 122, 206), 170, (40, 18, 40), lambda q, d: SPIKE if d[2] > 0.72 else W.BLUE if q % 13 == 0 else BEAST)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + F * 70 + S_ * m * 120 + U * 66, (S_, U, F), (52, 52, 52), 34, (26, 18, 26), lambda q, d: W.BLUE if (d[0] * m) > 0.7 else PLATE)
    return c + F * 260


def legs(w):
    for x, L, wd in ((330, 0.86, 92), (-330, 1.0, 122)):
        for m in (-1, 1):
            r = at(x, -300, 330 * m)
            kn = at(x + (70 if x > 0 else 120), -600, 400 * m)
            ft = at(x + (0 if x > 0 else -20) + 60 * m, -910, 380 * m)
            R = W.resample(np.array([hold(p, 500, 1080) for p in B.bezier([r, kn, ft], 30)]), 40)
            b = B.Body(B.path(R), [(0, wd * 1.3), (0.5, wd * 0.82), (1, wd * 0.74)], None)
            skin(w, b, len(R), 42, 11, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 2 else BEAST))
            for j in range(3):
                d = W.unit(at(1, -0.1, (j - 1) * 0.6 + 0.2 * m))
                w.part = "toe"
                w.plate(hold(R[-1] + d * (wd * 0.74 + 34), 500, 1135), Y, d, (40, 40, 48), SPIKE)


def plates(w):
    """Two rows, left and right by turns, and the biggest over the hips."""
    top = np.array([at(RX * math.cos(a), RY * math.sin(a), 0) for a in np.linspace(0.42, math.pi - 0.36, 60)])
    L = np.concatenate([NECK[::-1][4:32] + Y * 90, top, TAIL[8:36] + Y * 90])
    L = W.resample(L, 10)
    N = 17
    for k in range(N):
        t = (k + 0.5) / N
        i = int(t * (len(L) - 1))
        g = W.unit(L[min(len(L) - 1, i + 3)] - L[max(0, i - 3)])
        o = W.unit(np.cross(g, Z)); o = o if o @ L[i] > 0 else -o
        m = 1 if k % 2 else -1
        up = W.unit(o + Z * m * 0.30)
        n = W.unit(np.cross(g, up))
        H = 120 + 390 * math.sin(math.pi * min(1, t * 0.88 + 0.02)) ** 1.5
        wd = 70 + 0.46 * H
        c = L[i] + Z * m * 62 + up * 34
        rows = max(4, int(H / 46))
        for j in range(rows):
            u = (j + 0.5) / rows
            half = wd * (0.52 + 1.5 * u if u < 0.32 else (1 - u) / 0.68) * 0.5 + 8     # a kite
            cols = max(1, int(round(half * 2 / 46)))
            for q in range(cols):
                v = (q + 0.5) / cols * 2 - 1
                p = c + up * u * H + g * v * half
                rim = cols > 1 and q in (0, cols - 1)
                w.part = "plate"
                w.plate(hold(p, 474, 1138), n, up, (2 * half / cols * 0.90, 46, H / rows * 0.90), SPIKE if rim else W.BLUE if (cols % 2 and q == cols // 2 and j % 2) else PLATE)


def ferns(w):
    for i in range(-15, 16):
        for j in range(-9, 10):
            x, z = 62 * i, 62 * j + 31 * (i % 2)
            y = -1010 + 22 * math.sin(x / 90 + z / 120)
            p = at(x, y, z)
            if np.linalg.norm(p) > 1130 or abs(z) > 460:
                continue
            w.part = "ground"
            w.plate(p, W.unit(Y + X * 0.1 * math.sin(z / 80)), X, (54, 18, 54), W.BLUE if (i * 7 + j * 5) % 11 == 0 else SPIKE)
    for x, z, s in ((880, 420, 1.0), (980, 60, 0.9), (700, 640, 0.9), (-760, 560, 1.0), (-880, -260, 1.1)):
        root = W.unit(at(x, -620, z)) * 1100
        for k in range(8):
            a = k / 8 * math.tau + x
            d = at(math.cos(a), 0, math.sin(a))
            P = [root, root + Y * 170 * s + d * 50, root + Y * 220 * s + d * 190 * s, root + Y * 90 * s + d * 260 * s]
            R = W.resample(np.array([hold(p, 520, 1125) for p in B.bezier(P, 24)]), 34)
            for i in range(1, len(R) - 1):
                g = W.unit(R[i + 1] - R[i]); sd = W.unit(np.cross(g, Y))
                w.part = "fern"
                w.plate(R[i], W.unit(np.cross(sd, g)), g, (92 * math.sin(math.pi * (i / len(R)) ** 0.6) + 12, 13, 22), SPIKE)


def build(w):
    ends(w)
    plates(w)
    legs(w)
    middle(w)
    ferns(w)
    B.first(w, "eye", "head", "spike", "plate", "toe", "rib", "neck", "tail", "side", "leg", "fern", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(900, 60, 940).tolist(), "target": at(560, -60, 100).tolist(), "fov": 112},
    "plates": {"pos": at(820, 800, 560).tolist(), "target": at(0, 420, 0).tolist(), "fov": 108},
    "tail": {"pos": at(-1000, 420, 760).tolist(), "target": at(-420, 160, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "NestFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Stegosaur", "Mass"), ("Midge", "Charge"), ("Grasshopper", "Space"))]
HIVES = []
