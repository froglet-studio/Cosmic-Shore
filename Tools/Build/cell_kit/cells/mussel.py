"""A mussel held down by its own ropes in a running sea, with the core between its shells.

It makes the ropes one at a time, with its foot, and glues down the far end of each.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mussel"
SEED = 1179
NAME = "It Has Tied Itself Down"
DESCRIPTION = "It lives where the sea breaks, which nobody else wants to do, and it has not got anything to hold on with. So it has made some rope. It makes it in its foot, a thread at a time, and puts out the foot and glues the end to the rock, and then it does another one over there. When the waves come round to the other side it cuts a few and ties some more. Fly down between the ropes, find the foot putting out a new one, and come up into the shells past the core."
PARTS = {"nucleus": "Higherplease", "membrane": "Reefwall", "cytoplasm": ("Seabed", "streams"), "sky": "Stormfront"}
ORIGIN = {
    "maker": "a living mussel on a rock where the sea breaks",
    "today": "a creature holds on with what it has",
    "needs": "a creature that makes its own rope and ties itself down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROCK, SHELL, ROPE = W.TEAMS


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


TIP = at(0, 1040, -120)                                                    # the round end, up in the water
BEAK = at(0, -500, 60)                                                     # the pointed end, where the ropes come out
AXIS = W.unit(TIP - BEAK); LONG = float(np.linalg.norm(TIP - BEAK))
FACE = W.unit(Z - AXIS * (Z @ AXIS))                                       # the way it gapes


def shell(w, m):
    """One half. It is a long drop with growth rings round the beak, and it leans out from the hinge."""
    for i in range(40):
        s = (i + 0.5) / 40
        half = 500 * math.sin(math.pi * min(1, 0.05 + 0.80 * s)) ** 0.75 * (1 if s < 0.80 else math.sqrt(max(0.05, 1 - ((s - 0.80) / 0.205) ** 2)))
        deep = 610 * math.sin(math.pi * (0.04 + 0.86 * s)) ** 0.62
        n = max(3, int(half * 2 / 52))
        for q in range(n):
            f = (q + 0.5) / n * 2 - 1                                      # -1 at the hinge behind, 1 at the lip in front
            out = deep * math.sqrt(max(0.0, 1 - (abs(f) ** 2.3) * 0.92)) * (1.0 + 0.10 * f)
            gape = 90 + 120 * (f + 1) / 2 * math.sin(math.pi * s)
            p = BEAK + AXIS * s * LONG + FACE * (f * half * 1.05 + 20) + X * m * (out * 0.80 + gape * 0.5)
            if not 486 < np.linalg.norm(p) < 1128:
                if np.linalg.norm(p) >= 1128:
                    continue
                p = hold(p, 486, 1128)
            nx = W.unit(X * m * 1.0 + FACE * f * abs(f) * 1.5 + AXIS * (s - 0.45) * 1.1)
            g = W.unit(AXIS - nx * (AXIS @ nx))
            w.part = "shell"
            w.plate(p, nx, g, (50, 20, LONG / 40 * 0.86), W.BLUE if i % 6 == 5 or q == n - 1 else SHELL)
            if q == n - 1 and 4 < i < 38:                                  # the frill just inside the lip
                w.part = "frill"
                for k in range(2):
                    w.plate(hold(p - X * m * (42 + 34 * k) + FACE * (16 + 12 * math.sin(i * 1.3 + k)), 480, 1130), FACE, AXIS, (30, 20, 30), ROCK)


def ropes(w):
    """Forty of them, all different lengths, and a round pad where each is glued."""
    for q in range(40):
        a = q * W.GOLDEN; r = 0.24 + 0.66 * ((q * 0.7549) % 1)
        e = at(math.cos(a) * r, 0, math.sin(a) * r) * 1085
        e = e - Y * math.sqrt(1085 ** 2 - e @ e)
        s_ = at(math.cos(a), 0, math.sin(a))
        o = at(0, -560, 60) + s_ * 46
        sag = 60 + 60 * r
        n = max(5, int(np.linalg.norm(e - o) / 36))
        T = [o + (e - o) * t - Y * sag * math.sin(math.pi * t) * 0.6 + s_ * sag * math.sin(math.pi * t) * 0.35 for t in np.linspace(0, 1, n)]
        T = [hold(p, 490, 1100) for p in T]
        w.part = "rope"
        w.rod(T, 27, 25, 33, lambda j, *_: W.BLUE if j % 7 == 6 else ROPE, normal=np.cross(Y, s_))
        w.part = "pad"
        d = W.unit(e); u = W.unit(np.cross(d, X)); v = np.cross(d, u)
        for k in range(6):
            b_ = k / 6 * math.tau
            w.plate(e + (u * math.cos(b_) + v * math.sin(b_)) * 36 - d * 10, -d, u * -math.sin(b_) + v * math.cos(b_), (34, 24, 36), ROPE)


def foot(w):
    """Out between the shells, and down, to stick on the next one."""
    P = curve([at(40, -480, 330), at(170, -500, 560), at(330, -590, 640), at(450, -760, 600), at(480, -900, 500)], 540, 1060, 30)
    k = [(0, 74), (0.5, 62), (0.85, 48), (1, 30)]
    skin(w, B.Body(B.path(P), k, k, back=Z), len(P), 36, 20, lambda s, f, i, q: ("foot", W.BLUE if i % 5 == 4 else SHELL))


def rock(w):
    for q, d in enumerate(W.fibonacci(2000)):
        if d @ Y > -0.62:
            continue
        w.part = "rock"
        bump = 24 * math.sin(6 * (d @ X) + 2) * math.sin(7 * (d @ Z))
        w.plate(d * (1118 + bump), -d, W.unit(np.cross(d, X)), (66, 22, 66), W.BLUE if q % 6 == 0 else ROCK)
    for q in range(34):                                                    # barnacles, which have simply cemented their heads on
        a = q * 2.399 + 0.8; r = 0.30 + 0.50 * ((q * 0.5698) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        u = W.unit(np.cross(d, X)); v = np.cross(d, u)
        for k in range(6):
            b_ = k / 6 * math.tau; o = u * math.cos(b_) + v * math.sin(b_)
            w.part = "barnacle"
            w.plate(d * 1052 + o * 30, W.unit(o - d * 0.5), -d, (30, 16, 46), W.BLUE if k % 3 == 0 else ROCK)


def build(w):
    for m in (-1, 1):
        shell(w, m)
    foot(w)
    ropes(w)
    rock(w)
    B.first(w, "pad", "foot", "shell", "rope", "frill", "barnacle", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "ropes": {"pos": at(-420, -560, 900).tolist(), "target": at(60, -620, 60).tolist(), "fov": 108},
    "side": {"pos": at(1080, 120, 380).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "above": {"pos": at(-420, 960, 480).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Charge"), ("Starfish", "Time"), ("Gull", "Space"))]
HIVES = []
