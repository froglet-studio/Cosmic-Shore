"""A bull elk with his nose in the air and his antlers laid back right over the core, making a noise like a gate.

You can see his breath.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elkbugle"
SEED = 1428
NAME = "You Would Think It Would Be Lower"
DESCRIPTION = "He weighs as much as a piano and he's got a tree on his head and he's up to his knees in mud that he made himself, and he opens his mouth, and out comes a noise like a small girl who's seen a spider. Then it goes up. Then he coughs. It carries for four miles. It's supposed to say come here to some people and go away to some others, and it does, it's just that nobody was ready for it. He's had his antlers since April and they come off in March, and he's grown the whole thing in between, an inch a day, and it itched. He hasn't eaten for a fortnight. Across the valley there's another one doing it back. That one's a bit higher. He's going to have to go over there."
SUBJECT = "A bull elk (wapiti) bugling with its antlers laid back."
PARTS = {"nucleus": "Paddlefaster", "membrane": "Musicfestival", "cytoplasm": ("Oakfall", "even"), "sky": "Moosemorning"}
ORIGIN = {
    "maker": "living elk, and a valley with another one on the other side",
    "today": "a very big animal with a very small voice",
    "needs": "a cold morning that can be heard",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BONE, FOREST, ELK = W.TEAMS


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


def elk(w):
    """A chest and a neck coming up out of the mist, and antlers laid back right over the core."""
    N = curve([at(560, -640, 40), at(700, -430, 40), at(800, -120, 40), at(760, 130, 50), at(640, 310, 60)], 600, 960, 23); tube_(w, N, [(0, 210), (0.3, 200), (0.65, 150), (1, 98)], "neck", 34, 14, lambda t, f, i, q: FOREST if t < 0.62 and i % 5 < 4 else W.BLUE if i % 5 == 4 else ELK, Z)
    for i in range(2, len(N) - 4):                                         # a mane, down the front of him
        w.part = "mane"; r = 205 - 100 * i / len(N)
        for z in (-70, 0, 70):
            o = W.unit(N[i] * np.array([1, 1, 1.0])); w.rod([hold(N[i] + o * (r * 0.9 + 21 * j) + Z * z - Y * 13 * j, 474, 1130) for j in range(3)], 26, 15, 23, lambda j, *_: W.BLUE if j == 2 else FOREST)
    c = N[-1] + at(20, 80, 0); f = W.unit(at(0.66, 0.70, 0.27)); s = W.unit(np.cross(f, at(-0.7, 0.7, 0))); u = np.cross(s, f); u = u if u @ X < 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (92, 100, 116), 100, (30, 17, 30), lambda i, d: W.BLUE if i % 9 == 0 else ELK)
    for g, h, n1, C in ((W.unit(f + u * 0.10), 66, 9, ELK), (W.unit(f - u * 0.42), 38, 7, FOREST)):
        w.part = "muzzle"; w.rod([hold(c + g * (100 + 21 * i), 474, 1150) for i in range(n1 - 1)], 76, h, 21, lambda i, *_, C=C, n1=n1: BONE if i == n1 - 2 else W.BLUE if i == 3 else C, normal=u, taper=lambda t: 1.2 - 0.45 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.95 + u * 0.30 + f * 0.25) * 106; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (40, 24, 38), BONE); w.plate(hold(e + W.unit(e - c) * 22, 474, 1145), W.unit(e - c), u, (20, 17, 20), W.BLUE)
        w.part = "ear"; o = W.unit(s * m * 0.75 - f * 0.65 + u * 0.05); w.rod([hold(c + o * (92 + 22 * i), 474, 1140) for i in range(6)], 46, 15, 22, lambda i, *_: W.BLUE if i == 5 else ELK, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * min(1, t + 0.15)))
        z = 120 * m; K = [c + u * 84 + s * m * 34, at(560, 640, z * 1.1), at(330, 760, z * 1.6), at(20, 800, z * 1.9), at(-300, 750, z * 1.9), at(-560, 590, z * 1.6), at(-700, 340, z * 1.2)]; B0 = curve(K, 640, 900, 23); w.part = "antler"; n = len(B0); w.rod(list(B0), 48, 48, 23, lambda i, *_: W.BLUE if i % 8 == 7 else BONE, taper=lambda t: 1.35 - 0.7 * t)
        for q, (t, L) in enumerate(((0.05, 11), (0.16, 11), (0.33, 12), (0.52, 13), (0.70, 11), (0.85, 9))):
            i = int(t * (n - 1)); g = W.unit(B0[min(n - 1, i + 1)] - B0[i]); o = W.unit(at(B0[i] @ X, B0[i] @ Y, 0)); d = W.unit(o - g * 0.45 + Z * 0.22 * m); w.part = "tine"; T = [B0[i] + d * (34 + 22 * j) + g * 0.9 * j * j for j in range(L)]; T = [v for v in T if np.linalg.norm(v) < 1130]
            if len(T) > 1:
                w.rod(T, 34, 34, 22, lambda j, *_, L=len(T): W.BLUE if j >= L - 2 else BONE, taper=lambda t: 1.3 - 0.85 * t)
    M = c + f * 268
    for q in range(12):                                                    # breath
        a = q * 2.399; p0 = M + f * (16 + 9 * (q % 4)) + (s * math.cos(a) + u * math.sin(a)) * (26 + 9 * q); d = W.unit(f * 0.25 + s * 0.8 * math.cos(a) + u * 0.8 * math.sin(a)); w.part = "breath"; V = [v for v in [p0 + d * 23 * j for j in range(5)] if 474 < np.linalg.norm(v) < 1150]
        if len(V) > 1:
            w.rod(V, 20, 14, 22, lambda j, *_: W.BLUE if j % 2 else BONE)
    P = curve([at(-760, -330, -120), at(-860, -300, -120)], 700, 1000, 22); w.part = "other one"                # over there, a bit higher
    w.rod([at(-700 - 23 * i, -330 + 2 * i, -60) for i in range(9)], 70, 76, 23, lambda i, *_: W.BLUE if i == 4 else ELK)
    for x in (-712, -742, -852, -880):
        w.rod([at(x, -380 - 22 * j, -60) for j in range(5)], 20, 20, 22, FOREST)
    w.rod([at(-690 + 9 * j, -300 + 22 * j, -60) for j in range(5)], 40, 40, 22, FOREST); w.rod([at(-640 + 20 * j, -190 + 10 * j, -60) for j in range(4)], 38, 36, 21, ELK)
    for m in (-1, 1):
        w.rod([at(-660 - 24 * j, -160 + 26 * j - 1.5 * j * j, -60 + 34 * m) for j in range(6)], 17, 17, 25, BONE)


def valley(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 72 * i + 36 * (j % 2), 74 * j; p = at(x, -530 + 30 * math.sin(0.45 * i) * math.cos(0.4 * j) - 0.00026 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (64, 6, 64), W.BLUE if (2 * i + j) % 9 == 0 else BONE if (3 * i + 7 * j) % 17 == 0 else FOREST)
    for q in range(26):                                                    # pointed trees, and another one over there
        a = 0.35 + q * W.GOLDEN; r = 740 + 90 * ((q * 0.7549) % 1); b0 = at(r * math.cos(a), -540 - 0.00026 * r * r, r * math.sin(a)); w.part = "fir"
        if abs(b0 @ X) < 420 and b0 @ Z > 0:
            continue
        for h in range(6):
            R1 = 66 - 10 * h
            for e in range(6 if h < 4 else 4):
                t = e / (6 if h < 4 else 4) * math.tau + 0.5 * h; d = at(math.cos(t), 0, math.sin(t)); p = b0 + Y * (40 + 44 * h) + d * R1
                if 480 < np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(d + Y * 0.8), W.unit(Y - d * 0.8), (R1 * 0.9 + 6, 16, 44), W.BLUE if (e + h) % 7 == 0 else FOREST)


def build(w):
    elk(w)
    valley(w)
    B.first(w, "eye", "muzzle", "head", "antler", "tine", "ear", "breath", "neck", "mane", "other one", "fir", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(660, 640, 960).tolist(), "target": at(700, 820, 140).tolist(), "fov": 78},
    "antlers": {"pos": at(-200, 980, 700).tolist(), "target": at(160, 860, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Kestrel", "Charge"), ("Rootvole", "Space"))]
HIVES = []
