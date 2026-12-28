"""A beaver walking up the bank on its back legs with the core held against its chest, which is a load of mud.

It's got its chin on the top to stop it sliding.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beavermud"
SEED = 1530
NAME = "It Has to Go Up There Before Tea"
DESCRIPTION = "There's a hole in the roof. It can feel the draught. So it's been down to the bottom of the pond and it's come up with as much mud as it can carry, and it carries it the way you'd carry the washing, with both arms round it and its chin on the top. And it walks. It gets up on its back legs and it walks out of the water and up the side of its own house, leaning back, with its tail out behind for balance, and it can't see its feet. Some of it's gone down its front. It gets to the top and it puts it down and pats it, and it has a look, and there's another hole. It's always been like this. Somebody once played it the sound of running water on a tape recorder, in a field, and it buried the tape recorder."
SUBJECT = "A beaver walking upright on its hind legs carrying mud in its arms to mend its lodge."
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Justthelastbit", "cytoplasm": ("Noneofthese", "even"), "sky": "Hehashadthecake"}
ORIGIN = {
    "maker": "living beavers, and a pond with a good bottom to it",
    "today": "somebody with a hole in the roof",
    "needs": "the side of a lodge, in October",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POND, STICK, BEAVER = W.TEAMS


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


def beaver(w):
    P = curve([at(0, -600, -330), at(0, -200, -580), at(0, 200, -580), at(0, 520, -360), at(0, 660, -60)], 580, 780, 21); tube_(w, P, [(0, 300), (0.35, 330), (0.75, 250), (1, 160)], "beaver", 42, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else BEAVER, X)
    c = at(0, 672, 320); f = W.unit(at(-0.20, -0.16, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (214, 172, 176), 340, (35, 15, 35), lambda i, d: W.BLUE if i % 14 == 0 else BEAVER)
    w.part = "muzzle"; ball(w, c + f * 150 - u * 40, (s, u, f), (118, 84, 84), 110, (30, 15, 30), lambda i, d: W.BLUE if i % 12 == 0 else BEAVER)
    for j in (-1, 0, 1):
        w.part = "nose"; w.plate(c + f * 246 + u * (12 - 8 * abs(j)) + s * 34 * j, f, u, (32, 24, 48), STICK)
    for m in (-1, 1):
        for i in range(4):                                                 # orange all the way through
            w.part = "tooth"; w.plate(c + f * 226 - u * (74 + 25 * i) + s * m * 23, f, u, (38, 20, 22), W.BLUE if i == 3 else POND)
        o = W.unit(s * m * 0.60 + u * 0.36 + f * 0.72); w.part = "eye"; w.plate(c + o * 196, o, u, (46, 22, 46), POND); w.plate(c + o * 218, o, u, (20, 17, 22), W.BLUE)
        for k in range(7):
            a = math.pi * k / 6; w.part = "ear"; w.plate(c + s * m * 176 + u * 128 + (s * math.cos(a) + u * math.sin(a)) * 40, f, s * -math.sin(a) + u * math.cos(a), (26, 22, 26), W.BLUE if k == 3 else BEAVER)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 200 + s * m * (118 + 25 * i) - u * (40 - 16 * j - 5 * i * j) for i in range(6)], 11, 11, 25, W.BLUE)
        A = curve([at(260 * m, 430, -260), at(560 * m, 300, -60), at(620 * m, 30, 180), at(470 * m, -190, 380), at(190 * m, -270, 500)], 540, 780, 21); tube_(w, A, [(0, 128), (0.4, 96), (0.85, 72), (1, 60)], "arm", 30, 14, lambda t, f1, i, q: STICK if t > 0.86 else W.BLUE if i % 6 == 5 else BEAVER, X)
        for j in range(5):
            w.part = "finger"; w.rod([hold(A[-1] + at(-m * (16 + 18 * i), 48 - 25 * j, 34 - 4 * i), 500, 1100) for i in range(5)], 19, 26, 18, lambda i, *_: W.BLUE if i == 4 else STICK, normal=Z)
        L = curve([at(260 * m, -540, -260), at(560 * m, -520, -40), at(560 * m, -620, 240), at(400 * m, -760, 380)], 600, 1000, 21); tube_(w, L, [(0, 160), (0.5, 116), (1, 74)], "leg", 32, 14, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BEAVER, X)
        for j in range(-2, 3):                                             # it can't see its feet
            w.part = "foot"; b = 0.26 * j + 0.22 * m; w.rod([v for v in [at((400 * m) + math.sin(b) * (30 + 30 * i), -800 - 3 * i, 390 + math.cos(b) * (30 + 30 * i)) for i in range(7)] if np.linalg.norm(v) < 1110], 42, 18, 30, lambda i, *_: W.BLUE if i == 6 else STICK, normal=Y)
    for i in range(15):                                                    # out behind, for balance
        t = i / 14; c0 = hold(at(-470 - 430 * t, -560 + 330 * t, -190 + 60 * t), 560, 1040); d = W.unit(at(-430, 330, 60)); g = W.unit(np.cross(Z, d)); wd = 60 + 128 * math.sin(math.pi * min(1, 0.15 + 0.80 * t))
        for j in range(-3, 4):
            v = c0 + g * wd * j / 3; w.part = "tail"
            if 500 < np.linalg.norm(v) < 1110:
                w.plate(v, Z, d, (wd / 3 * 0.88, 20, 33), W.BLUE if (i + j) % 4 == 0 else STICK)


def lodge(w):
    for q in range(230):                                                   # its own house
        a = q * W.GOLDEN; r = 90 + 860 * math.sqrt((q * 0.7549) % 1); y = -900 + 90 * (1 - r / 950); p = at(r * math.cos(a), y, r * math.sin(a)); b = a + 1.4 + 0.9 * math.sin(5 * q); d = at(math.cos(b), 0.12 * math.sin(3 * q), math.sin(b)); n = 3 + q % 5; V = [p + d * 46 * (i - n / 2) for i in range(n)]; w.part = "stick"
        if all(500 < np.linalg.norm(v) < 1112 for v in V):
            w.rod(V, 28, 28, 46, lambda i, *_: W.BLUE if i in (0, n - 1) else STICK if q % 5 else BEAVER)
    for k in range(7):
        n = 40 + 3 * k; r = 930 + 0 * k
        for i in range(n):
            a = i / n * math.tau + 0.1 * k; y = -640 + 24 * k; rr = math.sqrt(1080 ** 2 - y * y) - 26 * k; p = at(rr * math.cos(a), y, rr * math.sin(a)); w.part = "pond"
            if math.sin(a) < 0.80 and np.linalg.norm(p) < 1100:
                w.plate(p, Y, at(-math.sin(a), 0, math.cos(a)), (52, 11, math.tau * rr / n * 0.72), W.BLUE if (i + 2 * k) % 9 == 0 else POND)
    for m, y in ((-1, -430), (1, -380), (0, -470)):                        # some of it's gone down its front
        w.part = "drip"; w.rod([at(150 * m, y - 26 * i, 330 + 0 * i) for i in range(5)], 34, 24, 26, lambda i, *_: W.BLUE if i == 4 else POND, taper=lambda t: 0.6 + 0.8 * t)
    for q in range(22):
        a = q / 22 * math.tau; r = 1000; L = 10 + q % 5; V = [at(r * math.cos(a) * 0.98, -560 + 52 * i, r * math.sin(a) * 0.98) for i in range(L)]; V = [v for v in V if np.linalg.norm(v) < 1112]; w.part = "reed"
        if len(V) > 2 and not (0.2 < a / math.pi < 0.8):
            w.rod(V, 26, 17, 52, lambda i, *_: W.BLUE if i == len(V) - 1 else POND, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    beaver(w)
    lodge(w)
    B.first(w, "nose", "tooth", "eye", "whisker", "ear", "muzzle", "head", "finger", "arm", "foot", "leg", "tail", "beaver", "drip", "stick", "reed", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 760, 1000).tolist(), "target": at(-20, 680, 120).tolist(), "fov": 82},
    "tail": {"pos": at(-820, -240, 820).tolist(), "target": at(-700, -400, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Minnow", "Time"), ("Heron", "Charge"), ("Moth", "Space"))]
HIVES = []
