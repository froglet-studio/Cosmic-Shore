"""A false scorpion getting a lift on a beetle, with its claws round the core so as not to fall off.

It has no sting and no car.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "falsescorpion"
SEED = 1336
NAME = "It Is Only Going As Far As the Next Tree"
DESCRIPTION = "It's about as big as a full stop, it has a scorpion's claws and nothing whatever at the back, and it lives in rotten logs. The trouble with a rotten log is that sooner or later there's no log. It can't fly, and the next one is a quarter of a mile away. So it waits for a beetle. When one comes by it takes hold with one claw, and gets in under the wings, and off they go. There may be six of them in there, all strangers, all not speaking. The beetle gets out at the next dead tree because that is what it wanted anyway. They get off. Nobody says thank you."
SUBJECT = "A pseudoscorpion hitching a ride on a harlequin beetle, phoresy."
PARTS = {"nucleus": "Grindstone", "membrane": "Beetles", "cytoplasm": ("Understorey", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "living false scorpions and a beetle that is going somewhere",
    "today": "a creature that travels by holding on to another one",
    "needs": "a lift, for whoever is small enough",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINGCASE, LEG, CLAW = W.TEAMS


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


def rider(w):
    P = curve([at(0, -500, 210), at(0, -590, 230), at(0, -720, 220), at(0, -860, 180), at(0, -960, 110)], 560, 1090, 29); n = len(P)
    W_ = [(0, 74), (0.22, 126), (0.30, 118), (0.62, 208), (0.88, 176), (1, 96)]
    b = B.Body(B.path(P), W_, [(s, 0.46 * v) for s, v in W_], back=Z)
    skin(w, b, n, 36, 24, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 0 or (abs(f) < 0.10 and s > 0.3) else LEG))
    for m in (-1, 1):
        for i in range(3):
            w.part = "eye"
            w.plate(hold(at(m * (92 + 4 * i), -540 - 30 * i, 262), 474, 1130), W.unit(at(m, 0.2, 1)), Y, (27, 24, 25), WINGCASE if i < 2 else W.BLUE)
        A = curve([at(m * 70, -520, 230), at(m * 260, -640, 330), at(m * 520, -640, 330), at(m * 700, -430, 280), at(m * 760, -190, 230)], 520, 1090, 28); k = len(A)       # an arm as long as itself
        skin(w, B.Body(B.path(A), [(0, 40), (0.30, 74), (0.42, 46), (0.75, 84), (1, 50)], [(0, 40), (0.30, 74), (0.42, 46), (0.75, 84), (1, 50)], back=Z), k, 31, 8, lambda s, f, i, q: ("arm", W.BLUE if i % 6 == 0 or 0.38 < s < 0.45 else CLAW))
        H = curve([at(m * 760, -190, 230), at(m * 800, 10, 210), at(m * 770, 190, 190)], 560, 1090, 28); h = len(H)
        skin(w, B.Body(B.path(H), [(0, 62), (0.5, 142), (1, 104)], [(0, 58), (0.5, 122), (1, 92)], back=Z), h, 33, 8, lambda s, f, i, q: ("hand", W.BLUE if i % 5 == 0 else CLAW))
        for K, r in (([at(m * 830, 200, 180), at(m * 800, 400, 160), at(m * 640, 590, 140), at(m * 420, 690, 120)], 50), ([at(m * 660, 190, 180), at(m * 610, 330, 170), at(m * 510, 450, 150), at(m * 370, 520, 130)], 38)):
            F = curve(K, 500, 1090, 27); w.part = "finger"
            w.rod(F, r * 1.5, r * 1.4, 27, lambda i, *_: W.BLUE if i % 6 == 5 else CLAW, taper=lambda t: 1.15 - 0.75 * t)
        for i in range(11):                                                # long hairs on its hands, to hear with
            q0 = at(m * (890 - 6 * i), -60 + 36 * i, 210); e = W.unit(at(m, 0.25 * math.sin(i * 1.3), 0.35 * math.cos(i * 2.1))); w.part = "hair"
            w.rod([hold(q0 + e * (18 + 26 * j), 520, 1145) for j in range(5)], 13, 13, 26, W.BLUE)
        for j in range(4):
            q0 = b.at(0.24 + 0.10 * j, m * 1.45, 4); a = -0.05 - 0.42 * j; L = curve([q0, q0 + at(m * 130, 60 * math.sin(a) + 20, 100), q0 + at(m * 290, 210 * math.sin(a), 70), q0 + at(m * 380, 300 * math.sin(a) - 20, -60)], 520, 1115, 27); w.part = "leg"
            w.rod(L, 34, 32, 27, lambda i, *_: W.BLUE if i % 5 == 4 else LEG, taper=lambda t: 1.35 - 0.7 * t)


def beetle(w):
    """What it is sitting on, which has somewhere to be."""
    for m in (-1, 1):
        for i in range(17):                                                # two wing cases, up, with grooves in them
            for j in range(12):
                u = 0.10 + 1.42 * i / 16; v = 0.06 + 1.25 * j / 11
                p = at(m * (120 + 860 * math.sin(v) * math.sin(u) ** 0.6), -700 + 1300 * (1 - math.cos(u)) * 0.72, -560 * math.cos(v) - 220 + 180 * math.sin(u)); r = np.linalg.norm(p); w.part = "wingcase"
                if r > 1105:
                    p = p * 1105 / r
                if np.linalg.norm(p) > 620:
                    w.plate(p, W.unit(at(-m * math.sin(v), -0.2, math.cos(v))), W.unit(at(0, 1, 0.3)), (56, 16, 62), W.BLUE if j % 3 == 2 else WINGCASE)
        for j in range(9):                                                 # and the real ones, going
            a = 0.62 - 0.12 * j; e = W.unit(at(m * math.cos(a), math.sin(a), 0.12)); w.part = "wing"
            w.rod([hold(at(m * 420, -780 + 20 * j, -200) + e * (20 + 33 * i), 560, 1140) for i in range(15)], 26, 16, 33, lambda i, *_, j=j: W.BLUE if i % 4 == 3 or j % 3 == 0 else LEG, normal=Z)
    for q in range(5):                                                     # the others, not speaking
        x = (q - 2) * 210; y = 700 - 0.0008 * x * x; c = at(x, y, -330); w.part = "other"
        ball(w, c, (X, Y, Z), (44, 62, 30), 18, (27, 20, 27), lambda i, d: W.BLUE if i % 4 == 0 else CLAW)
        for m in (-1, 1):
            w.rod([hold(c + at(m * (40 + 20 * i), 40 + 24 * i - 2 * i * i, 16), 474, 1130) for i in range(5)], 24, 22, 26, lambda i, *_: LEG if i > 2 else CLAW)


def build(w):
    rider(w)
    beetle(w)
    B.first(w, "eye", "finger", "hand", "arm", "body", "leg", "other", "hair", "wingcase", "wing")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, -460, 1100).tolist(), "target": at(0, -640, 220).tolist(), "fov": 84},
    "line": {"pos": at(900, 460, 700).tolist(), "target": at(640, 300, 150).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Earwig", "Charge"), ("Isopod", "Space"))]
HIVES = []
