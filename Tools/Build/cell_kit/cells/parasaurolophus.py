"""Parasaurolophus with its head up, calling, and the core in the middle of the sound.

The thing on its head is a trombone. It goes up and round and down again and there is only air in it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parasaurolophus"
SEED = 1163
NAME = "It Only Knows One Note"
DESCRIPTION = "The thing on the back of its head is a pipe as long as you are, doubled over, and all of it is nose. When it blows, everybody in the valley knows about it, and where it is, and that it is well. It only has the one note. Another one always answers. Fly in along the note, round the core, up the neck, and out by the end of the pipe."
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Museum", "cytoplasm": ("Pappus", "streams"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "a living crested dinosaur, calling at first light",
    "today": "a creature keeps its weapons on its head",
    "needs": "a creature that carries an instrument about and has learned one note",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NOTE, HIDE, CREST = W.TEAMS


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


F = W.unit(at(0.97, 0.10, 0.20))                                           # the way it is calling
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)
H = at(150, 700, 210)


def head(w):
    P = [H - F * 120, H, H + F * 130 - V * 24, H + F * 250 - V * 44, H + F * 345 - V * 40]
    b = B.Body(B.path([hold(p, 500, 1085) for p in P]), [(0, 92), (0.3, 112), (0.6, 78), (0.8, 88), (1, 104)], [(0, 100), (0.3, 118), (0.6, 72), (0.85, 42), (1, 26)], back=V)
    skin(w, b, 12, 42, 20, lambda s, f, i, q: ("bill", W.BLUE if i == 11 else CREST) if s > 0.7 else ("head", W.BLUE if i == 7 else HIDE))
    for k in range(7):                                                     # the lower half of the bill, dropped open
        for e in (-1, 0, 1):
            p = H + F * (90 + 38 * k) - V * (112 + 13 * k) + S_ * e * (38 + 4 * k)
            w.part = "jaw"
            w.plate(hold(p, 480, 1120), W.unit(-V + S_ * e * 0.4), F, (40, 20, 36), W.BLUE if k == 6 else HIDE)
    C = curve([H + F * 60 + V * 96, H - F * 70 + V * 185, H - F * 280 + V * 215, H - F * 500 + V * 150, H - F * 700 + V * 10, H - F * 830 - V * 160], 520, 1062, 38)
    k = [(0, 64), (0.2, 92), (0.8, 84), (1, 62)]
    skin(w, B.Body(B.path(C), k, [(0, 70), (0.2, 108), (0.8, 98), (1, 72)], back=V), len(C), 40, 20, lambda s, f, i, q: ("crest", W.BLUE if i % 5 == 4 else CREST))
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.2)
        w.part = "eye"
        w.plate(hold(H + o * 124 + V * 26 + F * 10, 480, 1130), o, V, (62, 26, 62), NOTE)
        w.plate(hold(H + o * 146 + V * 26 + F * 12, 480, 1130), o, V, (26, 20, 26), W.BLUE)


def beast(w):
    P = curve([H - F * 110 - V * 40, at(-230, 590, 40), at(-540, 400, -150), at(-640, 60, -400), at(-530, -240, -480), at(-250, -400, -590), at(120, -400, -660), at(470, -270, -690), at(790, -60, -560), at(1000, 160, -280), at(1040, 330, 0)], 600, 1060, 46)
    k = [(0, 88), (0.15, 92), (0.28, 130), (0.42, 235), (0.56, 262), (0.7, 180), (0.85, 88), (1, 30)]
    b = B.Body(B.path(P), k, [(s, r * 1.08) for s, r in k], back=Y)
    b.back = None
    skin(w, b, len(P), 58, 20, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 else CREST if (abs(f) < 0.5 and i % 3 == 0) else HIDE))
    for a, e, c, t, wd in ((at(-520, -400, -330), at(-660, -600, -170), at(-560, -820, -90), at(-470, -900, 30), 80),
                           (at(-330, -480, -430), at(-300, -680, -330), at(-200, -850, -230), at(-90, -890, -110), 80),
                           (at(330, -420, -480), at(560, -560, -260), at(470, -790, -330), at(560, -890, -110), 130),
                           (at(130, -520, -660), at(230, -740, -480), at(130, -900, -530), at(200, -945, -330), 130)):
        for p, q, r in ((a, e, wd), (e, c, wd * 0.7), (c, t, wd * 0.62)):
            L = np.linalg.norm(q - p); n = max(3, int(L / 40))
            w.part = "leg"
            w.rod([hold(p + (q - p) * j / n, 480, 1120) for j in range(n + 1)], r, r * 0.8, L / n * 0.92, lambda j, *_, n=n: W.BLUE if j == n - 1 else HIDE, normal=Z)


def note(w):
    """The one note: hoops of sound that start round the core and go away down the valley."""
    ax = W.unit(at(0.90, -0.24, 0.40))
    u = W.unit(np.cross(Y, ax)); v = np.cross(ax, u)
    for j in range(6):
        d = 60 + 150 * j; r = 476 + 46 * j
        n = int(math.tau * r / 62)
        for i in range(n):
            a = i / n * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            p = ax * d + o * r
            if not 476 < np.linalg.norm(p) < 1125:
                continue
            w.part = "note"
            w.plate(p, W.unit(o - ax * 0.35), v * math.cos(a) - u * math.sin(a), (50 - 6 * j, 34 - 3 * j, math.tau * r / n * 0.86), W.BLUE if i % 9 == 0 else NOTE)


def valley(w):
    for q, d in enumerate(W.fibonacci(1500)):
        y = d @ Y
        if y > -0.80:
            continue
        p = d * (1050 + 22 * math.sin(q * 1.7))
        w.part = "ground"
        w.plate(p, -d, W.unit(np.cross(d, X)), (80, 24, 80), W.BLUE if q % 7 == 0 else NOTE)


def build(w):
    head(w)
    beast(w)
    note(w)
    valley(w)
    B.first(w, "eye", "crest", "bill", "jaw", "head", "leg", "body", "note", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(620, 420, 900).tolist(), "target": at(0, 720, 20).tolist(), "fov": 100},
    "neck": {"pos": at(-1040, 240, 420).tolist(), "target": at(-60, 180, -60).tolist(), "fov": 112},
    "over": {"pos": at(120, 900, -640).tolist(), "target": at(-60, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Triceratops", "Mass"), ("Dragonfly", "Charge"), ("Pterosaur", "Time"), ("Archaeopteryx", "Space"))]
HIVES = []
