"""A bald red face looking out of a great deal of fur, and the core is its nose.

It's meant to be that colour. It's the ones who aren't that you want to worry about.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "uakariface"
SEED = 1515
NAME = "He Has Been Told About the Sun"
DESCRIPTION = "There's a tree standing in the river up to its neck, it's flooded, it does that half the year. And in the top of it there's a man of about seventy who's fallen asleep on a beach. That's what you see. He's bald and he's as red as a post box, and he's got a big ginger coat on, with the collar up. He looks at you. He looks as if you'd asked him for money. It's a monkey. It's blood, it's all just under the skin, and the redder he is the better he's feeling, so if there's one who's gone a bit pink they all give him a wide berth, and nobody marries him. He's got hardly any tail. All the others have got a lovely tail. He's got a nut that you couldn't open with a hammer, and he puts it in his mouth, and there's a crack, and he goes on looking at you."
SUBJECT = "The face of a bald uakari monkey."
PARTS = {"nucleus": "Bellowscamera", "membrane": "Whosthere", "cytoplasm": ("Lastofafly", "even"), "sky": "Shafts"}
ORIGIN = {
    "maker": "a living uakari, and a forest standing in a river",
    "today": "somebody who's feeling very well, thank you",
    "needs": "the top of a drowned forest",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, WOOD, FACE = W.TEAMS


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
    for k in range(12):                                                    # bald, and as red as that
        r0 = 462 + 26 * k; z = 260 - 40 * k; n = int(math.tau * r0 / 48)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; up = max(0.0, math.sin(a)); r = r0 * (1 + 0.80 * up ** 1.3 * min(1, k / 7) + 0.05 * max(0, -math.sin(a))); p = ring(a, r, z + 150 * up * min(1, k / 7)); w.part = "face"
            if np.linalg.norm(p) < 1100 and not (k > 8 and up < 0.2):
                w.plate(p, W.unit(Z * 0.8 + ring(a, 0.75)), ring(a, 1), (math.tau * r / n * 0.87, 13, 50), W.BLUE if k % 4 == 3 and math.sin(a) > 0.25 else FACE)
    for m in (-1, 1):
        c = at(205 * m, 520, 350); o = W.unit(at(0.12 * m, 0.1, 1)); w.part = "eye"
        for k in range(1, 4):
            for i in range(6 * k):
                a = i / (6 * k) * math.tau; d = X * math.cos(a) + Y * math.sin(a); w.plate(c + d * 25 * k + o * (60 - 8 * k), o, d, (24, 20, 22), W.BLUE if k < 2 else LEAF)
        w.part = "brow"; w.rod([c + at((-90 + 26 * i) * m, 100 + 26 * math.sin(math.pi * i / 7), 10) for i in range(8)], 46, 34, 27, lambda i, *_: W.BLUE if i in (0, 7) else FACE, normal=Z)
        w.part = "cheek"; ball(w, at(430 * m, 90, 270), (X, Y, Z), (92, 124, 80), 100, (30, 15, 30), lambda i, d: FACE if i % 7 else W.BLUE)
        E = [at((690 + 44 * math.sin(math.pi * i / 9)) * m, 420 - 27 * i, 60) for i in range(10)]; w.part = "ear"; w.rod(E, 60, 34, 27, lambda i, *_: W.BLUE if i % 4 == 0 else FACE, normal=Z)
    for i in range(23):                                                    # as if you'd asked him for money
        t = i / 22 * 2 - 1; w.part = "mouth"; w.plate(at(300 * t, -520 - 62 * t * t, 290 - 90 * t * t), Z, Y, (25, 26, 34), W.BLUE); w.part = "lip"
        for q in (-1, 1):
            w.plate(at(310 * t, -520 - 62 * t * t + 50 * q, 296 - 90 * t * t), Z, Y, (26, 26, 44), LEAF if q < 0 else FACE)
    for q in range(330):                                                   # with the collar up
        a = q * W.GOLDEN; v = (q * 0.7549) % 1; r = 720 + 230 * v; d = ring(a, 1)
        if math.sin(a) > 0.62 + 0.1 * v:
            continue
        b = d * r + Z * (-60 - 110 * v); g = W.unit(d + Z * 0.15 - Y * 0.45); V = [b + g * (18 + 29 * i) - Y * 1.4 * i * i for i in range(5)]; w.part = "fur"
        if all(500 < np.linalg.norm(p) < 1100 for p in V):
            w.rod(V, 34, 13, 29, lambda i, *_: W.BLUE if i == 4 and q % 3 == 0 else WOOD, normal=Z, taper=lambda t: 1.25 - 0.7 * t)


def river(w):
    for K, r in (([at(-1000, -500, 330), at(-600, -780, 420), at(0, -880, 440), at(600, -780, 420), at(1000, -470, 330)], 66), ([at(-880, 420, -480), at(-420, 800, -500), at(200, 900, -420), at(700, 720, -380)], 58)):
        P = curve(K, 700, 1070, 24); tube_(w, P, [(0, r * 0.6), (0.5, r), (1, r * 0.5)], "bough", 32, 12, lambda t, f, i, q: W.BLUE if i % 7 == 6 else WOOD, Z)
        for i in range(2, len(P) - 1, 2):
            for m in (-1, 0, 1):
                o = W.unit(at(0.6 * m, 0.8 * math.sin(2.7 * i + m), 0.7 * math.cos(1.9 * i))); v = P[i] + o * (r + 50); w.part = "leaf"
                if 520 < np.linalg.norm(v) < 1100:
                    w.plate(v, W.unit(Z + o * 0.4), o, (52, 15, 92), W.BLUE if (i + m) % 5 == 0 else LEAF)
    for m in (-1, 1):                                                      # and he's holding on to it
        for i in range(4):
            w.part = "finger"; w.rod([hold(at((330 + 52 * i) * m, -720 + 8 * i + 60 * math.sin(0.5 * j), 440 + 66 * math.cos(0.5 * j)), 500, 1100) for j in range(6)], 42, 32, 31, lambda j, *_: W.BLUE if j == 4 else FACE)
    c = at(20, -700, 560); w.part = "nut"; ball(w, c, (X, Y, Z), (66, 58, 60), 60, (27, 16, 27), lambda i, d: W.BLUE if abs(d[1]) < 0.15 else LEAF)


def build(w):
    face(w)
    river(w)
    B.first(w, "eye", "mouth", "lip", "brow", "cheek", "ear", "nut", "finger", "face", "bough", "leaf", "fur")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 420, 1080).tolist(), "target": at(0, 60, 100).tolist(), "fov": 92},
    "nut": {"pos": at(160, -420, 1130).tolist(), "target": at(0, -640, 420).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("TreeFrog", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
