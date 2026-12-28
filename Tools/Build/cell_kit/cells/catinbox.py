"""Looking down on a cat in a cardboard box, which it fills, with the core in the middle of it.

The thing that came in the box is over there, on the floor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catinbox"
SEED = 1463
NAME = "If It Fits"
DESCRIPTION = "It came this morning. It took four people and it cost a great deal, and it's a cat tree, with a hammock, and a tower, and a sort of a mouse on a spring. It's stood over there by the window. This is the box. It's got a bit of tape on it still. She looked in, and she put in one foot, and then she poured herself in, and turned round twice, and she's square. She goes right up to the corners. There's some that comes over the edge, and she isn't bothered about that, she's asleep, or she's got her eyes shut at you. It's cardboard, it's warm, nobody can come up behind you. You can't have it back. There's a smaller one in the hall and she's got plans for that."
SUBJECT = "A cat sitting in a cardboard box."
PARTS = {"nucleus": "Itfits", "membrane": "Thirdonedown", "cytoplasm": ("Mailroom", "even"), "sky": "Hehashadthecake"}
ORIGIN = {
    "maker": "living cats, and somebody to keep ordering things",
    "today": "an animal that's the shape of whatever it's in",
    "needs": "a box with no room left",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TAPE, CARDBOARD, CAT = W.TEAMS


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
    P = [box(a, 640, 10) for a in np.linspace(-0.55, 4.75, 74)]; tube_(w, P, [(0, 128), (0.3, 168), (0.6, 176), (0.85, 158), (1, 120)], "cat", 34, 15, lambda t, f, i, q: TAPE if i % 9 in (0, 1) and q % 9 < 6 else W.BLUE if i % 9 == 5 else CAT, Z)
    c = box(-0.98, 660, 150); w.part = "head"; ball(w, c, (X, Y, Z), (190, 168, 128), 320, (31, 16, 31), lambda i, d: TAPE if d[1] > 0.35 and abs(abs(d[0]) - 0.28) < 0.09 else W.BLUE if i % 14 == 0 else CAT)
    for m in (-1, 1):
        for i in range(6):
            w.part = "ear"; w.plate(c + at(m * (112 + 6 * i), 142 + 21 * i, 40), Z, Y, (112 - 18 * i, 18, 19), W.BLUE if i == 4 else CAT)
        w.part = "eye"; w.rod([c + at(m * 82 + 16 * i, 14 - 3.6 * i * i, 136 - 1.5 * i * i) for i in range(-3, 4)], 22, 26, 17, W.BLUE, normal=Z)
        for j in range(3):
            w.part = "whisker"; w.rod([c + at(m * (74 + 23 * i), -46 - 16 * (j - 1) - (j - 1) * 5 * i, 134 - 3 * i) for i in range(8)], 10, 10, 23, TAPE)
        for i in range(6):                                                 # arms over the front, like somebody in a bath
            w.part = "paw"; w.plate(hold(box(-0.98, 660, 150) + at(m * 250, -96 - 25 * i, 96 + 26 * math.sin(math.pi * i / 6)), 474, 1100), W.unit(Z - Y * 0.2), Y, (88, 26, 23), W.BLUE if i == 4 else CAT)
    w.part = "nose"; w.plate(c + at(0, -34, 144), Z, Y, (36, 24, 25), TAPE); w.rod([c + at(13 * i, -66 - 9 * math.cos(1.1 * i), 140) for i in range(-3, 4)], 14, 22, 14, TAPE, normal=Z)
    T = curve([box(-0.62, 640, 100), at(760, -330, 230), at(940, -160, 220), at(965, 90, 150), at(900, 260, 60)], 620, 1060, 22); w.part = "tail"; w.rod(list(T), 86, 78, 22, lambda i, *_: TAPE if i % 5 in (0, 1) else CAT, normal=Z)


def carton(w):
    for k in range(8):                                                     # four sides
        z = -250 + 52 * k; r = 838 - 0 * k; n = 88
        for i in range(n):
            a = i / n * math.tau; p = box(a, r, z, 0.10); s = X if abs(math.cos(a)) > abs(math.sin(a)) else Y; o = s * math.copysign(1, p @ s); w.part = "carton"
            if np.linalg.norm(p) < 1112:
                w.plate(p, o, Z, (68, 17, 46), W.BLUE if (i + 2 * k) % 13 == 0 else CARDBOARD)
    for s, u in ((X, Y), (Y, X)):                                          # flaps, one bent by somebody sitting on it
        for m in (-1, 1):
            for i in range(5):
                for j in range(-6, 7):
                    d = W.unit(s * m * 0.80 + Z * (0.35 - 0.16 * i * (m > 0))); p = s * m * 872 + Z * 130 + d * 44 * i + u * 62 * j; w.part = "flap"
                    if np.linalg.norm(p) < 1118:
                        w.plate(p, W.unit(np.cross(d, u)), d, (56, 16, 39), TAPE if j == 0 else W.BLUE if (i + j) % 7 == 0 else CARDBOARD)
    for i in range(-8, 9):
        for j in range(-8, 9):
            p = at(94 * i, 94 * j, -300); w.part = "bottom"
            if 500 < np.linalg.norm(p) < 1105 and max(abs(94 * i), abs(94 * j)) < 800:
                w.plate(p, Z, X, (84, 13, 84), TAPE if abs(j) < 1 else W.BLUE if (i + 2 * j) % 9 == 0 else CARDBOARD)


def build(w):
    cat(w)
    carton(w)
    B.first(w, "eye", "nose", "whisker", "ear", "paw", "head", "tail", "cat", "carton", "flap", "bottom")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, -480, 1040).tolist(), "target": at(430, -560, 150).tolist(), "fov": 74},
    "side": {"pos": at(0, -1000, 520).tolist(), "target": at(0, -300, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
