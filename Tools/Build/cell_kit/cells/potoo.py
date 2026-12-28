"""A potoo on the end of a broken tree, with its mouth open and the core in it.

All day it is the end of the tree.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "potoo"
SEED = 1123
NAME = "It Is Not a Branch After Nine"
DESCRIPTION = "In the daytime it sits up straight on a stump with its eyes shut and its beak in the air, and is the rest of the stump. You could put your hat on it. It has two notches in each eyelid so that it can go on looking at you. Then it gets dark, and the eyes come open, and the mouth comes open, and it is nearly all mouth. The core is a moth, as far as it knows. Go in over the lip, round the back, and out past an eye."
PARTS = {"nucleus": "Anglerfish", "membrane": "Foam", "cytoplasm": ("Lamplight", "clumps"), "sky": "Sincethursday"}
ORIGIN = {
    "maker": "a living potoo on a dead tree by moonlight",
    "today": "a creature that hides goes somewhere else",
    "needs": "a creature that hides by being the next piece of whatever it is sitting on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FEATHER, MOUTH, STUMP = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


F = W.unit(at(-0.16, 0.10, 0.98))                                         # the way it gapes
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)


def gape(a, c):
    """The inside of its mouth. c is 0 at the back and 1 at the lip. Very wide, and not very tall."""
    th = c * 1.62
    r = 520 + 60 * c
    q = (S_ * math.cos(a) * 1.36 + V * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.06)) * math.sin(th) - F * math.cos(th)
    return q * r


def mouth(w):
    rows = 13
    for j in range(rows):
        c = (j + 0.6) / rows
        n = max(8, int(math.tau * 600 * math.sin(c * 1.62) / 62))
        for q in range(n):
            a = (q + 0.5 * (j % 2)) / n * math.tau
            p = gape(a, c)
            g = W.unit(gape(a, c + 0.02) - p); t = W.unit(gape(a + 0.02, c) - gape(a - 0.02, c))
            w.part = "mouth"
            w.plate(hold(p, 480, 1130), np.cross(t, g), g, (np.linalg.norm(gape(a + math.pi / n, c) - gape(a - math.pi / n, c)) * 0.86, 14, 54), W.BLUE if q % 8 == 3 else MOUTH)
    for q in range(76):                                                    # the lip, and the little hook in the middle of it
        a = (q + 0.5) / 76 * math.tau
        p = gape(a, 1.0) * 1.07 + F * 26
        t = W.unit(gape(a + 0.02, 1.0) - gape(a - 0.02, 1.0))
        w.part = "lip"
        w.plate(hold(p, 490, 1134), W.unit(p), t, (56, 44, 50), STUMP)
    for dn, L in ((1, 7), (-1, 4)):
        p = gape(math.pi / 2 * dn, 1.0) * 1.07 + F * 60
        w.part = "hook"
        w.rod([hold(p + F * 34 * s - V * dn * (4.5 * s * s) + V * dn * 14, 490, 1136) for s in range(L)], 104, 60, 33, STUMP, normal=V, taper=lambda t: 1.2 - 0.8 * t)


def head(w):
    """What is round the mouth, which is not a great deal."""
    for j in range(7):
        c = 0.96 - 0.13 * j
        n = int(math.tau * 760 * math.sin(max(0.35, c * 1.62)) / 74)
        for q in range(n):
            a = (q + 0.5 * (j % 2)) / n * math.tau
            p = gape(a, c) * (1.20 + 0.035 * j)
            if p @ V < -330:
                continue
            g = W.unit(gape(a, c) - gape(a, c + 0.02)); t = W.unit(gape(a + 0.02, c) - gape(a - 0.02, c))
            w.part = "face"
            w.plate(hold(p, 520, 1138), W.unit(np.cross(t, g) + g * 0.2), g, (66, 18, 92), W.BLUE if (q * 3 + j) % 7 == 0 else FEATHER)
    for m_ in (-1, 1):
        e = hold(S_ * m_ * 400 + V * 760 + F * 130, 480, 945)
        o = W.unit(F * 0.86 + S_ * m_ * 0.42 + V * 0.18)
        s1 = W.unit(np.cross(V, o)); s2 = np.cross(o, s1)
        w.part = "eye"
        ball(w, e, (s1, s2, o), (178, 178, 110), 170, (38, 22, 38), lambda q, d: W.BLUE if d[2] > 0.90 else STUMP, keep=lambda d: d[2] > -0.1)
        for q in range(22):
            a = q / 22 * math.tau
            w.part = "lid"
            w.plate(hold(e + (s1 * math.cos(a) + s2 * math.sin(a)) * 206 + o * 6, 480, 1138), W.unit(s1 * math.cos(a) + s2 * math.sin(a) + o), -s1 * math.sin(a) + s2 * math.cos(a), (44, 26, 50), W.BLUE if q % 2 else FEATHER)
    for k in range(18):                                                    # whiskers
        a = math.pi * (0.06 + 0.88 * k / 17)
        p = gape(a, 1.0) * 1.13
        o = W.unit(W.unit(p) + F * 1.1)
        w.part = "whisker"
        w.rod([hold(p + o * (20 + 42 * s) + V * 5 * s * s, 480, 1138) for s in range(4)], 17, 14, 40, FEATHER if k % 3 else W.BLUE, normal=V, taper=lambda t: 1.3 - 0.8 * t)


def crown(w):
    """Its head goes up between its eyes, and flat over the top, and down the back."""
    for j in range(7):
        for q in range(11):
            f = (q - 5) / 5
            t = j / 6
            p = V * (690 + 190 * math.sin(t * 2.2 + 0.25)) + S_ * f * (430 - 40 * t) + F * (190 - 560 * t) - V * 90 * f * f
            w.part = "crown"
            w.plate(hold(p, 520, 1100), W.unit(V * (0.45 + t) + F * (1 - 1.6 * t) + S_ * f * 0.4), W.unit(V * (1 - 1.5 * t) - F * (0.3 + t)), (74, 24, 84), W.BLUE if (q * 2 + j) % 5 == 0 else FEATHER)


def body(w):
    """It goes down into the stump without a join."""
    b = B.Body(B.path([hold(p, 640, 1100) for p in (at(0, -600, -330), at(0, -760, -250), at(-20, -900, -190), at(-30, -1010, -160))]), [(0, 400), (0.4, 330), (1, 230)], [(0, 250), (0.5, 210), (1, 170)], back=Z)
    skin(w, b, 8, 62, 20, lambda s, f, i, q: ("body", W.BLUE if (q + i // 3) % 5 == 0 else FEATHER))
    for m_ in (-1, 1):
        for k in range(5):
            p = hold(at(m_ * (330 - 24 * k), -560 - 70 * k, -160 + 40 * k), 560, 1080)
            d = W.unit(at(-m_ * 0.30, -1, 0.1))
            w.part = "wing"
            w.rod([hold(p + d * 52 * s, 540, 1130) for s in range(7)], 74, 20, 50, lambda i, *_: W.BLUE if i % 4 == 3 else FEATHER, normal=W.unit(Z + X * m_ * 0.6), taper=lambda t: 1.1 - 0.5 * t)
    for k in range(21):                                                    # the end of a tree
        a = k / 21 * math.tau
        o = X * math.cos(a) + Z * math.sin(a)
        top = -730 - 60 * (k % 3) + 60 * math.sin(a * 2)
        P = [at(0, top, -120) + o * 330, at(0, -880, -100) + o * 300, at(0, -1040, -80) + o * 330]
        w.part = "stump"
        w.rod(W.resample(np.array([hold(p, 560, 1130) for p in B.bezier(P, 20)]), 48), 84, 30, 47, STUMP if k % 4 else W.BLUE, normal=o)
    for m_ in (-1, 1):
        for j in range(3):
            w.part = "claw"
            w.rod([hold(at(m_ * 120 + (j - 1) * 56, -700 - 34 * s, 230 + 22 * math.sin(s)), 520, 1130) for s in range(4)], 32, 26, 33, MOUTH, normal=Z, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    mouth(w)
    head(w)
    crown(w)
    body(w)
    B.first(w, "hook", "eye", "lid", "lip", "whisker", "claw", "crown", "face", "mouth", "wing", "stump", "body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-560, 760, 900).tolist(), "target": at(-300, 420, 200).tolist(), "fov": 104},
    "side": {"pos": at(1060, 160, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "back": {"pos": at(420, 300, -1040).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BeardLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bromeliad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Staghorn", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Nightjar", "Mass"), ("Moth", "Charge"), ("Firefly", "Time"), ("Beetle", "Space"))]
HIVES = []
