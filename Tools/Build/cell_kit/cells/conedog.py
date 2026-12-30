"""A dog in a plastic cone, looking straight at you out of the bottom of it, and the core is its nose.

It's walked into every door in the house.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "conedog"
SEED = 1453
NAME = "He Has Had a Little Operation"
DESCRIPTION = "He doesn't want to talk about it. He went in on Tuesday, he quite likes it there, they've got a jar, and he had a sleep, and he woke up in this. There's no edges any more. There's just what's straight in front. He's walked into the door, both sides of it, and the table, and the backs of your knees, and he's stood for ten minutes facing into a corner because he couldn't see how you'd get out. When he drinks he puts it down round the bowl like a lid. Everything's very loud. He can hear a biscuit in it from upstairs. It's for ten days, so that he won't lick, and he's got an itch now, it's exactly there, and he can't get at any of himself. He's looking at you. You did this."
SUBJECT = "A dog in a cone collar (Elizabethan collar) after the vet."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Somebodythere", "cytoplasm": ("Paw", "even"), "sky": "Mostofithere"}
ORIGIN = {
    "maker": "living dogs who have been to the vet",
    "today": "a dog that can only see forwards",
    "needs": "a lampshade with somebody in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOG, CONE, INSIDE = W.TEAMS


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


def cone(w):
    for k in range(15):                                                    # it's meant to be see-through
        t = k / 14; r = 640 + 330 * t; z = -330 + 830 * t; n = 64
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, z); w.part = "cone"
            if abs(a - 0.55) < 0.05 or np.linalg.norm(p) > 1118:           # where it does up
                continue
            w.plate(p, W.unit(ring(a, 0.93) - Z * 0.37), Z, (math.tau * r / n * 0.84, 11, 50), W.BLUE if i % 8 == 0 else CONE)
    for i in range(96):                                                    # the rim, with a soft bit on it
        a = i / 96 * math.tau; w.part = "rim"; w.plate(ring(a, 962, 545), ring(a, 1), Z, (55, 26, 34), W.BLUE if i % 6 == 0 else CONE)
    for q in range(5):
        w.part = "popper"; a = 0.55; r = 660 + 72 * q; w.plate(ring(a, r, -280 + 181 * q) * 1.0, W.unit(ring(a, 0.93) - Z * 0.37), Z, (40, 24, 40), INSIDE)


def dog(w):
    for k in range(9):                                                     # the face, as a dish, all of it pointing at you
        r = 470 + 40 * k; z = -30 - 32 * k; n = int(math.tau * r / 50)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r * (1 - 0.06 * math.sin(a)), z); w.part = "face"
            if r > 610 and False:
                continue
            blaze = abs(p @ X) < 74 and p @ Y > 0; mouth = p @ Y < -430 and k in (3, 4) and abs(p @ X) < 330
            w.plate(p, W.unit(Z + ring(a, 0.55)), ring(a, 1), (math.tau * r / n * 0.86, 15, 42), INSIDE if blaze or mouth else W.BLUE if k % 4 == 3 else DOG)
    for m in (-1, 1):
        e = at(300 * m, 505, 60)
        for j, (s, C) in enumerate(((112, INSIDE), (66, W.BLUE))):         # he's looking at you
            for i in range(-3, 4):
                h = math.sqrt(max(0, 1 - (i / 3.6) ** 2)); w.part = "eye"; w.plate(e + X * s * 0.36 * i + Z * (38 * j + 6) - Y * (0 if j == 0 else 14), Z, Y, (s * 0.31, 26, s * 1.75 * h), C)
        w.part = "brow"; w.rod([at((190 + 36 * i) * m, 640 - 5 * i * i + 14 * i * (1 if i < 3 else 0.4), 40) for i in range(7)], 34, 26, 36, lambda i, *_: INSIDE, normal=Z)
        E = [at((520 + 40 * math.sin(0.30 * i)) * m, 560 - 45 * i, 50 + 7 * i) for i in range(17)]; w.part = "ear"
        for i, p in enumerate(E):                                          # folded, both of them
            t = i / 16; wd = 210 * math.sin(math.pi * min(1, 0.22 + 0.74 * t)) ** 0.7
            for j in range(5):
                w.plate(p + X * m * (0.36 * wd * (j - 2) / 2 * 1.2) + Z * (36 - 7 * (j - 2) ** 2), Z, Y, (wd / 5 * 0.86, 17, 40), W.BLUE if i % 5 == 4 else INSIDE)
    for i in range(12):                                                    # tongue, a bit
        for j in range(4):
            w.part = "tongue"; w.plate(at((j - 1.5) * 42, -500 - 24 * i, 130 + 16 * i - 1.6 * i * i), W.unit(Z + Y * 0.3), Y, (37, 16, 22), W.BLUE if i == 5 else DOG)


def body(w):
    for k in range(12):                                                    # and the rest of him, behind, sitting
        r = 380 + 220 * math.sin(math.pi * min(1, 0.12 + 0.075 * k)); z = -470 - 44 * k; n = int(math.tau * r / 58)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, z) - Y * 60; w.part = "body"
            if 480 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(ring(a, 1)), Z, (math.tau * r / n * 0.86, 14, 38), W.BLUE if k % 4 == 3 else DOG)


def build(w):
    dog(w)
    cone(w)
    body(w)
    B.first(w, "eye", "brow", "tongue", "ear", "popper", "rim", "face", "cone", "body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(420, 560, 900).tolist(), "target": at(290, 480, 60).tolist(), "fov": 78},
    "ear": {"pos": at(-900, 300, 760).tolist(), "target": at(-560, 240, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
