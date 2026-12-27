"""A mink going round the core with an eel in its mouth, and the eel going round the other way.

There's a bit more eel than it thought.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "minkeel"
SEED = 1550
NAME = "There Is More of It Than There Was"
DESCRIPTION = "It's got hold of one end. It went in off the bank with hardly a splash, and it was gone for a bit, and it's come up with an eel. It's very pleased. It's got it just behind the head, and it's set off home with it, along the edge, under the roots, and there's still some coming out of the water. It stops and has a look. It goes on. The eel's gone round a post. And the eel's gone round the mink. It's got a knot in it now, and it's got the mink in the knot, and neither one of them's going anywhere until somebody thinks. It's as long as a ruler, a mink, you wouldn't credit the temper. They got out of a farm. It lets go. It has a think about which bit to have hold of, and it's still coming out of the water."
SUBJECT = "American mink hunting an eel on a river bank, Neovison vison, mustelid predation, escaped fur farm mink"
PARTS = {"nucleus": "Snakecharmer", "membrane": "Reefwall", "cytoplasm": ("Bubbles", "even"), "sky": "Herons"}
ORIGIN = {
    "maker": "living mink, and a very long eel",
    "today": "somebody who's started now",
    "needs": "the bank of a slow river, under the alders",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EEL, ROOT, MINK = W.TEAMS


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


def mink(w):
    P = curve([ring(math.radians(158 - 226 * t), 640 + 30 * t, 80) for t in np.linspace(0, 1, 18)], 560, 760, 21); tube_(w, P, [(0, 84), (0.12, 100), (0.5, 116), (0.85, 116), (1, 66)], "mink", 29, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else MINK, Z)
    c = ring(math.radians(172), 660, 150); f = W.unit(ring(math.radians(172 + 58), 1) + Z * 0.55); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (106, 90, 122), 200, (28, 15, 28), lambda i, d: W.BLUE if i % 14 == 0 or (d[1] < -0.5 and d[2] > 0.2) else MINK)
    for q in (-1, 1):
        w.part = "jaw"; w.rod([c + f * (108 + 20 * i) + u * q * (28 + 4 * i) for i in range(5)], 78 if q > 0 else 62, 28, 20, lambda i, *_: W.BLUE if i == 4 else MINK, normal=u, taper=lambda t: 1.15 - 0.45 * t)
        o = W.unit(s * q * 0.72 + u * 0.46 + f * 0.52); w.part = "eye"; w.plate(c + o * 116, o, f, (36, 22, 38), W.BLUE); w.plate(c + o * 138, o, f, (17, 17, 18), ROOT)
        for k in range(6):
            a = math.pi * k / 5; w.part = "ear"; w.plate(c + s * q * 86 + u * 70 - f * 30 + (s * math.cos(a) + u * math.sin(a)) * 28, W.unit(u + f * 0.4), s * -math.sin(a) + u * math.cos(a), (24, 18, 22), W.BLUE if k == 2 else MINK)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 150 + s * q * (58 + 22 * i) + u * (4 + 13 * j + 4 * i * j) for i in range(6)], 10, 10, 22, W.BLUE)
    T = [ring(math.radians(-70 - 4.2 * i), 676 + 10 * i, 80) for i in range(15)]; w.part = "tail"; w.rod(T, 84, 74, 50, lambda i, *_: W.BLUE if i % 4 == 3 else MINK, taper=lambda t: 1.2 - 0.75 * t)
    for d0, sw in ((126, 16), (108, -14), (-38, 18), (-56, -14)):
        a = math.radians(d0); w.part = "leg"; w.rod([ring(a + math.radians(sw) * i / 8, 750 + 19 * i, 50 - 10 * i) for i in range(9)], 58, 50, 20, lambda i, *_: W.BLUE if i == 8 else MINK, taper=lambda t: 1.3 - 0.45 * t)
    return c + f * 158


def eel(w, m0):                                                            # round the other way
    K = [m0 + ring(math.radians(172), 150), m0 + ring(math.radians(172), 60), m0]
    K = [m0 + ring(math.radians(230), -150) * 0 + at(-190, 40, 130), m0 + at(-90, 10, 70), m0, m0 + at(70, -70, 60)]
    for i in range(40):
        t = i / 39; a = math.radians(188 + 610 * t); r = 800 + 100 * math.sin(3.2 * math.pi * t) + 60 * t; K.append(ring(a, r, 250 * math.cos(2.35 * math.pi * t) + 20))
    E = curve(K, 500, 1040, 22); tube_(w, E, [(0, 62), (0.03, 70), (0.5, 62), (0.9, 40), (1, 18)], "eel", 28, 14, lambda t, f, i, q: W.BLUE if math.cos(f) < -0.55 or i % 11 == 10 else EEL, Z)
    d = W.unit(E[0] - E[2]); s = W.unit(np.cross(Z, d))
    for q in (-1, 1):
        w.part = "eeleye"; w.plate(E[1] + s * q * 62 + Z * 34, W.unit(s * q + Z * 0.6), d, (24, 20, 26), W.BLUE)


def bank(w):
    for q in range(15):                                                    # under the roots
        a = q / 15 * math.tau + 0.1; P = curve([ring(a, 1040, 260 * math.sin(3 * q)), ring(a + 0.16 * math.sin(q), 1000, 60), ring(a + 0.30 * math.cos(2 * q), 960, -230), ring(a + 0.40 * math.sin(q), 800, -480), ring(a + 0.9, 640, -640)], 780, 1070, 32); w.part = "root"; w.rod(list(P), 58, 54, 32, lambda i, *_: W.BLUE if i % 6 == 5 else ROOT, taper=lambda t: 1.3 - 0.8 * t)
    for k in range(7):
        r = 470 + 74 * k; n = int(math.tau * r / 88)
        for i in range(n):
            a = (i + 0.35 * k) / n * math.tau; p = ring(a, r, -400 + 16 * math.sin(5 * a + k)); w.part = "river"
            if np.linalg.norm(p) < 1096 and (i + k) % 4:
                w.plate(p, W.unit(Z + ring(a, 0.12)), ring(a + math.pi / 2, 1), (52, 10, math.tau * r / n * 0.86), W.BLUE if (i + 2 * k) % 7 == 0 else EEL)


def build(w):
    m0 = mink(w)
    eel(w, m0)
    bank(w)
    B.first(w, "eye", "eeleye", "jaw", "ear", "whisker", "head", "eel", "leg", "tail", "mink", "root", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-700, -420, 960).tolist(), "target": at(-660, -40, 160).tolist(), "fov": 78},
    "knot": {"pos": at(700, 420, 820).tolist(), "target": at(480, 260, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Heron", "Charge"), ("Crayfish", "Space"))]
HIVES = []
