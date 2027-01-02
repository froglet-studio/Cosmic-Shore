"""The last two great auks on their rock, with the core for the only egg.

They took turns.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "greatauk"
SEED = 1329
NAME = "They Took It in Turns"
DESCRIPTION = "There were millions of them once. They stood up straight like people at a bus stop, and couldn't fly, and weren't afraid of anybody, which was the trouble. By the end there was one rock, off Iceland, too steep to land on. It's June in 1844 and there are two of them and an egg. Every egg had its own scribble on it, no two the same, so that you'd know it was yours. She has just come back from the sea to do her turn. We don't know what they said. So here they have got it back, and it is still warm, and nobody else can land."
SUBJECT = "The last pair of great auks, extinct in 1844, on Eldey rock in Iceland with their single scribbled egg."
PARTS = {"nucleus": "Twostepsback", "membrane": "Penguins", "cytoplasm": ("Quayside", "even"), "sky": "Whichnumber"}
ORIGIN = {
    "maker": "living auks, which there are not any of",
    "today": "a creature that shares one job between two and never leaves it alone",
    "needs": "a rock that is too steep for anybody to land on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHEST, ROCK, COAT = W.TEAMS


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


def auk(w, m):
    P = curve([at(m * 850, -600, 60), at(m * 820, -400, 110), at(m * 790, -120, 140), at(m * 775, 150, 150), at(m * 745, 380, 150)], 640, 1110, 29); n = len(P)
    W_ = [(0, 78), (0.22, 178), (0.52, 184), (0.80, 128), (1, 92)]
    b = B.Body(B.path(P), W_, W_, back=W.unit(at(m, 0, -0.45)))            # its coat to the wall and its front to the egg
    skin(w, b, n, 37, 18, lambda s, f, i, q: ("coat", COAT if abs(f) < 1.72 + (2.0 if s > 0.88 else 0) else CHEST if i % 5 else W.BLUE))
    c = at(m * 700, 470, 160); f = W.unit(at(-m * 0.92, 0.04, 0.38)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (106, 100, 126), 160, (31, 21, 31), lambda i, d: CHEST if d[2] > 0.45 and d[1] > 0.05 and abs(d[0]) > 0.25 else W.BLUE if i % 11 == 0 else COAT)     # a white patch before the eye
    for i in range(9):                                                     # an enormous bill, with grooves in it
        h = [96, 104, 106, 102, 94, 82, 66, 46, 26][i]
        for v in (-1, 1):
            for j in (-1, 1):
                w.part = "bill"
                w.plate(hold(c + f * (128 + 24 * i) + u * (v * h * 0.27 - 2.0 * i - 0.55 * i * i) + s * j * (17 - 1.4 * i), 474, 1140), W.unit(s * j + u * v * 0.25), f, (h * 0.50, 21, 22), CHEST if i in (3, 5, 7) else ROCK)
    for j in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * j * 108 + f * 22 + u * 20, 474, 1140), s * j, f, (28, 24, 28), CHEST)
        for i in range(9):                                                 # wings that were no use, except under water
            q0 = b.at(0.78 - 0.052 * i, j * 1.52, 16); hw = [1, 2, 2, 2, 2, 1, 1, 1, 0][i]
            for k in range(-hw, hw + 1):
                w.part = "wing"
                w.plate(hold(q0 + W.unit(at(m, 0, -0.4)) * 27 * k + Z * j * 8, 474, 1130), W.unit(q0 - P[int((0.78 - 0.052 * i) * (n - 1))]), Y, (25, 22, 30), W.BLUE if i == 8 or (i == 7) else COAT)
        for a in (-0.55, 0, 0.55):                                         # feet
            e = W.unit(at(-m * math.cos(a), 0, 0.5 * j + math.sin(a))); w.part = "foot"
            w.rod([hold(at(m * 830, -692, 90 + 74 * j) + e * (20 + 26 * i), 474, 1130) for i in range(5)], 30, 26, 26, lambda i, *_: W.BLUE if i == 4 else ROCK)


def scribble(w):
    """Whose it is, written on it."""
    for k in range(7):
        a0 = k * W.GOLDEN; w.part = "scribble"; L = 20 + 5 * (k % 3); Q = []
        for i in range(L):
            a = a0 + 0.055 * i + 0.22 * math.sin(i * 0.5 + k); e = -0.9 + 0.30 * k + 0.17 * math.sin(i * 0.83 + 2 * k) + 0.02 * i
            Q.append(at(math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)) * 448)
        for i in range(L - 1):
            d = Q[i + 1] - Q[i]; w.plate((Q[i] + Q[i + 1]) / 2, W.unit(Q[i]), W.unit(d), (24, 27, np.linalg.norm(d) * 0.88), COAT if k % 2 else CHEST)


def rock(w):
    for lay in range(7):                                                   # it goes straight down
        y = -742 - 54 * lay; R = 940 - 62 * lay
        for q in range(int(math.tau * R / 88)):
            t = (q + 0.5 * (lay % 2)) / int(math.tau * R / 88) * math.tau; r = R * (0.93 + 0.07 * math.sin(5 * t + lay)); p = at(r * math.cos(t), y + 16 * math.sin(3 * t), 0.80 * r * math.sin(t)); w.part = "rock"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(math.cos(t), 0.25, math.sin(t))), Y, (80, 17, 50), W.BLUE if (q + lay) % 5 == 0 else ROCK)
    for i in range(-12, 13):
        for j in range(-10, 11):
            x, z = 70 * i, 70 * j; p = at(x, -725 + 12 * math.sin(i * 1.3 + j), z); w.part = "top"
            if (x / 900) ** 2 + (z / 700) ** 2 < 1 and np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(0.15 * math.sin(i * 2.0), 1, 0.15 * math.cos(j * 1.7))), X, (62, 11, 62), W.BLUE if (i * 3 + j * 5) % 8 == 0 else ROCK)
    for q in range(26):                                                    # and the sea, a good way below
        t = q / 26 * math.tau
        for k in range(3):
            p = at(math.cos(t) * 520, -960 - 24 * k, math.sin(t) * 520) + at(math.cos(t), 0, math.sin(t)) * 40 * k; w.part = "foam"
            if np.linalg.norm(p) < 1140:
                w.plate(p, W.unit(at(math.cos(t), 0.8, math.sin(t))), at(-math.sin(t), 0, math.cos(t)), (34, 22, 70), CHEST if (q + k) % 2 else W.BLUE)


def build(w):
    auk(w, 1)
    auk(w, -1)
    scribble(w)
    rock(w)
    B.first(w, "eye", "bill", "head", "wing", "foot", "coat", "scribble", "top", "rock", "foam")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 620, 1060).tolist(), "target": at(640, 440, 150).tolist(), "fov": 76},
    "egg": {"pos": at(0, -300, 1060).tolist(), "target": at(0, -100, 0).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Skua", "Mass"), ("Tern", "Time"), ("Crab", "Charge"), ("Gull", "Space"))]
HIVES = []
