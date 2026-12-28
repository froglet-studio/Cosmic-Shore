"""A cat sitting round the core with one leg straight up in the air, having a wash.

It's stopped, because you came in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catleg"
SEED = 1464
NAME = "Do You Mind"
DESCRIPTION = "It was in the middle of something. It'd got one leg up, right up, like somebody playing a cello, and it was doing the far end of itself, and then you came in. So it's stopped. It hasn't put the leg down. It's looking at you with its tongue still out, about a quarter of an inch, it's forgotten about that. This could go on for some time. They spend half of the day on it, when they're awake, and it isn't about being clean all the time. If it falls off something, it washes. If it's been made to look silly then it sits down there and then and does a shoulder. The tongue's got hooks on it, tiny ones, like a brush. You go out again. You wait. You can hear it start."
SUBJECT = "A cat washing itself with one leg in the air."
PARTS = {"nucleus": "Itfits", "membrane": "Itpicksupeverything", "cytoplasm": ("Pockets", "even"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "living cats with somewhere warm to do it",
    "today": "a private moment, eleven hundred yards high",
    "needs": "a cat you've walked in on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUG, SOCK, CAT = W.TEAMS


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


def box(a, r, z=0.0, k=0.34):
    """Round a corner that's nearly square."""
    c, s = math.cos(a), math.sin(a); q = (abs(c) ** (2 / k) + abs(s) ** (2 / k)) ** (-k / 2)
    return at(r * q * c, r * q * s, z)


def cat(w):
    P = curve([at(-330, -560, 10), at(-660, -330, 0), at(-700, 60, 0), at(-560, 420, 10), at(-260, 640, 50), at(-20, 690, 90)], 640, 780, 21); tube_(w, P, [(0, 176), (0.3, 206), (0.65, 168), (1, 126)], "cat", 34, 7.6, lambda t, f, i, q: W.BLUE if i % 7 == 6 else CAT, Z)
    c = at(140, 650, 210); w.part = "head"; s, u, f = (np.array(v, float) for v in ((0.97, -0.24, 0), (0.24, 0.95, -0.17), (0.04, 0.16, 0.98))); ball(w, c, (s, u, f), (176, 156, 132), 320, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else CAT)
    for m in (-1, 1):
        for i in range(6):
            w.part = "ear"; w.plate(hold(c + s * m * (104 + 6 * i) + u * (128 + 21 * i) + f * 30, 474, 1140), f, u, (106 - 17 * i, 18, 19), W.BLUE if i == 4 else SOCK if i < 3 and False else CAT)
        for r, C in ((46, SOCK), (0, W.BLUE)):                             # you
            n = max(1, int(math.tau * r / 24))
            for i in range(n):
                a = i / n * math.tau; w.part = "eye"; w.plate(c + s * (m * 78 + r * math.cos(a)) + u * (16 + r * math.sin(a)) + f * 142, f, W.unit(s * math.cos(a) + u * math.sin(a)) if r else u, (24 if r else 24, 24, 24 if r else 62), C)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + s * m * (66 + 23 * i) - u * (44 + 15 * (j - 1) + (j - 1) * 5 * i) + f * (136 - 3 * i), 474, 1140) for i in range(8)], 10, 10, 23, SOCK)
    w.part = "nose"; w.plate(c - u * 30 + f * 148, f, u, (34, 24, 24), SOCK)
    for i in range(4):                                                     # it's forgotten about that
        w.part = "tongue"; w.plate(c - u * (74 + 21 * i) + f * (146 + 3 * i), f, u, (50 - 5 * i, 22, 19), W.BLUE if i == 3 else RUG)
    L = curve([at(-260, -620, 60), at(180, -660, 80), at(560, -480, 90), at(690, -60, 80), at(680, 340, 70), at(640, 700, 70), at(620, 900, 70)], 640, 1100, 22); tube_(w, L, [(0, 150), (0.25, 168), (0.45, 128), (0.7, 74), (0.92, 60), (1, 72)], "leg", 30, 8.2, lambda t, f1, i, q: SOCK if t > 0.80 else W.BLUE if i % 7 == 6 else CAT, Z)
    e = L[-1]
    for j in range(4):                                                     # with its toes spread
        d = W.unit(at((j - 1.5) * 0.52, 1, 0.1)); w.part = "toe"; w.rod([hold(e + d * (52 + 21 * i), 474, 1130) for i in range(4)], 46, 48, 21, lambda i, *_: W.BLUE if i == 3 else SOCK, taper=lambda t: 0.9 + 0.3 * math.sin(math.pi * t))
    A = curve([at(-430, 430, 150), at(-560, 160, 250), at(-540, -180, 280), at(-560, -430, 270)], 560, 780, 22); tube_(w, A, [(0, 96), (0.5, 66), (1, 62)], "arm", 27, 14, lambda t, f1, i, q: SOCK if t > 0.74 else W.BLUE if i % 7 == 6 else CAT, Z)
    T = curve([at(-420, -600, -60), at(-760, -600, 40), at(-960, -380, 120), at(-900, -140, 170)], 660, 1080, 22); w.part = "tail"; w.rod(list(T), 84, 76, 22, lambda i, *_: SOCK if i > len(T) - 6 else W.BLUE if i % 7 == 6 else CAT, normal=Z)


def rug(w):
    for k in range(12):
        r = 190 + 72 * k; n = int(math.tau * r / 66)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(r * math.cos(a), -838, r * math.sin(a)); w.part = "rug"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.9, 14, 64), W.BLUE if k % 3 == 2 else SOCK if k % 3 == 0 and i % 4 == 0 else RUG)
    for i in range(90):
        a = i / 90 * math.tau; d = at(math.cos(a), -0.35, math.sin(a)); w.part = "fringe"; w.rod([v for v in [at(715 * math.cos(a), -838, 715 * math.sin(a)) + d * 20 * j for j in range(4)] if np.linalg.norm(v) < 1160], 18, 11, 20, RUG)


def build(w):
    cat(w)
    rug(w)
    B.first(w, "eye", "tongue", "nose", "whisker", "ear", "head", "toe", "arm", "leg", "cat", "tail", "rug", "fringe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 700, 1080).tolist(), "target": at(140, 640, 220).tolist(), "fov": 72},
    "toe": {"pos": at(900, 560, 900).tolist(), "target": at(640, 620, 70).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
