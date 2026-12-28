"""Guineafowl all running round the core as fast as they'll go, seen from above, and one of them has noticed that it's a ring.

It was the one in front that started it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "guineafowlrun"
SEED = 1531
NAME = "What Are We Running From"
DESCRIPTION = "One of them's seen something. It might've been a leaf. So it's off, with its neck out and its skirts up, shouting, and the one behind it's seen it go, and that's good enough. There's ten of them now. They've got a body like a pudding in a spotted dress, and a tiny blue head with no hat, and two little legs going like a sewing machine, and they're all shouting the same thing, which is come back, come back, and nobody's coming back. They've been round the barn. They're coming up behind the one that started it, and it can hear them. It's looked round. There's nine of them, they're all screaming, and they're after it. It was right. It knew there was something."
SUBJECT = "A flock of guineafowl running round in a ring, seen from above."
PARTS = {"nucleus": "Golfgreen", "membrane": "Racecourse", "cytoplasm": ("Raceday", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "living guineafowl, and a leaf",
    "today": "somebody who thought it saw something",
    "needs": "the yard behind a barn",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, SKIRT, FOWL = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def fowl(w, a, r, k, q, first=False):
    f = ring(a + math.pi / 2, 1); s = ring(a, 1); u = Z; c = ring(a, r, 20 * math.sin(3 * q)); s, u = (s, u) if np.cross(s, f) @ u > 0 else (-s, u); w.part = "fowl"
    V = [c + f * k * (1.22 - 0.122 * i) for i in range(21)]; tube_(w, np.array(V), [(0, k * 0.30), (0.25, k * 0.72), (0.6, k * 0.90), (0.88, k * 0.62), (1, k * 0.28)], "fowl", k * 0.22, 10, lambda t, f1, i, q1: W.BLUE if (i + q1) % 3 == 0 else FOWL, u)   # a spotted dress
    N = [c + f * k * (1.12 + 0.17 * i) + s * k * 0.10 * math.sin(i + q) + u * k * (0.12 + 0.05 * i) for i in range(6)]; w.part = "neck"; w.rod(N, k * 0.40, k * 0.38, k * 0.17, lambda i, *_: W.BLUE if i == 3 else YARD, taper=lambda t: 1.3 - 0.6 * t)
    h = N[-1] + f * k * 0.26; g = -s * 0.6 + f * 0.2 if first else f; g = W.unit(g); t = W.unit(np.cross(u, g)); w.part = "head"; ball(w, h, (t, u, g), (k * 0.34, k * 0.34, k * 0.40), 60, (k * 0.17, 14, k * 0.17), lambda i, d: YARD)
    for q0 in (-1, 1):                                                     # come back, come back
        w.part = "bill"; w.rod([h + g * k * (0.44 + 0.12 * i) + t * q0 * k * (0.03 + 0.05 * i) for i in range(3)], k * 0.13, k * 0.16, k * 0.12, FOWL, taper=lambda t: 1.2 - 0.7 * t)
        w.part = "eye"; w.plate(h + t * q0 * k * 0.33 + u * k * 0.16 + g * k * 0.05, W.unit(t * q0 + u), g, (k * 0.13, 16, k * 0.13), W.BLUE); w.part = "wattle"; w.plate(h + t * q0 * k * 0.42 + g * k * 0.18, W.unit(u + t * q0 * 0.5), g, (k * 0.12, 15, k * 0.17), FOWL)
        for i in range(6):                                                 # its skirts up
            for j in range(2):
                v = c + t * q0 * k * (0.84 + 0.13 * j + 0.03 * i) + f * k * (0.52 - 0.24 * i) + u * k * (0.34 + 0.05 * i); w.part = "wing"
                if 470 < np.linalg.norm(v) < 1130:
                    w.plate(v, W.unit(u + t * q0 * 0.4), f, (k * 0.20, 13, k * 0.22), W.BLUE if (i + j) % 2 else SKIRT)
        sw = 0.75 if (q + (q0 > 0)) % 2 else -0.65; V = [c + t * q0 * k * (0.55 + 0.05 * i) - u * k * (0.62 + 0.14 * i) + f * k * sw * 0.16 * i for i in range(7)]; w.part = "leg"; w.rod(V, k * 0.15, k * 0.15, k * 0.17, lambda i, *_: W.BLUE if i == 6 else SKIRT)
    w.part = "horn"; w.rod([h + u * k * (0.33 + 0.12 * i) - g * k * 0.05 * i for i in range(3)], k * 0.14, k * 0.12, k * 0.12, FOWL, taper=lambda t: 1.2 - 0.6 * t)
    for j in (-1, 0, 1):
        w.part = "tail"; w.rod([c - f * k * (1.16 + 0.15 * i) + s * k * 0.16 * j * (1 + 0.4 * i) - u * k * 0.05 * i for i in range(3)], k * 0.22, 14, k * 0.15, W.BLUE if j == 0 else FOWL, normal=u)


def flock(w):
    n = 8
    for q in range(n):
        fowl(w, (q + 0.25) / n * math.tau, 690 + 15 * math.sin(2.1 * q), 150, q, first=q == 2)
    for q, a in enumerate((0.75, 3.9)):                                    # there's ten of them now
        fowl(w, a, 975, 78, q + 20)


def yard(w):
    for i in range(330):
        a = i * W.GOLDEN; r = 470 + 590 * math.sqrt((i + 0.5) / 330); p = ring(a, r, -250 - 0.08 * (r - 470)); b = a + math.pi / 2 + 0.3 * math.sin(3 * i); w.part = "yard"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.12)), ring(b, 1), (30, 9, 70), W.BLUE if i % 8 == 0 else SKIRT)
    for q in range(46):                                                    # going like a sewing machine
        a0 = q * W.GOLDEN; r = 850 + 210 * ((q * 0.7549) % 1); z = -170 + 330 * ((q * 0.5698) % 1); V = [ring(a0 + 0.05 * i, r, z) for i in range(4 + q % 5)]; w.part = "dust"
        if np.linalg.norm(V[0]) < 1090:
            w.rod(V, 18, 18, 0.05 * r, lambda i, *_: W.BLUE if q % 3 == 0 else SKIRT, taper=lambda t: 0.5 + 0.8 * t)
    for q in range(3):                                                     # it might've been a leaf
        c = ring(1.95 + 0.09 * q, 985 + 20 * q, 90 - 60 * q)
        w.part = "leaf"; w.rod([c + ring(2.0 + q, 21) * i for i in range(-2, 3)], 46, 13, 21, lambda i, *_: W.BLUE if i == 0 else YARD, normal=Z, taper=lambda t: 0.4 + 1.2 * math.sin(math.pi * t))


def build(w):
    flock(w)
    yard(w)
    B.first(w, "eye", "bill", "horn", "wattle", "head", "neck", "tail", "leg", "wing", "fowl", "leaf", "dust", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "close": {"pos": at(-560, -560, 760).tolist(), "target": at(-480, -430, 20).tolist(), "fov": 84},
    "first": {"pos": at(60, 900, 720).tolist(), "target": at(-120, 640, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Beetle", "Time"), ("Swallow", "Charge"), ("Hare", "Space"))]
HIVES = []
