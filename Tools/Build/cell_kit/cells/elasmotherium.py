"""An elasmotherium with its head down in the snow, and its horn going up over the core.

It was a rhinoceros. It is the best explanation anybody has for the unicorn.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elasmotherium"
SEED = 1180
NAME = "The Rest Is Exaggeration"
DESCRIPTION = "There were such things as unicorns, and this is one. It ate grass. It weighed as much as an elephant, it had a hump, and it needed a haircut, and right in the middle of its forehead was a horn as long as a man. People saw it, and told other people, who told other people, and somewhere along the way it lost a good deal of weight. Go in under the hair, past the core, over the nose, and up the horn to the very end."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Bison", "cytoplasm": ("Rightofway", "layers"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living elasmotherium in winter grass",
    "today": "a story starts with nothing",
    "needs": "a creature that a story could have started from",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, COAT, HORN = W.TEAMS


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


P = curve([at(-690, 120, -160), at(-560, 440, -260), at(-200, 640, -340), at(140, 760, -260), at(430, 650, -60), at(640, 400, 170), at(740, 120, 370)], 620, 1000, 42)


def body(w):
    n = len(P)
    k = [(0, 150), (0.12, 240), (0.45, 285), (0.62, 300), (0.85, 220), (1, 170)]
    b = B.Body(B.path(P), k, k, back=Y)
    skin(w, b, n, 58, 9, lambda s, f, i, q: ("coat", W.BLUE if (i * 2 + q) % 9 == 0 else COAT))
    for i in range(0, n, 1):                                               # the coat, down to its knees
        s = (i + 0.5) / n
        for f in (-1.75, 1.75):
            r = b.at(s, f, 6); o = b.out(s, f)
            L = 5 + (i * 5) % 4
            T = [hold(r + o * (10 + 5 * j) - Y * 38 * j, 500, 1125) for j in range(L)]
            w.part = "fringe"
            w.rod(T, 36, 16, 36, lambda j, *_, L=L, i=i: W.BLUE if j == L - 1 or i % 2 else COAT, normal=o, taper=lambda t: 1.1 - 0.5 * t)
    for pts, t in (((at(-610, 60, -40), at(-650, -300, 60), at(-600, -720, 100)), (200, 140, 118)), ((at(-500, 60, -420), at(-540, -330, -440), at(-500, -780, -400)), (200, 140, 118)),
                   ((at(480, 330, 60), at(540, -260, 20), at(500, -760, 20)), (200, 140, 118)), ((at(330, 300, -420), at(400, -320, -470), at(380, -800, -430)), (200, 140, 118))):
        Q = B.path(list(pts)); k = [(0, t[0] / 2 + 20), (0.5, t[1] / 2 + 10), (1, t[2] / 2 + 12)]
        D = sum(np.linalg.norm(b_ - a_) for a_, b_ in zip(pts, pts[1:]))
        skin(w, B.Body(Q, k, k, back=Z), int(D / 44), 50, 9, lambda s, f, i, q: ("leg", W.BLUE if i % 5 == 4 else COAT))
        for k_ in (-1, 0, 1):
            w.part = "toe"
            w.plate(hold(pts[-1] - Y * 34 + X * 44 * k_ + Z * 36, 480, 1130), Y, Z, (36, 44, 66), HORN)


H = P[-1]
F = W.unit(at(-0.10, -0.88, 0.46))                                         # its nose goes down
V = W.unit(at(-0.45, 0.45, 0.80) - F * (at(-0.45, 0.45, 0.80) @ F)); S_ = np.cross(V, F)


def head(w):
    T = curve([H - F * 40, H + F * 150 + V * 10, H + F * 330, H + F * 480 - V * 16], 500, 1090, 36)
    k = [(0, 172), (0.3, 168), (0.65, 122), (0.85, 116), (1, 88)]
    b = B.Body(B.path(T), k, k, back=V)
    skin(w, b, len(T), 48, 16, lambda s, f, i, q: ("head", W.BLUE if i % 4 == 3 else COAT))
    c = T[-1]
    w.part = "lip"
    for q in range(12):
        a = q / 12 * math.tau
        w.plate(hold(c + F * 12 + (S_ * math.cos(a) + V * math.sin(a)) * 56, 480, 1130), F, S_ * -math.sin(a) + V * math.cos(a), (40, 28, 40), SNOW)
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.75)
        w.part = "eye"
        w.plate(hold(H + F * 235 + o * 186, 480, 1130), o, F, (84, 30, 84), SNOW)
        w.plate(hold(H + F * 235 + o * 216, 480, 1134), o, F, (38, 26, 38), W.BLUE)
        e = W.unit(-F * 0.8 + S_ * m * 0.8 + V * 0.1)
        for r in range(5):
            w.part = "ear"
            w.plate(hold(H - F * 30 + S_ * m * 130 + V * 50 + e * (40 + 32 * r), 480, 1134), V, e, ((50, 76, 80, 58, 28)[r], 20, 31), W.BLUE if r == 4 else COAT)


def horn(w):
    R = H + F * 90 + V * 150
    Q = curve([R, R + V * 150 + Y * 60, at(440, 440, 660), at(180, 720, 600), at(-140, 910, 440), at(-430, 960, 260)], 520, 1085, 34)
    n = len(Q)
    k = [(0, 126), (0.08, 108), (0.3, 84), (0.7, 52), (1, 16)]
    skin(w, B.Body(B.path(Q), k, k, back=Y), n, 40, 46, lambda s, f, i, q: ("horn", W.BLUE if i % 4 == 3 else HORN))
    w.part = "horn tip"
    g = W.unit(Q[-1] - Q[-3])
    for j in range(2):
        w.plate(hold(Q[-1] + g * (20 + 36 * j), 480, 1134), np.cross(g, X), g, (30 - 12 * j, 26 - 10 * j, 34), HORN)


def snow(w):
    for q, d in enumerate(W.fibonacci(1900)):
        if d @ Y > -0.70:
            continue
        w.part = "snow"
        w.plate(d * (1090 + 24 * math.sin(5 * (d @ X) + 3) * math.cos(4 * (d @ Z))), -d, W.unit(np.cross(d, X)), (70, 24, 70), W.BLUE if q % 7 == 0 else SNOW)
    for q in range(26):                                                    # grass coming through
        a = q * W.GOLDEN; r = 0.20 + 0.52 * ((q * 0.7549) % 1)
        c = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r) * 1060
        for k in range(5):
            b_ = k * 1.257 + q; o = at(math.cos(b_), 0, math.sin(b_))
            w.part = "grass"
            w.rod([hold(c + o * (12 + 5 * j * j) + Y * 36 * j, 500, 1110) for j in range(5)], 16, 14, 34, lambda j, *_: W.BLUE if j == 4 else SNOW, normal=np.cross(Y, o))


def build(w):
    horn(w)
    head(w)
    body(w)
    snow(w)
    B.first(w, "eye", "lip", "ear", "horn tip", "horn", "head", "toe", "fringe", "leg", "coat", "grass", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, -260, 1090).tolist(), "target": at(640, -60, 480).tolist(), "fov": 104},
    "horn": {"pos": at(-560, 480, 920).tolist(), "target": at(300, 420, 400).tolist(), "fov": 108},
    "side": {"pos": at(-1040, -120, 420).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MuskOx", "Mass"), ("Waxwing", "Charge"), ("Hare", "Time"), ("Wolf", "Space"))]
HIVES = []
