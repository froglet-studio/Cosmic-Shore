"""A bird's neck coming out of a hole in a tree and going right round the core, hissing.

It isn't a snake. It'd rather you didn't look into it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wrynecksnake"
SEED = 1512
NAME = "It Is a Snake, and That Is That"
DESCRIPTION = "You put your hand in the hole to see if there's any eggs. And something in there goes ssssss, and up comes a neck, and it's twisting. It's grey and brown with a dark stripe down it, and it goes one way, and then it goes all the way round the other way like somebody wringing out a cloth, and it's got its tongue out, it's a very long tongue. You take your hand out. You take your hand out so fast you hit it on the tree. It's a bird. It's a small woodpecker that can't peck wood. It's no bigger than a sparrow and it's got nothing, it hasn't got a claw worth talking about, and it's just thought, what's the worst thing that could be in a hole? And it's done that. Witches used to tie it on a wheel. That's where the word jinx comes from, it's this bird's name."
SUBJECT = "A wryneck twisting its neck and hissing like a snake from its nest hole."
PARTS = {"nucleus": "Signhere", "membrane": "Swamphouse", "cytoplasm": ("Migration", "even"), "sky": "Giraffes"}
ORIGIN = {
    "maker": "living wrynecks, and a hole to live in",
    "today": "somebody small, doing an impression",
    "needs": "an old apple tree with somebody in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TONGUE, BARK, WRYNECK = W.TEAMS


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


def neck(w):
    K = [ring(math.radians(-22 + 350 * t), 830 - 215 * t + 20 * math.sin(9 * t), -190 + 430 * t) for t in np.linspace(0, 1, 26)]; P = curve(K, 560, 960, 21)
    tube_(w, P, [(0, 150), (0.25, 128), (0.7, 112), (1, 100)], "neck", 28, 15, lambda t, f, i, q: W.BLUE if i % 8 == 7 else TONGUE if abs(math.atan2(math.sin(f - 7 * t), math.cos(f - 7 * t))) < 0.5 else WRYNECK, Z)   # like somebody wringing out a cloth
    e = P[-1]; g = W.unit(P[-1] - P[-4]); f = W.unit(g + Z * 0.45 + W.unit(e) * 0.5); c = e + f * 90; s = W.unit(np.cross(Z, f)); u = np.cross(f, s)
    w.part = "head"; ball(w, c, (s, u, f), (118, 108, 134), 210, (29, 15, 29), lambda i, d: W.BLUE if i % 12 == 0 else WRYNECK)
    for q in (-1, 1):
        w.part = "bill"; w.rod([hold(c + f * (130 + 20 * i) + u * q * (15 + 8 * i), 484, 1150) for i in range(6)], 44, 26, 20, lambda i, *_: W.BLUE if i == 5 else WRYNECK, normal=u, taper=lambda t: 1.3 - 0.8 * t)
    T = [c + f * (150 + 21 * i) + s * 46 * math.sin(0.42 * i) - u * 0.4 * i * i for i in range(17)]; w.part = "tongue"; w.rod([hold(v, 484, 1140) for v in T], 26, 20, 21, lambda i, *_: W.BLUE if i % 5 == 4 else TONGUE, taper=lambda t: 1.3 - 0.6 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.8 + u * 0.3 + f * 0.5); v = c + o * 122; w.part = "eye"; w.plate(hold(v, 484, 1150), o, u, (46, 22, 46), TONGUE); w.plate(hold(v + o * 20, 484, 1150), o, u, (22, 17, 22), W.BLUE)
        w.part = "stripe"; w.rod([hold(c + W.unit(s * m + u * 0.1) * 124 - f * (24 * i + 10), 484, 1150) for i in range(5)], 40, 15, 24, W.BLUE, normal=W.unit(s * m))
    for i in range(9):                                                     # all on end
        for j in (-1, 0, 1):
            w.part = "crest"; b = c + u * (108 - 2.2 * i * i * 0.5) + s * 36 * j + f * (70 - 26 * i); w.rod([hold(b + W.unit(u - f * 0.4) * (8 + 16 * k), 484, 1150) for k in range(3)], 20, 13, 16, W.BLUE if i % 3 == 0 else WRYNECK)


def tree(w):
    for k in range(-13, 14):                                               # an old apple tree
        y = 78 * k; r0 = 215 + 26 * math.sin(0.9 * k) + 0.00018 * y * y; n = 15
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; c0 = at(840, y, -260); p = c0 + at(math.cos(a), 0, math.sin(a)) * (r0 + 16 * math.sin(3 * a + k)); hole = math.hypot(y + 290, (p - c0) @ X * 0.8 - (-60)) < 170 and math.sin(a) > 0; w.part = "tree"
            if 505 < np.linalg.norm(p) < 1108 and not hole:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r0 / n * 0.84, 15, 72), W.BLUE if (i * 2 + k * 3) % 9 == 0 else BARK)
    for i in range(22):                                                    # the hole
        a = i / 22 * math.tau; w.part = "lip"; w.plate(at(770 + 188 * math.cos(a), -290 + 190 * math.sin(a), 10 - 30 * abs(math.cos(a))), W.unit(at(math.cos(a), math.sin(a), 0.5)), at(-math.sin(a), math.cos(a), 0), (44, 32, 50), W.BLUE if i % 4 == 0 else BARK)
    for K, r in (([at(760, 520, -300), at(420, 800, -330), at(-60, 890, -300), at(-560, 780, -200)], 74), ([at(800, 760, -240), at(620, 930, 60), at(260, 960, 330)], 52), ([at(700, -640, -300), at(300, -850, -240), at(-240, -900, -60), at(-660, -760, 120)], 88), ([at(740, -700, -120), at(520, -840, 260), at(120, -900, 480)], 70)):
        P = curve([at(0, 0, 0) + v for v in K], 640, 1075, 24); tube_(w, P, [(0, r), (1, r * 0.4)], "bough", 32, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BARK, Z)
        for i in range(4, len(P) - 1, 2):
            for m in (-1, 1):
                o = W.unit(at(0.3 * math.sin(3 * i), m, 0.6 * math.cos(2 * i))); v = P[i] + o * (r * 1.0 + 34); w.part = "leaf"
                if 500 < np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(Z + o * 0.3), o, (32, 13, 56), W.BLUE if i % 6 == 0 else TONGUE)


def build(w):
    neck(w)
    tree(w)
    B.first(w, "eye", "tongue", "bill", "stripe", "crest", "head", "neck", "lip", "tree", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, -120, 1120).tolist(), "target": at(560, -120, 300).tolist(), "fov": 84},
    "hole": {"pos": at(1020, -120, 640).tolist(), "target": at(720, -280, -60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
