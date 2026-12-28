"""A baby elephant sitting behind the core with its own trunk wound right round it, trying to find out what it's for.

It's trodden on it twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "trunkpractice"
SEED = 1549
NAME = "It Came With This and Nobody Has Said"
DESCRIPTION = "It's three weeks old and there's something on its face. It hangs down. It moves when it isn't looking. It's picked up a stick with it, nearly, it had it and then it was over there, and it's tried swinging it, and it goes round, and round, and hits it in the ear. There's forty thousand muscles in that. You've only got about six hundred and look how long you were. It goes down to the river with everybody and they all put theirs in, and it watches, and it puts its own in, and it blows. So it gets down on its knees and drinks with its mouth. And in the end it puts it in its mouth and sucks it, and that's nice, that's what it's for. In about a year it'll be able to pick up a pea. Everybody's standing round it with their legs like a wood. Nobody's laughing. One of them's had to look at a tree."
SUBJECT = "A baby elephant that hasn't learnt to use its trunk, wound round the core."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Baobab", "cytoplasm": ("Trunkcall", "even"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "living elephants, and one very new one",
    "today": "somebody who's never been told",
    "needs": "a dry river bed, with everybody watching",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DUST, EAR, CALF = W.TEAMS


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


def calf(w):
    P = curve([at(0, -560, -360), at(0, -150, -600), at(0, 260, -590), at(0, 560, -380)], 600, 800, 22); tube_(w, P, [(0, 300), (0.4, 340), (1, 230)], "calf", 52, 6, lambda t, f, i, q: W.BLUE if i % 7 == 6 else CALF, X)
    c = at(0, 690, 130); f = W.unit(at(0, -0.20, 0.98)); s = X; u = W.unit(np.cross(f, s)); u = u if u @ Y > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (232, 208, 200), 370, (37, 15, 37), lambda i, d: W.BLUE if i % 15 == 0 else CALF)
    for i in range(14):
        a = i * W.GOLDEN; o = W.unit(u + (s * math.cos(a) + f * math.sin(a)) * 0.55 * math.sqrt(i / 14)); w.part = "hair"; w.rod([v for v in [c + o * (218 + 19 * k) for k in range(3)] if np.linalg.norm(v) < 1150], 10, 10, 19, W.BLUE)
    for m in (-1, 1):
        o = W.unit(s * m * 0.66 + u * 0.12 + f * 0.74); w.part = "eye"; w.plate(c + o * 222, o, u, (62, 22, 54), EAR); w.plate(c + o * 244, o, u, (28, 17, 30), W.BLUE); w.part = "brow"; w.rod([c + o * 224 + u * (48 - 3 * k * k) + s * m * 23 * k for k in range(-2, 3)], 20, 26, 23, CALF, normal=o)
        for i in range(12):                                                # and hits it in the ear
            for j in range(9):
                x, y = (i + 0.5) / 12, (j - 4) / 4; h = 235 * (0.55 + 0.75 * math.sin(math.pi * min(1, 0.18 + 0.70 * x))); p = at(m * (212 + 38 * i), 690 + 40 * x + y * h - 80 * x * (1 if y < 0 else 0.2) - 60 * x * x, 90 + 44 * math.sin(2.4 * x) - 60 * x); w.part = "ear"
                if abs(y) > 1.02 - 0.45 * x ** 5 or np.linalg.norm(p) > 1118:
                    continue
                w.plate(p, W.unit(Z + X * m * 0.2), X, (h / 4 * 0.88, 20, 34), W.BLUE if i == 11 or (abs(j - 4) == 4 and i % 2) else EAR)
        L = curve([at(270 * m, -540, -260), at(620 * m, -520, 0), at(640 * m, -640, 300), at(560 * m, -700, 460)], 600, 1010, 22); tube_(w, L, [(0, 176), (0.6, 138), (1, 128)], "leg", 46, 6, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else CALF, X)
        A = curve([at(330 * m, 280, -400), at(740 * m, 80, -200), at(800 * m, -260, 60), at(780 * m, -520, 240)], 620, 1020, 22); tube_(w, A, [(0, 168), (0.6, 122), (1, 126)], "leg", 46, 6, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else CALF, X)
        for e in (L[-1], A[-1]):
            for k in range(4):
                w.part = "nail"; w.plate(hold(e + at(46 * (k - 1.5), -34, 78 if e is L[-1] else 130), 500, 1108), Z, Y, (34, 22, 38), W.BLUE)
    T = [c + f * 190 - u * 40, at(-60, 560, 470)]                          # round, and round
    for i in range(27):
        t = i / 26; a = math.radians(100 + 520 * t); r = 512 + 116 * t ** 1.2; T.append(at(r * math.cos(a), r * math.sin(a), 330 - 120 * t + 70 * math.sin(3 * a) * 0.3))
    T = curve(T, 540, 800, 21); tube_(w, T, [(0, 104), (0.12, 84), (0.6, 60), (1, 44)], "trunk", 32, 7, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else CALF, Z)
    e = T[-1]; d = W.unit(T[-1] - T[-3])
    for q in (-1, 1):
        w.part = "tip"; w.rod([hold(e + d * (16 + 17 * i) + ring(1.0, q * (20 + 4 * i)), 500, 1100) for i in range(4)], 24, 26, 17, lambda i, *_: W.BLUE if i == 3 else EAR)


def bed(w):
    for i in range(330):
        a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -810 + 0.05 * r + 14 * math.sin(4 * a), r * math.sin(a)); b = 2.2 * a; w.part = "dust"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(at(0.15 * math.cos(b), 1, 0.15 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (56, 13, 74), W.BLUE if i % 10 == 0 else DUST)
    for q in range(9):                                                     # with their legs like a wood
        a = math.radians(196 + 18.5 * q); r = 985; n = 25; V = [at(r * math.cos(a), -560 + 46 * i, r * math.sin(a)) for i in range(n)]; V = [v for v in V if np.linalg.norm(v) < 1070]; w.part = "wood"
        for v in V:
            for k in range(6):
                b = k / 6 * math.tau; o = at(math.cos(b), 0, math.sin(b)); w.plate(v * 0.95 + o * 62, o, Y, (52, 11, 38), W.BLUE if k == 0 and int(v @ Y) % 3 == 0 else DUST)
    w.part = "stick"; w.rod([at(-420 + 26 * i, -690 + 3 * i, 640 - 3 * i) for i in range(9)], 26, 26, 26, lambda i, *_: W.BLUE if i % 3 == 2 else DUST)   # it had it


def build(w):
    calf(w)
    bed(w)
    B.first(w, "eye", "brow", "hair", "tip", "trunk", "nail", "ear", "head", "leg", "calf", "stick", "wood", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 820, 1040).tolist(), "target": at(0, 620, 180).tolist(), "fov": 82},
    "trunk": {"pos": at(720, -160, 980).tolist(), "target": at(180, -60, 240).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
