"""Three owlets round the core, all looking at you, each with its head on at a different angle.

One of them's got it upside down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owletbob"
SEED = 1532
NAME = "We Have Been Looking at You for Some Time"
DESCRIPTION = "There's three of them in the hole in the tree and they're out on the branch tonight, and you're the first thing that's happened. They've not seen one of you. So they're looking. They go up, and down, and round, and one of them's got its head right over on its side, and the other one's gone past that and it's coming up from underneath, and none of them's moved their feet. It isn't being rude. They can't turn their eyes, they're fixed in like headlamps, so if they want to know how far away you are they've got to take the whole head and try it from over there. That's you done. You're eleven feet away. They've agreed on it. One of them's hissing, and it doesn't know why, it just comes out."
SUBJECT = "Three owlets bobbing and tilting their heads on a branch."
PARTS = {"nucleus": "Betterorworse", "membrane": "Cilia", "cytoplasm": ("Moth", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "living owls, and something new to look at",
    "today": "somebody who's never seen one of you",
    "needs": "a branch outside a hole in an ash tree",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARK, DOWN, DISC = W.TEAMS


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


def owlet(w, a, roll, shut=False):
    c = ring(a, 730, 90); f = W.unit(at(0, 0, 1) + ring(a, -0.16)); up = W.unit(ring(a, 1) - f * (ring(a, 1) @ f)); s0 = W.unit(np.cross(up, f)); ss = s0 * math.cos(roll) + up * math.sin(roll); u = np.cross(f, ss)
    o0 = ring(a, 740, -190); w.part = "owlet"; ball(w, o0, (s0, up, f), (232, 236, 190), 300, (40, 16, 40), lambda i, d: W.BLUE if i % 9 == 0 else DOWN)
    w.part = "head"; ball(w, c - f * 20, (ss, u, f), (226, 204, 116), 250, (38, 16, 38), lambda i, d: W.BLUE if i % 11 == 0 else DOWN)
    for m in (-1, 1):                                                      # fixed in like headlamps
        e = c + ss * m * 94 + u * 14 + f * 108
        for k, C, n in ((30, W.BLUE, 6), (58, BARK, 13), (84, DISC, 18), (108, DISC, 22)):
            for i in range(n):
                b = i / n * math.tau; d = ss * math.cos(b) + u * math.sin(b)
                if k > 80 and (d @ ss) * m < -0.62:
                    continue
                w.part = "eye" if k < 60 else "disc"; w.plate(e + d * k + f * (26 - 0.24 * k), W.unit(f + d * 0.25), np.cross(f, d), (24, 17 if k < 60 else 13, math.tau * k / n * 0.86), W.BLUE if (k == 108 and i % 3 == 0) else C)
        w.part = "eye"; w.plate(e + f * 34, f, u, (34, 20, 34), W.BLUE)
        for i in range(7):                                                 # a tuft that isn't in yet
            w.part = "tuft"; w.rod([c + ss * m * (104 + 13 * j + 15 * (i - 3)) + u * (168 + 23 * j - 5 * abs(i - 3)) + f * 20 for j in range(3)], 15, 13, 23, W.BLUE if i == 3 else DOWN, normal=f)
    for i in range(4):
        w.part = "beak"; w.plate(c + f * (132 + 10 * i) - u * (22 + 22 * i), W.unit(f + u * 0.2), u, (42 - 8 * i, 26, 23), W.BLUE if i == 3 else BARK)
    for m in (-1, 1):                                                      # none of them's moved their feet
        for j in (-1, 0, 1):
            w.part = "claw"; V = [ring(a, 516 - 6 * i) + s0 * (92 * m + 32 * j) - Z * 20 + Z * 21 * i for i in range(4)]; V = [v for v in V if np.linalg.norm(v) > 480]; w.rod(V, 24, 22, 21, lambda i, *_: W.BLUE if i == 3 else BARK, normal=ring(a, 1)) if len(V) > 1 else None
        for i in range(6):
            for j in range(3):
                v = o0 + s0 * m * (212 + 14 * j) + up * (110 - 50 * i) + f * (70 - 46 * j); w.part = "wing"
                if 470 < np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(s0 * m + f * 0.5), up, (38, 14, 44), W.BLUE if (i + j) % 4 == 0 else DISC)


def branch(w):
    P = curve([ring(math.radians(b), 505, -190 + 0 * b) for b in range(0, 361, 24)], 500, 560, 22); w.part = "branch"   # it goes all the way round
    for i, p in enumerate(P[:-1]):
        d = W.unit(P[i + 1] - p); g = W.unit(np.cross(Z, d))
        for j in range(8):
            b = j / 8 * math.tau + 0.1 * i; o = g * math.cos(b) + Z * math.sin(b); v = p + o * 46
            if np.linalg.norm(v) > 470:
                w.plate(v, o, d, (32, 8, 20), W.BLUE if (i + 3 * j) % 11 == 0 else BARK)
    for q in range(3):
        a = math.radians(30 + 120 * q); V = [ring(a + 0.10 * math.sin(0.4 * i + q), 560 + 32 * i, -190 - 15 * i) for i in range(16)]; w.part = "bough"; w.rod(V, 80, 70, 33, lambda i, *_: W.BLUE if i % 5 == 4 else BARK, taper=lambda t: 1.2 - 0.5 * t)
        for k in range(10):
            b = a + (1 if k % 2 else -1) * (0.10 + 0.032 * k); r = 700 + 34 * k; p = ring(a, r, -210)
            for i in range(5):
                v = p + (ring(b, r + 60) - ring(a, r)) * (0.4 + 0.33 * i) + Z * 14 * i; w.part = "leaf"
                if np.linalg.norm(v) < 1105:
                    w.plate(v, Z, W.unit(ring(b, r + 60) - ring(a, r)), (38 * math.sin(math.pi * (i + 1) / 6), 7, 42), W.BLUE if i == 4 else BARK)


def night(w):
    for i in range(260):
        a = i * W.GOLDEN; r = 520 + 520 * math.sqrt((i + 0.5) / 260); p = ring(a, r, -480 - 0.2 * (r - 500)); w.part = "ash"; b = a + 1.1
        if np.linalg.norm(p) < 1096:
            for j in (-1, 1):
                w.plate(p + ring(b + math.pi / 2, 23 * j), W.unit(Z + ring(b, 0.3)), ring(b + 0.6 * j, 1), (24, 6, 60), W.BLUE if i % 6 == 0 else BARK)


def build(w):
    for a, r in ((math.radians(90), 0.30), (math.radians(212), -1.45), (math.radians(328), 0.10)):
        owlet(w, a, r)
    branch(w)
    night(w)
    B.first(w, "eye", "beak", "disc", "tuft", "claw", "head", "wing", "owlet", "branch", "bough", "leaf", "ash")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 700, 980).tolist(), "target": at(0, 690, 60).tolist(), "fov": 74},
    "side": {"pos": at(-640, -400, 900).tolist(), "target": at(-600, -380, 60).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Flittermouse", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
