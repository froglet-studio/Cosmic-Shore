"""A boxer crab squaring up to you with a live sea anemone in each claw, and the core behind its guard.

If it loses one it tears the other in half, and then it has two again.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "boxercrab"
SEED = 1192
NAME = "It Will Use Them"
DESCRIPTION = "It is the size of a button and it is not frightened of anybody, because it has got hold of two sea anemones. It has one in each claw and it holds them by the waist. They sting. Come any nearer and it will wave them at you, and if you still come nearer it will wave them again. It has not worked out what to do about eating, with its hands full. Come in between the two of them, past the core, over the crab, and mind the ends."
PARTS = {"nucleus": "Nowopen", "membrane": "Thirdonedown", "cytoplasm": ("Eelgrass", "swell"), "sky": "Hewastoldawallaby"}
ORIGIN = {
    "maker": "a living boxer crab and the two anemones it carries",
    "today": "a creature fights with what it has grown",
    "needs": "a creature that arms itself with other creatures, and looks after them",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
REEF, CRAB, STING = W.TEAMS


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


def bloom(w, c, g, seed):
    """An anemone held by the waist: a stalk, a mouth, and four rings of fingers."""
    u = W.unit(np.cross(g, Y + X * 0.1)); v = np.cross(g, u)
    for i in range(6):                                                     # the stalk, squeezed in the middle
        r = 78 + 7 * (i - 2) ** 2
        for q in range(9):
            a = q / 9 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.part = "stalk"
            w.plate(hold(c + g * (-130 + 34 * i) + o * r, 478, 1130), o, g, (math.tau * r / 9 * 0.88, 26, 31), W.BLUE if i == 2 else STING)
    top = c + g * 66
    for ring, (m, r0, L, lean) in enumerate(((7, 36, 5, 0.10), (11, 70, 6, 0.42), (14, 104, 7, 0.85), (16, 134, 7, 1.35))):
        for q in range(m):
            a = (q + 0.5 * (ring % 2)) / m * math.tau
            o = u * math.cos(a) + v * math.sin(a); t_ = np.cross(g, o)
            p = top + o * r0 - g * ring * 7
            d = W.unit(g * math.cos(lean) + o * math.sin(lean))
            T = []
            for j in range(L):
                T.append(hold(p + d * 33 * j + o * 2.6 * j * j * (0.5 + ring * 0.2) - g * 1.6 * j * j * ring * 0.5 + t_ * 9 * math.sin(j * 1.1 + q * 1.7 + seed), 478, 1130))
            w.part = "finger"
            w.rod(T, 21, 24, 32, lambda j, *_, L=L: W.BLUE if j == L - 1 else STING, taper=lambda t: 1.1 - 0.1 * t)
    w.part = "mouth"
    for q in range(6):
        a = q / 6 * math.tau; o = u * math.cos(a) + v * math.sin(a)
        w.plate(hold(top + o * 20 + g * 8, 478, 1130), g, o, (18, 22, 20), W.BLUE)


def crab(w):
    C = at(0, -720, 250)
    F = W.unit(at(0, 0.34, 0.94)); U = W.unit(at(0, 0.94, -0.34))
    w.part = "shell"
    for q, d in enumerate(W.fibonacci(330)):
        if d[1] < -0.55:
            continue
        rad = (400 * (1 + 0.05 * abs(d[0])), 190, 235)
        p = C + X * d[0] * rad[0] + U * d[1] * rad[1] + F * d[2] * rad[2]
        o = W.unit(X * d[0] / rad[0] + U * d[1] / rad[1] + F * d[2] / rad[2])
        line = abs(math.sin(d[0] * 7) * math.cos(d[2] * 6)) < 0.13         # it is drawn all over like a map
        w.plate(hold(p, 480, 1130), o, W.unit(F - o * (F @ o) + X * 1e-3), (50, 24, 50), W.BLUE if line else CRAB)
    for m in (-1, 1):
        b = C + F * 215 + U * 100 + X * m * 112
        g = W.unit(F * 0.5 + U * 0.85 + X * m * 0.2)
        w.part = "eye stalk"
        w.rod([hold(b + g * 30 * j, 480, 1130) for j in range(5)], 38, 38, 29, CRAB)
        w.part = "eye"
        ball(w, b + g * 186, (X, U, F), (74, 74, 74), 54, (34, 24, 34), STING)
        w.plate(hold(b + g * 186 + W.unit(F + Y * 0.6) * 88, 480, 1134), W.unit(F + Y * 0.6), X, (50, 24, 50), W.BLUE)
        S = C + X * m * 330 + F * 130                                      # the arm, and the claw, no thicker than it need be
        E = at(m * 690, -560, 480); H = at(m * 690, -230, 430)
        for a, b_, r0, r1 in ((S, E, 66, 58), (E, H, 54, 66)):
            n = max(3, int(np.linalg.norm(b_ - a) / 34)); k = [(0, r0), (1, r1)]
            skin(w, B.Body(B.path([a + (b_ - a) * t for t in np.linspace(0, 1, 6)]), k, k, back=Z), n, 42, 24, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else CRAB))
        w.part = "elbow"
        ball(w, E, (X, Y, Z), (72, 72, 72), 34, (40, 28, 40), CRAB)
        g = W.unit(at(m * -0.10, 0.62, 0.78))
        for e in (-1, 1):                                                  # two fingers round the waist
            T = [H + g * 20 + X * e * 84, H + g * 90 + X * e * 170, H + g * 200 + X * e * 128]
            w.part = "claw"
            w.rod([hold(p, 480, 1130) for p in B.bezier(T, 5)], 34, 40, 30, lambda j, *_: W.BLUE if j == 4 else CRAB)
        bloom(w, H + g * 200, g, m)
        for q in range(3):                                                 # legs
            a = C + X * m * (330 - 30 * q) - F * (30 + 90 * q)
            k_ = at(m * (690 + 20 * q), -620 - 20 * q, 130 - 270 * q); e = at(m * (640 - 10 * q), -900, 170 - 280 * q)
            for p0, p1, r0, r1 in ((a, k_, 48, 42), (k_, e, 38, 16)):
                p0, p1 = hold(p0, 480, 1080), hold(p1, 480, 1100)
                n = max(3, int(np.linalg.norm(p1 - p0) / 34)); kk = [(0, r0), (1, r1)]
                skin(w, B.Body(B.path([p0 + (p1 - p0) * t for t in np.linspace(0, 1, 6)]), kk, kk, back=Z), n, 40, 22, lambda s, f, i, q_: ("leg", W.BLUE if i % 4 == 3 else CRAB))


def reef(w):
    for q, d in enumerate(W.fibonacci(1900)):
        if d @ Y > -0.70:
            continue
        w.part = "floor"
        w.plate(d * (1106 + 18 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))), -d, W.unit(np.cross(d, X)), (68, 28, 68), W.BLUE if q % 6 == 0 else REEF)
    for q in range(20):                                                    # little branching corals
        a = q * W.GOLDEN; r = 0.34 + 0.38 * ((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r); c = d * 1080
        for k in range(5):
            b_ = k * 1.257 + q; o = W.unit(-d + at(math.cos(b_), 0, math.sin(b_)) * 0.6)
            w.part = "coral"
            w.rod([hold(c + o * (18 + 30 * j), 560, 1120) for j in range(3 + (q + k) % 3)], 28, 26, 28, lambda j, *_: W.BLUE if j > 2 else REEF)


def build(w):
    for part in (crab, reef):
        part(w)
    B.first(w, "claw", "eye", "mouth", "finger", "stalk", "claw", "eye stalk", "elbow", "arm", "shell", "leg", "coral", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "sting": {"pos": at(-200, 300, 1040).tolist(), "target": at(500, 120, 480).tolist(), "fov": 108},
    "above": {"pos": at(420, 860, 480).tolist(), "target": at(0, -300, 150).tolist(), "fov": 112},
    "behind": {"pos": at(-380, 260, -1000).tolist(), "target": at(0, -200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Charge"), ("Seahorse", "Time"), ("Octopus", "Space"))]
HIVES = []
