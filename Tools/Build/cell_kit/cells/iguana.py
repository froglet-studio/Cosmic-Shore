"""A marine iguana lying over the core to get warm, sneezing out the salt from its lunch.

It would like you to know that it isn't crying.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "iguana"
SEED = 1248
NAME = "It Is Not a Cold"
DESCRIPTION = "It is the only lizard that goes into the sea to eat. It walks in, holds on to a rock at the bottom with its claws, scrapes off the weed for ten minutes and comes out as cold as a stone. Then it lies down on something warm, which is why it is lying on you. There is a great deal of salt in a lunch like that. It keeps it all in a gland over its eyes, and blows it out through its nose, and most of it comes down on top of its head like a hat. Go up its back between the spikes, over the hat, and out through the sneeze."
PARTS = {"nucleus": "Minehead", "membrane": "Mangrove", "cytoplasm": ("Salt", "even"), "sky": "Tyrants"}
ORIGIN = {
    "maker": "a living marine iguana on black rocks by the sea",
    "today": "a creature that eats takes in what is good for it",
    "needs": "a creature that takes in too much, and has to do something about it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPRAY, ROCK, LIZARD = W.TEAMS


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


SPINE = [(-960, -420, -160), (-960, -90, -200), (-840, 250, -150), (-560, 540, -60), (-180, 690, 40), (200, 680, 120), (480, 540, 220), (610, 360, 340)]


def lizard(w):
    P = curve([at(*q) for q in SPINE], 560, 1060, 33); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 22), (0.25, 66), (0.45, 130), (0.62, 226), (0.8, 216), (0.93, 132), (1, 128)], [(0, 26), (0.25, 74), (0.45, 120), (0.62, 160), (0.8, 160), (0.93, 124), (1, 116)], back=Y), n, 41, 13, lambda s, f, i, q: ("body", W.BLUE if i % 7 == 6 or (i % 7 == 3 and q % 5 == 2) else LIZARD))
    for i in range(3, n - 1, 1):                                            # the crest, tall and not quite straight
        t = i / n; g = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); s = W.unit(np.cross(g, P[i])); u = np.cross(s, g) * -1; u = u if u @ P[i] > 0 else -u; r = np.interp(t, (0, 0.25, 0.45, 0.62, 0.8, 0.93, 1), (26, 74, 120, 160, 160, 124, 116)); L = 2 + int(3.4 * math.sin(math.pi * min(1, 0.12 + t)) + (i % 2)); w.part = "crest"
        w.rod([hold(P[i] + u * (r + 24 + 30 * j) - g * 7 * j * j, 480, 1128) for j in range(L)], 32, 30, 29, lambda j, *_, L=L: W.BLUE if j == L - 1 else SPRAY, normal=s, taper=lambda t: 1.2 - 0.7 * t)
    c = at(640, 270, 440)
    f = W.unit(at(-0.86, 0.06, 0.50)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (142, 128, 168), 210, (38, 22, 38), lambda q, d: SPRAY if d[1] > 0.52 else W.BLUE if q % 11 == 0 else LIZARD, keep=lambda d: d[2] > -0.75)
    for q in range(26):                                                    # the hat
        a = q * W.GOLDEN; r = math.sqrt(q / 26) * 92; w.part = "salt"
        w.plate(hold(c + u * (142 + 14 * ((q * 0.7549) % 1) - r * r / 180) + s * r * math.cos(a) + f * r * math.sin(a), 470, 1130), u, W.unit(s * math.cos(q) + f * math.sin(q)), (34, 30, 34), W.BLUE if q % 3 == 0 else SPRAY)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.90 + f * 0.36 + u * 0.24); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 142; w.part = "eye"
        w.plate(hold(e + n_ * 12, 470, 1130), n_, b_, (34, 30, 34), W.BLUE)
        for q in range(11):
            t = q / 11 * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 8 + g * 47, 470, 1130), n_, W.unit(g), (27, 32, 26), SPRAY)
        w.part = "lip"
        w.rod([hold(c + f * (150 - 24 * j) + s * m * (40 + 26 * j - 1.4 * j * j) - u * (52 + 2 * j), 470, 1130) for j in range(6)], 24, 26, 26, W.BLUE)
        o = c + f * 165 + s * m * 34 + u * 26                              # and here it comes
        for k in range(20):
            a = k * W.GOLDEN; sp = 0.04 + 0.22 * ((k * 0.7549) % 1); g = W.unit(f * 0.70 + u * 0.36 + s * m * 0.10 - X * 0.45 + (s * math.cos(a) + np.cross(f, s) * math.sin(a)) * sp); N_ = 6 + k % 6
            for j in range(2 + k % 3, N_ + 2):
                p = o + g * (44 * j) - Y * 2.4 * j * j
                if 470 < np.linalg.norm(p) < 1128:
                    w.part = "sneeze"
                    w.plate(p, g, u, (14 + 1.1 * j, 14 + 1.1 * j, 25), W.BLUE if (j + k) % 4 == 0 else SPRAY)
    for T in ([at(-380, 480, 130), at(-520, 300, 480), at(-430, -20, 620), at(-330, -200, 560)], [at(-420, 480, -220), at(-520, 260, -500), at(-430, -80, -560)], [at(470, 480, 120), at(780, 200, 60), at(760, -160, 140), at(640, -420, 240)], [at(420, 420, 20), at(690, 200, -160), at(610, -120, -220)]):
        Q = curve(T, 505, 1080, 30); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, 104), (0.45, 74), (1, 46)], [(0, 104), (0.45, 74), (1, 46)], back=Y), k, 34, 13, lambda s_, f_, i, q: ("leg", W.BLUE if i % 6 == 5 else LIZARD))
        g = W.unit(Q[-1] - Q[-3]); d = W.unit(Q[-1]); v = np.cross(g, d)
        for j in range(5):
            h = W.unit(g + v * (j - 2) * 0.42); w.part = "claw"
            w.rod([hold(Q[-1] + h * (24 + 27 * i) - d * 4 * i * i, 470, 1130) for i in range(6 - abs(j - 2) // 2)], 28, 26, 27, lambda i, *_: W.BLUE if i > 3 else LIZARD, normal=d, taper=lambda t: 1.15 - 0.5 * t)


def rocks(w):
    for q in range(58):                                                    # lava, which breaks in lumps
        a = q * W.GOLDEN; h = -0.34 - 0.62 * ((q + 0.5) / 58); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); R = 74 + 60 * ((q * 0.5698) % 1); u = W.unit(np.cross(d, X + 0.3 * Z)); v = np.cross(d, u); c = d * (1120 - R * 0.75)
        for i, e in enumerate(W.fibonacci(int(R * 0.52))):
            if e[1] > 0.45:
                continue
            k = max(abs(e[0]), abs(e[1]), abs(e[2])) ** 0.55; p = c + (u * e[0] * 1.2 + d * e[1] * 0.8 + v * e[2]) * R / k * 0.86
            if 470 < np.linalg.norm(p) < 1124:
                w.part = "rock"
                w.plate(p, W.unit(u * e[0] + d * e[1] + v * e[2]), W.unit(np.cross(d, e[0] * u + v * e[2] + 0.01 * d)), (44, 13, 44), W.BLUE if i % 9 == 0 else ROCK)
    for q in range(60):                                                    # weed on them
        a = q * W.GOLDEN + 0.6; h = -0.50 - 0.42 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); g = W.unit(-d + 0.7 * at(math.sin(q), 0, math.cos(q))); w.part = "weed"
        w.rod([hold(d * 960 + g * (24 + 32 * j) + X * 9 * math.sin(j + q), 640, 1120) for j in range(5)], 30, 14, 32, lambda j, *_: W.BLUE if j == 4 else SPRAY)


def build(w):
    lizard(w)
    rocks(w)
    B.first(w, "eye", "eye ring", "lip", "salt", "head", "crest", "claw", "body", "leg", "sneeze", "rock", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "sneeze": {"pos": at(260, 420, 1160).tolist(), "target": at(400, 260, 420).tolist(), "fov": 92},
    "crest": {"pos": at(-700, 820, 600).tolist(), "target": at(-380, 440, -40).tolist(), "fov": 96},
    "behind": {"pos": at(-300, 260, -1120).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Gull", "Charge"), ("Seal", "Time"), ("Penguin", "Space"))]
HIVES = []
