"""A maned rat over the core chewing a poisonous branch, with its hair up and a stripe down each side.

It isn't going to swallow.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "manedrat"
SEED = 1421
NAME = "It Is Putting On Its Poison"
DESCRIPTION = "That tree's what people used to put on arrows for elephants. The rat's chewing it. It doesn't swallow, it works it up into a paste, very carefully, and then it turns round and does its sides. It's got special hair there, with holes in, like a wick. When it's done it looks like a big soft badger that you'd like to pick up. If anybody comes at it, it doesn't run, it isn't good at that, it parts its hair down the middle and shows them the stripe, like somebody opening a coat, and says go on then. Dogs do go on, once. The ones who lived won't go near it. Nobody knows why it isn't dead itself. It's got a wife, and they do each other's necks. It's very gentle, it's just that you can't hold hands."
SUBJECT = "An African crested rat (maned rat) chewing poison arrow tree bark to poison its hair."
PARTS = {"nucleus": "Hamsterwheel", "membrane": "Justthefringe", "cytoplasm": ("Spore", "even"), "sky": "Apointtomake"}
ORIGIN = {
    "maker": "living maned rats, and a tree that nobody ought to chew",
    "today": "a soft animal that borrows its poison",
    "needs": "a rocky place with one bad tree in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WICK, BARK, HAIR = W.TEAMS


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


def rat(w):
    P = curve([at(-640, 250, -40), at(-540, 540, -20), at(-200, 720, 0), at(180, 760, 20), at(500, 640, 70), at(660, 430, 140)], 650, 940, 25); n = len(P); R = [(0, 120), (0.3, 178), (0.7, 168), (1, 104)]
    tube_(w, P, R, "rat", 38, 4.6, lambda t, f, i, q: BARK if 1.15 < abs(f) < 1.75 and 0.1 < t < 0.93 else W.BLUE if i % 7 == 6 else HAIR)
    for i in range(3, n - 2):                                              # its coat, open
        t = i / (n - 1); r = float(np.interp(t, [a for a, _ in R], [b for _, b in R])); g = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); o = W.unit(np.cross(Z, g)); o = o if o @ P[i] > 0 else -o
        for a, L in ((0.0, 5), (0.42, 5), (-0.42, 5)):
            d = W.unit(o * math.cos(a) + Z * math.sin(a) - g * 0.45); w.part = "crest"; w.rod([hold(P[i] + (o * math.cos(a) + Z * math.sin(a)) * (r + 14) + d * 23 * k, 474, 1120) for k in range(L)], 20, 22, 23, lambda k, *_, i=i: W.BLUE if k == 4 and i % 2 else WICK if k > 2 else HAIR)
        for m in (-1, 1):
            w.part = "wick"; w.rod([hold(P[i] + W.unit(Z * m - o * 0.12) * (r + 13 + 3 * k) + (-o * 0.55 - g * 0.8) * 23 * (k - 1), 474, 1120) for k in range(3)], 21, 26, 21, WICK, normal=Z * m)
    c = P[-1] + at(56, -110, 70); f = W.unit(at(0.22, -0.70, 0.62)); s, u = face_(w, c, f, 1.05, "rat", HAIR, BARK, 4)
    for m in (-1, 1):
        for k in range(1, 4):
            for q in range(7 * k):
                a = q / (7 * k) * math.tau; w.part = "ear"; w.plate(hold(c + s * m * (92 + 20 * k * math.cos(a)) + u * (92 + 20 * k * math.sin(a)) - f * 14, 474, 1140), f, W.unit(s * math.cos(a) + u * math.sin(a)), (19, 14, 18), WICK if k == 1 else HAIR)
        for j in range(4):
            w.part = "whisker"; w.rod([hold(c + f * 158 + s * m * (44 + 24 * i) + u * (-20 + 15 * (j - 1.5) + 5 * (j - 1.5) * i), 474, 1140) for i in range(6)], 10, 12, 21, WICK)
        w.part = "tooth"; w.rod([hold(c + f * (196 + 15 * i) + s * m * 13 - u * (36 + 14 * i), 474, 1140) for i in range(3)], 20, 18, 18, WICK)
    q0 = c + f * 224 - u * 66                                              # the branch, held in both hands
    K = [q0 + W.unit(at(0.80, 0.12, -0.35)) * 26 * i + Y * 9 * math.sin(0.5 * i) for i in range(-13, 9)]; w.part = "branch"; w.rod([hold(v, 474, 1130) for v in K], 42, 42, 26, lambda i, *_: W.BLUE if i % 5 == 4 else WICK if i in (12, 13) else BARK)
    for i in (1, 4, 7, 18, 20):
        for m in (-1, 1):
            w.part = "leaf"; w.rod([hold(K[i] + W.unit(at(-0.3, 0.8 * m, 0.4)) * (28 + 21 * k), 474, 1130) for k in range(5)], 36, 13, 21, lambda k, *_: W.BLUE if k == 4 else BARK, normal=Z, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, t + 0.15)))
    for m in (-1, 1):
        A = curve([P[-3] + Z * m * 90, at(560, 160, 110 + 170 * m), q0 + at(-90 * m - 40, -30, 34)], 520, 1000, 23); tube_(w, A, [(0, 66), (1, 32)], "arm", 26, 6, lambda t, f1, i, q: BARK if t > 0.85 else W.BLUE if i % 5 == 4 else HAIR, Z)
        for x0, K2 in ((0, [P[int(0.10 * n)] + Z * m * 100, at(-690, 40, 190 * m), at(-560, -190, 210 * m), at(-600, -360, 210 * m)]), (1, [P[int(0.72 * n)] + Z * m * 110, at(430, 400, 250 * m), at(470, 60, 300 * m), at(400, -240, 330 * m), at(420, -370, 330 * m)])):
            if x0 == 0 or m < 0:
                Q = leg_(w, K2, [(0, 98), (0.5, 60), (1, 44)], "leg", HAIR, BARK, 29, 5)
                for j in range(-2, 3):
                    w.part = "toe"; w.rod([hold(Q[-1] + W.unit(at(0.9, -0.15, 0.32 * j)) * (34 + 17 * i), 474, 1100) for i in range(3)], 15, 15, 17, BARK)
    T = curve([P[0], at(-760, 60, -80), at(-880, -100, -60), at(-940, -290, 20)], 700, 1040, 22); w.part = "tail"
    for i in range(1, len(T)):
        g = W.unit(T[i] - T[i - 1]); s1 = W.unit(np.cross(g, Z)); k = 10 if i > 1 else 8
        for q in range(k):
            a = q / k * math.tau; d = s1 * math.cos(a) + Z * math.sin(a); w.rod([hold(T[i] + d * (24 + 19 * j) + g * 13 * j, 474, 1115) for j in range(3)], 18, 8, 20, lambda j, *_, i=i: WICK if j == 2 and i > len(T) - 5 else W.BLUE if i % 5 == 0 else HAIR)


def rocks(w):
    for q in range(22):
        a = q * W.GOLDEN; r = 830 * math.sqrt((q + 0.5) / 22); c = at(r * math.cos(a), -560 - 0.00026 * r * r - 30 * ((q * 0.7549) % 1), r * math.sin(a)); k = 1.0 + 0.4 * ((q * 0.5698) % 1); w.part = "rock"
        for i, d in enumerate(W.fibonacci(30)):
            d = at(*d); p = c + X * (d @ X) * 150 * k + Y * (d @ Y) * 80 * k + Z * (d @ Z) * 140 * k
            if d @ Y > -0.45 and np.linalg.norm(p) < 1105:
                w.plate(hold(p, 480, 1110), W.unit(d + Y * 0.3), W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (84 * k, 8, 78 * k), W.BLUE if i % 8 == 0 else BARK)


def build(w):
    rat(w)
    rocks(w)
    B.first(w, "rat eye", "tooth", "whisker", "rat nose", "ear", "rat head", "branch", "leaf", "toe", "arm", "wick", "crest", "leg", "rat", "tail", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 300, 1000).tolist(), "target": at(700, 260, 200).tolist(), "fov": 78},
    "coat": {"pos": at(-300, 820, 800).tolist(), "target": at(-200, 640, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Vinegaroon", "Charge"), ("Beetle", "Space"))]
HIVES = []
