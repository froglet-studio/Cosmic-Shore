"""Fourteen wildebeest going round the core in single file, and somebody waiting in the river underneath.

The one in front was pushed.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gnucrossing"
SEED = 1410
NAME = "They Are All Going Because He Went"
DESCRIPTION = "There's a million and a half of them on the bank, and none of them wants to. They've been here since yesterday. They come down to the edge and look at the water, and they all remember something at the top and go back up. The grass is on the other side. It was on this side in March, and it'll be on this side again in December, and they've been following it round in a circle for a million years, and there isn't a first one. There's just the one who's standing there when the ones behind lean. He's gone. He's in the air, with his beard, looking like a cow that's been put together by a committee. So now everybody has. The crocodile's been waiting since last year. It's got one meal in the diary and here it comes."
SUBJECT = "Wildebeest (gnus) crossing a river on migration, with crocodiles."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Herds", "cytoplasm": ("Bailing", "even"), "sky": "Wideopen"}
ORIGIN = {
    "maker": "living wildebeest, and a river with somebody in it",
    "today": "a crowd with no first person",
    "needs": "a plain that everybody walks round for ever",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MANE, RIVER, GNU = W.TEAMS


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


def gnu(w, a, k, beat):
    """Running on the inside of nothing: its feet are to the core."""
    r0 = 800; o = lambda b: at(math.cos(b), math.sin(b), 0); g = -at(-math.sin(a), math.cos(a), 0); up = o(a); c = up * (r0 + 26 * math.sin(beat)); z = 60 * math.sin(2.3 * beat); c = c + Z * z; tilt = 0.20 * math.cos(beat); f = W.unit(g + up * tilt); u = W.unit(up - g * tilt); w.part = "gnu"
    for i in range(7):                                                     # high in front and nothing much behind
        x = 88 - 31 * i; r = (62, 80, 78, 66, 58, 54, 42)[i] * k
        for q in range(9):
            t = q / 9 * math.tau; d = u * math.cos(t) + Z * math.sin(t) * 0.68; w.plate(hold(c + f * x * k + u * (16 - 4 * i) + d * r, 480, 1125), W.unit(d), f, (r * 0.62, 15, 28 * k), W.BLUE if i in (2, 5) and q % 2 else GNU)
    n0 = c + f * 104 * k + u * 40 * k; h = c + f * 150 * k + u * 20 * k; hf = W.unit(f * 0.62 - u * 0.78); w.part = "neck"; w.rod([n0, n0 + f * 24 * k - u * 4], 70 * k, 54 * k, 23, GNU); w.part = "head"; w.rod([hold(h + hf * 22 * i, 480, 1125) for i in range(6)], 50 * k, 44 * k, 21, lambda i, *_: MANE if i > 3 else GNU, normal=W.unit(f + u * 0.8), taper=lambda t: 1.15 - 0.3 * t)
    for m in (-1, 1):
        w.part = "horn"; w.rod([hold(h - hf * 14 + Z * m * (30 + 17 * i) + u * (18 - 14 * math.sin(math.pi * i / 4) + (15 * (i - 2) if i > 2 else 0)), 480, 1130) for i in range(5)], 17, 17, 18, lambda i, *_: W.BLUE if i == 4 else MANE); w.part = "eye"; w.plate(hold(h + hf * 26 + Z * m * 30 * k, 480, 1130), Z * m, hf, (15, 14, 15), W.BLUE)
        s = math.sin(beat + (0.6 if m > 0 else 0)); w.part = "leg"
        for x, sw in ((66, 0.9 * s + 0.25), (-86, -0.9 * s - 0.2)):
            d1 = W.unit(-u + f * sw); q0 = c + f * x * k - u * 44 * k + Z * m * 28 * k; K = [q0 + d1 * 22 * i for i in range(4)]; d2 = W.unit(-u - f * (0.7 if x > 0 else 0.9) * abs(s)); K += [K[-1] + d2 * 21 * (i + 1) for i in range(4)]; w.rod([hold(v, 480, 1125) for v in K], 22 * k, 22 * k, 20, lambda i, *_: MANE if i > 5 else W.BLUE if i == 3 else GNU)
    for i in range(5):
        w.part = "mane"; w.rod([hold(c + f * (118 - 25 * i) * k + u * (86 - 6 * i + 17 * j) * k, 480, 1125) for j in range(2)], 19, 15, 16, MANE, normal=Z); w.part = "beard"; w.rod([hold(c + f * (112 - 24 * i) * k - u * (62 + 18 * j) * k, 480, 1125) for j in range(2)], 19, 15, 17, MANE, normal=Z)
    w.part = "tail"; w.rod([hold(c - f * (112 + 18 * i) * k + u * (14 - 12 * i + 0) * k, 480, 1125) for i in range(5)], 14, 14, 19, lambda i, *_: MANE if i > 2 else GNU)


def river(w):
    for i in range(-15, 16):
        for j in range(-13, 14):
            x, z = 72 * i + 36 * (j % 2), 74 * j; p = at(x, -935 + 13 * math.sin(0.6 * j + 0.3 * i) - 0.00004 * (x * x + z * z), z); w.part = "river"
            if np.linalg.norm(p) < 1112 and (i * 5 + 3 * j) % 7:
                w.plate(p, W.unit(at(0, 1, -0.12 * math.cos(0.6 * j))), X, (64, 20, 40 if j % 2 else 62), W.BLUE if (i + 2 * j) % 6 == 0 else RIVER)
    for m in (-1, 1):                                                      # the two sides of it
        for k in range(7):
            for j in range(-9, 10):
                p = at(m * (720 + 34 * k + 20 * math.sin(j + k)), -720 + 52 * k, -160 + 70 * j - 40 * k); w.part = "bank"
                if 1112 > np.linalg.norm(p) > 940 and p @ Z < 330:
                    w.plate(p, W.unit(at(-m * 0.8, 0.6, 0)), Z, (50, 24, 62), W.BLUE if (j + 2 * k) % 9 == 0 else RIVER if (j + k) % 3 else GNU)


def crocodile(w, c, f, k):
    s = np.cross(Y, f); w.part = "crocodile"; w.rod([hold(c + f * 24 * i * k, 520, 1112) for i in range(9)], 92 * k, 26, 23 * k, lambda i, *_: W.BLUE if i % 4 == 3 else MANE, normal=Y, taper=lambda t: 1.15 - 0.6 * t); d = W.unit(f + Y * 0.55); w.rod([hold(c + d * 24 * i * k + Y * 34, 520, 1112) for i in range(1, 9)], 88 * k, 24, 23 * k, lambda i, *_: W.BLUE if i % 4 == 2 else MANE, normal=Y, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):
        w.part = "tooth"
        for i in range(2, 8):
            w.plate(hold(c + f * 24 * i * k + s * m * (44 - 3.4 * i) * k + Y * 24, 520, 1112), s * m, Y, (13, 13, 19), GNU if False else RIVER)
        w.part = "croc eye"; w.plate(hold(c + d * 20 * k + s * m * 32 * k + Y * 64, 520, 1112), W.unit(Y + s * m), f, (28, 26, 28), GNU); w.part = "back"; w.rod([hold(c - f * (26 + 25 * i) + s * m * 22 + Y * (10 - 1.2 * i), 520, 1112) for i in range(9)], 24, 26, 20, lambda i, *_: W.BLUE if i % 3 == 2 else MANE)


def build(w):
    for q in range(14):
        a = -math.pi / 2 + 0.36 + q * (math.tau - 0.72) / 13; gnu(w, a, 1.10 if q % 3 else 1.0, 1.9 * q)
    crocodile(w, at(210, -880, 330), W.unit(at(-0.75, 0.0, 0.66)), 1.15); crocodile(w, at(-330, -890, 160), W.unit(at(0.6, 0, 0.8)), 1.0)
    river(w)
    B.first(w, "eye", "horn", "head", "neck", "beard", "gnu", "mane", "leg", "tail", "croc eye", "tooth", "crocodile", "back", "bank", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(420, 760, 900).tolist(), "target": at(420, 680, 0).tolist(), "fov": 78},
    "river": {"pos": at(60, -560, 1000).tolist(), "target": at(0, -860, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Mayfly", "Time"), ("Beetle", "Charge"), ("Minnow", "Space"))]
HIVES = []
