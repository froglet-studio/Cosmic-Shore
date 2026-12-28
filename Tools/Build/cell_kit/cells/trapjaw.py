"""A trap-jaw ant with its jaws set wide open, and the core between them, nearly touching the hairs.

It is the fastest bite there is. It also works on the floor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "trapjaw"
SEED = 1321
NAME = "Mind the Two Little Hairs"
DESCRIPTION = "It walks about with its jaws locked open, flat out to the sides. There are two long hairs in the middle, and if anything brushes one of them the jaws shut. It takes about a tenth of a millisecond. You couldn't have seen it. It is a very good way to catch a springtail, and it is also a good way to leave. If something large comes along it puts its face to the floor and lets go, and goes up in the air backwards, over and over. It has no idea where it will come down. Nor has the something large."
SUBJECT = "A trap-jaw ant, Odontomachus, with its mandibles locked open and trigger hairs, about to snap on a springtail."
PARTS = {"nucleus": "Cannotreach", "membrane": "Antcity", "cytoplasm": ("Raceday", "even"), "sky": "Longgrass"}
ORIGIN = {
    "maker": "living trap-jaw ants, with something for them to shut on",
    "today": "a creature that throws itself out of trouble with its own mouth",
    "needs": "a trap with a trigger that anybody can brush",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAIR, EYE, ANT = W.TEAMS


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


def head(w):
    c = at(0, -760, 130)
    for d in W.fibonacci(430):                                             # wide at the top, with a waist, like a violin
        k = 1 + 0.30 * d[1]; p = c + X * d[0] * 270 * k + Y * d[1] * 215 + Z * d[2] * 165; n = W.unit(X * d[0] / 270 + Y * d[1] / 215 + Z * d[2] / 165); w.part = "head"
        if np.linalg.norm(p) < 1120:
            w.plate(hold(p, 474, 1130), n, W.unit(np.cross(n, X)), (37, 10, 37), W.BLUE if abs(d[0]) < 0.09 or (d[2] > 0.3 and abs(d[1] + 0.3 * abs(d[0])) < 0.10) else ANT)
    for m in (-1, 1):
        n = W.unit(at(m * 0.72, 0.10, 0.70)); p = c + at(m * 236, 60, 110); a = W.unit(np.cross(Y, n)); b = np.cross(n, a)
        for r in (0, 28, 56):
            k = max(1, int(math.tau * r / 26))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"
                w.plate(hold(p + n * (34 - 0.008 * r * r) + (a * math.cos(t) + b * math.sin(t)) * r, 474, 1140), W.unit(n + (a * math.cos(t) + b * math.sin(t)) * 0.012 * r), a, (24, 24, 24), W.BLUE if (q + r) % 5 == 0 else EYE)
        J = curve([at(m * 120, -600, 190), at(m * 330, -500, 210), at(m * 560, -300, 200), at(m * 690, -20, 180), at(m * 690, 270, 160), at(m * 590, 520, 140)], 520, 1080, 28); k = len(J)       # one jaw each side, all the way round
        w_ = [(0, 74), (0.3, 58), (0.8, 50), (1, 60)]
        skin(w, B.Body(B.path(J), w_, w_, back=Z), k, 31, 9, lambda s, f, i, q: ("jaw", W.BLUE if i % 8 == 0 else ANT))
        for i in range(6, k - 2, 2):
            g = W.unit(J[i + 1] - J[i - 1]); inn = W.unit(-(J[i] - Z * (J[i] @ Z))); w.part = "tooth"
            w.rod([hold(J[i] + inn * (62 + 22 * h), 446, 1100) for h in range(2)], 26, 22, 24, lambda h, *_: W.BLUE if h else EYE, taper=lambda t: 1.1 - 0.5 * t)
        for j, (L, a0) in enumerate(((7, 0.25), (6, 0.75), (4, 1.2))):      # three big ones on the end
            e = W.unit(at(-m * math.cos(a0), math.sin(a0), 0)); w.part = "tooth"
            w.rod([hold(J[-1] + e * (48 + 27 * h), 446, 1130) for h in range(L)], 48 - 6 * j, 34, 28, lambda h, *_, L=L: W.BLUE if h == L - 1 else EYE, taper=lambda t: 1.1 - 0.8 * t)
        T = curve([at(m * 58, -590, 250), at(m * 74, -470, 360), at(m * 86, -320, 420), at(m * 92, -200, 440)], 474, 1100, 26); w.part = "trigger"
        w.rod(T, 17, 17, 26, lambda i, *_: W.BLUE if i % 4 == 3 else HAIR)     # do not touch these
        A = curve([at(m * 170, -640, 250), at(m * 420, -720, 420), at(m * 700, -640, 380), at(m * 900, -420, 300), at(m * 1000, -240, 260)], 520, 1130, 28); w.part = "feeler"
        w.rod(A, 38, 38, 28, lambda i, *_: W.BLUE if i % 6 == 5 else HAIR)


def rest(w):
    P = curve([at(0, -700, -90), at(0, -760, -330), at(0, -690, -560), at(0, -560, -700)], 640, 1060, 28); n = len(P)
    W_ = [(0, 74), (0.28, 142), (0.55, 128), (0.80, 92), (1, 50)]; b = B.Body(B.path(P), W_, W_, back=Y)
    skin(w, b, n, 36, 8, lambda s, f, i, q: ("body", W.BLUE if (2 * i + 3 * q) % 12 == 0 else ANT))
    w.part = "tail"
    ball(w, at(0, -260, -880), (X, Y, Z), (196, 230, 150), 260, (38, 9, 38), lambda i, d: W.BLUE if abs((d[1] * 3) % 1) < 0.22 else ANT)
    for i in range(4):
        w.part = "waist"
        w.plate(hold(at(0, -545 + 22 * i, -735 - 15 * i), 474, 1120), Y, X, (60, 40, 60), W.BLUE if i == 2 else ANT)
    for m in (-1, 1):
        for K in (((m * 110, -760, -260), (m * 420, -560, -260), (m * 640, -640, -130), (m * 760, -800, 0)), ((m * 120, -740, -400), (m * 520, -450, -480), (m * 800, -480, -440), (m * 900, -640, -380)), ((m * 110, -680, -520), (m * 480, -300, -720), (m * 680, -280, -800), (m * 720, -520, -760))):
            L = curve([at(*p) for p in K], 520, 1130, 29)
            skin(w, B.Body(B.path(L), [(0, 40), (0.4, 38), (1, 20)], [(0, 40), (0.4, 38), (1, 20)], back=Y), len(L), 27, 6, lambda s, f, i, q: ("leg", W.BLUE if i % 8 == 7 else ANT))


def springtail(w):
    """What it is all for, half way out of the way."""
    o = at(120, 640, 360); f = W.unit(at(0.75, 0.5, 0.2)); u = W.unit(np.cross(np.cross(f, Y), f)); s = np.cross(u, f)
    w.part = "springtail"
    ball(w, o, (s, u, f), (66, 70, 110), 84, (29, 21, 29), lambda i, d: W.BLUE if int((d[2] + 1) * 5) % 3 == 0 else HAIR)
    ball(w, o + f * 146, (s, u, f), (52, 50, 48), 34, (26, 20, 26), lambda i, d: HAIR)
    for m in (-1, 1):
        w.part = "springtail"
        w.rod([hold(o + f * (180 + 22 * i) + s * m * (24 + 14 * i) + u * 16 * i, 474, 1140) for i in range(5)], 17, 17, 26, lambda i, *_: W.BLUE if i % 2 else HAIR)
        w.rod([hold(o - f * (90 + 25 * i) - u * (50 + 10 * i) + s * m * (10 + 13 * i), 474, 1140) for i in range(6)], 18, 17, 27, lambda i, *_: W.BLUE if i == 5 else HAIR)
        for j in range(3):
            w.rod([hold(o + f * (50 - 46 * j) + s * m * (56 + 15 * i) - u * (40 + 22 * i), 474, 1140) for i in range(3)], 16, 16, 25, HAIR)


def floor(w):
    for q in range(230):                                                   # the wood floor, all bits
        a = q * W.GOLDEN; r = 330 + 640 * ((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a); y = -930 + 0.00012 * r * r * 0.5; p = at(x, y, z); g = at(math.cos(q * 1.7), 0.1 * math.sin(q), math.sin(q * 1.7))
        if np.linalg.norm(p) < 1110:
            for h in range(-1, 2):
                w.part = "bits"
                w.plate(p + g * 36 * h, W.unit(Y + g * 0.1 + at(0.25 * math.sin(q * 3), 0, 0.25 * math.cos(q * 5))), g, (56 - 20 * abs(h), 30, 36), W.BLUE if h == 0 and q % 3 == 0 else HAIR if q % 2 else EYE)


def build(w):
    head(w)
    springtail(w)
    rest(w)
    floor(w)
    B.first(w, "eye", "trigger", "tooth", "jaw", "feeler", "head", "springtail", "waist", "body", "tail", "leg", "bits")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, -420, 1080).tolist(), "target": at(0, -640, 200).tolist(), "fov": 84},
    "line": {"pos": at(900, 460, 660).tolist(), "target": at(500, 300, 60).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 520, -940).tolist(), "target": at(0, -100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Odontomachus", "Mass"), ("Mayfly", "Time"), ("Beetle", "Charge"), ("Isopod", "Space"))]
HIVES = []
