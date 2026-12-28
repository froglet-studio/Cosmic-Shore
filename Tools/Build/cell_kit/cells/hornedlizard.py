"""A horned lizard, low down and as flat as a plate, doing the thing it does with its eyes, over the core.

It does it when everything else has been tried. It can reach a man.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hornedlizard"
SEED = 1116
NAME = "Please Do Not Upset It"
DESCRIPTION = "First it keeps still and is a stone. Then it blows itself up and is a bigger stone. Then it puts its horns up. If you are still there after that, and especially if you are a dog, it squirts blood at you out of the corners of its eyes, which is horrible, and works. The core is what it has been upset by. Fly under one of the jets, go up through the horns, and keep saying nice things."
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Beetles", "cytoplasm": ("Drought", "layers"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living horned lizard on the hot sand with a dog somewhere about",
    "today": "a creature that is attacked runs or bites",
    "needs": "a creature that goes through its answers one at a time, and has a last one that nobody would guess",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIZARD, SAND, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


C = at(0, -690, -40)


def back(w):
    """A plate with a fringe on."""
    def hide(q, d):
        if abs(d[0]) < 0.05:
            return W.BLUE
        return W.BLUE if q % 13 == 0 else LIZARD
    w.part = "back"
    ball(w, C, (X, Y, Z), (430, 120, 370), 420, (52, 11, 52), hide)
    for q, d in enumerate(W.fibonacci(170)):                               # thorns on top, in rows if you look
        if d[1] < 0.35:
            continue
        p = C + X * d[0] * 430 + Y * d[1] * 120 + Z * d[2] * 370
        L = 46 + 26 * (q % 3 == 0)
        w.part = "thorn"
        w.plate(hold(p + Y * (18 + L / 2), 474, 1138), X, W.unit(Y - Z * 0.35), (19, 19, L), HORN)
    for k in range(46):
        a = (k + 0.5) / 46 * math.tau
        if abs(math.cos(a)) < 0.42 and math.sin(a) > 0:
            continue
        d = at(math.cos(a), 0.12, math.sin(a))
        p = C + X * math.cos(a) * 436 + Z * math.sin(a) * 376 - Y * 6
        w.part = "fringe"
        w.rod([hold(p + d * s, 480, 1138) for s in (10, 44, 78)], 26, 20, 32, HORN if k % 3 else W.BLUE, normal=Y, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        for z, fz, L in ((190, 1, 1.0), (-190, -1, 1.1)):
            r = C + X * m * 360 + Z * z - Y * 30
            P = [r, r + X * m * 190 * L + Y * 30 + Z * fz * 40, r + X * m * 270 * L + Z * fz * 150 - Y * 110, r + X * m * 250 * L + Z * fz * 280 - Y * 130]
            R = W.resample(np.array([hold(p, 520, 1105) for p in B.bezier(P, 40)]), 38)
            b = B.Body(B.path(R), [(0, 80), (0.6, 50), (1, 40)], None)
            skin(w, b, max(5, len(R)), 36, 16, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 2 else LIZARD))
            for j in range(4):
                d = W.unit(Z * fz + X * m * (j - 1.2) * 0.4 - Y * 0.1)
                w.part = "toe"
                w.rod([hold(R[-1] + d * s, 520, 1138) for s in (24, 56, 88)], 18, 16, 30, HORN, normal=Y, taper=lambda t: 1.2 - 0.6 * t)
    P = [C - Z * 340, C - Z * 520 + X * 60, C - Z * 640 + X * 210 + Y * 40]
    R = W.resample(np.array([hold(p, 520, 1105) for p in B.bezier(P, 30)]), 38)
    b = B.Body(B.path(R), [(0, 110), (1, 14)], [(0, 70), (1, 12)], back=Y)
    skin(w, b, len(R), 36, 16, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 2 else LIZARD))


def head(w):
    h = at(0, -600, 440)
    F = W.unit(at(0, 0.30, 0.95)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "head"
    ball(w, h, (S_, U, F), (236, 156, 196), 330, (40, 18, 40), lambda q, d: W.BLUE if q % 12 == 0 else LIZARD)
    for i in range(11):                                                    # not pleased
        f = (i - 5) * 0.23
        w.part = "lip"
        w.plate(hold(h + S_ * 240 * math.sin(f) + F * 202 * math.cos(f) - U * (46 + 40 * abs(math.sin(f)) ** 2), 480, 1138), W.unit(S_ * math.sin(f) + F * math.cos(f)), W.unit(S_ * math.cos(f) - F * math.sin(f)), (22, 20, 42), W.BLUE)
    for m in (-1, 1):
        e = h + S_ * m * 176 + U * 78 + F * 104
        w.part = "eye"
        ball(w, e, (S_, U, F), (64, 60, 60), 48, (28, 18, 28), lambda q, d: W.BLUE if d[2] > 0.66 else HORN)
        for q in range(4):                                                 # and there it goes
            P = [e + S_ * m * 30, at((560 + 40 * q) * m, -330, 700 - 40 * q), at((850 - 60 * q) * m, 260 + 40 * q, 380), at((760 - 120 * q) * m, 700 + 60 * q, -40), at((360 - 90 * q) * m, 900 - 40 * q, -330)]
            R = W.resample(np.array([hold(p, 500, 1115) for p in B.bezier(P, 90)]), 50)
            for i in range(1 + q, len(R)):
                if (i * (q + 1)) % 6 == 3:
                    continue
                g = W.unit(R[i] - R[i - 1])
                t = i / len(R)
                w.part = "jet"
                w.plate(hold(R[i] + at(0, 9 * math.sin(i * 1.7 + q), 9 * math.cos(i * 2.3)), 480, 1130), W.unit(np.cross(g, R[i])), g, (46 - 14 * t, 40 - 14 * t, 46 - 10 * t), W.BLUE if (i + q) % 9 == 0 else HORN)
    for k in range(9):                                                     # a crown on the back of it
        f = (k - 4) / 4
        r = h - F * 90 + S_ * f * 190 + U * (100 - 60 * f * f)
        L = 400 - 90 * abs(abs(f) - 0.6) - 120 * (abs(f) < 0.2)
        d0 = W.unit(S_ * f * 1.35 + U * (0.72 - 0.25 * abs(f)) + F * 0.12 - F * 0.10)
        n = int(L / 34)
        w.part = "horn"
        R = [hold(r + d0 * 34 * j + S_ * np.sign(f) * 0.9 * j * j - Z * 0 + F * (0.0 if abs(f) > 0.3 else 7 * j), 482, 1130) for j in range(1, n)]
        w.rod(R, 78, 60, 33, (lambda i, nn: W.BLUE if i % 4 == 3 else HORN), normal=F, taper=lambda t: 1.15 - 0.85 * t)


def sand(w):
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 58 * i + 29 * (j % 2), 58 * j
            y = -888 + 22 * math.sin(x / 95 + 0.6 * math.sin(z / 160)) + 0.00005 * (x * x + z * z)
            p = at(x, y, z)
            if np.linalg.norm(p) > 1125:
                continue
            w.part = "sand"
            w.plate(p, W.unit(at(-0.23 * math.cos(x / 95), 1, 0)), Z, (51, 17, 53), W.BLUE if math.sin(x / 95 + 0.6 * math.sin(z / 160)) > 0.86 and j % 2 else SAND)


def build(w):
    head(w)
    back(w)
    sand(w)
    B.first(w, "eye", "lip", "horn", "head", "jet", "thorn", "fringe", "toe", "back", "leg", "tail", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, -240, 1100).tolist(), "target": at(0, -520, 380).tolist(), "fov": 96},
    "jet": {"pos": at(-960, 360, 620).tolist(), "target": at(-80, -80, 60).tolist(), "fov": 112},
    "over": {"pos": at(420, 820, -720).tolist(), "target": at(0, -200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moloch", "Mass"), ("Fennec", "Time"), ("Vulture", "Space"), ("Ant", "Charge"))]
HIVES = []
