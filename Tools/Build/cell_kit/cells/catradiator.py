"""A cat lying along the top of a radiator with its legs hanging down, and the core inside, keeping it hot.

It's on. It checked.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catradiator"
SEED = 1523
NAME = "It Knew Before You Did"
DESCRIPTION = "It's the first cold day and somebody's put the heating on. There was a clank. And before the clank had finished there was a cat on the radiator. You don't know where it was. It hasn't been seen since Thursday. It's flat, it's poured itself along the top with two legs down one side and two legs down the other, and its chin's over the end, and its tail goes down the back where the socks are. It's got lines across its stomach. If you touched it you'd burn your hand. The radiator goes tick, tick, and there's a gurgle that starts upstairs and comes all the way down the wall, and it goes under the cat, and the cat opens one eye. It says it's had that looked at. In April somebody will turn it off, and it'll stay up there for two days, giving you every chance to apologise."
SUBJECT = "A cat lying on a hot radiator."
PARTS = {"nucleus": "Sphinx", "membrane": "Itwaslikethat", "cytoplasm": ("Catflap", "even"), "sky": "Askingforafriend"}
ORIGIN = {
    "maker": "living cats, and the heating on",
    "today": "somebody who has been let down before",
    "needs": "a back bedroom in October",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SOCK, IRON, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(470, 690, 230), at(260, 740, 240), at(0, 750, 240), at(-260, 740, 240), at(-480, 670, 210)], 740, 900, 21); tube_(w, P, [(0, 104), (0.2, 134), (0.6, 152), (0.9, 128), (1, 84)], "cat", 31, 14, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, Y)
    c = at(630, 610, 330); f = W.unit(at(0.50, -0.34, 0.80)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (152, 128, 134), 260, (31, 15, 31), lambda i, d: W.BLUE if i % 14 == 0 else CAT)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + f * 112 + s * m * 42 - u * 38, (s, u, f), (52, 40, 46), 36, (24, 15, 24), lambda i, d: SOCK); e = c + W.unit(s * m * 0.52 + u * 0.24 + f * 0.82) * 144; g = s; w.part = "eye"
        if m > 0:                                                          # the cat opens one eye
            w.plate(e, W.unit(e - c), u, (52, 22, 30), SOCK); w.plate(e + W.unit(e - c) * 20, W.unit(e - c), u, (15, 17, 28), W.BLUE)
        else:
            w.rod([e + s * 17 * i - u * 6 * (4 - i * i) / 4 + f * 6 for i in (-2, -1, 0, 1, 2)], 17, 22, 17, W.BLUE, normal=f)
        for i in range(6):
            wd = 86 * (1 - i / 6.4); w.part = "ear"
            for j in (-1, 0, 1):
                w.plate(c + s * m * (94 + 5 * i) + u * (100 + 21 * i) + s * j * wd / 3, f, u, (wd / 3 * 0.88, 18, 20), SOCK if j == 0 and i < 4 else CAT)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 130 + s * m * (96 + 25 * i) - u * (36 - 14 * j - 4 * i * j) for i in range(6)], 11, 11, 25, W.BLUE)
        for x, L in ((330, 15), (-330, 16)):                               # two down one side and two down the other
            V = [at(x + 6 * i * (1 if x > 0 else -1), 670 - 30 * i, (360 + 190 * min(1, i / 4) ** 0.8) if m > 0 else (100 - 640 * min(1, i / 9) ** 0.9)) for i in range(L)]; Q = curve(V, 640, 900, 22) if False else V; w.part = "leg"; w.rod([v for v in Q if np.linalg.norm(v) > 500], 84, 66, 37, lambda i, *_: SOCK if i > L - 4 else W.BLUE if i % 4 == 3 else CAT, taper=lambda t: 1.2 - 0.3 * t)
    w.part = "nose"; w.plate(c + f * 168 - u * 14, f, u, (30, 24, 24), W.BLUE)
    T = curve([at(-520, 640, 180), at(-680, 520, 160), at(-720, 220, 160), at(-700, -60, 160), at(-760, -230, 90)], 640, 900, 21); w.part = "tail"; w.rod(list(T), 70, 66, 21, lambda i, *_: SOCK if i > len(T) - 6 else W.BLUE if i % 5 == 4 else CAT, taper=lambda t: 1.1 - 0.35 * t)


def radiator(w):
    for i in range(-5, 6):                                                 # it goes tick, tick
        x = 100 * i; gap = abs(x) < 380
        for m in (-1, 1):
            Y0 = [at(x, 400 - 62 * j, m * 448) for j in range(15)]; w.part = "rib"; V = [v for v in Y0 if 485 < np.linalg.norm(v) < 1080]
            if m > 0 and gap:                                              # you can see it in there
                V = [v for v in V if abs(v @ Y) > 250]
                for sgn in (-1, 1):
                    S = [v for v in V if (v @ Y) * sgn > 0]; w.rod(S, 60, 8, 62, lambda k, *_: W.BLUE if k == 0 else IRON) if len(S) > 1 else None
            else:
                w.rod(V, 60, 8, 62, lambda k, *_: W.BLUE if k in (0, len(V) - 1) else IRON)
        for k in range(7):
            b = math.pi * (k + 0.5) / 7; w.part = "cap"
            for y, sg in ((420, 1), (-530, -1)):
                w.plate(at(x, y + sg * 90 * math.sin(b), 448 * math.cos(b)), W.unit(at(0, sg * math.sin(b), 0.6 * math.cos(b))), X, (190, 9, 74), W.BLUE if k == 3 else IRON)
    for x in (-520, 520):
        for j in range(14):
            for k in range(-3, 4):
                p = at(x + 40 * math.copysign(1, x), 370 - 66 * j, 120 * k); w.part = "end"
                if 500 < np.linalg.norm(p) < 1080:
                    w.plate(p, X, Y, (108, 4, 60), W.BLUE if j % 5 == 2 else IRON)
    V = [at(660 + 0 * i, -480 - 26 * i, 200) for i in range(12)]; w.part = "pipe"; w.rod(V, 44, 44, 26, lambda i, *_: W.BLUE if i % 4 == 0 else IRON); ball(w, at(700, -430, 200), (X, Y, Z), (62, 56, 56), 50, (25, 16, 25), lambda i, d: SOCK)


def bedroom(w):
    for i in range(-13, 14):
        for j in range(-10, 11):
            p = at(82 * i, -840, 82 * j); w.part = "floor"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Y, X, (75, 4, 75), W.BLUE if (i // 2 + j // 2) % 4 == 0 else IRON)
    for q, x in enumerate((-410, -190, 60, 270)):                          # where the socks are
        for i in range(9):
            for j in range(3):
                v = at(x + 34 * (j - 1) + (0 if i < 6 else 26 * (i - 5)), 330 - 38 * min(i, 7) - 6 * i, -545 - 10 * (j == 1)); w.part = "sock"; w.plate(v, -Z, Y, (30, 20, 34), W.BLUE if i in (1, 3) else SOCK)


def build(w):
    cat(w)
    radiator(w)
    bedroom(w)
    B.first(w, "nose", "eye", "whisker", "cheek", "ear", "head", "leg", "tail", "cat", "sock", "pipe", "cap", "rib", "end", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 560, 980).tolist(), "target": at(580, 620, 80).tolist(), "fov": 74},
    "over": {"pos": at(-520, 1000, 640).tolist(), "target": at(-60, 640, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 320, -1020).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
