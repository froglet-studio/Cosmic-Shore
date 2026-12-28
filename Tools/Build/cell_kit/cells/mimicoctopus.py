"""A mimic octopus with six arms down a hole and the other two out, being a sea snake, all the way round the core.

It can do a flatfish as well, and something with a lot of spines.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mimicoctopus"
SEED = 1191
NAME = "It Is Being a Snake at the Moment"
DESCRIPTION = "A damselfish came to shout at it. So it put six of its arms down a hole and held out the other two, one each way, and made them go in stripes, and now it is a sea snake, which is what damselfish are afraid of. If you were a sole it would have been something else. It has not said how it knows. Try not to look at the eyes, which are doing their best. Go along one arm to the end, round the core, and back down the other to the hole."
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Seabed", "cytoplasm": ("Eightarms", "knot"), "sky": "Fancorals"}
ORIGIN = {
    "maker": "a living mimic octopus on a muddy sea bed",
    "today": "a creature pretends to be one thing",
    "needs": "a creature that decides what to pretend to be when it sees who is asking",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, OCTOPUS, BAND = W.TEAMS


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


def arms(w):
    L = [at(150, -560, 520), at(470, -540, 500), at(800, -330, 330), at(900, 90, 140), at(740, 540, 40), at(380, 850, 30), at(-40, 900, 160), at(-300, 780, 380)]
    R = [at(-150, -560, 520), at(-450, -590, 480), at(-790, -420, 300), at(-930, -40, 60), at(-820, 400, -160), at(-480, 740, -330), at(0, 860, -380), at(420, 700, -480)]
    for T0, sd in ((L, 0), (R, 1)):
        P = curve(T0, 600, 1000, 34)
        n = len(P)
        P = [hold(p + W.unit(np.cross(W.unit(p), W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]))) * 34 * math.sin(i * 0.42 + sd), 560, 1020) for i, p in enumerate(P)]
        k = [(0, 124), (0.10, 112), (0.5, 88), (0.88, 56), (1, 30)]
        b = B.Body(B.path(P), k, k, back=Z)
        skin(w, b, n, 46, 17, lambda s, f, i, q: ("arm", BAND if i % 7 < 4 else W.BLUE))
        for i in range(8, n - 5, 3):                                       # it has forgotten to do anything about the suckers
            s = (i + 0.5) / n; g = W.unit(P[i + 1] - P[i]); d = -W.unit(P[i])
            d = W.unit(d - g * (d @ g)); r = float(np.interp(s, [0, 0.1, 0.5, 0.88, 1], [124, 112, 88, 56, 30]))
            for m in (-1, 1):
                w.part = "sucker"
                e = W.unit(d + np.cross(g, d) * m * 0.42)
                w.plate(hold(P[i] + e * (r + 20), 476, 1130), e, g, (r * 0.42, 22, r * 0.42), OCTOPUS)


def octopus(w):
    H = at(0, -560, 560)
    w.part = "head"
    ball(w, H, (X, Y, Z), (176, 130, 120), 150, (42, 30, 42), lambda q, d: W.BLUE if q % 6 == 0 else OCTOPUS)
    w.part = "bag"                                                         # what it keeps everything else in, lying behind
    M = curve([at(0, -590, 440), at(-20, -680, 250), at(-40, -740, 30), at(-40, -740, -160)], 600, 1000, 36)
    k = [(0, 120), (0.3, 190), (0.65, 200), (0.9, 130), (1, 60)]
    skin(w, B.Body(B.path(M), k, k, back=Y), len(M), 52, 26, lambda s, f, i, q: ("bag", W.BLUE if i % 4 == 3 else OCTOPUS))
    for m in (-1, 1):                                                      # the eyes stand up on two bumps, with a horn on each
        c = H + at(m * 104, 122, 20)
        w.part = "eye"
        ball(w, c, (X, Y, Z), (56, 58, 56), 40, (30, 24, 30), OCTOPUS)
        w.plate(hold(c + Z * 74 + Y * 6, 480, 1134), Z, X, (70, 26, 40), BAND)
        w.plate(hold(c + Z * 94 + Y * 6, 480, 1134), Z, X, (56, 20, 12), W.BLUE)
        for j in range(3):
            w.plate(hold(c + W.unit(at(m * 0.4, 1, 0)) * (76 + 27 * j), 480, 1130), Z, W.unit(at(m * 0.4, 1, 0)), (26 - 7 * j, 24 - 6 * j, 26), W.BLUE if j == 2 else OCTOPUS)
    for q in range(6):                                                     # and six down the hole
        a = (q - 2.5) * 0.46
        c = at(math.sin(a) * 150, -640, 560 + math.cos(a) * 30)
        T = curve([c, c + at(math.sin(a) * 90, -90, 60), at(math.sin(a) * 210, -900, 470)], 600, 1060, 32)
        k = [(0, 60), (1, 42)]
        skin(w, B.Body(B.path(T), k, k, back=Z), len(T), 36, 22, lambda s, f, i, q_: ("tucked", W.BLUE if i % 4 == 3 else OCTOPUS))


def bottom(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.70:
            continue
        p = d * 1100
        c = at(0, -930, 440); r = np.linalg.norm(p - c)
        up = 150 * math.exp(-((r - 270) / 110) ** 2)                       # a heap round the hole
        if r < 190:
            continue
        w.part = "sand"
        w.plate(p - d * (up + 12 * math.sin(8 * (d @ X) + 5 * (d @ Z))), -d, W.unit(np.cross(d, X)), (64, 22, 64), W.BLUE if q % 6 == 0 else SAND)
    for q in range(3):                                                     # the damselfish, thinking again
        c = (at(-470, 60, 540), at(-560, 180, 500), at(-430, 260, 520))[q]
        f = W.unit(at(-0.8, 0.15 * (q - 1), 0.3)); u = W.unit(Y - f * (Y @ f)); s_ = np.cross(u, f)
        for r in range(6):
            h = (34, 66, 74, 60, 30, 58)[r]
            for k in range(max(1, h // 34)):
                w.part = "fish"
                w.plate(c - f * 26 * (r - 3) + u * ((k + 0.5) * 34 - h / 2), s_, f, (30, 34, 23), W.BLUE if r in (1, 4) else SAND)


def build(w):
    arms(w)
    octopus(w)
    bottom(w)
    B.first(w, "eye", "fish", "head", "arm", "sucker", "bag", "tucked", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, -300, 1110).tolist(), "target": at(0, -540, 540).tolist(), "fov": 100},
    "arm": {"pos": at(620, 820, 520).tolist(), "target": at(-60, 0, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-560, 200, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flounder", "Mass"), ("Minnow", "Charge"), ("Eel", "Time"), ("Firefish", "Space"))]
HIVES = []
