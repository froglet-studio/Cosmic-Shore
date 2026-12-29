"""A sea scorpion eight feet long, with the core between its claws.

The back pair of its legs are oars.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "eurypterid"
SEED = 1190
NAME = "It Was Bigger Than the Door"
DESCRIPTION = "This is what there was before there were sharks to worry about. It was longer than a man, it was made of plates, and it rowed. It had two eyes on the top of its head that looked up and two on the front that looked at you. Nobody has seen the whole of one, because the big ones only ever left a claw, and the claw was as long as your arm, and people looked at it for a while and then did the sum. Come in between the claws, past the core, and along its back to the spike."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Divingboat", "cytoplasm": ("Ordovician", "streams"), "sky": "Shafts"}
ORIGIN = {
    "maker": "a living sea scorpion in a warm shallow river",
    "today": "the biggest thing in the water is a fish",
    "needs": "a jointed creature big enough to be frightened of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUD, PLATE, CLAW = W.TEAMS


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


P = curve([at(0, -500, 520), at(0, -600, 330), at(0, -760, 40), at(0, -830, -260), at(0, -720, -580), at(0, -400, -850), at(0, 40, -960), at(0, 420, -920)], 640, 1010, 34)


def body(w):
    n = len(P); path = B.path(P)
    for i in range(n):
        s = i / (n - 1)
        g = W.unit(path(min(1, s + .01)) - path(max(0, s - .01))); up = W.unit(-W.unit(P[i])); up = W.unit(up - g * (up @ g)); s_ = np.cross(g, up)
        half = float(np.interp(s, [0, 0.06, 0.16, 0.34, 0.55, 0.72, 0.86, 1], [170, 250, 285, 330, 250, 130, 74, 16]))
        seg = i % 4
        m = max(3, int(half * 2 / 56))
        for q in range(m):
            f = (q + 0.5) / m * 2 - 1
            p = P[i] + s_ * f * half * (1.05 if seg == 3 else 1) + up * (92 * (1 - f * f) + (14 if seg == 0 else 0)) * (half / 330)
            w.part = "plate"
            w.plate(hold(p, 484, 1130), W.unit(up + s_ * f * 0.8), g, (half * 2 / m * 0.9, 36, 31), W.BLUE if seg == 3 else PLATE)
        if seg == 3 and 0.18 < s < 0.86:                                   # a spike on each corner
            for m_ in (-1, 1):
                w.part = "corner"
                e = W.unit(s_ * m_ + g * 0.7)
                for k in range(2):
                    w.plate(hold(P[i] + s_ * m_ * half * 1.04 + e * (22 + 30 * k), 484, 1132), up, e, (30 - 13 * k, 20, 30), PLATE)
    g = W.unit(P[-1] - P[-3])
    for j in range(5):
        w.part = "spike"
        w.plate(hold(P[-1] + g * (24 + 34 * j), 484, 1130), X, g, (44 - 7 * j, 34 - 5 * j, 33), W.BLUE if j == 4 else CLAW)


def head(w):
    H = P[0]
    for m in (-1, 1):
        o = W.unit(at(m * 0.34, 0.62, 0.70))                               # kidney shaped, one each side
        c = H + at(m * 118, 66, 34)
        u = W.unit(np.cross(o, X)); v = np.cross(o, u)
        for k in range(3):
            for q in range(9):
                a = (q / 8 * 1.25 - 0.62) * math.pi + (0 if m > 0 else math.pi)
                w.part = "eye"
                w.plate(hold(c + (v * -math.cos(a) + u * math.sin(a)) * (30 + 21 * k) + o * (30 - 7 * k), 484, 1130), o, u, (22, 26, 22), W.BLUE if k == 1 else MUD)
    for q in range(-5, 6):                                                 # the front edge
        w.part = "brow"
        w.plate(hold(H + X * q * 38 + Z * (70 - 2.6 * q * q) - Y * 14, 484, 1130), W.unit(Z + X * q * 0.12), X, (34, 34, 36), W.BLUE if q % 2 else PLATE)


def claws(w):
    for m in (-1, 1):
        A_ = curve([at(m * 110, -520, 600), at(m * 380, -520, 660), at(m * 660, -330, 560), at(m * 800, 20, 420), at(m * 720, 340, 340)], 560, 960, 38)
        k = [(0, 60), (0.3, 72), (0.32, 58), (0.62, 78), (0.64, 62), (1, 96)]
        skin(w, B.Body(B.path(A_), k, k, back=Z), len(A_), 46, 13, lambda s, f, i, q: ("arm", W.BLUE if i % 6 == 5 else CLAW))
        W0 = A_[-1]
        w.part = "wrist"
        ball(w, W0, (X, Y, Z), (112, 108, 104), 50, (46, 32, 46), CLAW)
        fixed = curve([W0, at(m * 700, 620, 280), at(m * 480, 860, 260), at(m * 190, 960, 280)], 560, 1050, 34)
        moving = curve([W0 - X * m * 50, at(m * 520, 460, 330), at(m * 330, 600, 350), at(m * 110, 690, 380)], 560, 1000, 34)
        for T, sg, tag in ((fixed, -1, "claw"), (moving, 1, "claw")):
            path = B.path(T)
            k = [(0, 76), (0.4, 64), (0.8, 36), (1, 14)]
            skin(w, B.Body(path, k, [(s, r * 0.7) for s, r in k], back=Z), len(T), 40, 13, lambda s, f, i, q: (tag, W.BLUE if i % 5 == 4 else CLAW))
            for j in range(3, len(T) - 2, 2):                              # teeth, long and short
                g = W.unit(T[j + 1] - T[j - 1]); o = W.unit(np.cross(g, Z)) * m * sg
                L = 3 if j % 4 == 3 else 1
                r = float(np.interp(j / len(T), [0, 0.4, 0.8, 1], [76, 64, 36, 14]))
                for e in range(L):
                    w.part = "tooth"
                    w.plate(hold(T[j] + o * (r + 20 + 27 * e), 484, 1132), Z, o, (26 - 7 * e, 24 - 5 * e, 26), W.BLUE)


def oars(w):
    for m in (-1, 1):
        for a, b_, c in ((at(m * 200, -640, 330), at(m * 470, -640, 480), at(m * 520, -900, 420)), (at(m * 240, -700, 180), at(m * 580, -640, 260), at(m * 660, -860, 180)), (at(m * 260, -760, 40), at(m * 620, -680, 50), at(m * 720, -820, -60))):
            Q = curve([a, b_, c], 600, 1100, 32)
            w.part = "leg"
            w.rod(list(Q), 40, 36, 30, lambda j, *_: W.BLUE if j % 5 == 4 else MUD, taper=lambda t: 1.3 - 0.8 * t)
        Q = curve([at(m * 270, -790, -120), at(m * 560, -560, -60), at(m * 740, -330, 20)], 640, 1000, 34)
        w.part = "leg"
        w.rod(list(Q), 66, 40, 32, lambda j, *_: W.BLUE if j % 4 == 3 else MUD)
        g = W.unit(at(m * 0.62, 0.74, 0.10)); n_ = W.unit(at(m * -0.55, 0.35, 0.75)); n_ = W.unit(n_ - g * (n_ @ g)); s_ = np.cross(g, n_)
        for i in range(10):
            wd = 250 * math.sin(math.pi * (i + 1.2) / 11.6) ** 0.6
            k_ = max(2, int(wd / 46))
            for q in range(k_):
                f = (q + 0.5) / k_ * 2 - 1
                p = Q[-1] + g * (20 + 40 * i) + s_ * f * wd / 2 - n_ * 20 * f * f
                if 484 < np.linalg.norm(p) < 1130:
                    w.part = "oar"
                    w.plate(p, n_, g, (wd / k_ * 0.9, 38, 36), W.BLUE if i == 9 or abs(f) < 0.12 else MUD)


def river(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.90:
            continue
        w.part = "mud"
        w.plate(d * (1132 + 8 * math.sin(9 * (d @ X) + 4 * (d @ Z))), -d, W.unit(np.cross(d, X)), (74, 18, 74), W.BLUE if q % 2 == 0 else MUD)


def build(w):
    head(w)
    claws(w)
    body(w)
    oars(w)
    river(w)
    B.first(w, "eye", "tooth", "claw", "wrist", "arm", "brow", "spike", "plate", "corner", "oar", "leg", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "claw": {"pos": at(-160, 480, 1000).tolist(), "target": at(200, 300, 320).tolist(), "fov": 108},
    "above": {"pos": at(0, 1000, -520).tolist(), "target": at(0, -300, -60).tolist(), "fov": 112},
    "side": {"pos": at(980, 420, -420).tolist(), "target": at(0, -100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Eurypterid", "Mass"), ("Triops", "Charge"), ("Trilobite", "Time"), ("Cephalaspis", "Space"))]
HIVES = []
