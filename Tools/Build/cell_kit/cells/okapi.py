"""An okapi standing over the core, with its head turned round to wash its own ear.

The back half is a zebra. The front half has not been told.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "okapi"
SEED = 1169
NAME = "It Can Wash Its Own Ears"
DESCRIPTION = "It lives by itself in the thickest part of the forest, and it is so quiet that everybody outside was sure that it had been made up. It has the legs of a zebra, the neck of something taller, and a coat like velvet that the rain runs off. Its tongue is blue and goes all the way round the back of its head. It uses it to clean its ears, and then to look thoughtful. Go in between the striped legs, round the core, and up over the shoulder to the ear."
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Kelp", "cytoplasm": ("Tracks", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "a living okapi in deep forest",
    "today": "a creature is one kind of thing",
    "needs": "a creature that looks put together from two others and can wash its own ears",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOREST, STRIPE, COAT = W.TEAMS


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


def beast(w):
    P = curve([at(-650, 430, -330), at(-420, 600, -400), at(-60, 640, -440), at(300, 640, -390), at(560, 560, -260)], 660, 980, 46)
    k = [(0, 150), (0.12, 235), (0.5, 225), (0.8, 250), (1, 190)]
    b = B.Body(B.path(P), k, [(s, r * 1.02) for s, r in k], back=Y)
    skin(w, b, len(P), 60, 20, lambda s, f, i, q: ("body", (W.BLUE if i % 2 else STRIPE) if s < 0.22 else W.BLUE if (3 * i + q) % 17 == 0 else COAT))
    N = curve([at(560, 600, -230), at(760, 660, 0), at(740, 740, 260), at(520, 790, 400), at(330, 740, 440)], 700, 985, 42)
    k = [(0, 190), (0.3, 130), (0.8, 92), (1, 88)]
    skin(w, B.Body(B.path(N), k, k), len(N), 50, 20, lambda s, f, i, q: ("neck", W.BLUE if (2 * i + q) % 13 == 0 else COAT))
    # back legs, then front; shoulder, knee, ankle, hoof
    for a, c, d, e, back in ((at(-640, 330, -230), at(-690, -30, -100), at(-760, -290, -200), at(-690, -640, -130), 1),
                             (at(-560, 300, -520), at(-560, -40, -520), at(-640, -300, -610), at(-560, -640, -560), 1),
                             (at(560, 340, -120), at(610, -60, -60), at(600, -330, -80), at(590, -660, -40), 0),
                             (at(480, 330, -440), at(560, -60, -480), at(560, -330, -500), at(530, -660, -480), 0)):
        k = 0
        for p, q, t0, t1 in ((a, c, 210 if back else 165, 118), (c, d, 112, 78), (d, e, 74, 66)):
            g = W.unit(q - p); L = np.linalg.norm(q - p); n = int(L / 34)
            s_ = W.unit(np.cross(g, Z)); f_ = np.cross(g, s_)
            for i in range(n):
                t = t0 + (t1 - t0) * i / n; k += 1
                sock = q is e and i < n - 3
                for h in range(6):
                    an = h / 6 * math.tau
                    o = s_ * math.cos(an) + f_ * math.sin(an)
                    w.part = "leg"
                    w.plate(hold(p + g * (i + 0.5) * L / n + o * t * 0.5, 480, 1130), o, g, (t * 0.52, 22, L / n * 0.86), W.BLUE if sock or k % 2 else STRIPE)
        w.part = "hoof"
        for m in (-1, 1):
            w.plate(hold(e - Y * 40 + X * m * 26, 480, 1130), Y, Z, (44, 62, 92), COAT)
    T = curve([at(-720, 480, -330), at(-840, 380, -260), at(-880, 160, -220), at(-870, -60, -200)], 700, 1080, 34)
    w.part = "tail"
    w.rod(T, 34, 28, 32, lambda j, *_, n=len(T): COAT if j < n - 3 else W.BLUE, normal=Z)


F = W.unit(at(-0.94, -0.16, 0.24))                                         # it has turned right round
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)
H = at(250, 700, 440)


def head(w):
    b = B.Body(B.path([H - F * 40, H + F * 90 - V * 6, H + F * 230 - V * 34, H + F * 370 - V * 50]), [(0, 92), (0.3, 104), (0.65, 66), (0.9, 74), (1, 52)], [(0, 88), (0.3, 104), (0.65, 72), (0.9, 66), (1, 44)], back=V)
    skin(w, b, 11, 44, 20, lambda s, f, i, q: ("face", COAT if i > 8 else W.BLUE if abs(f) > 1.0 and i in (3, 4, 5) else STRIPE if i > 5 else COAT))
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.25 + F * 0.1)
        w.part = "eye"
        w.plate(H + F * 70 + V * 22 + o * 116, o, F, (54, 24, 66), FOREST)
        w.plate(H + F * 70 + V * 22 + o * 138, o, F, (24, 20, 28), W.BLUE)
        w.part = "horn"
        w.rod([hold(H + F * 40 + V * (106 + 30 * j) - F * 14 * j + S_ * m * (34 + 4 * j), 480, 1136) for j in range(4)], 36, 30, 29, lambda j, *_: W.BLUE if j == 3 else COAT, normal=F)
        e = W.unit(S_ * m * 0.9 + V * 0.55 - F * 0.42)
        n_ = W.unit(F - e * (F @ e)); t_ = np.cross(e, n_)
        for r in range(6):                                                 # ears like dishes
            wd = 118 * math.sin(math.pi * (r + 1.2) / 7.6)
            for x in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(H - F * 26 + V * 50 + e * (96 + 38 * r) + t_ * x * wd * 0.36 + n_ * 26 * abs(x), 480, 1136), W.unit(n_ - t_ * x * 0.6), e, (wd * 0.36, 18, 35), STRIPE if x == 0 else COAT)
    m = 1 if S_ @ Z > 0 else -1                                            # the tongue goes to the ear on the near side
    T = [H + F * 400 - V * 60, H + F * 450 + S_ * m * 110 - V * 60, H + F * 330 + S_ * m * 230 - V * 10, H + F * 130 + S_ * m * 260 + V * 40, H - F * 20 + S_ * m * 250 + V * 110]
    T = W.resample(np.array([hold(p, 480, 1134) for p in B.bezier(T, 40)]), 34)
    w.part = "tongue"
    w.rod(T, 58, 24, 32, lambda j, *_: W.BLUE if j % 5 == 4 else FOREST, normal=S_ * m, taper=lambda t: 1.2 - 0.6 * t)


def forest(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.70:
            continue
        p = d * (1040 + 30 * math.sin(q * 1.3))
        w.part = "floor"
        w.plate(p, -d, W.unit(np.cross(d, X)), (76, 24, 76), W.BLUE if q % 7 == 0 else FOREST)
    for x, z in ((-890, 60), (880, 90), (-560, -760), (700, -640), (60, -900)):                 # trunks with the light between
        h = math.sqrt(1075 ** 2 - x * x - z * z)
        Q = [at(x, y, z) for y in np.arange(-h, h, 44)]
        k = [(0, 104), (0.2, 66), (1, 58)]
        skin(w, B.Body(B.path(Q), k, k, back=Z), len(Q), 46, 12, lambda s, f, i, q: ("trunk", W.BLUE if (i + 3 * q) % 8 == 0 else FOREST))


def build(w):
    head(w)
    beast(w)
    forest(w)
    B.first(w, "eye", "tongue", "horn", "ear", "face", "neck", "hoof", "leg", "body", "tail", "trunk", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(-420, 900, 560).tolist(), "target": at(230, 700, 400).tolist(), "fov": 96},
    "legs": {"pos": at(-560, -420, 800).tolist(), "target": at(0, -60, -160).tolist(), "fov": 112},
    "behind": {"pos": at(-260, 860, -700).tolist(), "target": at(0, 80, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Zebra", "Mass"), ("Butterfly", "Charge"), ("Chameleon", "Time"), ("Giraffe", "Space"))]
HIVES = []
