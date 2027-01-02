"""A mountain weta frozen solid round the core, until spring.

It does this every night in winter. In the morning it goes on with what it was doing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "weta"
SEED = 1236
NAME = "Back in the Spring"
DESCRIPTION = "It is a cricket about the size of a mouse, and it lives under a stone near the top of a mountain where the nights are ten below. It does not hibernate, and it does not go anywhere warm. It just freezes. Its blood goes to ice and its heart stops, and it stands there with one foot up like something in a museum. Then the sun gets round to the stone, and it puts the foot down. Come in between the feelers, over its back, down past the big spiny knees, and in under it where the core is keeping one small part of it warm."
PARTS = {"nucleus": "Skijumper", "membrane": "Iceage", "cytoplasm": ("Thaw", "even"), "sky": "Backwards"}
ORIGIN = {
    "maker": "a living weta under a stone on a mountain",
    "today": "a creature that freezes has died",
    "needs": "a creature that freezes and has not",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, LEG, SHELL = W.TEAMS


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


def body(w):
    """Seen from the front and a little above, holding the core under its chest with all six."""
    P = curve([at(0, -60, -1000), at(0, 330, -860), at(0, 640, -560), at(0, 740, -160), at(0, 690, 190), at(0, 610, 420)], 560, 1080, 36)
    r = [(0, 60), (0.25, 190), (0.6, 238), (0.8, 226), (1, 190)]; h = [(0, 44), (0.25, 130), (0.6, 160), (0.8, 158), (1, 140)]
    # the plates of its back: each one a band with a pale edge
    skin(w, B.Body(B.path(P), r, h, back=Y), len(P), 42, 24, lambda s, f, i, q: ("back", W.BLUE if i % 4 == 3 else SHELL) if abs(f) <= 2.3 else None)
    c = at(0, 500, 560); f = W.unit(at(0, -0.42, 1)); u = W.unit(at(0, 1, 0) - f * (at(0, 1, 0) @ f)); s = np.cross(u, f)
    w.part = "head"
    ball(w, c, (s, u, f), (182, 206, 128), 330, (37, 22, 37), lambda q, d: W.BLUE if abs(d[0]) < 0.10 and d[1] > 0.1 else SHELL, keep=lambda d: d[2] > -0.35)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + u * 0.35 + f * 0.62); e = c + s * m * 138 + u * 74 + f * 84; a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        w.plate(hold(e + n_ * 22, 470, 1130), n_, b_, (52, 32, 70), W.BLUE)
        for q in range(12):
            t = q / 12 * math.tau; g = a_ * math.cos(t) * 0.8 + b_ * math.sin(t)
            w.plate(hold(e + n_ * 14 + g * 58, 470, 1130), n_, W.unit(g), (31, 36, 26), ICE)
        for j in range(4):
            w.part = "jaw"
            w.plate(hold(c + s * m * (92 - 16 * j) - u * (150 + 34 * j) + f * (66 + 8 * j), 470, 1130), W.unit(f + s * m * 0.4), W.unit(u + s * m * 0.35), (74 - 12 * j, 30, 32), W.BLUE if j == 3 else LEG)
        T = curve([c + s * m * 60 + u * 130 + f * 110, at(m * 210, 830, 720), at(m * 560, 860, 560), at(m * 860, 560, 380), at(m * 1000, 130, 300), at(m * 960, -300, 330), at(m * 800, -560, 420)], 560, 1118, 36)
        w.part = "feeler"
        w.rod(T, 27, 25, 32, lambda j, *_: W.BLUE if j % 5 == 4 else SHELL, taper=lambda t: 1.2 - 0.5 * t)


LEGS = (  # hip, knee, ankle, toe, thickness, spines
    ((150, 560, 330), (470, 560, 640), (560, 120, 690), (420, -250, 700), 44, 5),
    ((200, 610, 60), (720, 640, 330), (860, 160, 420), (740, -330, 470), 48, 5),
    ((190, 600, -260), (900, 560, -60), (930, -40, 60), (760, -560, 220), 84, 8),
)


def legs(w):
    for m in (-1, 1):
        for i, (a, b, c, d, th, sp) in enumerate(LEGS):
            a, b, c, d = (hold(at(m * p[0], p[1], p[2]), 560, 1085) for p in (a, b, c, d))
            if m > 0 and i == 0:                                           # one foot up. It was on its way somewhere.
                c, d = hold(at(700, 420, 720), 560, 1090), hold(at(640, 90, 800), 560, 1090)
            T = curve([a, (a + b) / 2 + Y * 40, b], 560, 1090, 33)
            skin(w, B.Body(B.path(T), [(0, th * 0.8), (0.4, th * 1.2), (1, th * 0.55)], [(0, th * 0.8), (0.4, th * 1.2), (1, th * 0.55)], back=Y), len(T), 34, 26, lambda s, f, j, q: ("thigh", W.BLUE if j % 4 == 3 else LEG))
            T = curve([b, c], 530, 1090, 33); w.part = "shin"
            w.rod(T, 34 + th * 0.25, 34 + th * 0.2, 30, lambda j, *_: W.BLUE if j == 0 else LEG)
            o = W.unit(at(m, 0.1, 0.25))
            for j in range(sp):
                p = b + (c - b) * (j + 1) / (sp + 0.6); g = W.unit(o + W.unit(c - b) * 0.35)
                w.part = "spine"
                w.rod([hold(p + g * L, 520, 1126) for L in (38, 68, 98)], 25, 24, 27, W.BLUE, taper=lambda s: 1.1 - 0.5 * s)
            T = curve([c, d, d + at(m * 60, -26, 60)], 510, 1100, 30); w.part = "foot"
            w.rod(T, 32, 30, 28, LEG)


def ice(w):
    """What the night has done to everything else: spires of it, up from the ground and down from the stone."""
    for q in range(84):
        a = q * W.GOLDEN; top = q % 3 == 0; h = (0.62 + 0.36 * ((q * 0.7549) % 1)) * (1 if top else -1); r = math.sqrt(1 - h * h); d = at(math.cos(a) * r, h, math.sin(a) * r)
        if top and d @ Z > 0.12:
            continue
        L = 3 + int(5 * ((q * 0.5698) % 1)); g = W.unit(-d + 0.35 * at(math.sin(5 * q), 0, math.cos(3 * q))); u = W.unit(np.cross(g, X + 0.2 * Z)); v = np.cross(g, u); th = 46 + 26 * ((q * 0.618) % 1)
        for j in range(L):
            rr = th * (1 - 0.72 * j / L)
            for k in range(6):
                t = k / 6 * math.tau; o = u * math.cos(t) + v * math.sin(t); p = d * 1118 + g * (18 + 40 * j) + o * rr * 0.86
                if np.linalg.norm(p) > 520:
                    w.part = "ice"
                    w.plate(p, W.unit(o + g * 0.1), g, (rr * 0.92, 14, 37), W.BLUE if j == L - 1 else ICE)


def build(w):
    body(w)
    legs(w)
    ice(w)
    B.first(w, "eye", "jaw", "head", "feeler", "spine", "thigh", "shin", "foot", "back", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-140, 700, 1010).tolist(), "target": at(0, 470, 300).tolist(), "fov": 84},
    "knee": {"pos": at(900, -120, 680).tolist(), "target": at(420, 260, 160).tolist(), "fov": 104},
    "above": {"pos": at(0, 1120, 260).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weta", "Mass"), ("Grasshopper", "Charge"), ("Beetle", "Time"), ("Hare", "Space"))]
HIVES = []
