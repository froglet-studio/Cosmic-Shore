"""Hallucigenia, out for a walk on the core, seven pairs of thin legs underneath and seven pairs of spines on top.

For a long time they had it in the book the other way up, and back to front.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hallucigenia"
SEED = 1094
NAME = "They Had It in the Book Upside Down"
DESCRIPTION = "When they first found it nobody could say which side was the top. They tried it walking on the spines. They tried the back end for the head. It has been looked at again since, and it turns out to have a small face with a smile on it, at the other end. The core is what it is walking on. Fly along between the spines, or go under and count the legs."
PARTS = {"nucleus": "Griffin", "membrane": "Dinoswamp", "cytoplasm": ("Ordovician", "even"), "sky": "Backwards"}
ORIGIN = {
    "maker": "a living hallucigenia and the sponges it walks between",
    "today": "a creature that is still alive is one that the cell has room for",
    "needs": "a creature that has no right way up, and can turn over and go on with the other side",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WORM, SPINE, SPONGE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def line():
    P = []
    for t in np.linspace(0, 1, 110):
        a = math.radians(-8 + 196 * t)
        r = 726 + 26 * math.sin(7 * math.pi * t)
        p = at(r * math.cos(a), r * math.sin(a), 110 * math.sin(2 * math.pi * t))
        if t > 0.82:                                                       # and the neck goes up and looks round
            k = (t - 0.82) / 0.18
            p = p + at(-120 * k, 300 * k ** 1.3, 330 * k ** 1.5)
        P.append(hold(p, 640, 1010))
    return np.array(P)


LINE = line()


def worm(w):
    b = B.Body(B.path(LINE), [(0, 30), (0.06, 72), (0.14, 100), (0.72, 100), (0.80, 72), (0.92, 64), (0.96, 80), (1, 60)], None, back=Y)
    skin(w, b, 58, 38, 17, lambda s, f, i, q: ("worm", W.BLUE if i % 7 == 3 else WORM))
    return b


def out(b, s):
    c, z, o, s_ = b.frame(s)
    d = W.unit(c - z * (c @ z))
    return c, z, d, np.cross(z, d)


def spines(w, b):
    for k in range(7):
        c, z, d, sd = out(b, 0.12 + 0.098 * k)
        for m in (-1, 1):
            v = W.unit(d + sd * m * 0.52 - z * 0.10)
            root = c + v * 78
            L = 370
            P = [root + v * L * t - z * 70 * t * t for t in np.linspace(0, 1, 14)]
            R = W.resample(np.array([hold(p, 480, 1142) for p in P]), 40)
            bb = B.Body(B.path(R), [(0, 44), (0.5, 30), (1, 7)], None)
            skin(w, bb, max(6, len(R)), 26, 15, lambda s, f, i, q: ("spine", W.BLUE if i % 4 == 3 else SPINE))


def legs(w, b):
    for k in range(7):
        c, z, d, sd = out(b, 0.12 + 0.098 * k)
        for m in (-1, 1):
            step = 60 * math.sin(2.1 * k + (0 if m > 0 else 2.4))
            root = c - d * 66 + sd * m * 40
            foot = W.unit(c + sd * m * 330 + z * step) * 452
            P = [root, root - d * 50 + sd * m * 180, foot + W.unit(foot) * 130 + sd * m * 60, foot]
            R = W.resample(np.array([hold(p, 446, 1000) for p in B.bezier(P, 30)]), 34)
            w.part = "leg"
            for q in range(3):
                f = q / 3 * math.tau
                g0 = W.unit(R[-1] - R[0]); u = W.unit(np.cross(g0, d + sd * 0.1)); v = np.cross(g0, u)
                o = u * math.cos(f) + v * math.sin(f)
                w.rod([p + o * 13 for p in R], 25, 13, 32, W.BLUE if q == 0 else WORM, normal=o, taper=lambda t: 1.2 - 0.5 * t)
            w.part = "claw"
            for q in (-1, 1):
                w.plate(hold(foot + W.unit(foot) * 14 + sd * m * 34 + z * q * 24, 440, 1000), W.unit(foot), W.unit(sd * m + z * q * 0.6), (15, 15, 46), SPINE)
    for k in range(3):                                                     # thin ones on the neck, that it does not walk on
        c, z, d, sd = out(b, 0.83 + 0.045 * k)
        for m in (-1, 1):
            P = [c - d * 50 + sd * m * 30, c - d * 170 + sd * m * 110, c - d * 230 + sd * m * 80 + z * 60]
            w.part = "feeler"
            w.rod(W.resample(np.array([hold(p, 460, 1130) for p in B.bezier(P, 20)]), 34), 20, 18, 32, WORM, normal=d, taper=lambda t: 1.2 - 0.6 * t)


def head(w, b):
    c, z, d, sd = out(b, 1.0)
    h = c + z * 70
    w.part = "head"
    ball(w, h, (sd, d, z), (122, 112, 150), 120, (34, 18, 36), WORM)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + sd * m * 96 + d * 66 + z * 60, (X, Y, Z), (50, 50, 50), 36, (27, 18, 27), SPONGE)
    L = [h + z * (162 - 40 * abs(f)) + sd * 82 * f + d * (-34 + 30 * f * f) for f in np.linspace(-1, 1, 9)]
    w.part = "smile"
    w.rod(np.array(L), 22, 20, 18, W.BLUE, normal=z)


def sponges(w):
    """What there was to look at, then."""
    rng = np.random.default_rng(1094)
    for x, z, g in ((-620, 380, 0.7), (-250, 640, 0.6), (330, 560, 0.75), (720, 120, 0.8), (-820, -120, 1.1), (60, -640, 1.0), (560, -560, 0.9), (-460, -620, 0.9)):
        root = W.unit(at(x, -820, z)) * 1085
        e = W.unit(-root * 0.8 + Y * 500 + rng.normal(size=3) * 60)
        for q in range(9):                                                 # a vase
            t = q / 8
            r = (40 + 74 * math.sin(math.pi * (0.16 + 0.62 * t))) * g
            w.part = "sponge"
            w.ring(hold(root + e * 40 * q * g, 480, 1120), e, r, 28 * g, 20, int(max(8, r / 7)), W.BLUE if q == 8 else SPONGE)
        for q in range(7):
            f = q / 7 * math.tau
            u = W.unit(np.cross(e, X)); v = np.cross(e, u)
            o = u * math.cos(f) + v * math.sin(f)
            w.part = "bristle"
            w.plate(hold(root + e * 372 * g + o * 80 * g, 480, 1135), o, W.unit(e + o * 0.6), (12, 12, 66 * g), SPINE)


def build(w):
    b = worm(w)
    head(w, b)
    spines(w, b)
    legs(w, b)
    sponges(w)
    B.first(w, "eye", "smile", "head", "spine", "claw", "leg", "feeler", "worm", "sponge", "bristle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-560, 560, 1000).tolist(), "target": at(-560, 420, 200).tolist(), "fov": 100},
    "along": {"pos": at(900, 130, 700).tolist(), "target": at(-200, 520, 0).tolist(), "fov": 112},
    "under": {"pos": at(-260, -560, 940).tolist(), "target": at(0, 160, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dinomischus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hallucigenia", "Space"), ("Marrella", "Time"), ("Opabinia", "Charge"), ("Anomalocaris", "Mass"))]
HIVES = []
