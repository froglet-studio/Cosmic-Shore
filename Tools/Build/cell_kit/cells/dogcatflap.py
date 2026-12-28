"""A dog in a cat flap: the front of it on one side of the door, the back of it on the other, and the core where it's stuck.

The cat can do it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogcatflap"
SEED = 1485
NAME = "Well, the Cat Can Do It"
DESCRIPTION = "The cat goes in and out all day. It goes flap, and she's in, and it goes flap and she's out, and nobody has to get up. The dog's watched this for four years. And there was a sausage. So it put its nose through and that was all right, and its ears went flat, and both its feet, and it was in the kitchen, it could see the sausage, and then the kitchen stopped. It's got half of itself in the garden. It's raining on that half. It can hear its own tail out there hitting the door. It isn't going to bark, because then somebody'd come, and it isn't supposed to be in the kitchen. The cat's had to go round by the window. She's on the side now, next to the sausage, looking at it. They took the door off in the end. It wore it to the vet's."
SUBJECT = "A dog stuck in a cat flap in a door."
PARTS = {"nucleus": "Helikesit", "membrane": "Nobodysawathing", "cytoplasm": ("Downpour", "even"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "living dogs, and a door that isn't for them",
    "today": "somebody who's half way there",
    "needs": "a kitchen on one side and a wet garden on the other",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAT, DOOR, DOG = W.TEAMS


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


def dog(w):
    F = curve([at(130, 440, 0), at(320, 470, 10), at(520, 470, 30), at(640, 520, 60)], 484, 860, 20); tube_(w, F, [(0, 150), (0.5, 172), (1, 112)], "dog", 33, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DOG, Z)
    R = curve([at(-130, 440, 0), at(-330, 480, 0), at(-560, 440, 0), at(-680, 330, 0)], 484, 860, 20); tube_(w, R, [(0, 150), (0.6, 178), (1, 122)], "dog", 33, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DOG, Z)
    for x, z, s in ((470, 130, 1), (420, -130, 1), (-640, 130, -1), (-600, -130, -1)):
        L = curve([at(x, 360, z), at(x + (30 if s > 0 else -90), 60, z * 1.2), at(x + (40 if s > 0 else 20), -250, z * 1.25), at(x + 60, -500, z * 1.3)], 484, 900, 21); tube_(w, L, [(0, 96), (0.5, 60), (1, 62)], "leg", 27, 11, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DOG, Z)
        w.part = "paw"; ball(w, hold(L[-1] + at(46, -20, 10), 500, 1100), (X, Y, Z), (92, 46, 66), 50, (30, 16, 30), lambda i, d: W.BLUE if i % 9 == 0 else DOG)
    c = at(740, 610, 130); f = W.unit(at(0.72, -0.34, 0.60)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (142, 134, 140), 280, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else DOG)
    tube_(w, [c + f * (100 + 22 * i) - u * 34 for i in range(8)], [(0, 92), (0.6, 78), (1, 58)], "muzzle", 27, 13, lambda t, f1, i, q: W.BLUE if i == 6 else DOG, u)
    w.part = "nose"; ball(w, c + f * 272 - u * 16, (s, u, f), (44, 34, 28), 30, (24, 16, 24), lambda i, d: W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.56 + u * 0.44 + f * 0.72) * 156; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (46, 26, 40), CAT); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (22, 17, 22), W.BLUE)
        for i in range(8):                                                 # flat
            for j in (-1, 0, 1):
                w.part = "ear"; w.plate(hold(c + s * m * (138 + 9 * i) + u * (92 - 27 * i) - f * (20 + 40 * j), 484, 1150), W.unit(s * m + u * 0.3), u, (34, 18, 25), W.BLUE if i == 6 else DOG)
    T = curve([at(-770, 420, 0), at(-890, 560, 20), at(-900, 700, 60)], 500, 1140, 20); w.part = "tail"; w.rod(list(T), 52, 52, 20, lambda i, *_: W.BLUE if i % 5 == 4 else DOG, taper=lambda t: 1.3 - 0.8 * t)


def door(w):
    for i in range(-12, 13):                                               # edge on, with a hole in it
        for j in range(-8, 9):
            y, z = 88 * i, 88 * j; p = at(0, y, z); r = np.linalg.norm(p); w.part = "door"
            if not 540 < r < 1096 or (math.hypot(y - 440, z) < 268):
                continue
            w.plate(p, X, Y, (80, 9, 80), W.BLUE if (abs(j) == 4 or i % 6 == 0) else DOOR)
    for i in range(30):
        a = i / 30 * math.tau; p = at(0, 440 + 232 * math.sin(a), 232 * math.cos(a)); w.part = "flap"
        if np.linalg.norm(p) > 470:
            w.plate(p, W.unit(at(0, math.sin(a), math.cos(a))), X, (44, 40, 92), CAT if i % 5 else W.BLUE)
    w.part = "handle"; ball(w, at(90, 60, 690), (X, Y, Z), (46, 46, 46), 40, (26, 16, 26), lambda i, d: CAT); ball(w, at(-90, 60, 690), (X, Y, Z), (46, 46, 46), 40, (26, 16, 26), lambda i, d: CAT)


def kitchen(w):
    for i in range(1, 13):                                                 # dry
        for j in range(-9, 10):
            p = at(80 * i, -640, 80 * j); w.part = "tile"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (73, 7, 73), DOOR if (i + j) % 2 else W.BLUE)
    for i in range(1, 14):                                                 # not dry
        for j in range(-10, 11):
            p = at(-78 * i - 20, -640 + 16 * math.sin(2.1 * i + 3 * j), 78 * j); w.part = "grass"
            if np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(Y + X * 0.2 * math.sin(3 * i + j)), X, (68, 6, 68), DOOR)
                if (i * 3 + j) % 4 == 0:
                    w.rod([p + W.unit(Y + X * 0.3 * math.sin(3 * i + j)) * (18 + 22 * q) for q in range(4)], 22, 13, 22, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)


def cat(w):
    b = at(690, -590, 480)                                                 # she's next to the sausage
    P = [b + Y * 25 * i for i in range(9)]; tube_(w, P, [(0, 104), (0.3, 108), (0.7, 74), (1, 52)], "cat", 24, 36, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, X); c = b + at(0, 262, 14); w.part = "cathead"; ball(w, c, (X, Y, Z), (74, 66, 68), 90, (25, 26, 25), lambda i, d: CAT)
    for m in (-1, 1):
        w.part = "catear"; w.rod([c + at(m * (42 + 5 * i), 54 + 19 * i, 0) for i in range(3)], 40, 20, 19, CAT, taper=lambda t: 1.1 - 0.8 * t); w.part = "cateye"; w.plate(c + at(30 * m, 14, 76), Z, Y, (24, 22, 22), W.BLUE)
    w.part = "cattail"; w.rod([b + at(-104 - 14 * i, 10 + 3 * i, 90 + 6 * i) for i in range(12)], 28, 28, 16, CAT); w.part = "sausage"; w.rod([hold(b + at(-270 + 22 * i, 12 + 3 * abs(i - 3), 170), 484, 1110) for i in range(7)], 56, 56, 22, lambda i, *_: W.BLUE if i in (0, 6) else DOG)


def build(w):
    dog(w)
    door(w)
    cat(w)
    kitchen(w)
    B.first(w, "eye", "nose", "ear", "muzzle", "head", "cateye", "catear", "cathead", "cat", "cattail", "sausage", "dog", "paw", "leg", "tail", "flap", "handle", "door", "tile", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(1000, 640, 700).tolist(), "target": at(720, 560, 120).tolist(), "fov": 80},
    "cat": {"pos": at(560, -240, 1100).tolist(), "target": at(680, -440, 480).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
