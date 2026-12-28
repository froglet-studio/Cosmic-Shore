"""A glass octopus coming up out of the dark, with nothing in it you cannot see, and the core for its supper.

The eyes are long and narrow so that they throw less of a shadow.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "glassoctopus"
SEED = 1103
NAME = "Nothing to Hide"
DESCRIPTION = "It is made of almost nothing. You can see its eyes, and the way its eyes are wired to the rest of it, and what it has had to eat. Everything else is clear, which is the only way to hide when there is nowhere to hide behind. The core is supper. Fly in under the skirt, go once round what it ate, and come up out of the top."
PARTS = {"nucleus": "Oneatatime", "membrane": "Somebodythere", "cytoplasm": ("Inkcloud", "layers"), "sky": "Tentacles"}
ORIGIN = {
    "maker": "a living glass octopus in the middle of the sea, a long way from anything",
    "today": "a creature hides behind something",
    "needs": "a creature that can be seen through, so that what it has eaten is all that gives it away",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, WEB, INSIDE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


M, RAD = at(0, 120, 0), np.array([505.0, 720.0, 505.0])


def wall(a, e, k=1.0):
    """The glass, by the way round (a) and up (e)."""
    return M + X * RAD[0] * k * math.cos(e) * math.cos(a) + Y * RAD[1] * k * math.sin(e) + Z * RAD[2] * k * math.cos(e) * math.sin(a)


def mantle(w):
    for k in range(20):
        a = (k + 0.5) / 20 * math.tau
        top = 1.36 if k % 2 == 0 else 1.05
        L = W.resample(np.array([wall(a, e) for e in np.linspace(-0.62, top, 70)]), 40)
        w.part = "glass"
        for i in range(len(L) - 1):
            g = W.unit(L[i + 1] - L[i]); o = W.unit(L[i] - M); o = W.unit(o - g * (o @ g))
            w.plate((L[i] + L[i + 1]) / 2, o, g, (30, 15, 36), W.BLUE if i % 6 == 5 else GLASS)
    for j, e in enumerate(np.linspace(-0.42, 1.16, 7)):                    # hoops as thin as a bubble's edge
        w.part = "hoop"
        n = int(math.tau * RAD[0] * math.cos(e) / 58)
        for q in range(n):
            a = (q + 0.5) / n * math.tau
            p = wall(a, e, 1.045)
            w.plate(p, W.unit(p - M), W.unit(-X * math.sin(a) + Z * math.cos(a)), (15, 12, 50), W.BLUE)
    for q, d in enumerate(W.fibonacci(150)):                               # and a few freckles
        if d[1] < -0.35 or d[1] > 0.93:
            continue
        p = M + (X * d[0] * RAD[0] + Y * d[1] * RAD[1] + Z * d[2] * RAD[2]) * 1.10
        w.part = "freckle"
        w.plate(hold(p, 480, 1130), W.unit(p - M), Y, (34, 14, 34), INSIDE)


def head(w):
    for m in (-1, 1):
        c = at(330 * m, -190, 500)
        F = W.unit(at(0.45 * m, 0.10, 1)); S_ = W.unit(np.cross(Y, F)); U = np.cross(F, S_)
        w.part = "eye"
        ball(w, c, (S_, U, F), (86, 118, 86), 84, (30, 20, 30), lambda q, d: W.BLUE if d[2] > 0.80 else INSIDE)
        w.part = "nerve"                                                   # how the eye is wired up
        P = [c - F * 70 + U * 60, at(470 * m, 120, 230), at(300 * m, 470, 150), at(60 * m, 640, 40)]
        w.rod(W.resample(np.array([hold(p, 446, 1100) for p in B.bezier(P, 40)]), 40), 26, 20, 36, INSIDE, normal=Z)
    for q in range(7):                                                     # and where it thinks
        a = q / 7 * math.tau
        w.part = "brain"
        ball(w, at(92 * math.cos(a), 650 + 20 * (q % 2), 92 * math.sin(a)), (X, Y, Z), (46, 46, 46), 18, (28, 17, 28), INSIDE)


def arm(k):
    a = (k + 0.5) / 8 * math.tau + 0.05
    sw = (0.25, -0.42, 0.42, -0.25, 0.25, -0.3, 0.3, -0.25)[k]                  # the front two go apart, to leave the door clear
    lift = (0, 210, 60, 330, 0, 260, 90, 380)[k]

    def r(a_, d, y):
        return at(d * math.cos(a_), y, d * math.sin(a_))
    P = [r(a, 440, -290), r(a, 640, -560), r(a + sw * 0.4, 780, -760 + lift * 0.4), r(a + sw, 930, -560 + lift), r(a + sw * 1.7, 760, -330 + lift)]
    return W.resample(np.array([hold(p, 490, 1110) for p in B.bezier(P, 80)]), 30)


def arms(w):
    A = [arm(k) for k in range(8)]
    for R in A:
        b = B.Body(B.path(R), [(0, 58), (0.5, 40), (1, 13)], None)
        skin(w, b, len(R) - 1, 34, 10, lambda s, f, i, q: None if i % 3 == 2 else ("arm", W.BLUE if i % 9 == 0 else GLASS))
        for i in range(2, len(R) - 2, 2):                                  # one row of suckers, all the way
            g = W.unit(R[i + 1] - R[i]); o = W.unit(-R[i] + g * (R[i] @ g))
            t = i / len(R)
            w.part = "sucker"
            w.plate(hold(R[i] + o * (84 - 50 * t), 480, 1130), o, g, (40 - 16 * t, 22, 40 - 16 * t), INSIDE)
    for k in range(8):                                                     # the web
        P, Q = A[k], A[(k + 1) % 8]
        for i in range(1, 17):
            i0 = i * 1.35
            a_, b_ = P[int(i0)], Q[int(i0)]
            sag = 1 - 0.10 * (i / 17)
            n = max(3, int(np.linalg.norm(b_ - a_) / 60))
            for q in range(1, n):
                u = q / n
                if i > 9 + 7 * abs(2 * u - 1):
                    continue
                f = lambda uu, ii: hold(((1 - uu) * P[int(ii)] + uu * Q[int(ii)]) * 1.0, 470, 1120) * (1 - 0.35 * (1 - sag) * math.sin(math.pi * uu))
                p = f(u, i0); s = W.unit(b_ - a_); g = W.unit(f(u, i0 + 1.35) - p); o = W.unit(np.cross(s, g)); 
                w.part = "web"
                w.plate(p, o, W.unit(g - o * (g @ o)), (np.linalg.norm(b_ - a_) / n * 0.86, 14, 37), W.BLUE if (i + q) % 7 == 0 else WEB)


def build(w):
    head(w)
    arms(w)
    mantle(w)
    B.first(w, "eye", "nerve", "brain", "sucker", "arm", "web", "glass", "freckle", "hoop")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(720, -120, 900).tolist(), "target": at(180, -80, 200).tolist(), "fov": 108},
    "under": {"pos": at(200, -1080, 300).tolist(), "target": at(0, 0, 0).tolist(), "fov": 115},
    "top": {"pos": at(-640, 860, 400).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Mass"), ("Minnow", "Time"), ("Squid", "Space"), ("Copepod", "Charge"))]
HIVES = []
