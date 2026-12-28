"""The face of a dog with a tennis ball in it, and the core's the ball.

It would like you to throw it. It isn't going to let go of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogball"
SEED = 1491
NAME = "It Will Not Let You Have It"
DESCRIPTION = "It's brought you the ball. It's walked right across the room with it and it's put it on your knee, with its mouth round it. It's wet through. It's gone grey. You say, oh, is that for me, and you get hold of the bit that's sticking out, and it doesn't let go. It looks at you. Its tail's going. It wants you to throw it, more than it's ever wanted anything, it's only got to open its mouth, and it can't do it. It's thought about it and it can't. So you say, all right then, and you go back to your book, and it's back, it's on your knee again, breathing. This'll go on till one of you's in bed. Under the sofa, right at the back, there's eleven more. It can't get at them. It knows they're there, it lies down and looks at them."
SUBJECT = "A dog with a tennis ball in its mouth that will not give it back."
PARTS = {"nucleus": "Allthetens", "membrane": "Lastonehome", "cytoplasm": ("Matchpoint", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "living dogs, and somebody to throw it",
    "today": "a friend who hasn't thought it through",
    "needs": "a game with one rule that nobody can get past",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EAR, RUG, DOG = W.TEAMS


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
    for k in range(13):                                                    # top half, over the ball
        r0 = 470 + 22 * k; z = 210 - 44 * k; n = int(math.tau * r0 / 46)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; up = max(0.0, math.sin(a)); lo = max(0.0, -math.sin(a)); r = r0 * (1 + 0.36 * up ** 1.6 * min(1, k / 6) + 0.10 * abs(math.cos(a)) * min(1, k / 4) + 0.04 * lo * (k > 4)); p = ring(a, r, z - 60 * lo); w.part = "face"
            if np.linalg.norm(p) > 1090:
                continue
            w.plate(p, W.unit(Z * 0.8 + ring(a, 0.75)), ring(a, 1), (math.tau * r / n * 0.86, 14, 48), W.BLUE if k % 5 == 4 else EAR if (k < 2) else RUG if (abs(p @ X) < 60 + 6 * k and up > 0.3) else DOG)
    w.part = "nose"; ball(w, at(0, 530, 330), (X, Y, Z), (104, 74, 62), 90, (30, 20, 30), lambda i, d: W.BLUE)
    for m in (-1, 1):
        c = at(270 * m, 690, 110); w.part = "eye"; ball(w, c, (X, Y, Z), (74, 72, 66), 80, (27, 18, 27), lambda i, d: EAR if d[2] < 0.86 else W.BLUE); w.part = "brow"; w.rod([c + at(24 * i, 104 - 3 * i * i + 7 * i * m, 40) for i in range(-3, 4)], 36, 26, 24, RUG, normal=Z)
        for i in range(17):                                                # ears
            wd = 120 + 90 * math.sin(math.pi * i / 17); o = at(m * (560 + 24 * min(i, 8)), 660 - 30 * i + 40 * math.sin(math.pi * min(1, i / 8)), -30 + 9 * i)
            for j in range(6):
                v = o + X * m * wd * (j / 6) + Z * (18 - 10 * (j - 2.5) ** 2 * 0.6); w.part = "ear"
                if np.linalg.norm(v) < 1120:
                    w.plate(v, Z, X, (wd / 6 * 0.9, 18, 27), W.BLUE if i % 6 == 5 else EAR)
        for j in range(4):                                                 # teeth. it isn't going to
            a = math.pi / 2 + m * (0.34 + 0.16 * j); w.part = "tooth"; w.rod([ring(a, 476 - 2 * i, 262 + 18 * i) for i in range(3)], 34, 24, 18, W.BLUE, normal=ring(a, 1), taper=lambda t: 1.2 - 0.6 * t)
        P = curve([at(330 * m, -560, -60), at(400 * m, -690, 120), at(360 * m, -760, 330)], 600, 1080, 21); tube_(w, P, [(0, 104), (1, 88)], "arm", 28, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DOG, Y); w.part = "paw"; ball(w, at(350 * m, -770, 410), (X, Y, Z), (112, 66, 90), 90, (32, 17, 32), lambda i, d: EAR)
    T = curve([at(-120, -560, -560), at(-400, -380, -640), at(-700, -120, -540), at(-930, 260, -330)], 560, 1090, 22); tube_(w, T, [(0, 72), (0.5, 66), (1, 28)], "tail", 26, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DOG, Z)


def rug(w):
    for i in range(-12, 13):
        for j in range(-9, 10):
            p = at(80 * i, -890, 78 * j); w.part = "rug"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Y, X, (73, 14, 71), W.BLUE if (i % 6 == 0 or j % 6 == 0) else RUG)
    for q in range(11):                                                    # it knows they're there
        a = math.pi + (q + 0.5) / 11 * math.pi; c = at(720 * math.cos(a), -806, 640 * math.sin(a) - 0); w.part = "ball"
        if np.linalg.norm(c) < 1085:
            ball(w, c, (X, Y, Z), (54, 54, 54), 54, (24, 15, 24), lambda i, d: W.BLUE if abs(d[0] - 0.5 * d[1]) < 0.18 else EAR)


def build(w):
    face(w)
    rug(w)
    B.first(w, "nose", "tooth", "eye", "brow", "ear", "face", "paw", "arm", "tail", "ball", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(420, 760, 1060).tolist(), "target": at(140, 620, 150).tolist(), "fov": 78},
    "side": {"pos": at(1080, -160, 520).tolist(), "target": at(300, 60, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Mouse", "Space"))]
HIVES = []
