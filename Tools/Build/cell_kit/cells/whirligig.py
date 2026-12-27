"""Whirligig beetles going round and round the core on the top of a pond.

Each of them has two pairs of eyes, one for upstairs and one for downstairs.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "whirligig"
SEED = 1211
NAME = "Everybody Has the Right of Way"
DESCRIPTION = "There are nine of them and they have been going round since April and nobody has bumped into anybody. They can feel each other coming in the ripples. Each one has an eye cut in half, so that it can look at the sky with the top and at the fish with the bottom, both at once, which would make most people sit down. Come in low over the water, join in, go round with them as far as you like, then through a gap between two ripples and round the core underneath, where the legs are."
PARTS = {"nucleus": "Beetleball", "membrane": "Pondwater", "cytoplasm": ("Leapyear", "even"), "sky": "Aurora"}
ORIGIN = {
    "maker": "living whirligig beetles on a still pond",
    "today": "a creature looks ahead",
    "needs": "a creature that watches two worlds at once",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POND, LEGS, BACK = W.TEAMS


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


N_ = W.unit(at(0.10, 0.86, 0.50)); A_ = W.unit(np.cross(N_, Z)); C_ = np.cross(N_, A_)   # the top of the water, tipped so that you can see it


def flat(r, a, h=0.0):
    return (A_ * math.cos(a) + C_ * math.sin(a)) * r + N_ * h


def pond(w):
    """Ripples: seven rings of water, high and low by turns, with a clear lane between every two."""
    for k in range(7):
        r = 505 + 98 * k; n = int(math.tau * r / 60)
        for q in range(n):
            a = q / n * math.tau
            if math.sin(3 * a + 1.9 * k) > 0.93:                           # a gap to go down through
                continue
            up = 14 * math.sin(5 * a + k); o = flat(1, a)
            for j in (-1, 1):
                w.part = "ripple"
                w.plate(flat(r + 17 * j, a, up - 9 * abs(j) + 6 * j), W.unit(N_ + o * 0.55 * j), np.cross(N_, o), (32, 14, math.tau * r / n * 0.92), W.BLUE if j > 0 and q % 2 == k % 2 else POND)


def beetle(w, r, a, k):
    """Swimming along its ring, leaning into the bend."""
    c = flat(r, a, 62 * k); F = np.cross(N_, flat(1, a)); S = np.cross(F, N_); V = N_
    ok = lambda c, rad: lambda d: 470 < np.linalg.norm(c + S * d[0] * rad[0] + V * d[1] * rad[1] + F * d[2] * rad[2]) < 1134
    Q = [c + F * x * k for x in np.linspace(-168, 150, 8)]
    wd, hi = [(0, 30 * k), (0.2, 82 * k), (0.5, 104 * k), (0.85, 88 * k), (1, 60 * k)], [(0, 20 * k), (0.2, 52 * k), (0.5, 72 * k), (0.85, 58 * k), (1, 40 * k)]
    skin(w, B.Body(B.path(Q), wd, hi, back=V), 8, 34 * k, 22, lambda s, f, i, q: None if abs(f) > 2.1 else ("shell", W.BLUE if i == 6 or (abs(f) < 0.35 and i % 2 == 0) else BACK))
    h = c + F * 168 * k
    w.part = "head"
    ball(w, h, (S, V, F), (62 * k, 46 * k, 52 * k), 20, (31 * k, 24, 31 * k), BACK, keep=ok(h, (62 * k, 46 * k, 52 * k)))
    for m in (-1, 1):
        for v in (-1, 1):                                                  # half an eye above the water and half below
            w.part = "eye"
            w.plate(hold(h + S * m * 64 * k + V * v * 36 * k + F * 22 * k, 470, 1134), W.unit(S * m + V * v * 0.9), F, (42 * k, 26, 42 * k), LEGS if v > 0 else W.BLUE)
        g = W.unit(S * m * 0.75 + F * 0.75); w.part = "arm"                # long front arms
        w.rod([hold(c + F * 110 * k + S * m * 66 * k + g * 34 * j * k - V * 18 * k, 470, 1130) for j in range(1, 6)], 30, 28, 30 * k, LEGS)
        for e in range(2):                                                 # four paddles
            g = W.unit(S * m - F * (0.35 + 0.5 * e)); o = c - F * (20 + 74 * e) * k + S * m * 88 * k - V * 34 * k
            for j in range(3):
                w.part = "paddle"
                w.plate(hold(o + g * (22 + 32 * j) * k, 470, 1130), V, g, ((26, 44, 60)[j] * k, 22, 30 * k), W.BLUE if j == 2 else LEGS)


def under(w):
    """What the bottom half of the eye is looking at."""
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ N_ > -0.80 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "bed"
        w.plate(d * (1104 + 13 * math.sin(8 * (d @ X))), -d, W.unit(np.cross(d, X)), (62, 38, 62), W.BLUE if q % 6 == 0 else POND)
    for q in range(26):                                                    # water weed, standing up from the bed
        a = q * W.GOLDEN; r = 0.62 * math.sqrt((q * 0.7549) % 1) + 0.05
        d = W.unit(-N_ + flat(1, a) * r); R = [d * 1076]
        for j in range(9):
            R.append(hold(R[-1] + W.unit(N_ + flat(0.35, a + 0.8 * math.sin(j * 0.9 + q))) * 38, 520, 1120))
        w.part = "weed"
        w.rod(R, 40, 34, 34, lambda j, *_: W.BLUE if j % 4 == 0 else LEGS)


def build(w):
    pond(w)
    for i, (r, a, k) in enumerate(((610, 0.5, 1.25), (640, 2.7, 1.15), (640, 4.75, 1.15), (815, 1.65, 1.25), (815, 3.65, 1.1), (830, 5.75, 1.2), (985, 0.55, 1.0), (985, 2.65, 0.95), (985, 4.6, 0.95))):
        beetle(w, r, a, k)
    under(w)
    B.first(w, "eye", "head", "shell", "paddle", "arm", "ripple", "weed", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "over": {"pos": at(420, 900, 560).tolist(), "target": at(0, 60, 0).tolist(), "fov": 108},
    "low": {"pos": at(-840, 120, 640).tolist(), "target": at(200, 40, 60).tolist(), "fov": 104},
    "under": {"pos": at(260, -820, 560).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Lotus", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Mass"), ("Krill", "Charge"), ("Dragonfly", "Time"), ("WaterStrider", "Space"))]
HIVES = []
