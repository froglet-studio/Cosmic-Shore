"""The face of a triceratops from in front, as wide as the cell, with the core on the end of its nose.

It only eats salad. That is why nobody has ever told it what to do.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "triceratops"
SEED = 1092
NAME = "It Only Eats Salad"
DESCRIPTION = "It has three horns, a beak like a parrot's and a collar the size of a door, with a pair of big painted eyes on the collar in case the real ones were not enough. All of this belongs to somebody who eats ferns. The core is on the end of its nose. Fly up between the horns, round the edge of the collar, and down past an eye. Do not take its fern."
PARTS = {"nucleus": "Dinohall", "membrane": "Dinoswamp", "cytoplasm": ("Spore", "even"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "a living triceratops among ferns",
    "today": "a creature that does no harm carries nothing to do it with",
    "needs": "a creature that harms nobody until it is crowded, and then the whole front of it is the warning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, HORN, PAINT = W.TEAMS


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
    return at(x, y, -620 + 0.00050 * r2) + n * up, n


def rim(a):
    """The collar: wide and high, and nothing below the cheeks."""
    s = math.sin(a)
    return 1000 + 40 * math.cos(2 * a) + 16 * math.cos(17 * a) if s > -0.42 else 0


def collar(w):
    for row in range(17):
        r = 430 + 37 * row
        n = int(math.tau * r / 52)
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            if r > rim(a) - 16:
                continue
            x, y = r * math.cos(a), r * math.sin(a)
            eye = min(math.hypot(x - m * 530, y - 560) for m in (-1, 1))
            if eye < 40:
                dom = W.BLUE
            elif eye < 96:
                dom = HIDE
            elif eye < 205:
                dom = PAINT
            elif eye < 235:
                dom = W.BLUE
            else:
                dom = HIDE
            p, nn = on(x, y, 14 * math.sin(6 * a))
            w.part = "collar"
            w.plate(p, nn, W.unit(at(-math.sin(a), math.cos(a), 0)), (math.tau * r / n * 0.90, 9, 34), dom)
    k = 21
    for i in range(k):                                                     # small bones all round the edge
        a = -0.40 + (math.pi + 0.80) * (i + 0.5) / k
        r = rim(a) + 6
        p, nn = on(r * math.cos(a), r * math.sin(a), 10)
        o = at(math.cos(a), math.sin(a), 0.42)
        for q in range(3):
            w.part = "edge bone"
            w.plate(hold(p + W.unit(o) * (24 + 27 * q), 500, 1140), nn, W.unit(o), (104 - 34 * q, 26, 26), HORN)


def horns(w):
    for m in (-1, 1):
        P = [at(m * 330, 400, -330), at(m * 420, 520, 60), at(m * 560, 640, 400), at(m * 500, 860, 560)]
        R = W.resample(np.array([hold(p, 520, 1130) for p in B.bezier(P, 50)]), 40)
        b = B.Body(B.path(R), [(0, 104), (0.3, 80), (0.7, 48), (1, 10)], None)
        skin(w, b, len(R), 38, 20, lambda s, f, i, q: ("horn", W.BLUE if i % 5 == 4 else HORN))
        w.part = "brow"
        ball(w, at(m * 330, 380, -330), (X, Y, Z), (142, 120, 120), 70, (44, 20, 44), HIDE, keep=lambda d: d[2] > -0.3)
    P = [at(0, 440, 120), at(0, 560, 260), at(0, 720, 330)]                # and the short one
    R = W.resample(np.array(B.bezier(P, 20)), 38)
    b = B.Body(B.path(R), [(0, 92), (0.5, 58), (1, 12)], None)
    skin(w, b, len(R), 36, 20, lambda s, f, i, q: ("nose horn", W.BLUE if i % 4 == 3 else HORN))


def face(w):
    for m in (-1, 1):
        c = at(m * 540, 60, -190)
        w.part = "eye"
        ball(w, c, (X, Y, Z), (74, 74, 74), 56, (32, 18, 32), lambda q, d: W.BLUE if (d @ W.unit(at(m * 0.1, 0, 1))) > 0.72 else HORN)
        for k in range(3):
            w.part = "eyelid"
            w.ring(c + Z * (10 - 22 * k), W.unit(at(m * 0.2, 0.1, 1)), 104 + 26 * k, 30, 26, 32, HIDE if k != 1 else W.BLUE, face="axis")
        # a cheek, and the horn that everybody forgets
        for i in range(5):
            c2 = at(m * (560 + 62 * i), -230 - 44 * i, -190 - 26 * i)
            w.part = "cheek"
            w.ring(hold(c2, 480, 1120), W.unit(at(m * 0.8, -0.55, -0.1)), 104 - 20 * i, 42, 48, 24, HIDE if i < 3 else HORN)
        w.part = "cheek"
        w.rod([c2 + W.unit(at(m * 0.8, -0.55, -0.1)) * q for q in (34, 70, 104)], 30, 30, 34, HORN, taper=lambda t: 1 - 0.7 * t)
    # the beak, under the core, hooked
    for side in (-1, 1):
        for i in range(11):
            t = i / 10
            x0 = side * (430 * (1 - t) ** 0.7)
            for q in range(7):
                v = q / 6
                p = at(x0 * (1.12 - 0.25 * v), -360 - 330 * t ** 0.8 * (0.45 + 0.55 * v) - 90 * v, -60 + 420 * t - 60 * v)
                if np.linalg.norm(p) < 452:
                    continue
                n = W.unit(at(side * (1.1 - t), -0.25, 0.35 + 0.9 * t))
                w.part = "beak"
                w.plate(hold(p, 460, 1130), n, W.unit(at(-side * 0.9, -0.7 * t - 0.2, 0.7)), (56, 24, 56), W.BLUE if q == 6 else HORN)


def fern(w, root, d, L, droop):
    """Its dinner."""
    s = W.unit(np.cross(d, Z))
    P = [root, root + d * L * 0.5, root + d * L * 0.85 + droop * 0.5, root + d * L + droop]
    R = W.resample(np.array([hold(p, 520, 1125) for p in B.bezier(P, 40)]), 36)
    for i in range(1, len(R) - 1):
        z = W.unit(R[i + 1] - R[i - 1])
        t = i / len(R)
        w.part = "fern stem"
        w.plate(R[i], W.unit(np.cross(z, s)), z, (14, 14, 34), W.BLUE)
        for m in (-1, 1):
            e = W.unit(np.cross(z, W.unit(np.cross(z, s))) * m + z * 0.45)
            k = max(1, int(3.6 * math.sin(math.pi * (0.12 + 0.86 * t))))
            for q in range(k):
                w.part = "fern"
                w.plate(hold(R[i] + e * (32 + 42 * q), 500, 1138), W.unit(np.cross(z, s)), e, (27 - 5 * q, 22, 39), PAINT)


def ferns(w):
    fern(w, at(-150, -700, 420), W.unit(at(0.95, -0.10, 0.25)), 560, at(120, -160, 60))   # the one it is eating
    for x, y, z, d, L in ((-900, -560, -100, (0.35, 0.9, 0.3), 560), (900, -560, -80, (-0.35, 0.9, 0.3), 560), (-640, -860, 260, (0.0, 0.7, 0.6), 420), (560, -900, 240, (0.1, 0.7, 0.6), 420), (0, -1050, -200, (0.2, 0.7, -0.6), 420), (-300, -1000, -300, (-0.5, 0.8, -0.3), 460)):
        fern(w, at(x, y, z), W.unit(at(*d)), L, at(math.copysign(160, x), -90, 60))


def build(w):
    face(w)
    horns(w)
    collar(w)
    ferns(w)
    B.first(w, "eye", "nose horn", "horn", "eyelid", "brow", "cheek", "beak", "edge bone", "fern stem", "fern", "collar")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-560, 260, 1010).tolist(), "target": at(-240, 160, -200).tolist(), "fov": 105},
    "side": {"pos": at(1010, 60, 560).tolist(), "target": at(100, 60, -60).tolist(), "fov": 112},
    "under": {"pos": at(-760, -420, 780).tolist(), "target": at(0, -60, -100).tolist(), "fov": 110},
}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Magnolia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Triceratops", "Mass"), ("Dragonfly", "Time"), ("Beetle", "Charge"), ("Pterosaur", "Space"))]
HIVES = []
