"""A zebra foal going round the core with its nose up against its mother's, reading her, seen from above.

She won't let it look at anybody else till it's learnt it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "zebrafoal"
SEED = 1559
NAME = "I Would Know You Anywhere"
DESCRIPTION = "It's up. It took eleven minutes. It's all leg, it's brown where she's black, and it's looking for its mother, and there's two hundred of them. They've all got stripes on. So the first thing she does is she gets in the way. She stands in front of it, whichever way it looks, she goes round, and if her sister comes over to see she's sent off with her ears back. It's got to be only her. It's got a day, about. It has a good look at her shoulder, there's a bit there like a letter Y, and there's how it goes over her back, and there's what she sounds like. She smells of her. Nobody's got the same ones. And then she steps out of the way, and there's all of them. And it goes straight past a hundred and ninety-nine zebras and it puts its head under the right one. It was easy. She was the one that looked like that."
SUBJECT = "newborn zebra foal imprinting on its mother's stripes, mare keeping the herd away, Serengeti"
PARTS = {"nucleus": "Rockinghorse", "membrane": "Plains", "cytoplasm": ("Firstouting", "even"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "living zebras, and one who's just got here",
    "today": "somebody eleven minutes old",
    "needs": "short grass in the Serengeti, early on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLAIN, FOAL, ZEBRA = W.TEAMS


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


def zebra(w, a0, a1, r, k, C, tag, bend):
    P = curve([ring(math.radians(a0 + (a1 - a0) * t), r - 12 * math.sin(math.pi * t), 50) for t in np.linspace(0, 1, 14)], 540, 960, 20); sg = 1 if a1 < a0 else -1
    tube_(w, P, [(0, 74 * k), (0.12, 88 * k), (0.3, 150 * k), (0.6, 158 * k), (0.88, 150 * k), (1, 84 * k)], tag, 29, 13, lambda t, f, i, q: W.BLUE if (i + int(1.2 * math.cos(f))) % 4 < 2 else C, Z)
    a = math.radians(a0 + sg * 7); c = ring(a, r, 90); f = W.unit(ring(a + sg * math.pi / 2, 1) + ring(a, bend) + Z * 0.30); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = tag + "head"; L = 12
    for i in range(L):                                                     # a long face with a stripe down
        t = i / (L - 1); rr = (92 - 40 * t + 8 * math.sin(math.pi * t)) * k; n = 11
        for j in range(n):
            b = j / n * math.tau; o = u * math.cos(b) * 0.92 + s * math.sin(b); p = c + f * (24 * i - 30) * k + o * rr
            if 474 < np.linalg.norm(p) < 1115:
                w.plate(p, o, f, (math.tau * rr / n * 0.88, 14, 21 * k), C if i > L - 3 else W.BLUE if i % 3 == 1 else C)
    for m in (-1, 1):
        o = W.unit(s * m * 0.86 + u * 0.50); w.part = tag + "eye"; e = c + f * 60 * k + o * 106 * k; w.plate(e, o, f, (34 * k, 22, 40 * k), PLAIN); w.plate(e + o * 22, o, f, (16, 17, 20), W.BLUE); w.part = tag + "ear"; w.rod([c - f * (34 + 7 * i) * k + s * m * (52 + 11 * i) * k + u * (76 + 23 * i) * k for i in range(6)], 52 * k, 18, 24 * k, lambda i, *_: W.BLUE if i in (2, 5) else C, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
    for i in range(3, int(len(P) * 0.42)):                                 # mane
        w.part = tag + "mane"; p = P[i]; w.rod([p + Z * ((90 + 60 * min(1, i / 9)) * k + 20 * j) for j in range(3)], 16, 34, 20, W.BLUE if i % 2 else C)
    for d0, sw in ((0.36, 0.17), (0.44, -0.15), (0.86, 0.18), (0.94, -0.12)):
        a = math.radians(a0 + (a1 - a0) * d0); V = [ring(a + sw * sg * i / 11, r + (150 + 20 * i) * k ** 0.6, 30 - 14 * i) for i in range(12)]; V = [v for v in V if np.linalg.norm(v) < 1104]; w.part = tag + "leg"; w.rod(V, 58 * k, 52 * k, 24, lambda i, *_: W.BLUE if i % 3 == 1 else C, taper=lambda t: 1.35 - 0.6 * t)
    w.part = tag + "tail"; w.rod([ring(math.radians(a1 - sg * (3 + 2.6 * i)), r + 4 * i, 50) for i in range(7)], 30 * k, 28 * k, 32, lambda i, *_: W.BLUE if i % 2 else C, taper=lambda t: 1 if t < 0.6 else 1.8)


def plain(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 470 + 580 * math.sqrt((i + 0.5) / 420); p = ring(a, r, -240 - 0.12 * (r - 470)); b = 0.8 + 0.3 * math.sin(3 * a); w.part = "plain"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.35)), ring(b, 1), (24, 11, 78), W.BLUE if i % 9 == 0 else PLAIN)
    for q in range(9):                                                     # and there's all of them
        a = math.radians(-168 + 17 * q); c = ring(a, 1000, 230 - 24 * abs(q - 4)); f = ring(a + math.pi, 1); w.part = "herd"; w.rod([v for v in [c + ring(a + math.pi / 2, 21 * i) for i in range(-3, 4)] if np.linalg.norm(v) < 1105], 62, 56, 21, lambda i, *_: W.BLUE if i % 2 else FOAL)
        w.rod([v for v in [c + ring(a + math.pi / 2, 72 + 12 * i) + Z * (20 + 19 * i) for i in range(4)] if np.linalg.norm(v) < 1108], 34, 30, 22, lambda i, *_: W.BLUE if i % 2 else FOAL) if np.linalg.norm(c) < 1040 else None


def build(w):
    zebra(w, 172, -10, 780, 1.12, ZEBRA, "zebra", -0.10)
    zebra(w, 212, 318, 640, 0.72, FOAL, "foal", 0.25)
    plain(w)
    B.first(w, "foaleye", "zebraeye", "foalear", "zebraear", "foalhead", "zebrahead", "foalmane", "zebramane", "foalleg", "zebraleg", "foal", "zebra", "foaltail", "zebratail", "herd", "plain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "noses": {"pos": at(-820, -160, 840).tolist(), "target": at(-720, -20, 80).tolist(), "fov": 78},
    "foal": {"pos": at(-80, -820, 820).tolist(), "target": at(-60, -560, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Beetle", "Time"), ("Hare", "Charge"), ("Vulture", "Space"))]
HIVES = []
