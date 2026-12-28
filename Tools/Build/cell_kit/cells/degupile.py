"""Eight degus asleep in a ring round the core with their noses in and their tails out, on top of each other's feet.

There's ten babies in there. Nobody knows whose.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "degupile"
SEED = 1564
NAME = "Somebody Is Lying on My Foot"
DESCRIPTION = "There's a hole on a hill in Chile, and there's eight of them in it. They sing to each other, they've got fifteen different things to say, and it's mostly, is that you. And at night they get in and they lie down, and then somebody comes in late and lies on top of that. So the one underneath gets up and gets on top. It goes round. It's very warm in the middle and there's a draught on the outside, and by the morning everybody's had a go at both. Three of them have had babies, and they've put them all in together, and they feed whatever's nearest. Don't pull them by the tail, it comes off, it's got a little brush on the end and you'd be left holding it. Somebody's awake. It's got somebody's elbow in its ear. It's going to wait and see if it moves. It hasn't. It's saying, is that you."
SUBJECT = "degus huddling asleep in a burrow, Octodon degus, communal nursing, Chile"
PARTS = {"nucleus": "Phonebox", "membrane": "Nobodysneeze", "cytoplasm": ("Hibernation", "even"), "sky": "Hecameoverfaint"}
ORIGIN = {
    "maker": "living degus, and one hole",
    "today": "somebody who came in late",
    "needs": "under a thorn bush on a hill in Chile",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAY, BABY, DEGU = W.TEAMS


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


def degu(w, q):
    a = q / 8 * math.tau + 0.12; tw = 0.34; z0 = 60 if q % 2 else -30; P = curve([ring(a, 590, z0 + 50), ring(a + 0.10, 690, z0 + 60), ring(a + 0.24, 810, z0 + 30), ring(a + tw, 890, z0 - 10)], 540, 930, 19); tube_(w, P, [(0, 74), (0.3, 116), (0.7, 142), (1, 84)], "degu", 28, 4, lambda t, f, i, qq: W.BLUE if i % 5 == 4 else DEGU, Z)
    f = -ring(a - 0.04, 1); f = W.unit(f * 0.75 + ring(a - math.pi / 2, 0.65) + Z * 0.15); c = ring(a - 0.03, 585, z0 + 92); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (80, 72, 90), 130, (25, 9, 25), lambda i, d: W.BLUE if i % 12 == 0 else DEGU)
    w.part = "nose"; w.rod([hold(c + f * (84 + 15 * i) - u * 8, 478, 1100) for i in range(3)], 44, 38, 15, lambda i, *_: BABY if i == 2 else DEGU)
    for m in (-1, 1):
        for i in range(9):                                                 # it's got somebody's elbow in its ear
            e = i / 9 * math.tau; w.part = "ear"; w.plate(c + s * m * 74 + u * 58 - f * 26 + (s * math.cos(e) + f * math.sin(e)) * 30, W.unit(u + s * m * 0.3), -s * math.sin(e) + f * math.cos(e), (28, 17, 20), W.BLUE if i % 4 == 0 else BABY)
        o = W.unit(s * m * 0.76 + u * 0.50 + f * 0.42); g = W.unit(np.cross(u, o)); w.part = "eye"
        if q == 5:
            w.plate(c + o * 92, o, f, (34, 22, 34), BABY); w.plate(c + o * 112, o, f, (17, 16, 17), W.BLUE)
        else:
            w.rod([c + o * 94 + g * 13 * k - u * (6 - 3 * k * k) for k in (-1, 0, 1)], 18, 20, 13, BABY, normal=o)
        w.part = "whisker"
        for j in (-1, 1):
            w.rod([hold(c + f * 88 + s * m * (34 + 19 * i) + u * 7 * j * i * 0.5, 478, 1100) for i in range(5)], 9, 9, 19, W.BLUE)
        w.part = "foot"; w.rod([P[-3] + ring(a + 1.3 * m, 1) * (96 + 21 * i) + Z * (12 - 14 * i) for i in range(4)], 42, 24, 21, lambda i, *_: BABY if i > 1 else DEGU)
    T = [ring(a + tw + 0.035 * i, 940 + 15 * i - 0.4 * i * i, z0 - 20 + 5 * i) for i in range(10)]; w.part = "tail"; w.rod([v for v in T if np.linalg.norm(v) < 1090], 34, 32, 36, lambda i, *_: W.BLUE if i % 3 == 2 else DEGU); e = T[7]
    for i in range(12):                                                    # a little brush on the end
        o = W.unit(ring(a + tw + 0.9 * math.sin(i * W.GOLDEN) + 0.9, 1) + Z * math.cos(i * W.GOLDEN) * 0.8); w.part = "brush"; V = [e + o * (20 + 22 * j) for j in range(3)]; w.rod([hold(v, 484, 1110) for v in V], 18, 15, 20, W.BLUE if i % 4 == 0 else BABY)


def babies(w):
    for q in range(10):
        a = q / 10 * math.tau + 0.05; c = ring(a, 500 + 22 * (q % 2), 235 + 14 * math.sin(3 * q)); d = ring(a + 1.2 + math.sin(2 * q), 1); s = np.cross(Z, d); w.part = "baby"; ball(w, c, (s, Z, d), (38, 34, 58), 60, (22, 17, 22), lambda i, dd: W.BLUE if i % 8 == 0 else BABY); h = c + d * 66 + Z * 5; ball(w, h, (s, Z, d), (28, 26, 32), 28, (19, 13, 19), lambda i, dd: BABY)
        for m in (-1, 1):
            w.part = "babyear"; w.plate(h + s * m * 24 + Z * 26, W.unit(Z + s * m), d, (18, 14, 18), W.BLUE)


def hay(w):
    for i in range(620):
        a = i * W.GOLDEN; r = 470 + 580 * math.sqrt((i + 0.5) / 620); p = ring(a, r, -270 + 90 * ((r - 470) / 580) ** 2 + 20 * math.sin(7 * a)); b = a + math.pi / 2 + 0.6 * math.sin(3.7 * i); w.part = "hay"
        if np.linalg.norm(p) < 1098:
            w.rod([p + (ring(b, 1) + Z * 0.12 * math.sin(i)) * 38 * j for j in (-1, 0, 1)], 18, 15, 38, W.BLUE if i % 9 == 0 else HAY)


def build(w):
    for q in range(8):
        degu(w, q)
    babies(w)
    hay(w)
    B.first(w, "eye", "nose", "ear", "babyear", "baby", "whisker", "head", "foot", "brush", "tail", "degu", "hay")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(-460, -260, 820).tolist(), "target": at(-420, -300, 120).tolist(), "fov": 84},
    "babies": {"pos": at(360, 420, 720).tolist(), "target": at(330, 360, 160).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Gecko", "Space"))]
HIVES = []
