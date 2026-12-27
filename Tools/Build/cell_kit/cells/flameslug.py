"""A flame sea slug going over the core, on its way to an anemone that would sting anybody else.

It eats the anemone, stings and all, and keeps the stings, unused, in the tips of the spines along its back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flameslug"
SEED = 773
NAME = "It Kept the Stings"
DESCRIPTION = "A sea slug is going over the top of the core toward an anemone. It will eat it, stings and all, and it will not swallow the stings. It moves them up into the tips of the flames on its back, and then they are its own. Fly along its back between the flames, and down past the horns to where the anemone is waiting."
PARTS = {"nucleus": "Turtlereef", "membrane": "Tendrils", "cytoplasm": ("Eelgrass", "even"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living sea slug and the anemone it is eating",
    "today": "danger prisms belong to the creature that grew them, and go when it goes",
    "needs": "a thief: a creature that eats danger prisms without being hurt, and wears them on its own back from then on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLAME, SKIN, STING = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


SPINE = [(-1010, -160), (-900, 330), (-470, 640), (60, 690), (560, 560), (900, 180), (1010, -330)]


def spine():
    P = np.array([(x, y, 0.0) for x, y in SPINE], float)
    out = []
    for i in range(len(P) - 1):                                            # a smooth line through the marks
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [hold(at(p[0], p[1], 90 * math.sin(k * 0.10)), 585, 1090) for k, p in enumerate(out)]


def flame(w, p, d, L, r):
    """One spine: narrow, fat, then a tip with the stings in it."""
    a, b = W.tangent_pair(d)
    n = max(5, int(L / 40))
    for i in range(n):
        t = (i + 0.5) / n
        q = p + d * L * t + Y * 22 * t * t
        rr = r * (0.45 + 1.0 * math.sin(math.pi * min(1, 0.10 + 0.90 * t)) ** 0.8) if t < 0.95 else r * 0.4
        w.part = "tip" if i >= n - 2 else "flame"
        for j in range(4):
            f = math.tau * (j + 0.5 * (i % 2)) / 4
            o = a * math.cos(f) + b * math.sin(f)
            c = q + o * rr
            if 482 < np.linalg.norm(c) < 1128:
                w.plate(c, o, d, (rr * 1.25, 14, L / n * 0.88), STING if i == n - 1 else W.BLUE if i == n - 2 else FLAME)


def slug(w):
    b = B.Body(B.path(spine(), 60), [(0, 96), (0.10, 120), (0.4, 128), (0.75, 92), (1, 16)], [(0, 88), (0.10, 104), (0.4, 104), (0.75, 74), (1, 14)], back=Y)
    skin(w, b, 48, 44, 18, lambda s, f, i, q: ("foot", W.BLUE) if (b.at(s, f, 0) @ W.unit(b.path(s))) < np.linalg.norm(b.path(s)) - 60 else ("skin", STING if i % 6 == 0 else SKIN))
    for k in range(13):                                                    # flames, in clumps, both sides
        s = 0.20 + 0.056 * k
        p = b.path(s)
        o = W.unit(p)
        g = W.unit(b.path(s + 0.01) - b.path(s - 0.01))
        L = 250 * math.sin(math.pi * (0.20 + 0.72 * k / 12)) ** 0.7 + 40
        for m in (-1, 1):
            for j in range(5):
                e = 0.28 + 0.36 * j
                d = W.unit(o * math.cos(e) + Z * m * math.sin(e) + g * (0.16 * math.sin(k * 1.7 + j * 2.1) + 0.10))
                flame(w, p + o * 74 * math.cos(e) + Z * m * 104 * math.sin(e) + g * (j % 2 - 0.5) * 38, d, L * (1 - 0.07 * j), 19)
    h = b.path(0.0)
    g = W.unit(b.path(0.0) - b.path(0.03))
    o = W.unit(h)
    w.part = "face"
    ball(w, h, (Z, o, g), (112, 100, 92), 92, (36, 17, 36), SKIN, lambda d: d[2] > -0.35)
    for m in (-1, 1):                                                      # two horns to smell with, two to feel with
        r = b.path(0.04) + W.unit(b.path(0.04)) * 70 + Z * m * 100
        d = W.unit(W.unit(r) * 0.25 + g * 0.45 + Z * m * 0.90)
        a, c = W.tangent_pair(d)
        for i in range(9):
            rr = 62 * (1 - 0.07 * i)
            w.part = "horn"
            for j in range(7):
                f = math.tau * j / 7
                q = r + d * (16 + 29 * i) + (a * math.cos(f) + c * math.sin(f)) * rr
                if np.linalg.norm(q) < 1130:
                    w.plate(q, d, a * math.cos(f) + c * math.sin(f), (rr * 0.74, 14, 40), STING if i % 2 else W.BLUE)
        w.part = "feeler"
        P = B.bezier([h + g * 60 + Z * m * 60, h + g * 190 + Z * m * 210 + o * 30, h + g * 300 + Z * m * 330 + o * 10, h + g * 330 + Z * m * 470 - o * 60], 24)
        w.rod(W.resample(np.array([hold(q, 560, 1120) for q in P]), 38), 46, 40, 38, STING, normal=o, taper=lambda t: 1.2 - 0.8 * t)


def anemone(w):
    c = at(-560, -800, 120)
    ax = W.unit(at(-0.34, 0.92, 0.16))
    a, b = W.tangent_pair(ax)
    foot = B.Body(B.path([c - ax * 130, c - ax * 40, c + ax * 60, c + ax * 130], 12), [(0, 210), (0.5, 160), (1, 200)], [(0, 210), (0.5, 160), (1, 200)], back=Z)
    skin(w, foot, 7, 46, 20, lambda s, f, i, q: ("column", W.BLUE if q % 4 == 0 else STING))
    for ring, (n, r, L) in enumerate(((22, 190, 330), (16, 130, 300), (10, 70, 250))):
        for k in range(n):
            f = math.tau * (k + 0.5 * ring) / n
            d = a * math.cos(f) + b * math.sin(f)
            sp = 0.95 - 0.28 * ring
            r0 = c + ax * 130 + d * r
            P = B.bezier([r0, r0 + ax * L * 0.4 + d * 30, r0 + ax * L * 0.7 + d * L * 0.5 * sp, r0 + ax * L * (0.62 + 0.18 * ring) + d * L * sp + np.cross(ax, d) * 60 * math.sin(k * 1.3)], 20)
            P = W.resample(np.array([hold(q, 482, 1120) for q in P]), 40)
            w.part = "tentacle"
            w.rod(P, 34, 32, 39, STING if ring % 2 == 0 else W.BLUE, normal=d, taper=lambda t: 1.15 - 0.55 * t)
            w.part = "knob"
            w.plate(P[-1], W.unit(P[-1] - P[-2]), d, (32, 26, 32), FLAME)


def reef(w):
    for q, d in enumerate(W.fibonacci(420)):
        if d @ Y > -0.62:
            continue
        r = 1010 + 44 * math.sin(4 * (d @ X) + 1) + 24 * math.sin(6 * (d @ Z))
        p = d * r
        if np.linalg.norm(p - at(-560, -800, 120)) < 270:
            continue
        w.part = "reef"
        g = W.unit(np.cross(d, X + Z * math.sin(q)))
        w.plate(p, d, g, (126, 40, 126), SKIN if q % 5 == 0 else W.BLUE)


def build(w):
    slug(w)
    anemone(w)
    reef(w)
    B.first(w, "horn", "feeler", "face", "tip", "flame", "skin", "foot", "knob", "tentacle", "column", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-160, 460, 1060).tolist(), "target": at(-30, 130, 0).tolist(), "fov": 114},
    "head": {"pos": at(-960, 330, 700).tolist(), "target": at(-740, 40, 0).tolist(), "fov": 96},
    "back": {"pos": at(300, 1040, 480).tolist(), "target": at(0, 420, 0).tolist(), "fov": 104},
    "anemone": {"pos": at(-760, -180, 880).tolist(), "target": at(-560, -500, 60).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Anemone", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glaucus", "Charge"), ("Seahorse", "Time"), ("MantisShrimp", "Space"), ("Crab", "Mass"))]
HIVES = []
