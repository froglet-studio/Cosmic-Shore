"""A grasshopper with the core on its back and both its knees up, that could go at any moment.

It does not choose where. It only chooses when.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "grasshopper"
SEED = 1216
NAME = "It Could Go at Any Moment"
DESCRIPTION = "It is not using its legs to jump. It is far too slow for that. It has bent them up and locked them, and it has been stretching a spring inside each knee for the last half a second, and all it has to do now is let go. It has not looked to see where it will come down. The core is going with it, and has not been told. Come in under the feelers, over the head, round the core between the two knees, down one shin past the spikes, and out along the grass before it decides."
PARTS = {"nucleus": "Trampoline", "membrane": "Dandelions", "cytoplasm": ("Grain", "streams"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "a living grasshopper in long grass",
    "today": "a creature moves when it is chased",
    "needs": "a creature that winds itself up first and lets go all at once",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, SHIN, GREEN = W.TEAMS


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
    P = curve([at(-930, -430, 0), at(-560, -560, 0), at(-100, -640, 0), at(340, -640, 0), at(640, -560, 0)], 560, 1050, 38)
    r = [(0, 50), (0.3, 118), (0.7, 158), (1, 150)]; t = [(0, 56), (0.3, 126), (0.7, 170), (1, 168)]
    skin(w, B.Body(B.path(P), r, t, back=Y), len(P), 42, 20, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else SHIN if abs(f) > 2.3 else GREEN))
    c = at(780, -400, 40); F = W.unit(at(0.90, -0.40, 0.12)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
    w.part = "head"                                                        # a long flat face, like a horse
    ball(w, c, (S, V, F), (172, 236, 158), 260, (44, 24, 44), lambda q, d: W.BLUE if q % 9 == 0 else GREEN, keep=lambda d: np.linalg.norm(c + S * d[0] * 172 + V * d[1] * 236 + F * d[2] * 158) < 1128)
    for m in (-1, 1):
        e = c + S * m * 148 + V * 104 + F * 26; n_ = W.unit(S * m + F * 0.25 + V * 0.2)
        w.part = "eye"
        ball(w, e, (S, V, F), (76, 104, 80), 60, (35, 28, 35), lambda q, d: W.BLUE if q % 5 == 0 else SHIN, keep=lambda d, m=m: d[0] * m > -0.3)
        Q = curve([c + V * 214 + F * 60 + S * m * 50, at(960, 60, 120 * m), at(850, 480, 200 * m), at(560, 860, 260 * m), at(220, 1030, 290 * m)], 520, 1120, 36)
        w.part = "feeler"
        w.rod(Q, 24, 22, 34, lambda j, *_: W.BLUE if j % 4 == 3 else SHIN, taper=lambda t: 1.2 - 0.5 * t)
        for x, k in ((440, 0), (120, 1)):                                  # four ordinary legs, for ordinary things
            Q = curve([at(x, -600, m * 150), at(x + 130 - 60 * k, -520, m * 360), at(x + 190 - 130 * k, -760, m * 450), at(x + 250 - 170 * k, -940, m * 430)], 560, 1110, 32)
            w.part = "leg"
            w.rod(Q, 40, 38, 30, lambda j, *_: W.BLUE if j % 4 == 3 else SHIN)
    for i in range(26):                                                    # wings folded along its back
        s = i / 25; x = 420 - 1330 * s; y = -455 + 60 * s
        for m in (-1, 1):
            for k in range(3):
                w.part = "wing"
                w.plate(hold(at(x, y - 36 * k, m * (60 + 44 * k)), 500, 1125), W.unit(at(0, 1, m * (0.35 + 0.5 * k))), X, (46, 18, 48), W.BLUE if (i + k) % 6 == 0 else GRASS)


def knees(w):
    for m in (-1, 1):
        H, K, T = at(-520, -520, 200 * m), at(-690, 750, 260 * m), at(-960, -470, 300 * m)
        P = [H + (K - H) * x for x in np.linspace(0, 1, 34)]
        t = [(0, 100), (0.18, 186), (0.42, 160), (0.75, 74), (0.92, 58), (1, 84)]; r = [(0, 84), (0.16, 100), (0.45, 86), (0.8, 50), (0.92, 48), (1, 74)]

        def coat(s, f, i, q):                                              # the herringbone on a grasshopper's thigh
            if s > 0.93:
                return "knee", SHIN
            k = (i + int(6 * abs(math.sin(f)))) % 5
            return "thigh", W.BLUE if k == 0 else GREEN
        skin(w, B.Body(B.path(P), r, t, back=X), 32, 34, 22, coat)
        n = 34
        R = [hold(K + (T - K) * x, 486, 1130) for x in np.linspace(0.05, 1, n)]
        w.part = "shin"
        w.rod(R, 46, 44, np.linalg.norm(T - K) / n * 0.88, lambda j, *_: W.BLUE if j % 6 == 5 else SHIN)
        g = W.unit(T - K); b = W.unit(at(-1, -0.2, 0) - g * (at(-1, -0.2, 0) @ g))
        for j in range(4, 32, 3):                                          # spikes
            for z in (-1, 1):
                w.part = "spike"
                w.rod([hold(R[j] + W.unit(b + Z * z * 0.7 + g * 0.5) * (38 + 26 * k) , 486, 1134) for k in range(2)], 17, 17, 24, SHIN)
        w.part = "foot"
        w.rod([hold(T + at(-10 + 38 * j, -40 - 10 * j, 0), 486, 1130) for j in range(5)], 40, 32, 34, SHIN)


def grass(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.84 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1110 + 8 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 32, 60), W.BLUE if q % 6 == 0 else GRASS)
    for q in range(70):                                                    # blades, all leaning one way
        a = q * W.GOLDEN; r = 0.80 * math.sqrt((q * 0.7549) % 1) + 0.05; d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        if d @ Z > -0.12:
            continue
        L = 9 + (q * 5) % 9; p = d * 1070; lean = at(0.30 + 0.2 * math.sin(q), 0, 0.15 * math.cos(q))
        for j in range(L):
            t = j / L; g = W.unit(Y + lean * (0.3 + 2.2 * t)); w.part = "blade"
            if np.linalg.norm(p) > 500:
                w.plate(hold(p, 500, 1128), W.unit(np.cross(g, at(math.cos(q), 0, math.sin(q)))), g, (40 * (1 - t) ** 0.6 + 8, 20, 42), W.BLUE if j == 0 else GRASS)
            p = p + g * 47


def build(w):
    knees(w)
    body(w)
    grass(w)
    B.first(w, "eye", "spike", "foot", "knee", "shin", "feeler", "head", "thigh", "leg", "wing", "body", "blade", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, -160, 760).tolist(), "target": at(680, -380, 60).tolist(), "fov": 96},
    "knee": {"pos": at(-240, 620, 1000).tolist(), "target": at(-600, 420, 120).tolist(), "fov": 104},
    "behind": {"pos": at(340, 560, -960).tolist(), "target": at(-120, -40, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Ladybird", "Charge"), ("Owl", "Time"), ("Grasshopper", "Space"))]
HIVES = []
