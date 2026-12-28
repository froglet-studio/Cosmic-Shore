"""A blue-footed booby showing somebody his feet, one at a time, with the core for a present.

He has already shown her the left one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "booby"
SEED = 1154
NAME = "He Would Like You to See His Feet"
DESCRIPTION = "They are very blue. He eats a great deal of fresh fish to keep them that way, and she knows it. So he lifts one up, slowly, and puts it down, and lifts up the other, and looks at the sky as if it were nothing to do with him. If that goes well he fetches her a present. It is a twig, as a rule, or a small stone. Today he has done rather better, and he is standing on it. Go in under the foot that is up, round the present, and out beneath a wing."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Toyshop", "cytoplasm": ("Quayside", "even"), "sky": "Spiral"}
ORIGIN = {
    "maker": "a living booby on an island of rock",
    "today": "a creature is admired for its feathers, or its voice",
    "needs": "a creature that is judged by its feet, and holds them up to be looked at",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FEET, WING, BIRD = W.TEAMS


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


def web(w, c, n_, d, L, close=False):
    """A foot: three long toes, and all of the blue between them."""
    d = W.unit(d); n_ = W.unit(n_ - d * (n_ @ d)); s_ = np.cross(d, n_)
    rows = 9
    for j in range(rows):
        t = (j + 0.6) / rows
        for q in range(-7, 8):
            a = q / 7 * 0.72
            if abs(q) * 0.9 > 1.2 + 7.5 * t:
                continue
            a = q / 7 * 0.72
            scallop = 1 - 0.10 * abs(math.sin(q / 7 * math.pi)) * t        # the edge dips between the toes
            g = d * math.cos(a) + s_ * math.sin(a)
            r = L * t * scallop
            toe = q in (-7, 0, 7) or (t < 0.3 and abs(q) < 2)
            p = c + g * r
            if close:                                                      # laid over the present
                k = np.linalg.norm(p); p = p / k * max(452.0, k * 0 + 452 + (16 if toe else 0))
                nn = W.unit(p); g = W.unit(g - nn * (g @ nn))
            else:
                p = p + n_ * ((16 if toe else 0) - 60 * t * t); nn = n_
            w.part = "toe" if toe else "web"
            w.plate(hold(p, 440, 1138), nn, g, (max(24, L * t * 0.103 * 0.86), 26 if toe else 18, L / rows * 0.86), W.BLUE if (toe and j % 3 == 2) else FEET)
    for q in (-7, 0, 7):
        a = q / 7 * 0.72; g = d * math.cos(a) + s_ * math.sin(a)
        p = c + g * L * 1.04 - n_ * (0 if close else 60)
        if close:
            p = W.unit(p) * 460
        w.part = "nail"
        w.plate(hold(p, 446, 1138), W.unit(p) if close else n_, g if not close else W.unit(g - W.unit(p) * (g @ W.unit(p))), (24, 30, 40), W.BLUE)


def bird(w):
    P = curve([at(0, 540, -90), at(0, 640, -60), at(0, 760, -20), at(10, 860, 50), at(30, 940, 110)], 530, 1000, 30)
    b = B.Body(B.path(P), [(0, 150), (0.3, 235), (0.6, 205), (0.85, 112), (1, 90)], [(0, 110), (0.3, 170), (0.6, 150), (0.85, 96), (1, 84)], back=-Z)
    skin(w, b, 14, 46, 34, lambda s, f, i, q: ("body", W.BLUE if (i % 4 == 3 or (abs(f) > 2.5 and i % 2)) else BIRD))
    h = at(48, 978, 160); F = W.unit(at(0.42, 0.44, 0.78)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (98, 92, 104), 80, (38, 32, 38), lambda q, d: W.BLUE if q % 4 == 0 else BIRD)
    w.part = "bill"
    w.rod([hold(h + F * (92 + 34 * j), 480, 1138) for j in range(7)], 62, 56, 33, lambda j, *_: W.BLUE if j == 2 else FEET, normal=V, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        c = h + S_ * m * 78 + V * 24 + F * 52; o = W.unit(S_ * m + V * 0.2 + F * 0.5)
        w.part = "eye"
        w.plate(hold(c + o * 12, 480, 1138), o, V, (60, 26, 60), WING)
        w.plate(hold(c + o * 34, 480, 1138), o, V, (24, 18, 24), W.BLUE)
        A = curve([at(m * 130, 800, -30), at(m * 340, 910, -70), at(m * 570, 880, -80), at(m * 740, 740, -60)], 600, 1000)
        w.part = "arm"
        w.rod(A, 104, 70, 40, lambda i, *_: W.BLUE if i % 4 == 3 else WING, normal=Z, taper=lambda t: 1.2 - 0.4 * t)
        n = len(A)
        for i in range(1, n, 2):                                           # wings, held out and turned over to show the edge
            t = i / (n - 1)
            for row, (ln, z, col) in enumerate(((3, 44, W.BLUE), (8 if t < 0.5 else 10, 0, WING))):
                a = -1.62 + 1.35 * t ** 1.6
                d = W.unit(at(m * math.cos(a), math.sin(a), -0.1))
                w.part = "covert" if row == 0 else "quill"
                Q = [A[i] + d * (50 + 42 * j) + Z * z for j in range(ln)]
                Q = [q for q in Q if np.linalg.norm(q) < 1130 and np.linalg.norm(q) > 480]
                if len(Q) > 1:
                    w.rod(Q, 70, 18, 42, lambda j, *_, col=col: (BIRD if row == 0 and j % 2 else W.BLUE) if row == 0 or j == 4 else col, normal=Z, taper=lambda t: 1.15 - 0.55 * t)
        for k in range(3):
            d = W.unit(at(m * (0.12 + 0.2 * k), 0.5, -1))                  # tail up
            w.part = "tail"
            w.rod([hold(at(m * 30, 560, -190) + d * 42 * j, 480, 1130) for j in range(8)], 46, 16, 41, lambda j, *_: W.BLUE if j == 5 else WING, normal=Y, taper=lambda t: 1.2 - 0.7 * t)
    L1 = curve([at(110, 580, 60), at(330, 610, 260), at(420, 520, 470), at(420, 440, 590)], 540, 1000)
    w.part = "leg"
    w.rod(L1, 66, 60, 38, lambda i, *_: W.BLUE if i % 4 == 3 else FEET, normal=X)
    web(w, at(420, 430, 640), W.unit(at(-0.25, 0.10, 1)), W.unit(at(0.30, -0.95, 0.06)), 540)
    w.part = "leg"
    w.rod([at(-100, 610 - 36 * j, 40 + 12 * j) for j in range(4)], 66, 60, 36, FEET, normal=X)
    web(w, at(-110, 440, 90), W.unit(at(-0.2, 0.9, 0.4)), W.unit(at(-0.25, -0.45, 0.9)), 400, close=True)


def rocks(w):
    for i in range(330):
        a = i * W.GOLDEN; r = 830 * math.sqrt((i + 0.5) / 330)
        x, z = r * math.cos(a), r * math.sin(a)
        y = -800 + 44 * math.sin(x * 0.011) * math.cos(z * 0.012) - 0.00010 * r * r + 90 * max(0.0, 1 - abs(r - 560) / 160)
        p = at(x, y, z)
        if np.linalg.norm(p) > 1120:
            continue
        w.part = "rock"
        w.plate(p, W.unit(Y + 0.6 * at(math.sin(i * 2.1), 0, math.cos(i * 3.3))), at(1, 0.1, 0.2), (76, 9, 76), W.BLUE if i % 5 == 0 else WING)
    for k in range(9):                                                     # presents from before: some twigs, some stones
        a = k / 9 * math.tau + 0.2
        c = at(600 * math.cos(a), -590, 600 * math.sin(a))
        if k % 2:
            w.part = "stone"
            ball(w, c, (X, Y, Z), (74, 54, 74), 26, (40, 20, 40), lambda q, d: W.BLUE if q % 4 == 0 else WING)
        else:
            d = W.unit(at(-math.sin(a), 0.16, math.cos(a)))
            w.part = "twig"
            w.rod([hold(c + d * 40 * (j - 4), 480, 1130) for j in range(9)], 30, 26, 38, lambda j, *_: W.BLUE if j % 4 == 3 else WING, normal=Y)
            w.rod([hold(c + d * 40 + (d * 0.6 + Y * 0.8) * 36 * j, 480, 1130) for j in range(1, 5)], 22, 20, 34, WING, normal=Z)


def build(w):
    bird(w)
    rocks(w)
    B.first(w, "eye", "nail", "toe", "bill", "leg", "web", "head", "body", "arm", "covert", "quill", "tail", "twig", "stone", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 900, 980).tolist(), "target": at(60, 800, 80).tolist(), "fov": 92},
    "under": {"pos": at(620, -460, 960).tolist(), "target": at(120, 200, 120).tolist(), "fov": 108},
    "back": {"pos": at(-520, 760, -840).tolist(), "target": at(0, 300, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockJasmine", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Flyingfish", "Charge"), ("Crab", "Time"), ("Tern", "Space"))]
HIVES = []
