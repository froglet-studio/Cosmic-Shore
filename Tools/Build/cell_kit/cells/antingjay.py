"""A jay lying on an ants' nest with its wings spread out, and the core is the top of the nest.

Nobody knows for certain what it gets out of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "antingjay"
SEED = 1372
NAME = "It Is Having Its Ants Done"
DESCRIPTION = "It looks as if it's been dropped. It's lying flat on top of an ants' nest with both wings out and its tail squashed sideways and its beak open. The ants are furious. They're running up its sleeves, they're squirting it with acid, and it shuts its eyes and lets them. Now and then it shuffles round so that they can do the other side. It may be for lice, it may be good for the feathers. It might be so that the ants run out of vinegar and are nicer to eat. Nobody's sure. It has the look of somebody having their hair washed by somebody else. After about ten minutes it gets up, and shakes itself, and goes off to shout at a cat."
SUBJECT = "A Eurasian jay anting, lying on a wood ant nest with its wings spread."
PARTS = {"nucleus": "Holdstillsir", "membrane": "Threeturnsandstop", "cytoplasm": ("Foragers", "even"), "sky": "Nutgatherers"}
ORIGIN = {
    "maker": "living jays, and wood ants with a temper",
    "today": "a bird that goes to be bitten on purpose",
    "needs": "a heap of pine needles with a million owners",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINGPATCH, NEEDLES, JAY = W.TEAMS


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


def jay(w):
    """Splayed out round the core, seen from over its head."""
    P = curve([at(0, 860, 190), at(0, 700, 230), at(0, 580, 200)], 560, 1000, 24); n = len(P); W_ = [(0, 122), (0.5, 156), (1, 140)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 36, 13, lambda t, f, i, q: ("jay", W.BLUE if (i + q) % 9 == 0 else JAY))
    c = at(-30, 900, 270); f = W.unit(at(-0.55, 0.62, 0.45)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, f, u), (112, 118, 108), 110, (32, 18, 32), lambda i, d: W.BLUE if i % 10 == 0 else JAY)
    for g_ in (0.22, -0.30):                                               # a beak, open, for the moment
        w.part = "bill"; w.rod([hold(c + W.unit(f + u * g_) * (118 + 23 * i), 474, 1145) for i in range(5)], 42, 24, 22, lambda i, *_: W.BLUE if i == 4 else NEEDLES, taper=lambda t: 1.2 - 0.8 * t)
    for i in range(7):
        w.part = "crest"; w.rod([hold(c + s * 20 * (i - 3) + u * 104 - f * (10 + 23 * j) + u * 7 * j, 474, 1145) for j in range(4)], 16, 15, 22, lambda j, *_: NEEDLES if j % 2 else JAY)
    for m in (-1, 1):
        e = c + s * m * 92 + u * 44 + f * 40; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(s * m + u), f, (36, 24, 36), WINGPATCH); w.plate(hold(e + W.unit(s * m + u) * 22, 474, 1145), W.unit(s * m + u), f, (17, 18, 17), W.BLUE)
        def arm(t):                                                        # the wing goes round the core like a bracket
            a = math.pi / 2 - m * (0.20 + 1.75 * t); return at(math.cos(a), math.sin(a), 0), a
        for j in range(33):
            t = j / 32; o, a = arm(t); g = at(math.sin(a) * m, -math.cos(a) * m, 0); r0 = 548 + 20 * math.sin(math.pi * t); w.part = "shoulder"
            for h in range(2):
                w.plate(hold(o * (r0 + 34 * h) + Z * (240 - 90 * t - 14 * h), 474, 1130), W.unit(Z + o * 0.4), g, (32, 17, 34), W.BLUE if j % 6 == 5 else JAY)
            L = 6 + int(6 * math.sin(math.pi * min(1, 0.15 + 0.80 * t))); d = W.unit(o + g * (0.15 + 0.5 * t)); w.part = "wing"
            for i in range(L):                                             # and a patch of blue and black bars that it's known for
                p = o * (r0 + 82) + d * 33 * i + Z * (214 - 90 * t - 15 * i); C = (WINGPATCH if (i + (j // 2) % 2) % 2 else W.BLUE) if i < 4 and 0.22 < t < 0.92 else W.BLUE if i == L - 2 else JAY
                w.plate(hold(p, 474, 1125), W.unit(Z + o * 0.45), d, (44 if j % 2 else 38, 14, 30), C)
    for j in range(-4, 5):                                                 # a tail, going off to one side
        d = W.unit(at(0.55 + 0.10 * j, -0.10 + 0.14 * j, 0)); q0 = at(40 + 16 * j, 700 + 14 * j, 90); w.part = "tail"; w.rod([hold(q0 + (d * 0.35 + Y * 0.9 + X * 0.85) * (150 + 25 * i) * 0.8, 474, 1120) for i in range(9)], 27, 13, 24, lambda i, *_: W.BLUE if i % 4 == 3 else JAY)


def nest(w):
    for ring_ in range(11):                                                # pine needles, thatched
        r = 500 + 52 * ring_; k = int(math.tau * r / 60)
        for q in range(k):
            a = (q + 0.61 * ring_) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); e = at(-math.sin(a), math.cos(a), 0); p = o * r + Z * (60 - 0.0011 * (r - 420) ** 2 - 0.25 * (r - 500)); w.part = "needle"
            if np.linalg.norm(p) < 1112 and (q * 7 + ring_ * 3) % 5 > 1:
                g = W.unit(o + e * 0.9 * math.sin(4.1 * q + ring_) - Z * 0.4); w.plate(p, W.unit(Z + o * 0.5), g, (19, 13, 72), W.BLUE if (q + ring_) % 7 == 0 else NEEDLES)
    for q in range(92):                                                    # and the owners
        a = q * W.GOLDEN; r = 520 + 470 * ((q * 0.7549) % 1); o = at(math.cos(a), math.sin(a), 0); on = q % 2; c = o * r + Z * ((265 - 0.28 * (r - 520)) if on else (120 - 0.0011 * (r - 420) ** 2 - 0.25 * (r - 500))); g = W.unit(at(math.sin(3 * q), math.cos(2.3 * q), 0.1)); s = np.cross(Z, g); w.part = "ant"
        if np.linalg.norm(c) < 1060:
            for x, r_ in ((-27, 27), (0, 17), (24, 22)):
                w.plate(hold(c + g * x, 474, 1125), Z, g, (r_, 22, 23), W.BLUE if x == 0 else WINGPATCH)
            for m in (-1, 1):
                for x in (-9, 8):
                    w.plate(hold(c + g * x * 1.6 + s * m * 24, 474, 1125), Z, W.unit(s * m + g * 0.04 * x), (8, 12, 24), WINGPATCH)


def build(w):
    jay(w)
    nest(w)
    B.first(w, "eye", "bill", "crest", "head", "jay", "shoulder", "ant", "wing", "tail", "needle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 1010, 800).tolist(), "target": at(-60, 840, 260).tolist(), "fov": 76},
    "wing": {"pos": at(900, 120, 860).tolist(), "target": at(700, 60, 130).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Odontomachus", "Charge"), ("Swallow", "Space"))]
HIVES = []
