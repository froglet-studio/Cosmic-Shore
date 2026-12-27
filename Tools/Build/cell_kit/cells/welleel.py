"""An old eel going round the inside of a well, with the core for the light that's let down on a rope.

It was put there to keep the water clean. That was in 1859.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "welleel"
SEED = 1300
NAME = "It Was Down There the Whole Time"
DESCRIPTION = "A boy put it in the well when he was eight, to eat the beetles. People did that. He grew up, and he got old, and he died, and the eel went round. There were two wars. They changed the lid. It had nothing to look at so its eyes got bigger and bigger. Everybody who had the house showed it to their visitors, and the visitors never believed them, and they'd let down a lamp. It was a hundred and fifty five. It had meant to go to the sea, but nobody had asked."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Welldeep", "cytoplasm": ("Drop", "even"), "sky": "Wellshaft"}
ORIGIN = {
    "maker": "a living eel at the bottom of a well",
    "today": "a creature that outlives whoever put it there",
    "needs": "a wall that you go round and round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STONE, WATER, EEL = W.TEAMS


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


UP, AWAY = Z, -Y                                                           # you are looking straight down it


def dn(x, y, z):
    return at(x, -z, y)


def eel(w):
    C = []
    for i in range(40):                                                    # once and three quarters round, going down
        t = i / 39; a = 4.0 + t * 1.40 * math.tau; R = 790 - 210 * t; y = 190 - 640 * t
        R = min(R, math.sqrt(1010 ** 2 - y * y)); C.append(dn(R * math.cos(a), y, R * math.sin(a)))
    P = curve(C, 640, 1040, 30)[::-1]; n = len(P)
    b = B.Body(B.path(P), [(0, 24), (0.15, 62), (0.55, 88), (0.88, 104), (1, 92)], [(0, 15), (0.15, 40), (0.55, 76), (0.88, 94), (1, 84)], back=UP)
    skin(w, b, n, 32, 18, lambda s, f, i, q: ("body", W.BLUE if i % 9 == 4 else WATER if abs(f) > 2.2 else EEL))
    for i in range(0, int(n * 0.62)):                                      # one long fin, along the back
        s_ = i / (n - 1); T = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); w.part = "fin"
        for j in range(2):
            p = b.at(s_, 0, 24 + 27 * j)
            if np.linalg.norm(p) < 1135:
                w.plate(p, W.unit(np.cross(T, UP)), T, (30, 13, 27), W.BLUE if j else EEL)
    f = W.unit(P[-1] - P[-3]); u = W.unit(UP - f * (UP @ f)); s = np.cross(u, f); c = P[-1] + f * 50; w.part = "head"
    ball(w, c, (s, u, f), (104, 96, 176), 230, (34, 22, 34), lambda q, d: WATER if d[1] < -0.45 else W.BLUE if q % 13 == 0 else EEL)
    for m in (-1, 1):                                                      # enormous eyes
        n_ = W.unit(s * m * 0.90 + f * 0.34 + u * 0.38); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); o = c + f * 62 + s * m * 66 + u * 46; w.part = "eye"
        ball(w, hold(o + n_ * 26, 474, 1140), (a_, b_, n_), (74, 70, 42), 46, (27, 20, 27), STONE)
        for q in range(14):
            t = q / 14 * math.tau; w.part = "ring"
            w.plate(hold(o + n_ * 28 + (a_ * math.cos(t) + b_ * math.sin(t)) * 94, 474, 1140), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (21, 20, 38), W.BLUE)
        for i in range(6):
            w.part = "lip"
            w.plate(hold(c + f * (164 - 30 * i) + s * m * (44 + 9 * i) - u * (40 + 4 * i), 474, 1145), W.unit(s * m + f * 0.2), f, (20, 22, 29), W.BLUE)
        F = [hold(c - f * 140 + s * m * (104 + 27 * i) - u * 10 * i - f * 14 * i, 480, 1140) for i in range(4)]; w.part = "paddle"
        for i, p in enumerate(F):
            w.plate(p, u, s * m, (70 - 11 * i, 18, 25), W.BLUE if i == 3 else EEL)


def well(w):
    """Courses of stone, open here and there so that you can see in, and the mouth of it a long way up."""
    for h in range(-13, 15):
        y = 58 * h; R = math.sqrt(max(0, 1128 ** 2 - y * y)); R = min(R, 960); k = 22
        for q in range(k):
            a = (q + 0.5 * (h % 2)) / k * math.tau; o = dn(math.cos(a), 0, math.sin(a))
            if (q * 7 + h * 5) % 13 == 0 or (h % 3 == 1 and q % 2):
                continue
            j = 14 * math.sin(q * 3.1 + h * 1.7); w.part = "stone"
            w.plate(o * (R + j) + UP * y, o, UP, (math.tau * R / k * 0.42, 26, 50), W.BLUE if (q * 5 + h * 3) % 17 == 0 else STONE)
    for q in range(26):                                                    # the rim, and the sky in it
        a = q / 26 * math.tau; o = dn(math.cos(a), 0, math.sin(a)); w.part = "rim"
        w.plate(o * 640 + UP * 880, UP, o, (52, 34, 70), W.BLUE if q % 2 else STONE)
    for q in range(20):                                                    # the bail and hoop that the lamp hangs in
        a = q / 20 * math.tau; w.part = "hoop"
        w.plate(dn(452 * math.cos(a), 452 * math.sin(a), 0), dn(math.cos(a), math.sin(a), 0), dn(-math.sin(a), math.cos(a), 0), (30, 18, 70), WATER)
    for r in range(4):                                                     # rings on the water, right down
        R = 170 + 150 * r; k = int(math.tau * R / 52)
        for q in range(k):
            a = q / k * math.tau; w.part = "ripple"
            w.plate(dn(R * math.cos(a), -860, R * math.sin(a)), UP, dn(-math.sin(a), 0, math.cos(a)), (34, 18, 46), W.BLUE if q % 6 == 0 else WATER)


def build(w):
    eel(w)
    well(w)
    B.first(w, "eye", "ring", "lip", "head", "paddle", "fin", "body", "hoop", "rim", "ripple", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 420, 960).tolist(), "target": at(-420, 560, 200).tolist(), "fov": 80},
    "up": {"pos": at(300, -420, -760).tolist(), "target": at(-60, 80, 400).tolist(), "fov": 112},
    "down": {"pos": at(560, 300, 640).tolist(), "target": at(0, 0, -500).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tadpole", "Time"), ("Beetle", "Charge"), ("Wisp", "Space"))]
HIVES = []
