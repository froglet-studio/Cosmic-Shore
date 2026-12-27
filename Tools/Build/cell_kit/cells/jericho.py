"""Roses of Jericho: dead for forty years, by every test there is, and then it rains.

Dry, the plant rolls itself into a fist with its seeds inside. Wet, it lays itself out flat and green in an hour. There has been
one shower here, and it has crossed half the world.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "jericho"
SEED = 991
NAME = "Roses of Jericho"
DESCRIPTION = "They look dead, and have for forty years, each one a fist of dry arms as big as a hall. Then one shower crosses the world. Where it has been they have opened out flat and gone green, and where it is still falling you can catch them halfway. Fly into a fist through its fingers."
ORIGIN = {
    "maker": "a living plant that can wait",
    "today": "a withered plant is a dead plant",
    "needs": "a flora that closes when its cell is starved, keeps its crystal inside, and opens again",
}
N = 27
RAIN = W.unit(np.array([0.62, -0.30, 0.72]))
E1, E2 = W.tangent_pair(RAIN)


def wet(d):
    """The shower came in over one side and is a band by now: 1 behind it, 0 ahead of it."""
    q = max(0.0, min(1.0, (float(d @ RAIN) + 0.40) / 0.85))
    return q * q * (3 - 2 * q)


def build(w):
    feet = T.spread(N, 991, jitter=0.45)
    for i, d in enumerate(feet):
        q = wet(d)
        dom = W.TEAMS[i % 3]
        green = T.after(dom, 1 + (i // 3) % 2)
        S = (205, 165, 240)[i % 3]
        root = T.ground(d, d * 0 + T.round_about(d, 0.0), 0.5, 22)
        n = 15
        for j in range(n):
            a = j * math.tau / n + i
            o = T.round_about(d, a)
            s = np.cross(d, o)
            inner = j % 3 == 0
            L = S * (1.42 - 0.35 * inner) * (1 + 0.07 * math.sin(j * 2.7))
            # an arm of constant length whose curl is taken out of it by the rain
            curl = (3.35 + 0.5 * inner) * (1 - q) + 0.35 * q
            lift = (1.52 if inner else 1.05) * (1 - q) + (0.55 if inner else 0.16) * q - (1 - q) * 1.05
            pts, p, ang = [root + o * 26], root + o * 26, lift
            m = 14
            for z in range(m):
                p = p + (o * math.cos(ang) + d * math.sin(ang)) * L / m
                ang += curl / m
                pts.append(p)
            pts = np.array(pts)
            w.part = "arm"
            w.rod(pts, 15, 11, L / m, dom, normal=s, taper=lambda t: 1.35 - 0.75 * t)
            for z in range(2, m):                               # side fronds: fur when dry, feathers when wet
                g = W.unit(pts[z + 1] - pts[z - 1])
                k = np.cross(s, g)
                F_ = (0.13 + 0.17 * q) * S * math.sin(math.pi * (0.18 + 0.70 * z / m)) * (1.3 if q > 0.5 else 1.0)
                for h in (-1, 1):
                    b = W.unit(s * h * (0.35 + 0.65 * q) + g * 0.55 + k * 0.5 * (1 - q))
                    w.part = "frond"
                    w.plate(pts[z] + b * (8 + F_ * 0.5), np.cross(b, g), b, (L / m * 0.62, 5, F_), green if q > 0.45 else dom)
        w.part = "heart"                                        # what it was keeping
        c = root + d * (S * 0.42 if q < 0.5 else 34)
        T.turned(w, c, d, lambda v: (S * 0.15 * math.sin(math.pi * (0.08 + 0.84 * v)), -S * 0.16 * math.cos(math.pi * (0.08 + 0.84 * v))), 9, 5, T.after(dom, 3 - 1 - (i // 3) % 2), thick=9)
        if q > 0.75 and i % 2:                                  # and what comes up out of it by evening
            w.part = "spike"
            for z in range(3):
                o = T.round_about(d, z * math.tau / 3 + i)
                w.rod([root + d * (62 + 240 * t) + o * (22 + 46 * t * t) for t in np.linspace(0, 1, 7)], 10, 10, 36, green, taper=lambda t: 1.3 - 0.7 * t)
                w.plate(root + d * 320 + o * 72, o, d, (22, 8, 44), T.after(green))
        b = T.ground(d, T.round_about(d, i + 0.4), S * (0.75 + 0.8 * q) + 40, 2)
        w.sow(b, b, W.BED if q > 0.4 else W.LEDGE)
    w.part = "rain"                                             # the shower itself, a curtain in long strokes
    for j in range(230):
        a = j * W.GOLDEN
        z = -0.10 + 0.30 * ((j * 0.7549) % 1)
        r = 760 + 360 * ((j * 0.7549) % 1)
        d = W.unit(RAIN * z + (E1 * math.cos(a) + E2 * math.sin(a)) * math.sqrt(1 - z * z))
        g = W.unit(d + RAIN * 0.22)
        w.plate(d * r, np.cross(g, E1) + d * 0.01, g, (6, 6, 74), W.TEAMS[j % 3])
        if j % 4 == 0:
            w.plate(d * (r - 78), np.cross(g, E1), g, (12, 12, 20), W.TEAMS[j % 3])


F = T.spread(N, 991, jitter=0.45)
A = max(F, key=lambda d: d @ RAIN)
B = min(F, key=lambda d: d @ RAIN)
C = min(F, key=lambda d: abs(d @ RAIN - 0.03))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "fists": {"pos": (B * 860 + W.tangent_pair(B)[0] * 420).tolist(), "target": (B * 540).tolist(), "fov": 90},
    "shower": {"pos": (C * 800 - RAIN * 560).tolist(), "target": (C * 620 + RAIN * 60).tolist(), "fov": 98},
    "open": {"pos": (A * 900 + W.tangent_pair(A)[1] * 420).tolist(), "target": (A * 520).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Cactus", "membrane": "Tendrils", "cytoplasm": ("Valentine", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Poppy", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Ocotillo", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "RockJasmine", "element": "Mass", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Time"), ("Fennec", "Mass"), ("Beetle", "Space"), ("Swift", "Charge"), ("Gecko", "Mass"), ("Butterfly", "Space"))]
HIVES = []
