"""A cow, face to face, with her tongue out and up and round, and the core is her nose.

She can reach. She can reach the one next to it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cownose"
SEED = 1480
NAME = "She Does Each One in Turn"
DESCRIPTION = "She's come over to have a look at you. They all have, there's fourteen of them, they've stopped just there in a half circle, and they're blowing. Nobody wants to be in front. She's in front. She's got eyelashes. She's got a number in both ears. And then out comes this tongue, it's as long as your arm, it's grey, it's like a sock with somebody's hand in it, and it goes up one side of her nose, right in, and round, and then up the other. She isn't thinking about it. She's still looking at you. It's because of the smell of you, she wants to get it clear. It's always wet, that nose, and no two are the same, it's got a print on it like a finger. If you put your hand out they'll all jump. Then they'll all come back."
SUBJECT = "A cow licking its own nose with its tongue up its nostril."
PARTS = {"nucleus": "Itisgreener", "membrane": "Sunflowers", "cytoplasm": ("Meadow", "even"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "living cows, and a gate to look over",
    "today": "somebody very large who's shy",
    "needs": "a face as big as a field",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TONGUE, MEADOW, COW = W.TEAMS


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
    for k in range(13):                                                    # all of it, going back
        r0 = 455 + 24 * k; z = 90 - 42 * k; n = int(math.tau * r0 / 48)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; up = max(0, math.sin(a)); dn = max(0, -math.sin(a)); r = r0 * (1 + 0.42 * up ** 2 * min(1, k / 7) - 0.10 * dn * min(1, k / 5) - 0.07 * abs(math.cos(a)) * (k > 6)); p = ring(a, r, z); blaze = abs(p @ X) < 105 + 10 * k and up > 0.2; patch = math.sin(0.011 * (p @ X) + 1.4) * math.cos(0.010 * (p @ Y) + 0.05 * k) > 0.45; w.part = "face"
            if np.linalg.norm(p) > 1080:
                continue
            w.plate(p, W.unit(Z * 0.8 + ring(a, 0.7)), ring(a, 1), (math.tau * r / n * 0.86, 13, 50), MEADOW if (blaze and k > 1) else W.BLUE if k % 5 == 4 else TONGUE if False else COW)
    for m in (-1, 1):
        c = at(400 * m, 520, -60); w.part = "eye"; ball(w, c, (X, Y, Z), (92, 80, 84), 110, (28, 18, 28), lambda i, d: MEADOW); w.rod([c + X * 20 * i + Z * 104 for i in range(-2, 3)], 38, 24, 20, W.BLUE, normal=Z)
        for i in range(9):                                                 # she's got eyelashes
            b = 0.35 + 2.4 * i / 8; w.part = "lash"; w.rod([c + at(math.cos(b), math.sin(b), 0) * (100 + 20 * j) + Z * (66 - 5 * j) for j in range(4)], 14, 15, 20, lambda j, *_: W.BLUE if j == 3 else MEADOW)
        E = [at(m * (560 + 27 * i), 640 - 9 * i - 0.6 * i * i, -300 + 4 * i) for i in range(15)]
        for i, p in enumerate(E):
            wd = 210 * math.sin(math.pi * min(1, 0.20 + 0.76 * i / 14)) ** 0.8
            for j in range(5):
                v = p + Y * wd * (j - 2) / 5 + Z * (36 - 9 * (j - 2) ** 2); w.part = "ear"
                if np.linalg.norm(v) < 1125:
                    w.plate(v, Z, X, (wd / 5 * 0.88, 16, 24), W.BLUE if i % 5 == 4 else COW)
        for i in range(4):                                                 # and a number
            for j in range(3):
                w.part = "tag"; w.plate(at(m * (690 + 34 * (j - 1)), 500 - 34 * i, -210), Z, Y, (31, 22, 31), W.BLUE if (i + j) % 3 == 1 else TONGUE)
        H = [at(m * (250 + 24 * i + 0.6 * i * i), 830 + 24 * i - 0.5 * i * i, -350) for i in range(9)]; w.part = "horn"; w.rod([h for h in H if np.linalg.norm(h) < 1120], 62, 58, 26, lambda i, *_: W.BLUE if i % 3 == 2 else MEADOW, taper=lambda t: 1.2 - 0.75 * t)
        for i in range(16):                                                # nostril, one each side of you
            a = i / 16 * math.tau; w.part = "nostril"; w.plate(at(m * 445 + 52 * math.cos(a) * 0.8, -60 + 92 * math.sin(a), 200), Z, W.unit(at(math.cos(a), math.sin(a), 0)), (32, 34, 26), W.BLUE if i % 5 == 0 else COW)


def tongue(w):
    K = curve([at(-60, -500, 60), at(-20, -640, 230), at(200, -650, 380), at(440, -470, 430), at(560, -200, 400), at(520, 20, 330), at(455, 110, 280)], 500, 800, 19)
    for i, p in enumerate(K):
        g = W.unit(K[min(i + 1, len(K) - 1)] - K[max(i - 1, 0)]); t = i / (len(K) - 1); n = W.unit(p - g * (p @ g)); s = np.cross(g, n); wd = 260 * (1 - t) ** 0.55 * (1 - 0.15 * t) + 52
        for j in range(-3, 4):
            w.part = "tongue"; w.plate(hold(p + s * wd * j / 7 - n * 2.2 * j * j, 484, 1120), n, g, (wd / 7 * 0.88, 26, 18), W.BLUE if j == 0 and i % 3 else TONGUE)
    for q in range(13):                                                    # chin
        a = -math.pi / 2 + 0.085 * (q - 6)
        for k in range(4):
            w.part = "chin"; w.plate(ring(a, 700 + 44 * k, 10 - 60 * k), W.unit(Z - Y * 0.5), Y, (58, 16, 42), W.BLUE if k == 2 else MEADOW if abs(q - 6) < 3 else COW)


def meadow(w):
    for i in range(-13, 14):
        for j in range(-6, 7):
            x, z = 78 * i + 39 * (j % 2), 82 * j - 120; p = at(x, -900 + 12 * math.sin(3 * i + 5 * j), z); w.part = "meadow"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (70, 14, 74), W.BLUE if (i + 2 * j) % 9 == 0 else MEADOW)
                w.part = "grass"; w.rod([p + W.unit(Y + X * 0.3 * math.sin(3 * i + j)) * (20 + 22 * q) for q in range(3 + (i + j) % 3)], 24, 13, 22, MEADOW, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):                                                      # two of the other thirteen
        c = at(880 * m, -330, -420); w.part = "herd"; ball(w, c, (X, Y, Z), (110, 130, 110), 110, (40, 18, 40), lambda i, d: MEADOW if abs(d[0]) < 0.25 else COW); w.rod([c + at(24 * i, -70, 118) for i in range(-2, 3)], 60, 40, 24, W.BLUE, normal=Z)
        for q in (-1, 1):
            w.rod([hold(c + at(q * (120 + 22 * i), 60 - 3 * i, 0), 480, 1120) for i in range(3)], 44, 16, 22, COW, normal=Z)


def build(w):
    face(w)
    tongue(w)
    meadow(w)
    B.first(w, "tongue", "nostril", "eye", "lash", "tag", "horn", "ear", "chin", "face", "herd", "grass", "meadow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(560, 700, 900).tolist(), "target": at(340, 520, -150).tolist(), "fov": 76},
    "tongue": {"pos": at(620, -520, 960).tolist(), "target": at(260, -430, 330).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Hare", "Space"))]
HIVES = []
