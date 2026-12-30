"""A springbok two metres off the ground with all four legs straight, clean over the core, on its way to nowhere.

Nothing is chasing it. That is the point.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "springbok"
SEED = 1247
NAME = "He Is Only Showing Them That He Could"
DESCRIPTION = "When a springbok sees a lion it does not run away. It goes straight up in the air, stiff as a table, with its back bent like a bow and its nose on its knees, and a fan of long white hair opens all down its spine. Then it comes down and does it again. It is telling the lion not to bother. Lions have been seen to think about it and lie down. Some do it when there is no lion. Come in along the grass, up between the four legs and round the core, and out through the fan on his back."
PARTS = {"nucleus": "Headdown", "membrane": "Mindthecarpet", "cytoplasm": ("Overthebar", "even"), "sky": "Savanna"}
ORIGIN = {
    "maker": "a living springbok and its herd on dry grassland",
    "today": "a creature that is afraid runs away",
    "needs": "a creature that shows off instead, and is believed",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, FAN, BUCK = W.TEAMS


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


def buck(w, F, k, small=False):
    """Four stiff legs, a bent back and a head put down between its knees. `F` turns its own places into the cell's."""
    p = lambda x, y, z: F(x * k, y * k, z * k); st = 34 if not small else 44; th = 12 if not small else 20; tag = "" if not small else "far "
    v = lambda x, y, z: W.unit(F(x * k, y * k, z * k, False) - F(0, 0, 0, False))
    P = W.resample(np.array(curve_free([p(-560, 390, 0), p(-420, 620, 0), p(-40, 760, 0), p(330, 650, 0), p(500, 470, 0)])), st); n = len(P)
    skin(w, B.Body(B.path(list(P)), [(0, 90 * k), (0.2, 170 * k), (0.5, 150 * k), (0.8, 176 * k), (1, 110 * k)], [(0, 90 * k), (0.2, 160 * k), (0.5, 140 * k), (0.8, 190 * k), (1, 110 * k)], back=v(0, 1, 0)), n, 42 if not small else 48, th, lambda s, f, i, q: (tag + "body", W.BLUE if i % 6 == 5 else BUCK))
    N = W.resample(np.array(curve_free([p(470, 520, 0), p(640, 420, 0), p(720, 250, 0)])), st)
    skin(w, B.Body(B.path(list(N)), [(0, 110 * k), (1, 70 * k)], [(0, 130 * k), (1, 74 * k)], back=v(0, 1, 0)), len(N), 36, th, lambda s, f, i, q: (tag + "neck", W.BLUE if i % 4 == 3 else BUCK))
    H = W.resample(np.array([p(740, 300, 0), p(760, 170, 0), p(752, 30, 0), p(740, -50, 0)]), st)
    skin(w, B.Body(B.path(list(H)), [(0, 88 * k), (0.35, 80 * k), (1, 42 * k)], [(0, 88 * k), (0.35, 92 * k), (1, 46 * k)], back=v(1, 0, 0)), len(H), 32, th + 8, lambda s, f, i, q: (tag + "head", W.BLUE if i == len(H) - 1 else FAN if abs(math.sin(q * 1.0)) > 0.55 else BUCK))
    for m in (-1, 1):
        for x0, x1, x2 in ((-430, -500, -470), (400, 470, 430)):
            L = W.resample(np.array(curve_free([p(x0, 560, m * 90), p(x1, 280, m * 150), p(x1 + 10, -40, m * 160), p(x2, -400, m * 150)])), st)
            skin(w, B.Body(B.path(list(L)), [(0, 110 * k), (0.3, 62 * k), (0.55, 42 * k), (0.94, 34 * k), (1, 40 * k)], [(0, 110 * k), (0.3, 62 * k), (0.55, 42 * k), (0.94, 34 * k), (1, 40 * k)], back=v(1, 0, 0)), len(L), 32, th, lambda s, f, i, q, nn=len(L): (tag + "leg", W.BLUE if i > nn - 4 or i % 7 == 6 else BUCK))
        Q = [p(770 + 30 * math.sin(0.42 * j) + 14 * j, 330 + 30 * j, m * (36 + 80 * math.sin(0.33 * j))) for j in range(9)]; w.part = tag + "horn"
        w.rod(Q, 46 * k + 4, 40 * k + 4, 30 * k + 3, lambda j, *_: W.BLUE if j % 2 else FAN, taper=lambda t: 1.2 - 0.7 * t)
        if not small:
            w.part = "eye"
            w.plate(p(800, 190, m * 88), v(0.4, 0.1, m), v(0, 1, 0), (32, 34, 32), W.BLUE)
            for q in range(10):
                t = q / 10 * math.tau; w.part = "eye ring"
                w.plate(p(800 + 46 * math.cos(t), 190 + 46 * math.sin(t), m * 80), v(0.4, 0.1, m), v(math.cos(t), math.sin(t), 0), (26, 30, 24), FAN)
        for j in range(6 if not small else 0):
            w.part = tag + "ear"
            w.plate(p(700 - 34 * j, 330 + 30 * j, m * (76 + 34 * j)), v(0.5, 0.2, m * 0.6), v(-0.6, 0.6, m * 0.6), ((70 - 8 * abs(j - 2)) * k + 4, 18, 40 * k + 4), W.BLUE if j == 5 else BUCK)
    for i in range(9 if not small else 4):                                 # the fan, all the way open
        for q in range(-2, 3):
            t = 0.06 + 0.078 * i * (1 if not small else 1.6); j0 = int(t * (n - 1)); up = v(-0.62 + 0.13 * i, 1, q * 0.30); L = (8 - abs(q)) if not small else 3
            w.part = tag + "fan"
            w.rod([P[j0] + v(0, 0, 1) * q * 34 * k + up * (150 + 38 * r) * k for r in range(L)], 42 * k + 6, 24, 35 * k + 3, lambda r, *_, L=L: W.BLUE if r == L - 1 else FAN, normal=v(0, 0, 1), taper=lambda t: 1.15 - 0.55 * t)
    T = [p(-590 - 26 * j, 380 - 20 * j, 0) for j in range(7)]; w.part = tag + "tail"
    w.rod(T, 40 * k + 4, 30 * k + 4, 30 * k + 3, lambda j, *_: W.BLUE if j > 4 else BUCK)


def free(p, lo, hi):
    return p


def curve_free(P):
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return C


def herd(w):
    for q, (a, h, y0) in enumerate(((0.55, -0.62, 130), (-0.62, -0.60, 60), (1.9, -0.58, 150), (-1.85, -0.55, 170), (3.1, -0.60, 90), (0.0, -0.80, 60))):
        r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); up = -d; go = W.unit(np.cross(up, at(math.sin(a), 0.2, math.cos(a)))) * (1 if q % 2 else -1); sd = np.cross(go, up); o = d * (1040 - y0)
        buck(w, lambda x, y, z, held=True, o=o, go=go, up=up, sd=sd: (hold if held else free)(o + go * x + up * y + sd * z, 480, 1130), 0.24 + 0.02 * (q % 3), True)


def veld(w):
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.60 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1142, -d, W.unit(np.cross(d, X)), (56, 13, 56), W.BLUE if q % 8 == 0 else GRASS)
    for q in range(170):
        a = q * W.GOLDEN; h = -0.58 - 0.38 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); g = W.unit(-d + 0.45 * at(math.sin(0.4 * q), 0, math.cos(0.7 * q))); w.part = "grass"
        w.rod([hold(d * 1118 + g * (16 + 38 * j) + X * 3 * j * j, 640, 1130) for j in range(4 + int(4 * ((q * 0.5698) % 1)))], 26, 19, 36, lambda j, *_: W.BLUE if j % 5 == 4 else GRASS)


def build(w):
    a = 0.50; c_, s_ = math.cos(a), math.sin(a)
    buck(w, lambda x, y, z, held=True: (hold if held else free)(at(x * c_ - z * s_, y + 40, x * s_ + z * c_), 478, 1128), 1.0)
    herd(w)
    veld(w)
    B.first(w, "eye", "eye ring", "horn", "head", "ear", "fan", "neck", "body", "leg", "tail", "far horn", "far head", "far fan", "far neck", "far body", "far leg", "far tail", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 260, 1130).tolist(), "target": at(420, 240, 300).tolist(), "fov": 92},
    "fan": {"pos": at(-420, 1050, 560).tolist(), "target": at(-120, 700, 0).tolist(), "fov": 96},
    "below": {"pos": at(180, -760, 860).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gazelle", "Mass"), ("Dungbeetle", "Charge"), ("Lion", "Time"), ("Hobby", "Space"))]
HIVES = []
