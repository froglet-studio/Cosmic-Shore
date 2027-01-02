"""A markhor on a ledge, face to face, with the core between its horns.

The horns go up like two corkscrews, one each way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "markhor"
SEED = 1193
NAME = "Somebody Has Been Twisting It"
DESCRIPTION = "It is a goat, but it is a goat with a beard down to its knees and two corkscrews on its head, standing on a ledge the width of a book with nothing underneath, chewing. It got up there by itself. It does not see what you are looking at. If you want to know how old it is you count the turns, and if you want to know anything else you will have to come up. Go up round one horn to the point, across, down round the other, and through past the core."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Familytree", "cytoplasm": ("Nofootholds", "even"), "sky": "Stormfront"}
ORIGIN = {
    "maker": "a living markhor on a cliff",
    "today": "horns are for pushing",
    "needs": "a goat whose horns nobody could possibly explain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROCK, COAT, HORN = W.TEAMS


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


def horns(w):
    for m in (-1, 1):
        A_ = curve([at(m * 120, -430, 470), at(m * 330, -190, 480), at(m * 560, 130, 380), at(m * 700, 470, 260), at(m * 760, 790, 130)], 480, 1108, 26)
        n = len(A_); path = B.path(A_)
        for i in range(n):
            s = i / (n - 1)
            g = W.unit(path(min(1, s + .01)) - path(max(0, s - .01))); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
            a = m * s * 2.6 * math.tau
            wd = 150 * (1 - s) ** 0.75 + 16
            o = u * math.cos(a) + v * math.sin(a); t_ = np.cross(g, o)
            for e in (-1, 1):                                              # one flat blade, twisted, with a rim along both edges
                for k in range(max(1, int(wd / 44))):
                    kk = max(1, int(wd / 44))
                    p = A_[i] + o * e * wd * (k + 0.5) / kk
                    edge = k == kk - 1
                    w.part = "horn"
                    w.plate(hold(p, 474, 1132), t_, g, (wd / kk * 0.9, 54 if edge else 34, 25), W.BLUE if edge and i % 3 == 0 else HORN)


def head(w):
    P = curve([at(0, -460, 420), at(0, -560, 560), at(0, -690, 660), at(0, -800, 690)], 600, 1070, 32)
    n = len(P)
    k = [(0, 150), (0.22, 172), (0.55, 112), (0.82, 104), (1, 70)]
    b = B.Body(B.path(P), k, k, back=W.unit(at(0, 0.6, 0.8)))
    skin(w, b, n, 46, 18, lambda s, f, i, q: ("head", W.BLUE if abs(f) < 0.35 or i % 5 == 4 else COAT))
    for m in (-1, 1):
        o = W.unit(at(m * 0.62, 0.42, 0.66)); c = at(m * 128, -545, 610) + o * 46
        w.part = "eye"
        u = W.unit(np.cross(o, Y)); v = np.cross(o, u)
        for q in range(9):
            a = q / 9 * math.tau
            w.plate(hold(c + (u * math.cos(a) + v * math.sin(a)) * 58 + o * 10, 480, 1130), o, v * math.cos(a) - u * math.sin(a), (34, 42, 27), HORN)
        w.plate(hold(c + o * 24, 480, 1130), o, u, (66, 28, 34), W.BLUE)
        e = W.unit(at(m * 0.92, -0.22, 0.10))
        for r in range(6):
            wd = (60, 104, 118, 100, 66, 32)[r]
            for q in (-1, 1):
                w.part = "ear"
                w.plate(hold(at(m * 176, -590, 500) + e * (30 + 42 * r) + Y * q * wd * 0.24, 480, 1130), W.unit(Z + Y * q * 0.4), e, (wd * 0.46, 22, 38), W.BLUE if r % 3 == 2 else COAT)
        w.part = "nose"
        w.plate(hold(P[-1] + at(m * 40, 46, 92), 480, 1130), W.unit(Z + X * m * 0.4 + Y * 0.5), Y, (44, 26, 34), HORN)
    for q in range(-3, 4):                                                 # the beard
        L = 9 - abs(q)
        w.part = "beard"
        w.rod([hold(at(q * 34, -790 - 30 * j, 640 - 12 * abs(q) - 26 * j), 480, 1125) for j in range(L)], 30, 26, 32, lambda j, *_, L=L: W.BLUE if j == L - 1 else COAT, normal=Z)


def goat(w):
    P = curve([at(0, -500, 360), at(0, -600, 180), at(0, -610, -120), at(20, -560, -440), at(40, -470, -700)], 560, 900, 40)
    n = len(P)
    k = [(0, 150), (0.2, 205), (0.55, 230), (0.85, 200), (1, 110)]
    skin(w, B.Body(B.path(P), k, k, back=Y), n, 58, 16, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else COAT))
    for i in range(26):                                                    # and the coat hanging off its neck and chest
        t = i / 25; m = 1 if i % 2 else -1
        a = P[min(n - 1, int(t * n * 0.75))] + X * m * 190 - Y * 110
        L = 7 + i % 3
        w.part = "mane"
        w.rod([hold(a - Y * 34 * j + X * m * 3 * j, 480, 1120) for j in range(L)], 34, 24, 32, lambda j, *_, L=L: W.BLUE if j == L - 1 else COAT, normal=X)
    for x, z in ((-150, 130), (150, 210), (-160, -520), (170, -600)):
        w.part = "leg"
        w.rod([hold(at(x, -720 - 32 * j, z), 480, 1120) for j in range(8)], 74, 70, 30, lambda j, *_: W.BLUE if j % 4 == 3 else COAT)


def cliff(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.62 + 0.10 * math.sin(3 * math.atan2(d @ X, d @ Z)):
            continue
        step = 26 * round(1.6 * math.sin(5 * (d @ X) + 1) + 1.4 * math.cos(6 * (d @ Z)))
        w.part = "rock"
        w.plate(d * (1070 - step * 0.7), Y, W.unit(np.cross(Y, d)), (58, 40, 58), W.BLUE if q % 6 == 0 else ROCK)


def build(w):
    horns(w)
    head(w)
    goat(w)
    cliff(w)
    B.first(w, "eye", "nose", "horn", "ear", "head", "beard", "body", "mane", "leg", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "horn": {"pos": at(-300, 300, 1060).tolist(), "target": at(540, 240, 330).tolist(), "fov": 108},
    "face": {"pos": at(330, -420, 1090).tolist(), "target": at(0, -600, 560).tolist(), "fov": 98},
    "side": {"pos": at(1100, 200, -160).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Conifer", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockJasmine", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ram", "Mass"), ("Siskin", "Charge"), ("Leopard", "Time"), ("Vulture", "Space"))]
HIVES = []
