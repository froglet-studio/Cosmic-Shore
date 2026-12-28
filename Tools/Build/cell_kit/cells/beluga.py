"""A beluga under the ice blowing rings, with the core going through the middle one.

They do it when they are pleased. Nobody has thought of a better explanation, and people have tried.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beluga"
SEED = 1198
NAME = "It Is Doing It for No Reason"
DESCRIPTION = "It is a white whale with a forehead like a cushion, and it is one of the few that can change its face. It purses its lips and out comes a ring, and the ring goes off through the water getting bigger. Then it watches it. Then it does another. A good many clever people have sat in the cold and written down when it does this, and what it was doing before, and the answer is that it likes them. Follow the rings through, one, two, three, with the core in the second, turn under the ice, and come back along the whale."
PARTS = {"nucleus": "Somebodysin", "membrane": "Drillrig", "cytoplasm": ("Icefloe", "even"), "sky": "Icecave"}
ORIGIN = {
    "maker": "a living beluga under the winter ice",
    "today": "a creature does what it needs to",
    "needs": "a creature that makes something round and pretty, looks at it, and makes another",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHALE, ICE, RING = W.TEAMS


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


A = W.unit(at(0.95, -0.03, 0.31))                                          # the way the rings go
S_ = W.unit(np.cross(Y, A)); V_ = np.cross(A, S_)


def whale(w):
    P = curve([at(-650, 40, -160), at(-790, 120, -330), at(-780, 300, -440), at(-660, 530, -430), at(-420, 730, -330), at(-80, 850, -180), at(260, 860, -20)], 560, 960, 38)
    n = len(P)
    r = [(0, 150), (0.14, 200), (0.34, 245), (0.55, 190), (0.8, 105), (1, 48)]
    skin(w, B.Body(B.path(P), r, r, back=Y), n, 56, 18, lambda s, f, i, q: ("whale", W.BLUE if i % 5 == 4 else WHALE))
    c = at(-720, 50, -10)
    w.part = "melon"
    ball(w, c + V_ * 70, (S_, V_, A), (222, 215, 215), 200, (47, 24, 47), lambda q, d: W.BLUE if q % 10 == 0 else WHALE, keep=lambda d: d[2] > -0.35 and d[1] > -0.75)
    lip = c + A * 165 - V_ * 70
    for q in range(14):                                                    # lips pushed out in an O
        a = q / 14 * math.tau; o = S_ * math.cos(a) + V_ * math.sin(a)
        w.part = "lips"
        w.plate(hold(lip + o * 74 + A * 20, 474, 1130), W.unit(o + A * 0.6), A, (32, 28, 44), RING)
    for m in (-1, 1):
        n_ = W.unit(S_ * m + A * 0.35 + V_ * 0.1); e = c + S_ * m * 246 + A * 40 + V_ * 20
        w.part = "eye"
        w.plate(hold(e + n_ * 26, 474, 1130), n_, V_, (92, 30, 92), RING)
        w.plate(hold(e + n_ * 56, 474, 1130), n_, V_, (50, 26, 50), W.BLUE)
    for m, root in ((1, at(-770, 10, 30)), (-1, at(-800, 10, -400))):    # flippers, turned up at the ends
        for j in range(7):
            wd = (92, 116, 124, 116, 98, 70, 36)[j]
            p = root + S_ * m * 0 + at(-0.10, -0.86, 0.50 * m) * (60 + 40 * j) + at(-1, 0, 0) * 3 * j * j
            for q in (-1, 1):
                w.part = "flipper"
                w.plate(hold(p + X * q * wd / 4, 480, 1120), W.unit(Z * m + X * 0.2), W.unit(at(-0.10, -0.86, 0.50 * m)), (wd / 2 * 0.92, 22, 37), W.BLUE if j == 6 else WHALE)
    t = P[-1]; g = W.unit(P[-1] - P[-3]); s_ = W.unit(np.cross(g, Y)); u = np.cross(s_, g)
    for m in (-1, 1):
        for j in range(8):
            d = s_ * m * (30 + 38 * j) + g * (30 + 46 * math.sin(j * 0.42)) 
            w.part = "fluke"
            w.plate(hold(t + d, 480, 1120), u, g, (35, 22, 128 - 12 * j), W.BLUE if j == 7 else WHALE)


def rings(w):
    for (c, r, tube, m) in ((A * -165, 0, 0, 0), (A * 20, 512, 62, 54), (A * 560, 720, 40, 72), (A * -440, 235, 40, 26)):
        if not m:
            continue
        for q in range(m):
            a = q / m * math.tau; o = S_ * math.cos(a) + V_ * math.sin(a); t_ = V_ * math.cos(a) - S_ * math.sin(a)
            for k in range(7):
                b_ = k / 7 * math.tau + a * 2; n_ = o * math.cos(b_) + A * math.sin(b_)
                p = c + o * r * (1 + 0.02 * math.sin(5 * a)) + n_ * tube
                if not 470 < np.linalg.norm(p) < 1125:
                    continue
                w.part = "ring"
                w.plate(p, n_, t_, (math.tau * tube / 7 * 0.86, 21, math.tau * r / m * 0.8), W.BLUE if (q + k) % 9 == 0 else RING)
    for q in range(46):                                                    # small bubbles that got away
        t = (q * 0.7549) % 1; a = q * W.GOLDEN
        p = A * (-300 + 1100 * t) + (S_ * math.cos(a) + V_ * math.sin(a)) * (480 + 240 * ((q * 0.5698) % 1)) + Y * 120 * t
        if 500 < np.linalg.norm(p) < 1100:
            w.part = "bubble"
            w.plate(p, W.unit(p), A, (30, 26, 30), RING)


def ice(w):
    """The underside of the sea ice, in slabs, with a hole in it to breathe at."""
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y < 0.70 or np.linalg.norm(d - W.unit(at(0.45, 1, -0.1))) < 0.20:
            continue
        cell = math.sin(9 * (d @ X) + 3) * math.cos(8 * (d @ Z))
        w.part = "ice"
        w.plate(d * (1112 - (46 if cell > 0.35 else 0)), -d, W.unit(np.cross(d, X)), (68, 36, 68), W.BLUE if abs(cell) < 0.09 else ICE)
    for q in range(17):
        a = q * W.GOLDEN; r = 0.18 + 0.52 * ((q * 0.7549) % 1)
        d = W.unit(at(math.cos(a) * r, 1, math.sin(a) * r)); L = 3 + q % 4
        w.part = "icicle"
        w.rod([d * 1040 - Y * 38 * j for j in range(L)], 60, 54, 36, ICE, taper=lambda t: 1.1 - 0.75 * t)
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.86:
            continue
        w.part = "bed"
        w.plate(d * 1112, -d, W.unit(np.cross(d, X)), (66, 34, 66), W.BLUE if q % 6 == 0 else ICE)


def build(w):
    rings(w)
    whale(w)
    ice(w)
    B.first(w, "eye", "lips", "ring", "melon", "whale", "flipper", "fluke", "bubble", "ice", "icicle", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "through": {"pos": at(1080, 60, 420).tolist(), "target": at(-200, 20, -60).tolist(), "fov": 108},
    "face": {"pos": at(-420, -260, 980).tolist(), "target": at(-640, 60, -100).tolist(), "fov": 96},
    "back": {"pos": at(-360, -300, -1060).tolist(), "target": at(-60, 40, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Narwhal", "Mass"), ("Krill", "Charge"), ("Minnow", "Time"), ("Seal", "Space"))]
HIVES = []
