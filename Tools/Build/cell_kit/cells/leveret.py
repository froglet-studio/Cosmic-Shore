"""Looking down on a baby hare in the long grass, curled up round the core, not moving at all.

It's been told to stay there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leveret"
SEED = 1476
NAME = "It Is Not Lost"
DESCRIPTION = "You've found a baby hare. It's about as big as your hand, it's got its eyes open and its fur on, and it's on its own in the middle of a field with its ears flat, and it's looking at you, and it isn't breathing. You think, oh dear. Don't. It isn't lost. Its brother's over there, and its sister's by the gate, she's put them all in different places so that nobody can find the lot. It hasn't got a smell. She's three fields off, eating, and not looking this way, so as not to give it away. She'll come at sunset. She'll come once, she'll be five minutes. That's all it gets, the milk's like cream. So you go backwards the way you came. It doesn't blink. It's one day old, and it's extremely good at this."
SUBJECT = "A leveret (baby hare) alone in its form in long grass."
PARTS = {"nucleus": "Nowtherace", "membrane": "Thisisyourcard", "cytoplasm": ("Hedgerow", "even"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "living hares with small ones, and somewhere to put them",
    "today": "somebody hiding who's only just been born",
    "needs": "a hollow in a hayfield with somebody in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EAR, GRASS, HARE = W.TEAMS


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


def hare(w):
    A = np.linspace(-0.55, 4.05, 66); P = [ring(a, 690, 0) for a in A]; tube_(w, P, [(0, 112), (0.15, 178), (0.32, 206), (0.55, 178), (0.8, 160), (1, 118)], "hare", 34, 6.5, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HARE, Z)
    a = 4.42; c = ring(a, 705, 110); g = ring(a + math.pi / 2, 1); f = W.unit(g * 0.66 + Z * 0.66 - ring(a, 0.15)); s = W.unit(ring(a, 1) - f * (ring(a, 1) @ f)); u = np.cross(s, f); u = u if u @ Z > 0 or True else -u
    if u @ g > 0:
        u = -u
    w.part = "head"; ball(w, c, (s, u, f), (168, 156, 182), 360, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else HARE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.84 + u * 0.18 + f * 0.46) * 176; d = W.unit(e - c); x = W.unit(np.cross(d, u)); y = np.cross(d, x); w.part = "eye"
        for i in range(12):                                                # it isn't blinking
            b = i / 12 * math.tau; w.plate(hold(e + (x * math.cos(b) + y * math.sin(b)) * 46, 480, 1140), d, y, (24, 24, 24), EAR)
        w.plate(hold(e + d * 8, 480, 1140), d, u, (50, 24, 50), W.BLUE)
        E = [c + u * (128 + 25 * i) + s * m * (74 + 9 * i - 0.5 * i * i) + f * (66 - 1.8 * i * i * 0.6) for i in range(14)]; w.part = "ear"      # flat
        for i, p in enumerate(E):
            h = W.unit(E[min(i + 1, 13)] - E[max(0, i - 1)]); n = W.unit(Z - h * (Z @ h)); v = np.cross(h, n); wd = 112 * math.sin(math.pi * min(1, 0.20 + 0.76 * i / 13))
            for j in (-1, 0, 1):
                w.plate(hold(p + v * j * wd / 3 + Z * 70, 480, 1130), n, h, (wd / 3 * 0.88, 17, 23), W.BLUE if j == 0 and i % 3 == 2 else HARE if i > 11 and False else EAR)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + f * (168 - 5 * i) + s * m * (46 + 21 * i) - u * (30 + 13 * (j - 1) + (j - 1) * 4 * i), 480, 1140) for i in range(7)], 9, 9, 21, EAR)
        w.part = "paw"; w.rod([hold(c + f * (60 + 24 * i) + s * m * 92 - u * 40 - Z * (70 + 4 * i), 480, 1120) for i in range(1, 8)], 62, 46, 24, lambda i, *_: W.BLUE if i == 5 else HARE, normal=Z)
    w.part = "nose"; w.rod([c + f * 186 - u * 26 + s * 14 * i for i in (-1, 0, 1)], 26, 24, 15, EAR, normal=f)
    b = ring(0.55, 820, 90); L = curve([ring(0.05, 860, 80), ring(0.42, 900, 70), ring(0.85, 890, 40), ring(1.05, 860, 10)], 600, 1000, 22); tube_(w, L, [(0, 62), (0.4, 92), (1, 40)], "leg", 28, 8, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else HARE, Z)
    c2 = ring(-0.72, 700, 60); w.part = "scut"; ball(w, c2, (X, Y, Z), (74, 74, 74), 70, (28, 16, 28), lambda i, d: W.BLUE if i % 6 == 0 else EAR)


def grass(w):
    for q in range(230):                                                   # leaning in over the top
        a = q * W.GOLDEN; r = 860 + 150 * ((q * 0.7549) % 1); b = ring(a, r, -330 + 140 * ((q * 0.5698) % 1)); d = W.unit(Z - ring(a, 0.10 + 0.25 * ((q * 0.31) % 1)) + ring(a + math.pi / 2, 0.35 * math.sin(3 * q))); V = [v for v in [b + d * 27 * i - ring(a, 0.55 * i * i * 0.6) for i in range(9 + q % 8)] if 860 < np.linalg.norm(v) < 1122 or v @ Z < 0 and 520 < np.linalg.norm(v) < 1122]; w.part = "blade"
        if len(V) > 3:
            w.rod(V, 34, 12, 27, lambda i, *_, N=len(V): W.BLUE if i == N - 2 else EAR if i > N * 0.42 else GRASS, normal=ring(a, 1), taper=lambda t: 1.3 - 0.95 * t)
    for i in range(420):                                                   # a dent, exactly its size
        a = i * W.GOLDEN; r = 980 * math.sqrt((i + 0.5) / 420); p = ring(a, r, -560 + 330 * (r / 980) ** 2); w.part = "form"
        if 488 < np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(Z - ring(a, 0.65 * r / 980)), ring(a + 0.6, 1), (40, 7, 68), W.BLUE if i % 9 == 0 else GRASS)


def build(w):
    hare(w)
    grass(w)
    B.first(w, "eye", "nose", "whisker", "ear", "head", "paw", "scut", "leg", "hare", "form", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, -860, 980).tolist(), "target": at(-160, -640, 150).tolist(), "fov": 76},
    "ears": {"pos": at(-760, -420, 900).tolist(), "target": at(-420, -560, 140).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Bee", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
