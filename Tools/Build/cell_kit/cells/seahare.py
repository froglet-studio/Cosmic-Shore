"""A sea hare leaving, and the cloud of ink it has left behind to be eaten instead, both going round the core.

It used to have a shell. It decided on this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seahare"
SEED = 1240
NAME = "It Went the Other Way"
DESCRIPTION = "It is a slug the size of a rabbit with two tall ears that it smells with. It eats red weed, and keeps the red. When something large takes an interest it lets all of it go at once, a thick purple cloud that smells exactly like dinner, and while the large thing is busy eating the smell it walks off. It is not quick. It doesn't have to be. Come in at the ears, along its back between the two frills, into the cloud where it comes out, and right over the top of the core from one puff to the next, until you come to the weed that it was all made of."
PARTS = {"nucleus": "Hareandtortoise", "membrane": "Galleon", "cytoplasm": ("Boxingmatch", "streams"), "sky": "Lookouts"}
ORIGIN = {
    "maker": "a living sea hare in a bed of weed",
    "today": "a creature runs away and takes everything with it",
    "needs": "a creature that leaves the best of itself behind on purpose",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, INK, HARE = W.TEAMS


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


def hare(w):
    P = curve([at(-330, -800, 330), at(80, -760, 500), at(480, -640, 560), at(790, -320, 480), at(860, 60, 400), at(740, 420, 400)], 520, 1080, 32); n = len(P)
    r = [(0, 16), (0.15, 80), (0.45, 168), (0.75, 138), (0.92, 92), (1, 70)]; b = B.Body(B.path(P), r, r, back=X * 0.8 - Y * 0.2)
    skin(w, b, n, 40, 18, lambda s, f, i, q: ("body", W.BLUE if (i % 6 == 2 and q % 4 == 0) or i % 6 == 5 else HARE))
    for m in (-1, 1):                                                      # two frills along its back, that it can swim with
        for i in range(int(n * 0.26), int(n * 0.80)):
            t = (i / n - 0.26) / 0.54; g = W.unit(P[i + 1] - P[i - 1]); o = W.unit(P[i] - g * (P[i] @ g)); s = np.cross(g, o); h = 230 * max(0.0, math.sin(math.pi * t)) ** 0.6; rr = 150 * math.sin(math.pi * (0.2 + 0.62 * t)); wav = 0.55 + 0.42 * math.sin(6.5 * t + 1.2 * m)
            for j in range(5):
                e = W.unit(o * 0.75 + s * m * wav * (0.4 + 0.25 * j)); p = P[i] + o * rr * 0.62 + s * m * rr * 0.72 + e * (24 + h * j / 5)
                w.part = "frill"
                w.plate(hold(p, 500, 1130), W.unit(np.cross(e, g)), g, (h / 5 * 0.9 + 6, 18, 30), W.BLUE if j == 4 else HARE)
    c = P[-1]; g = W.unit(P[-1] - P[-4]); s = W.unit(np.cross(g, Z)); f = np.cross(s, g)
    w.part = "head"
    ball(w, c + g * 60, (s, f, g), (96, 92, 118), 110, (30, 20, 30), HARE, keep=lambda d: d[2] > -0.5)
    for m in (-1, 1):
        for j in range(8):                                                 # the ears: a leaf each, rolled up
            t = j / 7; o = c + g * (60 + 34 * j) + s * m * (56 + 30 * j - 1.2 * j * j) + f * 24; wd = 34 + 34 * math.sin(math.pi * (0.1 + 0.85 * t))
            for k in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(o + s * k * wd * 0.8 - f * abs(k) * 22, 480, 1132), W.unit(f + s * k * 0.8), g, (wd * 0.8, 20, 30), W.BLUE if j == 7 else HARE)
        w.part = "eye"
        w.plate(hold(c + g * 78 + s * m * 88 + f * 58, 480, 1130), W.unit(s * m + f), g, (34, 30, 34), W.BLUE)
        w.part = "lip"
        w.rod([hold(c + g * (120 + 20 * j) + s * m * (60 + 20 * j) - f * (30 + 8 * j), 480, 1130) for j in range(4)], 40, 30, 24, lambda j, *_: W.BLUE if j == 3 else HARE)


CLOUD = [(-120, -640, 560), (-480, -560, 500), (-790, -300, 420), (-890, 60, 350), (-780, 420, 330), (-520, 700, 300), (-190, 850, 270), (170, 880, 240), (470, 800, 200)]


def ink(w):
    """It comes out thin and gets fat. Puffs on puffs, each one a ball that is only a front."""
    Q = curve([at(*p) for p in CLOUD], 560, 1010, 14); n = len(Q)
    for i in range(46):
        t = (i / 45) ** 0.85; p = Q[int(t * (n - 1))]; R = 46 + 118 * t * (0.75 + 0.35 * math.sin(4.3 * i)); a = i * W.GOLDEN; g = W.unit(Q[min(n - 1, int(t * (n - 1)) + 4)] - Q[max(0, int(t * (n - 1)) - 4)]); u = W.unit(np.cross(g, p)); v = np.cross(g, u)
        c = p + (u * math.cos(a) + v * math.sin(a)) * (30 + 128 * t) * (0.5 + 0.5 * ((i * 0.7549) % 1)); c = hold(c, 440 + R, 1112 - R); k = max(12, int(4 * math.pi * R * R / 2900))
        w.part = "ink"
        ball(w, c, (X, Y, Z), (R, R, R), k, (44, 17, 44), lambda q, d: W.BLUE if q % 9 == 0 else INK, keep=lambda d: d @ W.unit(c) < 0.75)
    for i in range(34):                                                    # threads of it, still coming out of its back
        a = i * W.GOLDEN; s0 = 0.02 + 0.5 * ((i * 0.7549) % 1); T = [Q[min(n - 1, int((s0 + 0.018 * j) * (n - 1)))] + (X * math.cos(a) + Z * math.sin(a)) * (150 + 14 * j) * (0.6 + s0) for j in range(9)]
        w.part = "thread"
        w.rod([hold(p, 470, 1120) for p in T], 14, 14, 32, lambda j, *_: W.BLUE if j == 8 else INK)


def weed(w):
    for q in range(74):
        a = q * W.GOLDEN; h = -0.50 - 0.46 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); u = W.unit(np.cross(d, X + 0.1 * Z)); v = np.cross(d, u)
        if d @ Z > 0.42:
            continue
        m = 5 + int(5 * ((q * 0.5698) % 1))
        g = W.unit(u * math.cos(2.1 * q) + v * math.sin(2.1 * q)); s = np.cross(d, g)
        for j in range(m):                                                 # sea lettuce, frilled, standing up from the floor
            wd = 120 * math.sin(math.pi * (j + 0.8) / (m + 0.8)) ** 0.6; c = d * (1116 - 38 * j) + g * 16 * math.sin(1.3 * j + q)
            for k in range(3):
                x = (k - 1) * wd * 0.62
                w.part = "weed"
                w.plate(c + s * x + g * 26 * math.sin(2 * k + j), W.unit(g + s * 0.4 * math.sin(2.2 * k + j)), -d, (wd * 0.56, 14, 35), W.BLUE if j == m - 1 else WEED)
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.66 + 0.07 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * 1140, -d, W.unit(np.cross(d, X)), (60, 12, 60), W.BLUE if q % 8 == 0 else WEED)


def build(w):
    hare(w)
    ink(w)
    weed(w)
    B.first(w, "eye", "ear", "lip", "head", "frill", "body", "thread", "ink", "weed", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "ears": {"pos": at(330, 560, 1090).tolist(), "target": at(740, 380, 380).tolist(), "fov": 84},
    "cloud": {"pos": at(-420, 980, 760).tolist(), "target": at(-160, 480, 220).tolist(), "fov": 104},
    "behind": {"pos": at(-300, 240, -1120).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SpiderCrab", "Mass"), ("Clawfish", "Charge"), ("Glaucus", "Time"), ("Puffer", "Space"))]
HIVES = []
