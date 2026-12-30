"""A penguin taking a stone out of its neighbour's nest, while the neighbour's looking the other way.

The core's the nest, and it's nearly all been somebody else's.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pebblethief"
SEED = 1470
NAME = "I Was Just Looking at It"
DESCRIPTION = "There isn't anything to make a nest out of. There's rock, there's ice, and there's stones about so big, and there aren't enough of those. So he's been getting them since October. He gets one and he brings it home in his mouth and he puts it down in front of her and she has a look at it. It keeps the eggs up out of the wet when it thaws. There are good ones down at the beach but it's half a mile, and there's one just here. He walks past it with his flippers in, very slim, looking at the sky. He leans over. Then he's off, and he's got it, and he puts it on his own heap and goes back. While he was out somebody's had two of his. A scientist painted some red. They were all over the colony by Friday."
SUBJECT = "An Adelie penguin stealing pebbles from a neighbour's nest."
PARTS = {"nucleus": "Penguinmarch", "membrane": "Mindthepiano", "cytoplasm": ("Snowday", "even"), "sky": "Whichnumber"}
ORIGIN = {
    "maker": "living penguins, and not quite enough stones",
    "today": "a street where everybody's a burglar",
    "needs": "a nest made out of everybody else's",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHIRT, STONE, COAT = W.TEAMS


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


def penguin(w, P, V, c, f, m, k=1.0):
    n = len(P)
    b = B.Body(B.path(P), V, V, back=Z)
    skin(w, b, len(P), 32, 15, lambda t, d, i, q: ("coat", W.BLUE if i % 7 == 6 else SHIRT if math.cos(d) > 0.30 and t < 0.80 else COAT))
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (146 * k, 138 * k, 160 * k), 300, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else COAT)
    for q in (-1, 1):
        e = c + W.unit(s * q * 0.88 + u * 0.25 + f * 0.34) * 150 * k
        for i in range(10):                                                # a white ring, which makes it look surprised
            a = i / 10 * math.tau; d = W.unit(e - c); x = W.unit(np.cross(d, u)); y = np.cross(d, x); w.part = "eye"; w.plate(hold(e + (x * math.cos(a) + y * math.sin(a)) * 46, 474, 1140), d, y, (27, 26, 22), SHIRT)
        w.part = "eye"; w.plate(hold(e + W.unit(e - c) * 8, 474, 1140), W.unit(e - c), u, (36, 22, 36), W.BLUE)
    w.part = "bill"; w.rod([hold(c + f * (156 * k + 22 * i) - u * 8, 480, 1125) for i in range(6)], 70, 62, 22, lambda i, *_: W.BLUE if i == 5 else STONE, normal=u, taper=lambda t: 1.2 - 0.55 * t)


def pair(w):
    P = curve([at(770, -480, 0), at(860, -180, -10), at(840, 130, 0), at(700, 380, 40), at(540, 500, 90)], 600, 900, 22); penguin(w, P, [(0, 120), (0.3, 208), (0.6, 176), (1, 96)], at(470, 500, 190), W.unit(at(-0.62, -0.72, 0.30)), 1)   # leaning
    P = curve([at(-740, -480, 0), at(-840, -160, -10), at(-790, 180, 0), at(-700, 470, 20), at(-690, 640, 20)], 600, 960, 22); penguin(w, P, [(0, 120), (0.3, 210), (0.6, 176), (1, 96)], at(-690, 700, 70), W.unit(at(-0.92, 0.36, 0.25)), -1)   # looking at the sky
    for x0, m, K in ((900, 1, (0.25, -1)), (-880, -1, (0.05, -1))):
        for z in (-1, 1):
            d = W.unit(at(K[0] * m, K[1], 0.16 * z)); w.part = "flipper"; w.rod([hold(at((840 if m > 0 else 860) * m, 230, 176 * z) + d * 26 * i, 484, 1120) for i in range(15)], 74, 22, 26, lambda i, *_: W.BLUE if i in (5, 11) else COAT, normal=Z, taper=lambda t: 1.1 - 0.55 * t)
            for j in range(3):
                w.part = "foot"; w.rod([hold(at((740 + 20 * z) * m, -588, 110 * z + 40) + W.unit(at(-0.55 * m + 0.35 * (j - 1), 0, 0.8)) * 23 * i, 484, 1110) for i in range(1, 6)], 38, 24, 23, lambda i, *_: W.BLUE if i == 4 else STONE)
    c = at(300, 330, 330); w.part = "loot"; ball(w, hold(c, 540, 1000), (X, Y, Z), (62, 48, 56), 46, (26, 16, 26), lambda i, d: STONE)


def nest(w):
    for q in range(120):                                                   # all accounted for, he thinks
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; th = 1.85 + 0.75 * t; r = 535 + 60 * ((q * 0.5698) % 1); c = at(r * math.sin(th) * math.cos(a), r * math.cos(th), r * math.sin(th) * math.sin(a)); k = 0.8 + 0.5 * ((q * 0.31) % 1); w.part = "stone"
        for i in range(9):
            y = 1 - 2 * (i + 0.5) / 9; b = i * W.GOLDEN; h = math.sqrt(1 - y * y); d = at(h * math.cos(b), y, h * math.sin(b)); w.plate(c + d * np.array([40.0, 40.0, 40.0]) * k, d, W.unit(np.cross(d, at(0.3, 0.2, 0.9))), (36 * k, 15, 36 * k), W.BLUE if i == 0 and q % 3 == 0 else STONE)
    for i in range(-13, 14):
        for j in range(-12, 13):
            x, z = 80 * i + 40 * (j % 2), 80 * j; p = at(x, -640 - 0.00012 * (x * x + z * z) + 10 * math.sin(0.02 * x + 0.01 * z), z); w.part = "ice"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (74, 13, 74), W.BLUE if (i + 2 * j) % 7 == 0 else SHIRT)


def build(w):
    pair(w)
    nest(w)
    B.first(w, "eye", "bill", "loot", "head", "flipper", "foot", "coat", "stone", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "thief": {"pos": at(560, 520, 1060).tolist(), "target": at(500, 420, 140).tolist(), "fov": 78},
    "nest": {"pos": at(60, -120, 1140).tolist(), "target": at(0, -420, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Krill", "Charge"), ("Minnow", "Space"))]
HIVES = []
