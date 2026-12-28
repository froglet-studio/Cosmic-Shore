"""A flying fox with its wings out over the core, dipping its front in the river so that it can lick itself later.

It can't drink any other way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flyingfoxdip"
SEED = 1447
NAME = "Just the Front, Then Home"
DESCRIPTION = "She's thirsty. It's forty-two degrees and she's been hanging in a tree all day in a fur coat. She can't stand on the bank, she can't stand. So she comes down over the water with her arms out, a yard across, and drags her front through it, and goes up, and lands, and licks her front. It's about a teaspoon. There's a crocodile who knows all this. There are two hundred thousand bats and they each want a go, and there's just the one crocodile, so you've got to work it out and then try not to think about it. She's got a face like a small dog who's been told that there might be a walk. She plants trees. Nobody ever says thank you, they say what's that smell."
SUBJECT = "A flying fox (fruit bat) belly-dipping in a river to drink."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Templesteps", "cytoplasm": ("Cavern", "propeller"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "living flying foxes, and a living crocodile who's worked it out",
    "today": "a drink you have to put on and take home",
    "needs": "a warm river with somebody waiting in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DROP, RIVER, FOX = W.TEAMS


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


def fox(w):
    for i, d in enumerate(W.fibonacci(230)):                               # a body with a wet front
        d = at(*d); p = at(0, 640, 20) + X * (d @ X) * 128 + Y * (d @ Y) * 172 + Z * (d @ Z) * 118; w.part = "body"; w.plate(hold(p, 474, 1130), W.unit(X * (d @ X) / 128 + Y * (d @ Y) / 172 + Z * (d @ Z) / 118), Y if abs(d @ Y) < 0.9 else X, (31, 15, 31), DROP if d @ Y < -0.45 else W.BLUE if i % 11 == 0 else FOX)
    c = at(0, 830, 150); f = W.unit(at(0.10, -0.26, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (94, 90, 98), 110, (29, 16, 29), lambda i, d: W.BLUE if i % 12 == 0 else FOX)
    w.part = "nose"; w.rod([hold(c + f * (92 + 19 * i) - u * 20, 474, 1150) for i in range(5)], 66, 58, 19, lambda i, *_: RIVER if i == 4 else DROP, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.60 + u * 0.32 + f * 0.72) * 102; d = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), d, u, (40, 22, 40), DROP); w.plate(hold(e + d * 18, 474, 1145), d, u, (21, 17, 21), W.BLUE)
        w.part = "ear"; g = W.unit(u * 0.85 + s * m * 0.55); w.rod([hold(c + g * (92 + 19 * i), 474, 1145) for i in range(6)], 60, 16, 19, lambda i, *_: W.BLUE if i == 5 else FOX, normal=f, taper=lambda t: 1.2 - 0.85 * t)
        S0 = at(110 * m, 700, 30); E = at(560 * m, 850, 10); T = at(840 * m, 560, 30)
        A = curve([S0, at(330 * m, 800, 20), E, at(730 * m, 740, 20), T], 640, 1030, 23); w.part = "arm"; w.rod(list(A), 52, 46, 23, lambda i, *_: W.BLUE if i % 7 == 6 else FOX, taper=lambda t: 1.25 - 0.5 * t)
        tips = [at(1030 * m, 180, 40), at(930 * m, -170, 60), at(740 * m, -290, 70), at(560 * m, -60, 60), at(500 * m, 230, 40), at(150 * m, 520, 20)]; roots = [T, T, at(790 * m, 640, 25), E, at(400 * m, 810, 20), S0]; F = []
        for a, b in zip(roots, tips):
            F.append([a + (b - a) * j / 20 + W.unit(a) * 34 * math.sin(math.pi * j / 20) for j in range(21)])
        for q, V in enumerate(F[:-1]):                                     # fingers, and what's between them
            w.part = "finger"; V2 = [hold(v, 474, 1120) for v in V]; n = max(2, round(sum(np.linalg.norm(V2[j + 1] - V2[j]) for j in range(20)) / 23)); C2 = curve([V2[0], V2[7], V2[14], V2[20]], 474, 1120, 22); w.rod(list(C2), 22, 26, 22, lambda i, *_: W.BLUE if i % 9 == 8 else FOX)
        for q in range(5):
            L = np.linalg.norm(F[q][20] - F[q + 1][20]); na = max(3, round(max(L, np.linalg.norm(F[q][10] - F[q + 1][10])) / 44))
            for j in range(1, 21):
                for i in range(na):
                    v = (i + 0.5) / na; sag = 1 - 0.20 * math.sin(math.pi * v) * (j / 20) ** 3; jj = j * sag; j0 = int(min(19, jj)); fr = jj - j0; a = F[q][j0] + (F[q][j0 + 1] - F[q][j0]) * fr; b = F[q + 1][j0] + (F[q + 1][j0 + 1] - F[q + 1][j0]) * fr; p = a + (b - a) * v; wd = np.linalg.norm(b - a) / na; ln = (np.linalg.norm(F[q][j0 + 1] - F[q][j0]) + np.linalg.norm(F[q + 1][j0 + 1] - F[q + 1][j0])) / 2
                    if wd < 9 or not 440 < np.linalg.norm(p) < 1115:
                        continue
                    w.part = "wing"; g = W.unit(b - a); n0 = W.unit(np.cross(g, F[q][j0 + 1] - F[q][j0] + F[q + 1][j0 + 1] - F[q + 1][j0])); w.plate(hold(p, 474, 1115) - Z * 10, n0, g, (max(10, ln * 0.84), 9, wd * 0.86) if False else (ln * 0.84, 9, wd * 0.86), W.BLUE if j == 20 else RIVER if j % 5 == 0 else FOX)
        leg_(w, [at(60 * m, 500, 0), at(120 * m, 490, -120), at(150 * m, 500, -260)], [(0, 40), (1, 22)], "leg", FOX, RIVER, 22, 13)


def river(w):
    for i in range(-15, 16):
        for j in range(-14, 15):
            x, z = 70 * i + 35 * (j % 2), 72 * j; r = math.hypot(x, z); p = at(x, -520 + 24 * math.sin(0.04 * r) * math.exp(-r / 700) - 0.0002 * r * r, z); w.part = "river"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + at(x, 0, z) / (r + 1) * 0.4 * math.cos(0.04 * r)), X, (64, 9, 62), W.BLUE if int(r / 52) % 3 == 0 else RIVER)
    for q in range(30):                                                    # the splash
        a = q / 30 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "splash"; L = 5 + (q * 5) % 5; w.rod([hold(o * (300 + 26 * j) + Y * (-430 + 36 * j - 3.4 * j * j), 480, 1100) for j in range(L)], 26, 18, 30, lambda j, *_, L=L: W.BLUE if j == L - 1 else DROP, taper=lambda t: 1.3 - 0.7 * t)


def crocodile(w):
    """Two eyes and a nose, a little way off, not doing anything."""
    c = at(-430, -470, 560); f = W.unit(at(0.85, 0, -0.35)); s = np.cross(Y, f); w.part = "crocodile"
    for i in range(15):
        hw = 60 if i < 4 else 42 - 1.2 * i
        for m in (-1, 1):
            w.plate(hold(c + f * (24 * i) + s * m * hw * 0.5 + Y * (16 if i < 4 else 4), 474, 1125), W.unit(Y + s * m * 0.4), f, (hw, 26, 21), W.BLUE if i % 5 == 4 else DROP)
    for m in (-1, 1):
        w.part = "crocodile eye"; w.rod([hold(c + f * 50 + s * m * 34 + Y * (40 + 15 * i), 474, 1130) for i in range(2)], 30, 30, 15, lambda i, *_: W.BLUE if i else DROP)
    for i in range(20):
        w.part = "crocodile"; w.rod([hold(c - f * (30 + 23 * i) + s * 40 * math.sin(0.35 * i) + Y * (2 + 9 * j), 474, 1125) for j in range(2)], 40 - i, 20, 16, DROP)


def build(w):
    fox(w)
    river(w)
    crocodile(w)
    B.first(w, "eye", "nose", "ear", "head", "crocodile eye", "crocodile", "arm", "finger", "leg", "body", "splash", "wing", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 760, 1100).tolist(), "target": at(0, 810, 160).tolist(), "fov": 72},
    "crocodile": {"pos": at(-420, -220, 1080).tolist(), "target": at(-330, -460, 540).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Dragonfly", "Time"), ("Crocodile", "Charge"), ("Minnow", "Space"))]
HIVES = []
