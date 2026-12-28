"""Two great crested newts going round the core in a pond, he with his crest up and she not saying.

He grew it for this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "newtdance"
SEED = 1399
NAME = "He Grew It Specially"
DESCRIPTION = "For ten months of the year he's a small damp person under a log. Then in March he walks to the pond, and it comes up along his back like the edge of a saw, and his tail goes silver down the middle, and he's a dragon. He stands on his hands. He gets in front of her and he bends his tail round double and fans it, so that she gets it full in the face, the smell and everything. She's thinking about it. She moves off a bit and he runs round to be in front again. If it's yes she'll follow him, and later she'll wrap up three hundred eggs, one at a time, each in its own leaf, folding it with her feet. By July he's put it all away. If you met him in July you'd never know."
SUBJECT = "A pair of great crested newts courting in a pond, the male fanning his tail."
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Kingofthepond", "cytoplasm": ("Lilypond", "even"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "living newts, and a pond with leaves that fold",
    "today": "a small shy creature that's a dragon for two months",
    "needs": "a pond somebody walks back to every spring",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BELLY, WEED, NEWT = W.TEAMS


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


def newt(w, a0, a1, him):
    n = 60; K = [at((690 + (26 if him else 14) * math.sin(3.2 * t * math.pi)) * math.cos(a0 + (a1 - a0) * t), (690 + (26 if him else 14) * math.sin(3.2 * t * math.pi)) * math.sin(a0 + (a1 - a0) * t), 50 * math.sin(2 * math.pi * t)) for t in np.linspace(0, 1, 9)]
    P = curve(K, 600, 900, 27); n = len(P); V = [(0, 72), (0.10, 78), (0.28, 116), (0.45, 104), (0.55, 70), (0.8, 40), (1, 16)]; name = "him" if him else "her"
    tube_(w, P, V, name, 33, 14, lambda t, f, i, q: (BELLY if (i + q) % 4 else W.BLUE) if abs(f) > 2.0 else W.BLUE if i % 7 == 6 else WEED if (i * 5 + q * 3) % 13 == 0 else NEWT, W.unit(P[len(P) // 2]))
    rad = lambda i: float(np.interp(i / (n - 1), [v[0] for v in V], [v[1] for v in V])); T = lambda i: W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
    for i in range(3, n - 1):
        o = W.unit(P[i]); g = T(i); o = W.unit(o - g * (o @ g)); t = i / n
        if him:                                                            # a saw along the back, and a sail on the tail
            h = (128 if i % 3 == 1 else 62) if t < 0.5 else 24 if t < 0.55 else 150 * math.sin(math.pi * min(1, (t - 0.52) / 0.48)) ** 0.7; L = int(h / 24); w.part = "crest"
            if L:
                w.rod([hold(P[i] + o * (rad(i) + 14 + 24 * j) - g * 6 * j, 474, 1118) for j in range(L)], 24 if t > 0.5 or i % 3 == 1 else 22, 14, 23, lambda j, *_, L=L: W.BLUE if j == L - 1 else NEWT, normal=g if False else Z, taper=(lambda x: 1.2 - 0.6 * x) if t < 0.5 else None)
        if t > 0.55:
            h = (120 if him else 62) * math.sin(math.pi * min(1, (t - 0.52) / 0.48)) ** 0.7; L = int(h / 24); w.part = "keel"
            if L:
                w.rod([hold(P[i] - o * (rad(i) + 14 + 24 * j), 474, 1118) for j in range(L)], 24, 14, 23, BELLY, normal=Z)
            for m in (-1, 1):
                w.part = "stripe"; w.plate(hold(P[i] + Z * m * (rad(i) + 13), 474, 1118), Z * m, g, (max(16, rad(i) * 0.8), 14, 25), BELLY if him else W.BLUE)
    c = P[0]; f = -T(1); o = W.unit(c); s = Z; w.part = name + " head"; tube_(w, curve([c + f * 10, c + f * 80, c + f * 160], 560, 1000, 24), [(0, 78), (0.5, 84), (1, 50)], name + " head", 28, 15, lambda t, x, i, q: BELLY if abs(x) > 2.2 else W.BLUE if i % 4 == 3 else NEWT, o)
    for m in (-1, 1):
        e = c + f * 100 + o * 48 + s * m * 66; w.part = "eye"; d = W.unit(s * m + o * 0.5); w.plate(hold(e, 474, 1130), d, f, (42, 22, 42), BELLY); w.plate(hold(e + d * 21, 474, 1130), d, f, (19, 17, 19), W.BLUE)
        for i0, back in ((int(0.14 * n), 1), (int(0.44 * n), -1)):
            g = -T(i0) * back; oo = W.unit(P[i0]); q0 = P[i0] + s * m * rad(i0) * 0.85; K = [q0, q0 + s * m * 70 - oo * 40 + g * 30, q0 + s * m * 84 - oo * 110 + g * 80]; Q = curve(K, 480, 1000, 22); w.part = "leg"; w.rod(Q, 38, 34, 21, lambda i, *_: W.BLUE if i % 4 == 3 else NEWT, taper=lambda t: 1.2 - 0.4 * t)
            for j in range(-2, 3):
                w.part = "toe"; w.rod([hold(Q[-1] + W.unit(g * 0.9 - oo * (0.35 - 0.28 * j) + s * m * 0.15 * j) * (16 + 20 * i), 474, 1100) for i in range(4)], 13, 13, 19, lambda i, *_: BELLY if i % 2 else NEWT)


def pond(w):
    for i in range(210):
        a = i * W.GOLDEN; r = 60 + 820 * math.sqrt((i + 0.5) / 210); p = at(r * math.cos(a), -790 - 0.00012 * r * r, r * math.sin(a)); w.part = "mud"
        if np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(at(0.15 * math.sin(3 * i), 1, 0.15 * math.cos(2 * i))), W.unit(at(math.cos(i), 0, math.sin(i))), (62, 20, 54), W.BLUE if i % 8 == 0 else WEED if i % 4 else BELLY)
    for q in range(15):                                                    # water weed, with an egg wrapped in some of it
        a = 0.35 + q * W.GOLDEN; r = 640 + 260 * ((q * 0.7549) % 1); x, z = r * math.cos(a), -abs(r * math.sin(a)) * 0.9 if q % 4 else 0.5 * r * abs(math.sin(a)); w.part = "weed"; K = [v for v in [at(x + 16 * math.sin(0.4 * i + q), -780 + 25 * i, z + 14 * math.cos(0.4 * i)) for i in range(26 + 3 * (q % 5))] if 640 < np.linalg.norm(v) < 1106]
        if len(K) > 4:
            w.rod(K, 15, 15, 23, WEED)
            for i in range(3, len(K) - 1, 4):
                for m in (-1, 1):
                    w.part = "leaf"; d = W.unit(at(m * math.cos(q + i), 0.45, math.sin(q + i))); w.rod([hold(K[i] + d * (16 + 22 * j), 480, 1112) for j in range(4)], 28, 13, 21, lambda j, *_, i=i, q=q: BELLY if j == 1 and (i + q) % 3 == 0 else W.BLUE if j == 3 else WEED, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * min(1, t + 0.15)))


def build(w):
    newt(w, 0.10, 3.02, True)
    newt(w, 3.62, 5.95, False)
    pond(w)
    B.first(w, "eye", "crest", "stripe", "him head", "her head", "him", "her", "keel", "leg", "toe", "leaf", "weed", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "him": {"pos": at(880, 300, 860).tolist(), "target": at(760, 160, 60).tolist(), "fov": 80},
    "her": {"pos": at(-760, -420, 880).tolist(), "target": at(-620, -320, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Mass"), ("Minnow", "Time"), ("Triops", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
