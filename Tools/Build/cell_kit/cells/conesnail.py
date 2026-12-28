"""A cone snail going for a walk, with the core inside, and its harpoon out.

It has the prettiest shell on the beach. That has gone badly for a number of people.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "conesnail"
SEED = 1068
NAME = "Pretty, but Put It Down"
DESCRIPTION = "The best shell on the whole beach is patterned all over with little tents, and there is somebody in. It has a nose for smelling out fish, two small eyes, and one tooth, which it keeps in a tube and fires. The core is inside the shell. Go in by the long slit, round and out again, and then along the nose. Not too close to the end."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Oneofeach", "cytoplasm": ("Afterrain", "even"), "sky": "Fillherup"}
ORIGIN = {
    "maker": "a living cone snail and the small fish that has not seen it",
    "today": "what is slow is safe to be near",
    "needs": "something slow with one fast part: a creature that takes all afternoon to arrive, and then is over in less time than it takes to see it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TENT, BAND, FLESH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


D = W.unit(at(0.88, -0.42, 0.16))                                          # from the spire to the narrow end
UP = W.unit(Z - D * (Z @ D))                                               # the slit is on this side
SD = np.cross(D, UP)
PROFILE = [(-900, 24), (-850, 90), (-790, 190), (-730, 330), (-680, 500), (-640, 660), (-600, 735), (-540, 752), (-300, 676), (0, 560), (300, 410), (600, 262), (860, 150), (960, 104)]


def rad(t):
    k = np.array(PROFILE, float)
    return float(np.interp(t, k[:, 0], k[:, 1]))


def shell(w):
    ts = [-880 + 40 * i for i in range(8)] + [-560 + 46 * i for i in range(33)]
    for i, t in enumerate(ts):
        r = rad(t)
        spire = t < -590
        n = max(6, int(math.tau * r / 50))
        slope = (rad(t + 12) - rad(t - 12)) / 24
        for q in range(n):
            f = (q + 0.5) / n * math.tau
            f = (f + math.pi) % math.tau - math.pi
            slit = 0.0 if spire else 0.50 + 0.34 * math.exp(-((t - 40) / 330) ** 2)
            if abs(f) < slit:
                continue
            out = UP * math.cos(f) + SD * math.sin(f)
            p = D * t + out * r
            if not 480 < np.linalg.norm(p) < 1135:
                continue
            nn = W.unit(out - D * slope)
            g = W.unit(D + out * slope)
            lip = abs(f) < slit + 0.9 * math.tau / n
            # tents: triangles standing in rows, small ones inside big ones
            k = 9
            a = abs(((f / math.tau * k + 0.5 * (int((t + 560) // 184) % 2)) % 1) - 0.5) * 2
            b = ((t + 560) % 184) / 184
            tent = a < b * 0.95 and not a < (b - 0.42) * 0.9
            belt = -330 < t < -260 or 210 < t < 270
            w.part = "lip" if lip else "spire" if spire else "shell"
            dom = FLESH if lip else BAND if (spire and i % 2) or belt else W.BLUE if tent else TENT
            w.plate(p, nn, g, (math.tau * r / n * 0.90, 30 if lip else 14, 41 if spire else 42), dom)


def snail(w):
    # its nose, held up and sniffing
    tip = D * 960 * 0.98
    tube(w, (tip * 0.93 + UP * 30, tip * 0.95 + UP * 190 + Y * 60, tip * 0.80 + UP * 400 + Y * 150, tip * 0.62 + UP * 560 + Y * 330), [(0, 74), (0.6, 56), (1, 76)], [(0, 74), (0.6, 56), (1, 76)], 17, 34,
         lambda s, f, i, q: ("nose", BAND if i % 4 == 0 else W.BLUE if i % 4 == 2 and q % 2 else FLESH), back=Y, lo=520, hi=1120)
    # and the other thing: thin, long, with a tooth at the end
    P = [hold(p, 520, 1125) for p in B.bezier((tip * 0.90 + UP * 70 - Y * 60, tip * 0.80 + UP * 420 - Y * 110, D * 420 + UP * 850 - Y * 160, D * 40 + UP * 930 - Y * 320), 50)]
    R = W.resample(np.array(P), 36)
    for q in range(3):
        f = q * math.tau / 3
        w.part = "tube"
        w.rod([p + (Y * math.cos(f) + D * math.sin(f)) * 15 for p in R], 27, 14, 33, FLESH, normal=W.unit(Y * math.cos(f) + D * math.sin(f)), taper=lambda t: 1.2 - 0.5 * t)
    g = W.unit(R[-1] - R[-3])
    w.part = "tooth"
    w.rod([hold(R[-1] + g * L, 520, 1132) for L in (20, 60, 100, 140)], 20, 20, 37, BAND, normal=Y, taper=lambda t: 1.4 - 1.0 * t)
    for m in (-1, 1):
        w.plate(hold(R[-1] + g * 88 + Y * m * 20, 520, 1130), D, W.unit(-g + Y * m * 0.8), (13, 13, 44), BAND)
    for m in (-1, 1):
        w.part = "eye"
        r = tip * 0.90 + UP * 100 + SD * m * 90
        w.rod([hold(r + W.unit(UP + SD * m * 0.7) * L, 520, 1120) for L in (10, 44, 78)], 24, 24, 31, FLESH, normal=D)
        ball(w, hold(r + W.unit(UP + SD * m * 0.7) * 112, 520, 1110), (SD, UP, D), (27, 27, 27), 16, (21, 18, 21), BAND)
    # the foot it walks on, under the slit's edge
    for i in range(26):
        t = -420 + 48 * i
        for q in range(5):
            u = -1 + q / 2
            half = 150 * math.sin(math.pi * (i + 0.8) / 27) ** 0.6
            p = D * t - Y * (rad(t) * 1.02 + 62 + 14 * u * u) * 1.0 + Z * (u * half + 60 + 8 * math.sin(i * 0.9 + q))
            if 520 < np.linalg.norm(p) < 1130:
                w.part = "foot"
                w.plate(p, -Y, D, (half / 2.5 * 0.9 + 8, 20, 43), W.BLUE if (i + q) % 4 == 0 else FLESH)


def little_fish(w):
    c = hold(D * -330 + UP * 860 - Y * 420, 600, 1010)
    g = W.unit(-D + Y * 0.1)
    s_ = W.unit(np.cross(g, Y))
    o = np.cross(s_, g)
    w.part = "fish"
    ball(w, c, (s_, o, g), (34, 62, 104), 54, (28, 18, 32), lambda q, d: W.BLUE if abs(d[2] - 0.15) < 0.16 else BAND)
    for m in (-1, 1):
        w.rod([c - g * L + o * m * (L - 100) * 0.8 for L in (112, 144, 176)], 26, 14, 30, BAND, normal=s_)
        w.part = "fish eye"
        w.ring(c + s_ * m * 34 + g * 66 + o * 14, s_ * m, 14, 12, 16, 10, FLESH, face="axis")


def build(w):
    shell(w)
    snail(w)
    little_fish(w)
    B.first(w, "eye", "fish eye", "tooth", "tube", "nose", "fish", "lip", "spire", "shell", "foot")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pattern": {"pos": at(-420, 860, 640).tolist(), "target": at(-60, 100, 0).tolist(), "fov": 110},
    "nose": {"pos": at(640, 260, 1000).tolist(), "target": at(560, -200, 300).tolist(), "fov": 108},
    "spire": {"pos": at(-1020, 120, 520).tolist(), "target": at(-300, 120, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Time"), ("Scallop", "Mass"), ("Firefish", "Charge"), ("Crab", "Space"))]
HIVES = []
