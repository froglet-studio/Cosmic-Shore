"""A tapir and her calf by the water at night, with the core between them.

She is black at both ends and white in the middle. The calf has come out as something else.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tapir"
SEED = 1174
NAME = "The Small One Is a Melon"
DESCRIPTION = "She is a sensible sort of animal with half a trunk, and somebody has put a blanket on her. In the dark she looks like a large stone. The calf does not look like her at all. It has stripes and spots from end to end, exactly like a melon, and in six months it will all have worn off and nobody will be able to talk about it. Go in under the blanket, past the core, and along the calf from its nose to where a tail would be."
PARTS = {"nucleus": "Fourposter", "membrane": "Starbear", "cytoplasm": ("Campsite", "layers"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living tapir and her calf beside a forest pool",
    "today": "the young look like the old, only smaller",
    "needs": "a creature whose young are dressed as something else altogether",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FERN, NIGHT, MELON = W.TEAMS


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


def legs(w, L, hoof, tag):
    for pts, t in L:
        for (p, t0), (q, t1) in zip(zip(pts, t), zip(pts[1:], t[1:])):
            g = W.unit(q - p); D = np.linalg.norm(q - p); n = max(2, int(D / 36))
            s_ = W.unit(np.cross(g, Z)); f_ = np.cross(g, s_)
            for i in range(n):
                r = (t0 + (t1 - t0) * i / n) / 2
                m = max(5, int(math.tau * r / 46))
                for h in range(m):
                    a = h / m * math.tau
                    o = s_ * math.cos(a) + f_ * math.sin(a)
                    w.part = tag
                    w.plate(hold(p + g * (i + 0.5) * D / n + o * r, 480, 1130), o, g, (math.tau * r / m * 0.88, 14, D / n * 0.86), W.BLUE if (i + h) % 6 == 0 else hoof)
        e = pts[-1]
        for k in (-1, 0, 1):                                               # three toes
            w.part = tag + " toe"
            w.plate(hold(e - Y * 26 + X * k * 34 + Z * (34 - 14 * abs(k)), 480, 1130), Y, Z, (28, 40, 60), W.BLUE)


def mother(w):
    P = curve([at(-660, 330, -300), at(-440, 560, -380), at(-60, 640, -420), at(320, 610, -360), at(600, 480, -200), at(760, 280, 20)], 650, 960, 46)
    n = len(P)
    k = [(0, 130), (0.12, 235), (0.45, 268), (0.7, 235), (0.86, 170), (1, 135)]
    b = B.Body(B.path(P), k, [(s, r * 0.98) for s, r in k], back=Y)
    skin(w, b, n, 58, 13, lambda s, f, i, q: ("mother", W.BLUE if 0.14 < s < 0.62 else NIGHT))
    H = P[-1]; F = W.unit(at(-0.10, -0.62, 0.62)); V = W.unit(at(0.7, 0.4, 0.6) - F * (at(0.7, 0.4, 0.6) @ F)); S_ = np.cross(V, F)
    T = curve([H, H + F * 170, H + F * 310 - V * 10, H + F * 420 - V * 70, H + F * 460 - V * 170], 500, 1080, 34)
    t = [(0, 138), (0.35, 112), (0.65, 72), (1, 44)]
    skin(w, B.Body(B.path(T), t, t, back=V), len(T), 44, 20, lambda s, f, i, q: ("mother head", W.BLUE if s > 0.86 or (i % 5 == 4 and q % 2) else NIGHT))
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.45)
        w.part = "eye"
        w.plate(H + F * 150 + o * 136, o, F, (46, 24, 46), FERN)
        w.plate(H + F * 150 + o * 158, o, F, (20, 20, 20), W.BLUE)
        e = W.unit(V + S_ * m * 0.7 - F * 0.35)
        for r in range(4):
            wd = (62, 84, 74, 40)[r]
            for x in (-1, 1):
                w.part = "ear"
                w.plate(hold(H + F * 20 + S_ * m * 60 + V * 60 + e * (70 + 34 * r) + np.cross(e, F) * x * wd * 0.25, 480, 1134), F, e, (wd * 0.48, 20, 32), W.BLUE if r == 3 else NIGHT)
    legs(w, (((at(-600, 300, -200), at(-680, -40, -100), at(-760, -340, -160), at(-720, -690, -90)), (230, 150, 104, 96)),
             ((at(-520, 260, -520), at(-560, -60, -560), at(-640, -360, -600), at(-600, -700, -540)), (220, 150, 104, 96)),
             ((at(600, 280, -240), at(660, -60, -220), at(640, -380, -200), at(620, -720, -160)), (190, 136, 104, 96)),
             ((at(440, 260, -480), at(540, -80, -540), at(520, -400, -540), at(500, -740, -500)), (190, 136, 104, 96))), NIGHT, "leg")


def calf(w):
    P = curve([at(-430, -560, 500), at(-260, -500, 560), at(-20, -490, 590), at(210, -500, 570), at(360, -430, 540), at(430, -330, 500)], 640, 900, 32)
    n = len(P)
    k = [(0, 60), (0.14, 108), (0.45, 120), (0.72, 104), (0.88, 74), (1, 72)]
    b = B.Body(B.path(P), k, k, back=Y)

    def melon(s, f, i, q):
        row = round(abs(f) / 0.42)
        return ("calf", W.BLUE if row % 2 and (row > 1 or i % 4) else MELON)
    skin(w, b, n, 34, 26, melon)
    H = P[-1]; F = W.unit(at(-0.30, 0.55, -0.30)); F = W.unit(at(-0.55, 0.62, 0.10)); V = W.unit(at(0.5, 0.6, 0.5) - F * (at(0.5, 0.6, 0.5) @ F)); S_ = np.cross(V, F)
    w.part = "calf head"
    ball(w, H + F * 40, (S_, V, F), (78, 76, 104), 84, (30, 20, 30), lambda q, d: W.BLUE if d[2] > 0.72 or (q % 5 == 0) else MELON)
    w.part = "calf nose"
    w.rod([hold(H + F * (150 + 28 * j) - V * 5 * j * j, 484, 1100) for j in range(4)], 62, 52, 27, lambda j, *_: W.BLUE if j == 3 else MELON, normal=V, taper=lambda t: 1.1 - 0.4 * t)
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.35 + F * 0.2)
        w.part = "calf eye"
        w.plate(H + F * 66 + o * 92, o, F, (34, 22, 34), FERN)
        w.plate(H + F * 66 + o * 112, o, F, (15, 18, 15), W.BLUE)
        e = W.unit(V * 0.9 + S_ * m * 0.7 - F * 0.5)
        w.part = "calf ear"
        for r in range(3):
            w.plate(hold(H - F * 10 + e * (92 + 28 * r), 480, 1130), F, e, ((44, 52, 30)[r], 18, 27), W.BLUE if r == 2 else MELON)
    legs(w, (((at(-330, -600, 590), at(-380, -720, 610), at(-350, -850, 600)), (100, 70, 56)), ((at(-290, -610, 470), at(-300, -740, 450), at(-280, -900, 440)), (100, 70, 56)),
             ((at(250, -600, 640), at(290, -720, 650), at(270, -840, 660)), (86, 66, 56)), ((at(250, -610, 490), at(270, -740, 470), at(260, -900, 460)), (86, 66, 56))), MELON, "calf leg")


def bank(w):
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.70:
            continue
        p = d * (1072 + 22 * math.sin(q * 1.3))
        w.part = "bank"
        w.plate(p, -d, W.unit(np.cross(d, X)), (70, 12, 70), W.BLUE if q % 7 == 0 else FERN)
    for c, g in ((at(-930, -420, 260), at(0.4, 0.75, 0.3)), (at(930, -460, 260), at(-0.35, 0.8, 0.3)), (at(-820, 480, 420), at(0.55, 0.3, 0.5)), (at(180, 1000, 260), at(-0.5, -0.2, 0.75)), (at(330, -300, -960), at(0.1, 0.9, 0.3)), (at(-330, -260, -980), at(-0.2, 0.9, 0.3))):
        g0 = W.unit(g)
        for k in range(3):                                                 # fronds
            n0 = -W.unit(c); s0 = W.unit(np.cross(g0, n0))
            g = W.unit(g0 + s0 * 0.75 * (k - 1)); n_ = W.unit(n0 - g * (n0 @ g)); s_ = np.cross(g, n_)
            for r in range(9):
                q = c + g * 44 * r - Y * 3.0 * r * r
                if not 560 < np.linalg.norm(q) < 1125:
                    continue
                w.part = "stalk"
                w.plate(q, n_, g, (16, 16, 40), W.BLUE)
                for e in (-1, 1):
                    L = 120 * math.sin(math.pi * (r + 1.5) / 11)
                    w.part = "frond"
                    w.plate(hold(q + (s_ * e + g * 0.35) * (L / 2 + 12), 500, 1132), n_, W.unit(s_ * e + g * 0.35), (30, 13, L), FERN)


def build(w):
    mother(w)
    calf(w)
    bank(w)
    B.first(w, "eye", "calf eye", "calf nose", "calf ear", "ear", "calf head", "calf", "calf leg toe", "calf leg", "mother head", "leg toe", "leg", "mother", "stalk", "frond", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "calf": {"pos": at(-260, -300, 1020).tolist(), "target": at(60, -480, 500).tolist(), "fov": 100},
    "mother": {"pos": at(960, 320, 520).tolist(), "target": at(300, 300, -180).tolist(), "fov": 112},
    "back": {"pos": at(-900, 200, 460).tolist(), "target": at(0, -60, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Zebra", "Mass"), ("Firefly", "Charge"), ("TreeFrog", "Time"), ("Moth", "Space"))]
HIVES = []
