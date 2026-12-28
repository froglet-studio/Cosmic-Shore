"""A dog's face with its head right over on one side, and the core for its nose.

You said something. It's nearly got it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "doghead"
SEED = 1533
NAME = "You Said a Word It Knows"
DESCRIPTION = "You were only talking. You were on the telephone, and you were saying it had been a long week, and you said you might go for a walk. And there's a face. It wasn't there before. It's got its head over on one side as far as it'll go, one ear's up and one's fallen over, and it's looking at your mouth. It heard one. It was in the middle, there, it went past very quickly. So it puts its head over on the other side in case it comes out of that ear. You've said no. You've said not now, you've said later, and it's got later, it's been told that one before. And now you're spelling it. You've spelt it out loud to somebody, one letter at a time, and it's gone to get the lead."
SUBJECT = "A dog tilting its head on one side at the word walk, a whole face."
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Justtheonebiscuit", "cytoplasm": ("Paw", "even"), "sky": "Hehasseenyou"}
ORIGIN = {
    "maker": "living dogs, and somebody on the telephone",
    "today": "somebody who's nearly got it",
    "needs": "a kitchen, about four o'clock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PATCH, TILE, COAT = W.TEAMS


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


R_ = math.radians(24)                                                      # as far as it'll go
S_ = np.array([math.cos(R_), math.sin(R_), 0.0]); U_ = np.array([-math.sin(R_), math.cos(R_), 0.0])


def pt(x, y, z):
    return at(*(S_ * x + U_ * y + np.array([0, 0, z])))


def vec(x, y, z):
    return W.unit(pt(x, y, z))


def face(w):
    for k in range(9):                                                     # a whole face, round the nose
        r = 436 + 50 * k; n = int(math.tau * r / 54); t = k / 8
        for i in range(n):
            b = (i + 0.5 * (k % 2)) / n * math.tau; x, y = r * math.cos(b), r * math.sin(b); p = pt(x, y, 330 - 250 * t ** 1.8); w.part = "face"
            blaze = abs(x) < 70 + 0.10 * max(0, y - 420) and y > 0; side = math.hypot(x - 340, y - 480) < 215
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(pt(x * 0.45 * t, y * 0.45 * t, 330)), vec(x, y, -120 * t), (math.tau * r / n * 0.88, 14, 45), W.BLUE if blaze or (k == 8 and i % 4 == 0) else PATCH if side else COAT)
    for m in (-1, 1):
        e = pt(340 * m, 480, 285); o = vec(0.10 * m, 0.10, 1)
        for k, C, n in ((38, W.BLUE, 7), (72, TILE, 13), (104, W.BLUE, 17)):
            for i in range(n):
                b = i / n * math.tau; d = S_[0] * 0 + vec(math.cos(b), math.sin(b), 0); w.part = "eye"; w.plate(e + d * k + o * (34 - 0.3 * k), o, vec(-math.sin(b), math.cos(b), 0), (31, 18, math.tau * k / n * 0.88), C)
        w.part = "eye"; w.plate(e + o * 40, o, vec(0, 1, 0), (44, 20, 44), TILE); w.part = "brow"; w.rod([pt((340 + 30 * (i - 3)) * m, 640 + 24 * m - 5 * (i - 3) ** 2, 262) for i in range(7)], 40, 28, 31, W.BLUE if m < 0 else COAT, normal=o)
    for m in (-1, 1):                                                      # cheeks, and where the whiskers go
        for i in range(9):
            for j in range(4):
                b = math.radians(-90 + m * (14 + 13 * i)); r = 468 + 40 * j; w.part = "lip"; p = pt(r * math.cos(b), r * math.sin(b) - 24 * math.sin(math.pi * i / 8), 400 - 26 * j)
                if np.linalg.norm(p) > 500:
                    w.plate(p, vec(0.5 * math.cos(b), 0.5 * math.sin(b), 1), vec(-math.sin(b), math.cos(b), 0), (37, 16, 94 + 8 * j), W.BLUE if (2 * i + j) % 5 == 0 else COAT)
        for j in range(3):
            w.part = "whisker"; w.rod([pt((470 + 37 * i) * m, -130 - 62 * j - 6 * i * (j - 0.4), 330 - 14 * i) for i in range(9)], 12, 12, 37, W.BLUE)
    for i in range(12):                                                    # the end of its tongue
        for j in range(-2, 3):
            w.part = "tongue"; p = pt(37 * j, -560 - 27 * i, 340 + 8 * math.sin(0.5 * i) - 4 * j * j); ed = abs(j) == 2 and i > 9
            if not ed and np.linalg.norm(p) < 1110:
                w.plate(p, vec(0, 0.1, 1), vec(0, 1, 0), (33, 16, 24), W.BLUE if j == 0 and i < 9 else TILE)


def ears(w):
    for i in range(11):                                                    # one ear's up
        t = i / 10; wd = 150 * (1 - t) ** 0.8 + 16
        for j in range(-2, 3):
            p = pt(-470 + 40 * t + wd * j / 2, 640 + 36 * i, 90 - 30 * t); w.part = "ear"
            if np.linalg.norm(p) < 1125:
                w.plate(p, vec(0.1, 0, 1), vec(0.1, 1, 0), (wd / 2 * 0.86, 20, 34), TILE if abs(j) < 2 and i < 8 else W.BLUE if i % 3 == 2 else COAT)
    Q = [np.array(q, float) for q in ((420, 660), (560, 770), (720, 780), (820, 680), (860, 540), (870, 400), (860, 270))]
    for i in range(19):                                                    # and one's fallen over
        t = i / 18 * 5.999; k = int(t); p0 = Q[k] + (Q[k + 1] - Q[k]) * (t - k); d = Q[min(k + 1, 6)] - Q[max(k - 1, 0)]; d = d / np.linalg.norm(d); g = np.array([-d[1], d[0]]); wd = 118 * math.sin(math.pi * (0.22 + 0.70 * i / 18)) + 12
        for j in range(-2, 3):
            x, y = p0 + g * wd * j / 2; p = pt(x, y, 150 + 9 * i - 5 * j * j); w.part = "ear"
            if np.linalg.norm(p) < 1125:
                w.plate(p, vec(0.15, 0.1, 1), vec(d[0], d[1], 0), (wd / 2 * 0.86, 20, 44), W.BLUE if i in (6, 12) else PATCH)
    P = curve([pt(60, -560, -250), pt(140, -790, -200), pt(200, -960, -140)], 620, 1000, 21); tube_(w, P, [(0, 260), (1, 300)], "neck", 40, 14, lambda t, f, i, q: PATCH if 4 <= i <= 6 else W.BLUE if i % 6 == 5 else TILE, Z)   # it has got its jumper on


def kitchen(w):
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(82 * i, 82 * j, -640); w.part = "tile"
            if 700 < np.linalg.norm(p) and math.hypot(82 * i, 82 * j) > 880 and np.linalg.norm(p) < 1098:
                w.plate(p, Z, Y, (74, 11, 74), W.BLUE if (i + j) % 7 == 0 else TILE if (i + j) % 2 else PATCH)
    for q in range(40):                                                    # the words, going past very quickly
        a = q / 40 * math.tau; r = 960 + 40 * math.sin(5 * a); p = ring(a, r, 330 + 60 * math.sin(3 * a)); w.part = "word"; g = ring(a + math.pi / 2, 1)
        if np.linalg.norm(p) < 1115:
            w.rod([p + g * 24 * i for i in range(2 + q * 7 % 4)], 26, 18, 24, W.BLUE if q == 9 else PATCH, normal=Z)


def build(w):
    face(w)
    ears(w)
    kitchen(w)
    B.first(w, "eye", "brow", "whisker", "tongue", "lip", "ear", "word", "neck", "face", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-260, 560, 1010).tolist(), "target": at(-260, 420, 200).tolist(), "fov": 82},
    "side": {"pos": at(900, 160, 760).tolist(), "target": at(200, 160, 120).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Butterfly", "Space"))]
HIVES = []
