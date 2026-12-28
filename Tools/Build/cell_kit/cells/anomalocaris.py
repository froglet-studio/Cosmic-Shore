"""Anomalocaris from in front, with both arms out and the core in the middle of its mouth, which is round.

The three parts of it were found one at a time and were given three names. One of them was a jellyfish.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "anomalocaris"
SEED = 1095
NAME = "They Thought the Mouth Was a Jellyfish"
DESCRIPTION = "First they found an arm and said it was a shrimp. Then they found a mouth, round, with teeth all the way in, and said it was a jellyfish. Then somebody found the lot in one piece, and it was as long as a table when nothing else was as long as a shoe. The core is in the middle of the jellyfish. Fly in between the arms and out along one of the fins."
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Drillrig", "cytoplasm": ("Feeding", "streams"), "sky": "Fillherup"}
ORIGIN = {
    "maker": "a living anomalocaris and what it lives on",
    "today": "the biggest creature in a cell is as big as the food there is",
    "needs": "a creature that is three creatures until it is seen whole",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELL, ARMS, FINS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    r2 = x * x + y * y
    n = W.unit(at(-0.0010 * x, -0.0010 * y, 1.0))
    return at(x, y, -540 + 0.00050 * r2) + n * up, n


def mouth(w):
    """Thirty-two plates and four of them bigger, like a slice of pineapple."""
    for k in range(32):
        a = (k + 0.5) / 32 * math.tau
        big = k % 8 in (3, 4)
        L = 250 if big else 190
        for q in range(5):
            r = 436 + L * (q + 0.5) / 5
            p, n = on(r * math.cos(a), r * math.sin(a), 70 - 14 * q + (16 if big else 0))
            w.part = "mouth"
            w.plate(p, W.unit(n + at(math.cos(a), math.sin(a), 0) * 0.25), at(math.cos(a), math.sin(a), -0.2), (math.tau * r / 32 * 0.84, 24, L / 5 * 0.9), W.BLUE if q == 4 else ARMS if big or q == 0 else SHELL)
        p, n = on(424 * math.cos(a), 424 * math.sin(a), 120)               # and the teeth
        w.part = "tooth"
        w.plate(hold(p, 446, 1000), at(-math.sin(a), math.cos(a), 0), W.unit(at(-math.cos(a), -math.sin(a), 0.7)), (26, 18, 62), FINS)


def head(w):
    for m in (-1, 1):
        P = [at(m * 330, 560, -260), at(m * 480, 760, -130), at(m * 570, 770, 60)]
        R = W.resample(np.array(B.bezier(P, 24)), 36)
        b = B.Body(B.path(R), 60, 60, None)
        skin(w, b, len(R), 34, 16, lambda s, f, i, q: ("stalk", W.BLUE if i % 3 == 0 else SHELL))
        e = P[-1] + at(m * 60, 6, 60)
        w.part = "eye"
        ball(w, e, (X, Y, Z), (134, 116, 124), 120, (33, 20, 33), lambda q, d: W.BLUE if (d @ W.unit(at(m * 0.2, 0, 1))) > 0.80 else FINS)
    for i, d in enumerate(W.fibonacci(360)):                               # a bonnet
        if d @ Y < 0.10 or d @ Z > 0.42 or d @ Z < -0.75:
            continue
        p = X * (d @ X) * 480 + Y * (330 + (d @ Y) * 480) + Z * ((d @ Z) * 330 - 300)
        if 480 < np.linalg.norm(p) < 1120:
            w.part = "bonnet"
            w.plate(p, d, W.unit(np.cross(d, X)), (56, 13, 56), W.BLUE if i % 13 == 0 else SHELL)


def arms(w):
    for m in (-1, 1):
        P = [at(m * 250, 640, 0), at(m * 520, 620, 520), at(m * 900, 120, 700), at(m * 760, -480, 640), at(m * 330, -640, 560), at(m * 200, -480, 640)]
        C = np.array([hold(p, 640, 1040) for p in B.bezier(P, 90)])
        b = B.Body(B.path(C), [(0, 78), (0.4, 66), (0.8, 42), (1, 18)], [(0, 76), (0.4, 64), (0.8, 40), (1, 18)], back=Z)
        n = 14
        skin(w, b, 42, 40, 18, lambda s, f, i, q: ("arm", W.BLUE if i % 3 == 0 else ARMS))
        for k in range(n):                                                 # two spines on every joint, on the inside
            s = 0.10 + 0.86 * k / n
            c, z, o, s_ = b.frame(s)
            d = -W.unit(c - z * (c @ z))
            sd = np.cross(z, d)
            L = 230 - 110 * s
            for q in (-1, 1):
                v = W.unit(d + sd * q * 0.55 + z * 0.35)
                w.part = "spine"
                w.rod([hold(c + v * (66 - 40 * s + L * t), 452, 1130) for t in (0, 0.33, 0.66, 1.0)], 30, 20, L / 3 * 0.9, ARMS, normal=sd, taper=lambda t: 1.2 - 0.85 * t)


def fins(w):
    """Eleven a side, one after the other, like a hand running along a railing."""
    for m in (-1, 1):
        for k in range(9):
            a = math.radians(74 - 16.5 * k)
            root = at(m * 640 * math.cos(a) * 1.0, 640 * math.sin(a), -330 - 14 * k)
            d = W.unit(at(m * math.cos(a), math.sin(a) - 0.12, -0.12 + 0.34 * math.sin(1.1 * k)))
            g = W.unit(at(-m * math.sin(a), math.cos(a), 0.0))
            n = W.unit(np.cross(d, g) + d * 0.0)
            if n @ Z < 0:
                n = -n
            L = 400 - 12 * abs(k - 4)
            for q in range(9):
                t = (q + 0.5) / 9
                wd = 160 * math.sin(math.pi * min(1, 0.28 + 0.68 * t)) ** 0.8
                c = root + d * L * t + n * 30 * (k % 2)
                for j in (-1, 1):
                    w.part = "fin"
                    w.plate(hold(c + g * j * wd * 0.26, 480, 1138), W.unit(n + g * j * 0.25), d, (wd * 0.48, 14, L / 9 * 0.92), W.BLUE if q == 8 or q % 3 == 2 and j > 0 else FINS)
    for k in range(5):                                                     # and the tail, a long way back
        for m in (-1, 1):
            for q in range(5):
                d = W.unit(at(m * (0.3 + 0.28 * k), -0.9 + 0.12 * k, -0.35))
                w.part = "tail"
                w.plate(hold(at(0, -560, -420) + d * (60 + 62 * q), 500, 1135), W.unit(np.cross(d, np.cross(Z, d))), d, (30 + 9 * q, 13, 56), SHELL if q < 4 else W.BLUE)


def prey(w):
    """They are all going the other way."""
    for x, y, z, f in ((-60, -930, 420, 0.2), (240, -880, 560, 0.6), (-420, -860, 500, -0.3), (560, -800, 420, 0.8), (40, -760, 760, 0.0), (-700, -680, 460, -0.7)):
        c = at(x, y, z)
        F = W.unit(at(math.sin(f), -0.35, math.cos(f)))
        U = W.unit(-c - F * (-c @ F))
        S_ = np.cross(U, F)
        for i in range(8):
            t = i / 7
            wd = 74 * math.sin(math.pi * (0.24 + 0.66 * t)) ** 0.7
            for j in (-1, 0, 1):
                w.part = "trilobite"
                w.plate(c + F * (74 - 23 * i) + S_ * j * wd * 0.62 + U * (18 if j == 0 else 4), W.unit(U + S_ * j * 0.4), S_, (21, 14, wd * 0.56), W.BLUE if i == 0 else ARMS if j == 0 else SHELL)


def build(w):
    arms(w)
    mouth(w)
    head(w)
    fins(w)
    prey(w)
    B.first(w, "eye", "tooth", "spine", "arm", "mouth", "stalk", "trilobite", "bonnet", "fin", "tail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "arm": {"pos": at(-1010, 80, 420).tolist(), "target": at(-200, -160, 300).tolist(), "fov": 110},
    "eyes": {"pos": at(260, 620, 960).tolist(), "target": at(60, 420, 0).tolist(), "fov": 108},
    "under": {"pos": at(160, -560, 960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Dinomischus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Anomalocaris", "Mass"), ("Marrella", "Time"), ("Hallucigenia", "Charge"), ("Opabinia", "Space"))]
HIVES = []
