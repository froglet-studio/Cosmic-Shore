"""A nuthatch coming down a tree head first, with the core wedged in the bark for it to hammer at.

Everybody else on the tree is going up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "nuthatch"
SEED = 1210
NAME = "It Came Down the Stairs Like That"
DESCRIPTION = "A woodpecker goes up a tree and has to fly back down to the bottom. A treecreeper goes up a tree and has to fly back down to the bottom. This one walks up, turns round, and walks down again head first, and it finds everything the other two missed. It has pushed the core into a crack in the bark so that it will stay still, and now it is going to hit it. Come in under the beak, go round the core, up along its orange belly between the feet, round the back of the tree, and out past its tail."
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Oldmanofthewood", "cytoplasm": ("Samara", "even"), "sky": "Itisforthewinter"}
ORIGIN = {
    "maker": "a living nuthatch on an old oak",
    "today": "a creature climbs up",
    "needs": "a creature that is at home the wrong way up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SLATE, BARK, BELLY = W.TEAMS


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


def tree(w):
    """Half of an old trunk, in plates of bark, with a hollow where the core is stuck."""
    for i in range(58):
        y = -1090 + 38 * i
        for q in range(36):
            a = (q / 35 - 0.5) * 3.3 + 0.10 * math.sin(i * 0.35)
            deep = 34 * (math.sin(6.5 * a + 1.2 * math.sin(y * 0.006)) > 0.45)
            r = 470 + 26 * math.sin(y * 0.004 + 1) - deep
            o = at(math.sin(a), 0, math.cos(a)); p = at(0, y, -640) + o * r
            if not 486 < np.linalg.norm(p) < 1126:
                continue
            if (i + 3 * (q // 3)) % 7 == 0:                                 # the cracks across
                continue
            w.part = "bark"
            w.plate(p, o, Y, (44, 24 if deep else 40, 35), W.BLUE if deep else BARK)
    for q in range(15):                                                    # the crack it is wedged in: a lip of bark all round
        a = q / 15 * math.tau; o = at(math.cos(a), math.sin(a), 0)
        for k in range(2):
            w.part = "wedge"
            w.plate(hold(o * (478 + 42 * k) + Z * (-150 - 70 * k), 486, 1100), W.unit(o + Z), at(-math.sin(a), math.cos(a), 0), (70, 40, 150), W.BLUE if q % 5 == 0 else BARK)


def bird(w):
    P = curve([at(480, 960, -200), at(410, 870, -70), at(290, 770, 70), at(140, 680, 210), at(20, 610, 350)], 560, 1080, 34)
    r = [(0, 60), (0.3, 142), (0.62, 190), (0.85, 170), (1, 130)]
    U = W.unit(at(-0.10, 0.55, 0.83))                                      # its back faces out

    def coat(s, f, i, q):
        x = abs(f)
        return "body", W.BLUE if i % 6 == 5 else SLATE if x < 1.15 else BELLY
    skin(w, B.Body(B.path(P), r, r, back=U), len(P), 40, 20, coat)
    c = at(0, 560, 460); F = W.unit(at(-0.52, -0.28, 0.81)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)

    def cap(q, d):
        return W.BLUE if abs(d[1] - 0.12) < 0.13 else SLATE if d[1] > 0.12 else BELLY
    w.part = "head"
    ball(w, c, (S, V, F), (176, 164, 186), 300, (38, 24, 38), cap, keep=lambda d: np.linalg.norm(c + S * d[0] * 176 + V * d[1] * 164 + F * d[2] * 186) > 486)
    for m in (-1, 1):
        n_ = W.unit(S * m * 0.80 + F * 0.55 + V * 0.12); e = c + S * m * 142 + F * 96 + V * 22
        w.part = "eye"
        for q in range(9):
            a = q / 9 * math.tau; u = W.unit(np.cross(n_, V)); v = np.cross(n_, u); o = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e + n_ * 36 + o * 46, 486, 1134), n_, o, (29, 30, 25), BELLY)
        w.plate(hold(e + n_ * 50, 486, 1134), n_, V, (46, 30, 46), BARK)
    w.part = "beak"
    for j in range(8):
        for v in (-1, 1):
            w.plate(hold(c + F * (196 + 33 * j) + V * v * (24 - 2.4 * j) - V * 6, 486, 1134), V * v, F, (64 - 7 * j, 22, 30), W.BLUE if j == 0 else BARK)
    g = W.unit(P[0] - P[3]); s_ = W.unit(np.cross(g, U))                   # tail and wings
    for q in range(-2, 3):
        for j in range(5):
            w.part = "tail"
            w.plate(hold(P[0] + W.unit(g + s_ * 0.16 * q) * (20 + 40 * j) + s_ * q * 26 + U * 30, 500, 1132), U, g, (32, 22, 38), W.BLUE if j == 4 else SLATE)
    for m in (-1, 1):
        for e in range(5):
            Q = [B.Body(B.path(P), r, r, back=U).at(s, m * (0.62 + 0.20 * e), 34 + 7 * e) for s in np.linspace(0.80 - 0.05 * e, 0.10 + 0.03 * e, 10)]
            for j in range(9):
                w.part = "wing"
                w.plate(hold(Q[j], 490, 1130), W.unit(Q[j] - B.path(P)(0.8 - 0.07 * j)), W.unit(Q[j + 1] - Q[j]), (34, 20, np.linalg.norm(Q[j + 1] - Q[j]) * 0.9), W.BLUE if e == 4 else SLATE)
        b = at(200 + m * 230, 740 + 60 * m, 60)                             # one foot high and one foot low
        L = curve([b, b + at(m * 60, -40, -70), b + at(m * 70, -120, -170)], 520, 1080, 32)
        w.part = "leg"
        w.rod(L, 38, 36, 30, lambda j, *_: W.BLUE if j == 2 else BARK)
        for e in range(3):
            d = W.unit(at((e - 1) * 0.55, -1, 0.10)); w.part = "toe"
            w.rod([hold(L[-1] + d * (30 + 32 * j) + Z * 14 * math.sin(j), 490, 1120) for j in range(5)], 26, 26, 29, BARK)


def ivy(w):
    """Ivy going up the tree, like everybody else."""
    for m in (-1, 1):
        P = curve([at(m * 330, -1000, -150), at(m * 470, -640, -160), at(m * 440, -240, -190), at(m * 560, 160, -230), at(m * 470, 560, -200), at(m * 520, 900, -260)], 520, 1110, 40)
        w.part = "stem"
        w.rod(P, 26, 26, 36, W.BLUE)
        for i in range(1, len(P) - 1, 2):
            t = P[i]; o = W.unit(at(m * 0.7 * (-1) ** (i // 2), 0.25, 0.75)); n = W.unit(at(m * 0.3, 0.3, 1)); u = W.unit(np.cross(n, o))
            for a, L in ((0, 3), (0.8, 2), (-0.8, 2)):
                d = o * math.cos(a) + u * math.sin(a)
                for j in range(L):
                    w.part = "leaf"
                    w.plate(hold(t + d * (52 + 36 * j) + n * 20, 500, 1130), n, d, (48 - 12 * j, 30, 34), BELLY)
    for q, d in enumerate(W.fibonacci(1900)):
        if d @ Y > -0.84 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1108 + 9 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (62, 32, 62), W.BLUE if q % 6 == 0 else SLATE)


def build(w):
    bird(w)
    tree(w)
    ivy(w)
    B.first(w, "eye", "beak", "head", "toe", "leg", "wing", "tail", "body", "stem", "leaf", "wedge", "bark", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 420, 1040).tolist(), "target": at(0, 560, 380).tolist(), "fov": 100},
    "side": {"pos": at(-880, 560, 420).tolist(), "target": at(80, 520, 140).tolist(), "fov": 110},
    "up": {"pos": at(240, -760, 780).tolist(), "target": at(0, 240, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Squirrel", "Space"))]
HIVES = []
