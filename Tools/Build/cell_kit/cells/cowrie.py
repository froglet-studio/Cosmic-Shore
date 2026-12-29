"""A cowrie from underneath, with the core inside, and its cloak coming up round both sides.

The shell is only so shiny because nobody else is ever allowed to touch it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowrie"
SEED = 1187
NAME = "It Has Never Been Dusted"
DESCRIPTION = "It wears its coat on the outside of its house. Two flaps come out of the slit underneath and go up the sides until they very nearly meet at the top, and they stroke, and stroke, and lay on a little more polish, all night. In the daytime they go back in and there is the shell, as if somebody had just that minute done it. People used it for money. Go in at the slit between the teeth, round the core, and out over the flaps, which are rough so that you will not notice the shell."
PARTS = {"nucleus": "Nowopen", "membrane": "Dollshouse", "cytoplasm": ("Seabed", "even"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "a living cowrie on a reef at night",
    "today": "a shell gets old and dull",
    "needs": "a creature that wears itself on the outside of its own house, to look after it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CLOAK, SHELL, TOOTH = W.TEAMS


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


A = W.unit(at(0.12, -0.16, 0.98))                                          # out of the slit
U = W.unit(at(0.42, 0.90, 0.1) - A * (at(0.42, 0.90, 0.1) @ A)); S_ = np.cross(U, A)
RX, RU, RA = 730, 985, 640


def egg(d):
    p = S_ * d[0] * RX + U * d[1] * RU * (1 + 0.04 * d[1]) + A * d[2] * RA
    n = W.unit(S_ * d[0] / RX + U * d[1] / RU + A * d[2] / RA)
    return p, n


def gap(v):
    """Half the width of the slit, a fraction v of the way up it."""
    return 205 * math.sqrt(max(0.0, 1 - v * v)) + 24


def shell(w):
    for q, d in enumerate(W.fibonacci(1500)):
        p, n = egg(d)
        x = p @ S_; v = d[1] / 0.93
        if d[2] > 0 and abs(v) < 1 and abs(x) < gap(v) + 70:
            continue
        lat = math.atan2(abs(d[0]), d[2])                                  # 0 at the slit, pi along the back
        hem = 1.95 + 0.17 * math.sin(d[1] * 13 + (1 if x > 0 else 2.4)) + 0.10 * math.sin(d[1] * 29)
        g = W.unit(U - n * (U @ n) + S_ * 1e-3)
        w.part = "shell"
        spot = math.sin(q * 2.17) > 0.55
        if lat > hem - 0.25:
            w.plate(p, n, g, (66, 16, 66), W.BLUE if spot else SHELL)
        if lat < hem and abs(d[1]) < 0.97:
            c = p + n * (56 + 10 * math.sin(d[1] * 17))
            if np.linalg.norm(c) > 1118:
                continue
            w.part = "cloak"
            w.plate(c, n, g, (64, 14, 64), W.BLUE if abs(lat - hem) < 0.10 else CLOAK)
            if q % 5 == 0:                                                 # and it is covered in little branching bristles
                w.part = "bristle"
                for k in range(3):
                    e = c + n * (24 + 30 * k)
                    if np.linalg.norm(e) < 1128:
                        w.plate(e, g, n, (22 - 5 * k, 20 - 4 * k, 28), W.BLUE if k == 2 else CLOAK)


def lips(w):
    N = 44
    for m in (-1, 1):
        for i in range(N):
            v = (i + 0.5) / N * 2 - 1
            d1 = v * 0.93
            x = m * (gap(v) + 36)
            d0 = x / RX; d2 = math.sqrt(max(0.02, 1 - d1 * d1 - d0 * d0))
            p, n = egg(np.array([d0, d1, d2]))
            g = W.unit(U - n * (U @ n))
            for k in range(3):                                             # rolled in, like the edge of a cushion
                w.part = "lip"
                b = k * 0.62
                w.plate(p - S_ * m * 40 * math.sin(b) - n * 46 * (1 - math.cos(b)) * 1.6 + n * 14, W.unit(n * math.cos(b) - S_ * m * math.sin(b)), g, (40, 24, 40), W.BLUE if k == 1 else SHELL)
            if i % 2 == 0:
                L = 2 if abs(v) > 0.75 else 3
                w.part = "tooth"
                for k in range(L):
                    e = p - S_ * m * (58 + 31 * k) - n * (24 + 12 * k * k)
                    if np.linalg.norm(e) > 470:
                        w.plate(e, g, W.unit(-S_ * m - n * 0.3 * k), (56 - 12 * k, 46 - 9 * k, 32), W.BLUE if k == L - 1 else TOOTH)


def head(w):
    """It looks out at one end. Two feelers with an eye at the foot of each, and a pipe to breathe through."""
    c = egg(np.array([0, 0.93, 0.37]))[0]
    for m in (-1, 1):
        d = W.unit(A * 0.8 + S_ * m * 0.75 + U * 0.05)
        T = [hold(c + d * (40 + 34 * j) - U * 4 * j * j, 500, 1125) for j in range(11)]
        w.part = "feeler"
        w.rod(T, 36, 34, 33, lambda j, *_: W.BLUE if j % 4 == 3 else TOOTH, taper=lambda t: 1.15 - 0.7 * t)
        w.part = "eye"
        w.plate(hold(c + d * 86 + np.cross(d, U) * 44, 500, 1130), d, U, (34, 34, 34), W.BLUE)
    g = W.unit(A * 0.9 + U * 0.28)
    for k in range(5):
        for q in range(9):
            a = q / 9 * math.tau
            o = S_ * math.cos(a) + np.cross(g, S_) * math.sin(a)
            w.part = "pipe"
            w.plate(hold(c + U * 26 + g * (24 + 34 * k) + o * 52, 500, 1130), o, g, (30, 20, 31), W.BLUE if k == 4 else TOOTH)


def reef(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.84:
            continue
        w.part = "reef"
        w.plate(d * (1134 + 6 * math.sin(q)), -d, W.unit(np.cross(d, X)), (74, 30, 74), W.BLUE if q % 5 == 0 else TOOTH)


def build(w):
    lips(w)
    head(w)
    shell(w)
    reef(w)
    B.first(w, "eye", "tooth", "feeler", "pipe", "lip", "shell", "cloak", "bristle", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "slit": {"pos": at(-360, -420, 980).tolist(), "target": at(0, 60, 300).tolist(), "fov": 106},
    "side": {"pos": at(1100, 120, -60).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "back": {"pos": at(-420, 560, -900).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Mass"), ("Glaucus", "Charge"), ("Seahorse", "Time"), ("SpinyLobster", "Space"))]
HIVES = []
