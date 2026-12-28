"""A white-faced saki looking at you, all fringe, with the core for its nose.

It's washed it. It's not done anything else.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sakifringe"
SEED = 1538
NAME = "It Just Dries Like That"
DESCRIPTION = "It isn't cross. It looks as though it's been woken up to sign for a parcel, but that's only the face, that's how it comes. It's got a flat white heart where the face should be, and a black nose in the middle, and round that there's hair. There's a great deal of hair. It comes forward over its forehead and it comes in from the sides, and it goes all down its back like a rug somebody's thrown over it. It sits on a branch and hangs its tail down, and it looks at you out of the middle of it all. Its wife's brown. She's got two neat lines down her cheeks and she's been ready for half an hour. When it rains it goes flat, and then it dries, and it does that. It's tried a parting."
SUBJECT = "A white-faced saki monkey face with a big fringe."
PARTS = {"nucleus": "Sloth", "membrane": "Justthefringe", "cytoplasm": ("Samara", "even"), "sky": "Hasallday"}
ORIGIN = {
    "maker": "living saki monkeys, and a wet forest",
    "today": "somebody who's been woken up",
    "needs": "a high branch in Guyana, just after the rain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FACE, HAIR, BRANCH = W.TEAMS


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


def face(w):
    NN = 520
    for i in range(NN):                                                    # a flat white heart
        b = i * W.GOLDEN; t = (i + 0.5) / NN if i % 2 else math.sqrt((i + 0.5) / NN); r = 425 + 265 * t; x, y = r * math.cos(b), r * math.sin(b); notch = y > 0 and abs(x) < 130 * (y / 690) and t > 0.45
        if notch:
            continue
        p = at(x * 1.02, y * 0.98, 330 - 90 * t * t); w.part = "face"; w.plate(p, W.unit(at(0.18 * x / 690, 0.18 * y / 690, 1)), W.unit(at(x, y, 0)), (46, 14, 46), W.BLUE if (i % 3 == 0) else FACE)
    for m in (-1, 1):
        e = at(300 * m, 390, 372); w.part = "eye"
        for k, C, n in ((34, W.BLUE, 7), (66, BRANCH, 13), (94, HAIR, 17)):
            for i in range(n):
                b = i / n * math.tau; w.plate(e + at(k * math.cos(b), k * math.sin(b), 26 - 0.25 * k), Z, at(-math.sin(b), math.cos(b), 0), (29, 18, math.tau * k / n * 0.88), C)
        w.plate(e + at(0, 0, 32), Z, Y, (40, 20, 40), HAIR)
        for i in range(9):                                                 # down past its mouth
            b = math.radians(-90 + m * (8 + 7 * i)); w.part = "lip"; w.plate(at(480 * math.cos(b), 480 * math.sin(b) + 10 * abs(i - 4), 372), Z, at(-math.sin(b), math.cos(b), 0), (30, 18, 52), W.BLUE if i == 4 else HAIR)
    for q in range(-9, 10):
        pass


def fringe(w):
    n = 84
    for q in range(n):                                                     # there's a great deal of hair
        a = q / n * math.tau; d = np.array([math.cos(a), math.sin(a)]); top = max(0.0, d[1]); L = 11 + (q * 5) % 4 + (2 if d[1] < -0.3 else 0); sw = 0.05 * math.sin(7 * a + q); V = []
        for i in range(L):
            r = 720 + 32 * i; z = 250 + 100 * math.sin(math.pi * min(1, i / 7)) - 15 * max(0, i - 5) ** 1.35; b = a + sw * i * 0.35 - 0.012 * i * i * 0.35 * math.copysign(1, d[0]) * (1 if d[1] > -0.6 else 0); V.append(at(r * math.cos(b), r * math.sin(b), z))
        V = [v for v in V if np.linalg.norm(v) < 1118]; w.part = "hair"
        if len(V) > 2:
            w.rod(V, 46, 11, 32, lambda i, *_: W.BLUE if i == len(V) - 1 and q % 2 else HAIR, normal=Z, taper=lambda t: 1.25 - 0.75 * t)
    for q in range(38):                                                    # and it comes in over the forehead
        x = 560 * (q - 18.5) / 19; V = [at(x * (1 - 0.018 * i), 760 - 30 * i + 22 * math.sin(2.1 * q) - 0.00035 * x * x, 400 + 22 * math.sin(0.4 * i)) for i in range(4 + (q * 3) % 4)]; w.part = "fringe"; w.rod(V, 25, 15, 30, lambda i, *_: W.BLUE if i == len(V) - 1 else HAIR, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
    for q in range(260):                                                   # like a rug somebody's thrown over it
        b = q * W.GOLDEN; t = (q + 0.5) / 260; r = 520 + 400 * math.sin(math.pi * (0.10 + 0.50 * t)); z = 40 - 720 * (1 - t); p = at(r * math.cos(b), r * math.sin(b), z); w.part = "rug"
        if 520 < np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(at(math.cos(b), math.sin(b), -0.4)), Z, (54, 9, 86), W.BLUE if q % 8 == 0 else HAIR)


def bough(w):
    P = curve([at(-960, -560, 260), at(-520, -800, 330), at(0, -880, 340), at(520, -820, 330), at(960, -600, 250)], 700, 1080, 21); tube_(w, P, [(0, 60), (0.3, 86), (0.7, 92), (1, 66)], "bough", 31, 14, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 11 == 0 else BRANCH, Y)
    for m in (-1, 1):                                                      # it sits on a branch
        for j in range(4):
            w.part = "finger"; w.rod([at((330 + 40 * j) * m, -770 - 22 * i - 0.10 * abs(330 + 40 * j - 400), 440 - 9 * i * i * 0.5) for i in range(6)], 32, 28, 23, lambda i, *_: W.BLUE if i == 5 else FACE, normal=Z)
    for q in range(36):
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; p = P[int(t * (len(P) - 1))]; d = W.unit(at(math.cos(a), 0.8 * math.sin(a) - 0.35, 0.5)); w.part = "leaf"
        for i in range(5):
            v = p + d * (110 + 34 * i) - Y * 5 * i * i
            if 500 < np.linalg.norm(v) < 1105:
                w.plate(v, W.unit(Z + d * 0.2), d, (62 * math.sin(math.pi * (i + 0.9) / 5.6) + 6, 12, 35), W.BLUE if i == 4 else BRANCH)


def build(w):
    face(w)
    fringe(w)
    bough(w)
    B.first(w, "eye", "lip", "fringe", "face", "finger", "hair", "bough", "leaf", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-300, 460, 1060).tolist(), "target": at(-260, 420, 250).tolist(), "fov": 80},
    "side": {"pos": at(980, 240, 640).tolist(), "target": at(200, 120, 120).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
