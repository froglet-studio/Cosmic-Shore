"""A pachycephalosaur with its head down, running, and the core for the top of its head.

The bone up there is as thick as your arm is long. The brain is the size of a pear.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pachycephalosaur"
SEED = 1153
NAME = "It Does Its Thinking With the Outside"
DESCRIPTION = "The top of its head is solid bone, and round, and polished, and it is by a long way the biggest thing about it. Behind that there is a small room with a brain in it. When there is something to be decided, it goes back a few steps, puts its head down, and runs at it. This has always worked. It has decided something about you. The core is the thick part. Get out of the way to one side, go round behind the frill of knobs, along its back, and down through the dust."
PARTS = {"nucleus": "Dinohall", "membrane": "Racecourse", "cytoplasm": ("Raceday", "streams"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "a living pachycephalosaur in fern country",
    "today": "a head is a box to keep the thinking in",
    "needs": "a creature that has put nearly all of its head on the outside, and settles things with it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FERN, HIDE, KNOB = W.TEAMS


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


def skull(w):
    P = [at(0, -440, -180), at(0, -520, 80), at(0, -600, 340), at(0, -680, 560), at(0, -710, 680)]
    b = B.Body(B.path(curve(P, 460, 1010)), [(0, 300), (0.25, 390), (0.5, 270), (0.8, 160), (1, 135)], [(0, 130), (0.3, 190), (0.6, 170), (1, 90)], back=Y)
    skin(w, b, 21, 56, 16, lambda s, f, i, q: ("face", W.BLUE if i % 5 == 4 else HIDE))
    e = b.path(1); F = W.unit(at(0, -0.1, 1))
    for j in range(3):                                                     # a small beak
        for q in range(-2, 3):
            w.part = "beak"
            w.plate(hold(e + at(q * 50 * (1 - 0.2 * j), 16 - 26 * j, 24 + 34 * j - 9 * q * q), 480, 1136), W.unit(at(q * 0.3, 0.6, 0.8)), W.unit(at(0, -0.6, 0.6)), (46, 26, 40), KNOB)
    for r, y0, z0, n, sz in ((470, -120, 1.0, 26, 74), (585, -170, 0.9, 24, 92)):   # the shelf: two rows of knobs, right round the back
        for i in range(n):
            a = -0.62 + (math.pi + 1.24) * (i + 0.5) / n                   # open at the front
            d = at(math.cos(a), 0, -math.sin(a))
            y = y0 + 190 * max(0.0, math.sin(a))
            p = d * r + Y * y
            o = W.unit(d + Y * 0.25)
            w.part = "knob"
            g = W.unit(np.cross(o, Y))
            for j in range(3):
                k = (1, 0.74, 0.40)[j]
                w.plate(hold(p + o * (10 + 30 * j), 474, 1130), o, g, (sz * k, 28, sz * k), W.BLUE if j == 1 else KNOB)
            w.part = "shelf"
            w.plate(hold(p - Y * 74, 474, 1130), W.unit(d - Y * 0.5), g, (72, 22, math.tau * r / 40 * 0.8), HIDE)
    for m in (-1, 1):
        c = at(m * 390, -330, 400); o = W.unit(at(m * 0.42, 0.34, 0.84)); u = W.unit(Y - o * (Y @ o)); v = np.cross(u, o)
        for r, dom, up, n in ((138, W.BLUE, 14, 18), (92, KNOB, 34, 12)):
            for k in range(n):
                a = k / n * math.tau
                w.part = "eye"
                w.plate(hold(c + o * up + (v * math.cos(a) + u * math.sin(a)) * r, 480, 1138), o, W.unit(u * math.cos(a) - v * math.sin(a)), (34, 26, math.tau * r / n * 0.84), dom)
        w.plate(hold(c + o * 46, 480, 1138), o, u, (110, 30, 110), KNOB)
        w.plate(hold(c + o * 72, 480, 1138), o, u, (30, 20, 86), W.BLUE)
        w.part = "brow"                                                    # it has made up its mind
        w.rod([hold(c + o * 60 + u * (176 - 30 * j) + v * m * (150 - 66 * j) * 1.0, 480, 1138) for j in range(6)], 70, 44, 60, lambda j, *_: W.BLUE if j == 2 else HIDE, normal=o)
        for k, (x, y, z) in enumerate(((110, -470, 500), (70, -540, 640))):
            w.part = "spike"
            d = W.unit(at(m * 0.4, 0.8, 0.45))
            w.rod([hold(at(m * x, y, z) + d * (16 + 28 * j), 480, 1136) for j in range(4)], 46, 40, 28, lambda j, *_: W.BLUE if j == 1 else KNOB, normal=Z, taper=lambda t: 1.2 - 0.9 * t)
        w.part = "nostril"
        w.plate(hold(at(m * 74, -618, 694), 480, 1138), W.unit(at(m * 0.4, 0.5, 0.8)), Y, (44, 28, 34), W.BLUE)


def body(w):
    P = curve([at(0, -430, -300), at(0, -240, -560), at(0, -130, -790), at(30, 60, -930), at(170, 380, -930), at(420, 660, -720), at(620, 760, -440)], 520, 1060)
    b = B.Body(B.path(P), [(0, 190), (0.2, 310), (0.4, 260), (0.6, 120), (1, 26)], [(0, 170), (0.2, 260), (0.4, 230), (0.6, 110), (1, 24)], back=Y)
    skin(w, b, len(P), 54, 11, lambda s, f, i, q: ("body", KNOB if (i % 6 in (0, 1) and abs(f) < 1.9) else W.BLUE if i % 6 == 2 else HIDE))
    for m, fwd in ((-1, 1), (1, -1)):                                      # running
        R = curve([at(m * 240, -330, -700), at(m * 380, -500, -560 + 200 * fwd), at(m * 400, -640, -640 + 60 * fwd), at(m * 390, -840, -480 + 250 * fwd)], 640, 1070)
        k = [(0, 140), (0.4, 90), (0.75, 56), (1, 60)]
        skin(w, B.Body(B.path(R), k, k, back=Z), len(R), 46, 12, lambda s, f, i, q: ("leg", W.BLUE if i % 5 == 4 else HIDE))
        for t in range(3):
            w.part = "toe"
            w.rod([hold(R[-1] + at((t - 1) * (24 + 16 * j), -14, 26 + 34 * j), 480, 1130) for j in range(5)], 42, 34, 34, lambda j, *_: KNOB if j > 2 else HIDE, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def ferns(w):
    for i in range(300):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 300)
        p = at(r * math.cos(a), -870 + 18 * math.sin(i * 1.9), r * math.sin(a))
        w.part = "earth"
        w.plate(p, W.unit(Y + 0.2 * at(math.sin(i), 0, math.cos(i))), Z, (62, 24, 62), W.BLUE if i % 6 == 0 else FERN)
    for k in range(12):                                                    # flattened on both sides of where it came through
        m = 1 if k % 2 else -1
        x, z = m * (640 + 60 * ((k * 0.618) % 1)), -520 + 190 * (k // 2)
        for f in range(4):
            g = W.unit(at(m * (0.7 + 0.2 * f), 1.0 - 0.18 * f, 0.7 * math.sin(k * 2.0 + f * 1.7)))
            Q = [hold(at(x, -720, z) + g * 52 * j - Y * 5.0 * j * j, 640, 1110) for j in range(9)]
            for j in range(1, 9):
                t = W.unit(Q[j] - Q[j - 1]); sd = W.unit(np.cross(t, Y))
                w.part = "frond"
                L = 78 * math.sin(math.pi * (j + 1.4) / 11)
                for e in (-1, 1):
                    w.plate(hold(Q[j] + sd * e * (L / 2 + 14), 480, 1134), W.unit(np.cross(sd, t)), sd, (24, 12, L), FERN)
                w.part = "stem"
                w.plate(Q[j], W.unit(np.cross(sd, t)), t, (14, 16, 44), W.BLUE)
    for i in range(80):                                                    # dust
        t = ((i * 0.7549) % 1); a = i * W.GOLDEN
        c = at(math.cos(a) * (240 + 330 * t), -760 + 420 * t * abs(math.sin(i * 1.3)), -760 + 260 * math.sin(a))
        w.part = "dust"
        w.plate(hold(c, 560, 1110), W.unit(at(math.sin(i), math.cos(i * 2), math.sin(i * 3))), X, (40 + 26 * t, 16, 40 + 26 * t), W.BLUE if i % 3 else FERN)


def build(w):
    skull(w)
    body(w)
    ferns(w)
    B.first(w, "eye", "nostril", "beak", "brow", "spike", "knob", "toe", "face", "shelf", "leg", "body", "stem", "frond", "dust", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, -40, 0).tolist(), "fov": 120},
    "charge": {"pos": at(540, -260, 1020).tolist(), "target": at(0, -300, 100).tolist(), "fov": 104},
    "over": {"pos": at(-700, 820, 360).tolist(), "target": at(0, -60, -200).tolist(), "fov": 112},
    "behind": {"pos": at(760, 300, -820).tolist(), "target": at(0, -160, -200).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Triceratops", "Mass"), ("Dragonfly", "Charge"), ("Beetle", "Time"), ("Ankylosaur", "Space"))]
HIVES = []
