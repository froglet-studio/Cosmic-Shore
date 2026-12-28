"""A rock hyrax's face with its mouth as wide as it goes and the core coming out of it, which is the song.

It's got as far as the second verse. There's a lot of verses.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hyraxsing"
SEED = 1546
NAME = "He Would Like to Do Another One"
DESCRIPTION = "He's about the size of a loaf and he looks like something you'd find behind the sofa, and his nearest relation's an elephant. Nobody's told the elephant. And he gets up on a rock at night and he sings. It starts off as a squeak, like somebody opening a cupboard, and it does that for a bit, and then there's a snort, and then there's a sort of a wail, and it goes on for five minutes, and it gets louder all the way, because that's how you do it, you save the best bit. He's telling them how big he is and how old he is and that he's got a bad shoulder. It's all in there. And they've studied it, and it's got sentences. And everybody who's camping there has got the pillow over their head. He's stopped. It's gone very quiet. He's only turning over the page."
SUBJECT = "A rock hyrax singing, its whole face with its mouth open."
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Deeptime", "cytoplasm": ("Tooth", "even"), "sky": "Cellos"}
ORIGIN = {
    "maker": "living rock hyraxes, and a rock to stand on",
    "today": "somebody with all the verses",
    "needs": "a heap of boulders on a dry hill, at night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROCK, MOUTH, HYRAX = W.TEAMS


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
    def lip(b):                                                            # how far out the mouth is, this way
        return 452 + 26 * math.cos(2 * b) ** 2
    for k in range(4):
        n = 40 + 3 * k
        for i in range(n):
            b = i / n * math.tau; r = lip(b) - 6 + 17 * k; p = at(r * math.cos(b), r * math.sin(b), 215 + 46 * k * 0.9 - 7 * k * k); w.part = "gum"
            if 480 < np.linalg.norm(p):
                w.plate(p, W.unit(at(-0.75 * math.cos(b), -0.75 * math.sin(b), 1)), at(-math.sin(b), math.cos(b), 0), (30, 15, math.tau * r / n * 0.88), W.BLUE if (i + k) % 8 == 0 else MOUTH)
    for k in range(8):                                                     # like something behind the sofa
        for i in range(56 + 4 * k):
            n = 56 + 4 * k; b = (i + 0.5 * (k % 2)) / n * math.tau; up = max(0, math.sin(b)); r = 545 + (38 + 13 * up) * k; p = at(r * math.cos(b) * 0.98, r * math.sin(b), 350 - 8 * k - 6.0 * k * k); w.part = "face"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(at(math.cos(b) * 0.13 * k, math.sin(b) * 0.13 * k, 1)), at(math.cos(b), math.sin(b), -0.1 * k), (math.tau * r / n * 0.78, 14, 34 + 9 * up), W.BLUE if (7 * i + 3 * k) % 23 == 0 else HYRAX)
    for m in (-1, 1):
        e = at(330 * m, 640, 372)
        for k, C, n in ((30, MOUTH, 6), (58, ROCK, 11), (84, W.BLUE, 15)):
            for i in range(n):
                b = i / n * math.tau; w.part = "eye"; w.plate(e + at(k * math.cos(b), k * math.sin(b), 24 - 0.25 * k), Z, at(-math.sin(b), math.cos(b), 0), (27, 18, math.tau * k / n * 0.88), C)
        for i in range(8):                                                 # two that show
            w.part = "tusk"; w.rod([at((92 + 26 * j) * m, 470 - 34 * i, 420 + 3 * i) for j in range(2)], 30 - 2 * 0, 24, 26 - 1.6 * i, W.BLUE if i % 4 != 3 else ROCK) if i < 6 else None
        for k in range(10):                                                # little round ears
            b = math.pi * (-0.15 + 1.3 * k / 9); c = at(560 * m, 800, 120)
            for rr in (40, 82):
                w.part = "ear"; p = c + at(rr * math.cos(b) * m, rr * math.sin(b), 0)
                if np.linalg.norm(p) < 1120:
                    w.plate(p, Z, at(-math.sin(b) * m, math.cos(b), 0), (36, 18, rr * 0.36), W.BLUE if rr > 50 and k % 3 == 0 else MOUTH if rr < 50 else HYRAX)
        for j in range(5):
            w.part = "whisker"; w.rod([at((300 + 40 * i) * m, 560 - 62 * j - (10 * (j - 1)) * i * 0.6, 424 - 11 * i) for i in range(13) if np.linalg.norm([300 + 40 * i, 560 - 62 * j, 424 - 11 * i]) < 1080], 12, 12, 40, W.BLUE)
        w.part = "nose"
        for k in range(4):
            w.plate(at((30 + 20 * k) * m, 585 + 20 * math.sin(k), 424 - 5 * k), Z, Y, (19, 24, 46 - 7 * k), MOUTH)
    for i in range(9):                                                     # its tongue
        for j in (-2, -1, 0, 1, 2):
            w.part = "tongue"; p = at(54 * j, -420 - 24 * i, 300 + 26 * i - 1.5 * i * i - 5 * j * j)
            if np.linalg.norm(p) > 485 and not (abs(j) == 2 and i > 6):
                w.plate(p, W.unit(at(0, 0.7, 1)), Y, (49, 15, 25), W.BLUE if j == 0 else MOUTH)


def song(w):
    for k in range(7):                                                     # louder all the way
        a0 = 0.7 + 0.86 * k; n = 13 + 2 * k; r = 960; V = [ring(a0 + 0.052 * i, r + 30 * math.sin(0.9 * i + k), 330 + 60 * math.sin(0.45 * i)) for i in range(n)]; w.part = "song"; w.rod([v for v in V if np.linalg.norm(v) < 1108], 16 + 5 * k, 16, 50, lambda i, *_: W.BLUE if i % 3 == 0 else MOUTH, taper=lambda t: 0.4 + 1.2 * t)


def boulders(w):
    for q in range(24):                                                    # a heap of boulders
        a = q * W.GOLDEN; r = 380 + 480 * ((q * 0.7549) % 1); R = 105 + 60 * ((q * 0.5698) % 1); c = at(r * math.cos(a), -800 + 60 * math.sin(2 * q), -160 + 0.75 * r * math.sin(a)); w.part = "rock"
        if np.linalg.norm(c) + R < 1105:
            ball(w, c, (X, Y, Z), (R * 1.2, R * 0.72, R), 74, (R * 0.40, 15, R * 0.40), lambda i, d: W.BLUE if i % 11 == 0 else ROCK)


def build(w):
    face(w)
    song(w)
    boulders(w)
    B.first(w, "eye", "tusk", "nose", "whisker", "ear", "tongue", "gum", "face", "song", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-260, 760, 1080).tolist(), "target": at(-240, 600, 300).tolist(), "fov": 80},
    "side": {"pos": at(960, 200, 680).tolist(), "target": at(200, 100, 150).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Leopard", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
