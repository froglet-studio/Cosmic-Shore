"""A leech, from in front, with the core just where it would like your arm to be.

It has three jaws, each like half of a small round saw, and they meet in the middle.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leech"
SEED = 1181
NAME = "You Will Not Feel a Thing"
DESCRIPTION = "It is quite true, you will not. It puts something in first so that it does not hurt, and something else so that it does not stop, and it is so polite about the whole business that people used to keep them in a jar by the bed. It has three jaws with a hundred teeth on each, and it leaves a mark like the badge on an expensive car. Go in between two of the jaws, once round the core, and down the inside until it gets tight."
PARTS = {"nucleus": "Snailhouse", "membrane": "Kelp", "cytoplasm": ("Feeding", "streams"), "sky": "Lookouts"}
ORIGIN = {
    "maker": "a living leech in a pond",
    "today": "you know when something has bitten you",
    "needs": "a creature that takes away the pain before it bites",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POND, SKIN, JAW = W.TEAMS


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


A = W.unit(at(-0.16, 0.10, 0.98))                                          # out of its mouth
U = W.unit(Y - A * (Y @ A)); S_ = np.cross(U, A)
Q = [A * 430, A * 130 - U * 10, -A * 200 + U * 20, -A * 480 + U * 150, -A * 640 + U * 430, -A * 560 + U * 760, -A * 200 + U * 990]
RAD = [(0, 905), (0.10, 800), (0.25, 740), (0.40, 610), (0.55, 380), (0.72, 230), (0.9, 150), (1, 110)]


def tube_(w):
    P = W.resample(np.array(B.bezier(Q[:4], 60)), 44)
    n = len(P)
    for i in range(n):
        s = i / (n - 1)
        r = float(np.interp(s, [0, 0.12, 0.35, 0.7, 1], [900, 800, 745, 610, 300]))
        g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
        u = W.unit(U - g * (U @ g)); v = np.cross(g, u)
        m = int(math.tau * r / 74)
        for q in range(m):
            a = (q + 0.5 * (i % 2)) / m * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            p = P[i] + o * r
            if not 480 < np.linalg.norm(p) < 1128:
                continue
            w.part = "skin"
            stripe = min(abs((a - c + math.pi) % math.tau - math.pi) for c in (0.6, -0.6, 2.2, -2.2)) < 0.09
            w.plate(p, -o, g, (66, 9, 36), POND if stripe else W.BLUE if i % 4 == 3 else SKIN)
    T = curve([P[-1] - A * 60 + U * 60, -A * 760 + U * 420, -A * 640 + U * 740, -A * 260 + U * 960, A * 200 + U * 960, A * 420 + U * 830 - S_ * 200], 640, 1010, 42)
    k = [(0, 250), (0.25, 190), (0.6, 140), (0.92, 90), (1, 80)]
    skin(w, B.Body(B.path(T), k, [(s, r * 0.7) for s, r in k], back=U), len(T), 56, 9, lambda s, f, i, q: ("tail", POND if abs(abs(f) - 0.7) < 0.25 else W.BLUE if i % 4 == 3 else SKIN))
    c = T[-1]; g = W.unit(T[-1] - T[-3]); u = W.unit(np.cross(g, U)); v = np.cross(g, u)
    for k in range(3):                                                     # and a sucker on that end as well
        for q in range(18):
            a = q / 18 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.part = "sucker"
            w.plate(hold(c + g * (20 + 14 * k) + o * (66 + 36 * k), 480, 1134), W.unit(g - o * 0.4), o, (math.tau * (66 + 36 * k) / 18 * 0.86, 20, 32), W.BLUE if k == 2 else JAW)


def lip(w):
    for k in range(3):
        for q in range(60):
            a = q / 60 * math.tau
            o = U * math.cos(a) + S_ * math.sin(a)
            r = 880 + 30 * k + 14 * math.cos(a * 9)
            p = A * (470 + 34 * k) + o * r
            w.part = "lip"
            w.plate(hold(p, 480, 1134), W.unit(-A * 0.5 - o), np.cross(A, o), (math.tau * r / 60 * 0.88, 24, 32), W.BLUE if k == 1 and q % 2 else JAW if k == 2 else SKIN)
    for q in range(10):                                                    # ten eyes, in a horseshoe on the upper lip
        a = (q - 4.5) * 0.20
        o = U * math.cos(a) + S_ * math.sin(a)
        w.part = "eye"
        w.plate(hold(A * 420 + o * 820, 480, 1130), -o, A, (44, 34, 44), POND)
        w.plate(hold(A * 420 + o * 794, 480, 1130), -o, A, (20, 24, 20), W.BLUE)


def jaws(w):
    for j in range(3):
        a = j * math.tau / 3
        o = U * math.cos(a) + S_ * math.sin(a); t_ = np.cross(A, o)
        c = o * 800 + A * 130
        for layer in (-1, 1):
            for r in range(6):
                R = 34 + 44 * r
                m = max(3, int(math.pi * R / 50))
                for q in range(m):
                    b = ((q + 0.5) / m - 0.5) * math.pi
                    d = -o * math.cos(b) + A * math.sin(b)
                    w.part = "jaw"
                    w.plate(hold(c + d * R + t_ * layer * (24 + (260 - R) * 0.36), 474, 1130), t_ * layer, d, (math.pi * R / m * 0.88, 34, 40), W.BLUE if r == 2 else JAW)
        for q in range(19):                                                # the teeth, along the edge
            b = ((q + 0.5) / 19 - 0.5) * math.pi
            d = -o * math.cos(b) + A * math.sin(b)
            w.part = "tooth"
            for k in range(2):
                p = c + d * (296 + 24 * k)
                if np.linalg.norm(p) > 462:
                    w.plate(p, t_, d, (34 - 14 * k, 44 - 16 * k, 24), W.BLUE if k else JAW)


def pond(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.80:
            continue
        w.part = "mud"
        w.plate(d * (1132 + 8 * math.sin(q * 1.3)), -d, W.unit(np.cross(d, X)), (76, 20, 76), W.BLUE if q % 6 == 0 else POND)


def build(w):
    jaws(w)
    lip(w)
    tube_(w)
    pond(w)
    B.first(w, "tooth", "jaw", "eye", "lip", "sucker", "skin", "tail", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "jaw": {"pos": at(300, -330, 760).tolist(), "target": at(-160, 240, 60).tolist(), "fov": 108},
    "outside": {"pos": at(1060, 460, -200).tolist(), "target": at(0, 120, -60).tolist(), "fov": 112},
    "back": {"pos": at(-560, 300, -960).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Matamata", "Mass"), ("Daphne", "Charge"), ("Tadpole", "Time"), ("Heron", "Space"))]
HIVES = []
