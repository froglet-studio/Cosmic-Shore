"""A backswimmer rowing along under the top of a pond, on its back, with the core on its belly.

It has always rowed like this. It thinks the sky is a floor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "backswimmer"
SEED = 1149
NAME = "It Is Everybody Else That Is Upside Down"
DESCRIPTION = "It is a boat, and it has oars, and the keel is on its back. It rows about under the top of the pond, looking down, or up, and hangs there by its tail to breathe. If something falls in, the ripples come and tell it where. It has seen the other beetles going round the right way up, and it is sorry for them. It has got the core on its lap. Come along under an oar, up over the side, between its hands and the core, and out through the ripples where its tail goes through."
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Reedbed", "even"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "a living backswimmer in a garden pond",
    "today": "a creature has a top and a bottom, and the top goes at the top",
    "needs": "a creature that is a boat, keel up, and takes the top of the water for the ground",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, HULL, OAR = W.TEAMS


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


def hull(w):
    P = curve([at(0, -360, 760), at(0, -560, 560), at(0, -690, 200), at(0, -690, -200), at(0, -520, -560), at(0, -120, -820), at(0, 330, -860)], 540, 1080)
    b = B.Body(B.path(P), [(0, 130), (0.12, 215), (0.35, 330), (0.6, 300), (0.85, 150), (1, 50)], [(0, 110), (0.12, 150), (0.35, 190), (0.6, 180), (0.85, 110), (1, 40)], back=-Y)

    def look(s, f, i, q):
        if abs(f) > 2.0:                                                   # the belly is flat, and has a keel of hair
            return ("belly", HULL if i % 3 else W.BLUE)
        return ("keel", W.BLUE) if abs(f) < 0.12 else ("hull", W.BLUE if i % 6 == 5 else HULL)
    skin(w, b, len(P), 58, 20, look)
    for m in (-1, 1):                                                      # eyes, most of the head
        c = b.at(0.035, m * 1.35, 14); o = W.unit(at(m * 0.62, 0.30, 0.72)); u = W.unit(Y - o * (Y @ o))
        w.part = "eye"
        ball(w, c, (np.cross(u, o), u, o), (130, 150, 90), 90, (44, 24, 44), lambda q, d: W.BLUE if q % 5 == 0 else OAR, keep=lambda d: d[2] > -0.2)
    w.part = "beak"
    w.rod([at(0, -300 + 34 * j, 800 - 12 * j) for j in range(5)], 60, 44, 33, OAR, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    return b


def oars(w):
    for m in (-1, 1):
        R = curve([at(m * 250, -560, -60), at(m * 560, -380, 60), at(m * 830, -130, 170), at(m * 1000, 130, 330)], 560, 1100)
        w.part = "oar"
        w.rod(R, 104, 64, 40, lambda i, *_: W.BLUE if i % 6 == 5 else OAR, normal=Y, taper=lambda t: 1.3 - 0.85 * t)
        n = len(R)
        for i in range(int(n * 0.36), n - 1):                              # a fringe on both sides, which is the blade
            g = W.unit(R[i + 1] - R[i])
            for e in (-1, 1):
                d = W.unit(np.cross(g, Z) * e + g * 0.55)
                L = 6 if i < n - 5 else 3
                w.part = "fringe"
                w.rod([hold(R[i] + d * (44 + 34 * j), 480, 1134) for j in range(L)], 34, 16, 32, lambda j, *_: W.BLUE if j % 2 else OAR, normal=Z, taper=lambda t: 1.15 - 0.6 * t)
        for z, y, k in ((360, 250, 0), (-240, 230, 1)):                    # and four hands, to hold on with
            S = curve([at(m * 200, -560, z), at(m * 540, -330, z * 1.05), at(m * 590, 40, z), at(m * 440, y, z * 0.9)], 500, 1000)
            w.part = "hand"
            w.rod(S, 62, 48, 38, lambda i, *_: W.BLUE if i % 5 == 3 else OAR, normal=Z, taper=lambda t: 1.25 - 0.6 * t)
            for e in (-1, 1):
                d = W.unit(at(-m * 0.8, 0.5, e * 0.5))
                w.rod([hold(S[-1] + d * (20 + 30 * j), 470, 1000) for j in range(3)], 24, 22, 28, W.BLUE, normal=Z)


def pond(w):
    """The top of the water, from underneath. Rings from the tail, and rings from something that has fallen in."""
    for c, n0, col in ((at(0, 0, -790), 9, WATER), (at(520, 0, 330), 6, W.BLUE), (at(-610, 0, 250), 4, W.BLUE)):
        for k in range(n0):
            r = 70 + (96 if col is WATER else 74) * k
            n = max(8, int(math.tau * r / 62))
            for i in range(n):
                a = i / n * math.tau
                x, z = c[0] + r * math.cos(a), c[2] + r * math.sin(a)
                y = 690 + 22 * math.cos(k * math.pi)
                if x * x + y * y + z * z > 1125 ** 2:
                    continue
                d = at(math.cos(a), 0, math.sin(a))
                w.part = "ring" if col is WATER else "drop"
                w.plate(at(x, y, z), W.unit(Y + d * (0.45 if k % 2 else -0.45)), np.cross(d, Y), (54, 16, math.tau * r / n * 0.88), WATER if (i + k) % 5 else W.BLUE)
    w.part = "tail"
    for i in range(12):
        a = i / 12 * math.tau
        d = at(math.cos(a), 0, math.sin(a))
        w.rod([hold(at(0, 450, -860) + d * (30 + 12 * j) + Y * 34 * j, 480, 1130) for j in range(6)], 20, 16, 34, lambda j, *_: W.BLUE if j % 2 else OAR, normal=d)
    for i in range(46):                                                    # midges, on the other side of it
        a = i * W.GOLDEN; r = 820 * math.sqrt((i + 0.5) / 46)
        p = at(r * math.cos(a), 800 + 60 * math.sin(i * 2.2), r * math.sin(a))
        if np.linalg.norm(p) < 1120:
            w.part = "weed"
            for m in (-1, 1):
                w.plate(p + at(m * 34, 0, 0), W.unit(at(m * 0.3, 1, 0)), W.unit(at(m, 0, 0.4)), (54, 14, 62), WATER)


def bubbles(w):
    for m in (-1, 1):
        for i in range(9):
            t = i / 8
            c = at(m * (330 - 60 * t), -500 + 860 * t ** 1.4, -520 - 300 * t)
            w.part = "bubble"
            ball(w, hold(c, 560, 1080), (X, Y, Z), (34, 34, 34), 14, (24, 12, 24), WATER)


def build(w):
    hull(w)
    oars(w)
    pond(w)
    bubbles(w)
    B.first(w, "beak", "eye", "hand", "oar", "fringe", "tail", "keel", "hull", "belly", "bubble", "ring", "drop", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, -330, 1080).tolist(), "target": at(0, -330, 600).tolist(), "fov": 92},
    "above": {"pos": at(620, 520, 820).tolist(), "target": at(-60, -120, 0).tolist(), "fov": 112},
    "keel": {"pos": at(-660, -920, -120).tolist(), "target": at(0, -300, 100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cattail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Backswimmer", "Mass"), ("WaterStrider", "Charge"), ("Midge", "Time"), ("Tadpole", "Space"))]
HIVES = []
