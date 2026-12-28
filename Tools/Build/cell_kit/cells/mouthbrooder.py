"""A cichlid with her mouth open and the core in it, and all of her children on their way back in.

She hasn't eaten for three weeks. She is afraid of making a mistake.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mouthbrooder"
SEED = 1255
NAME = "Everybody In, Quickly"
DESCRIPTION = "She keeps them in her mouth. She picked up the eggs one at a time as soon as she had laid them, and they hatched in there, and now they come out for a while in the afternoon and stay close. When something goes by overhead she backs up and dips her head and opens wide, and they all come home at once like water going down a sink, two hundred of them. She counts nobody. Sometimes there is one in there who isn't hers. Come down with the crowd, between her lips, round the core, and out through her gills on either side."
PARTS = {"nucleus": "Pollen", "membrane": "Alwaysabigger", "cytoplasm": ("Minnow", "clumps"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living cichlid and her brood in a warm lake",
    "today": "young creatures hide behind their mother",
    "needs": "young creatures who hide in her",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOTHER, WEED, FRY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


A = W.unit(at(0.86, 0.16, 0.48)); U = W.unit(Y - A * (Y @ A)); S = np.cross(U, A)      # A is where her mouth points


def mother(w):
    for i in range(20):                                                    # the head: a cup round the back of the core, open in front
        z = 330 - 74 * i; R = 560 * math.sqrt(max(0.02, 1 - ((z + 150) / 900) ** 2)) if z > -150 else np.interp(z, (-1090, -820, -500, -150), (70, 180, 400, 560)); k = max(8, int(math.tau * R / 56))
        for q in range(k):
            a = (q + 0.5 * (i % 2)) / k * math.tau; o = S * math.sin(a) * 0.86 + U * math.cos(a) * 1.10; p = A * z + o * R; r = np.linalg.norm(p); gill = abs(math.sin(a)) > 0.72 and -330 < z < -130
            if gill or not 474 < r < 1128:
                continue
            w.part = "scale"
            w.plate(p, W.unit(o * 1.0 + A * (0.10 if z > -200 else -0.45)), A, (47, 22, 63), W.BLUE if (2 * q + i) % 9 == 0 else MOTHER)
    for r, (R, z, dm, th) in enumerate(((566, 372, FRY, 78), (512, 414, W.BLUE, 34))):   # lips
        k = int(math.tau * R / 40)
        for q in range(k):
            a = q / k * math.tau; o = S * math.sin(a) * 0.86 + U * math.cos(a) * 1.10; w.part = "lip"
            w.plate(A * z + o * R, W.unit(o + A * 0.8), W.unit(np.cross(A, o)), (th, 46, 34), W.BLUE if q % 8 == 0 else dm)
    for m in (-1, 1):
        for g_ in range(3):                                                # the gill covers, standing open
            for q in range(11):
                a = m * (math.pi / 2) + (q - 5) * 0.135; o = S * math.sin(a) * 0.86 + U * math.cos(a) * 1.10; w.part = "gill"
                w.plate(A * (-250 - 52 * g_) + o * (600 + 26 * g_), W.unit(o + A * 0.7), W.unit(np.cross(A, o)), (36, 18, 66), W.BLUE if g_ == 1 else FRY)
        o_ = W.unit(S * m * 0.95 + U * 0.30 + A * 0.14); c = A * 150 + S * m * 500 + U * 215; a_ = W.unit(np.cross(o_, U)); b_ = np.cross(a_, o_); w.part = "eye"
        ball(w, hold(c, 480, 1090), (a_, b_, o_), (112, 112, 80), 70, (33, 27, 33), lambda q, d: W.BLUE if math.hypot(d[0], d[1]) < 0.5 else FRY, keep=lambda d: d[2] > 0.05)
        for j in range(10):
            t = j / 9; g = W.unit(S * m * 0.85 - A * (0.9 * t - 0.2) - U * 0.35); b = A * (-420 - 14 * j) + S * m * 400 - U * 130; w.part = "fin"
            w.rod([hold(b + g * (20 + 35 * i), 480, 1128) for i in range(11 - j // 2)], 40, 15, 34, lambda i, *_: W.BLUE if i % 4 == 3 else MOTHER, normal=W.unit(np.cross(g, U)))
    for m in (1, -1):
        for j in range(17):                                                # sails above and below
            z = -190 - 44 * j; R = np.interp(z, (-1090, -820, -500, -150), (70, 180, 400, 560)) * 1.10
            if m < 0 and j < 7:
                continue
            g = W.unit(U * m - A * 0.55); w.part = "sail"
            w.rod([p for i in range(5 + j % 2) for p in [A * z + U * m * R + g * (26 + 34 * i)] if np.linalg.norm(p) < 1128], 38, 17, 33, lambda i, *_: W.BLUE if i > 3 else MOTHER, normal=S) if np.linalg.norm(A * z + U * m * R + g * 94) < 1128 else None


def fry(w):
    """In they go. A long way off they are a crowd, and by the lips they are a queue."""
    for q in range(190):
        t = (q + 0.5) / 190; a = math.tau * ((q * 0.7549) % 1) + 1.8 * t; z = 440 + 560 * t ** 0.9; R = (80 + 640 * t ** 0.6) * math.sqrt((q * 0.5698) % 1) + 60; p = A * z + (S * math.sin(a) + U * math.cos(a)) * R; r = np.linalg.norm(p)
        if not 520 < r < 1070:
            continue
        aim = A * 330 + (S * math.sin(a + 0.5) + U * math.cos(a + 0.5)) * 330 * 0.8; g = W.unit(aim - p); s = W.unit(np.cross(g, U + 0.2 * S)); u = np.cross(s, g); k = 0.75 + 0.4 * ((q * 0.38) % 1)
        for j, wd in enumerate((17, 27, 25, 15)):
            for m in (-1, 1):
                w.part = "fry"
                w.plate(p + g * (36 - 24 * j) * k + s * m * wd * 0.36 * k, W.unit(s * m + g * 0.2 * (1.5 - j)), g, (wd * 1.6 * k, 11 * k, 23 * k), W.BLUE if j == 0 else FRY)
        for m in (-1, 1):
            w.part = "fry tail"
            w.plate(p - g * 64 * k + u * m * 13 * k, s, W.unit(-g + u * m * 0.7), (17 * k, 9, 30 * k), FRY)


def lake(w):
    for q in range(64):
        a = q * W.GOLDEN; h = -0.52 - 0.44 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r)
        if d @ A > 0.30:
            continue
        L = 7 + int(9 * ((q * 0.5698) % 1)); s = W.unit(np.cross(d, X)); w.part = "weed"
        w.rod([hold(d * 1115 * (1 - j / 60) + Y * 33 * j + s * 22 * math.sin(0.55 * j + q), 640, 1128) for j in range(L)], 46, 15, 34, lambda j, *_: W.BLUE if j % 5 == 4 else WEED, normal=d, taper=lambda t: 1.1 - 0.5 * t)
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.62 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "bed"
        w.plate(d * 1142, -d, W.unit(np.cross(d, X)), (56, 24, 56), W.BLUE if q % 8 == 0 else WEED)


def build(w):
    mother(w)
    fry(w)
    lake(w)
    B.first(w, "eye", "lip", "gill", "scale", "fin", "sail", "fry", "fry tail", "weed", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "mouth": {"pos": at(980, 260, 540).tolist(), "target": at(100, 60, 120).tolist(), "fov": 104},
    "side": {"pos": at(1060, 260, -420).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-640, 300, -900).tolist(), "target": at(0, 60, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Catfish", "Mass"), ("Heron", "Charge"), ("Turtle", "Time"), ("Koi", "Space"))]
HIVES = []
