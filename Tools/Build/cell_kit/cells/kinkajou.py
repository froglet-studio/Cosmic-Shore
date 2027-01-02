"""A kinkajou hanging upside down by its tail round the core with its face in a flower.

It's not a monkey. It's been asked.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kinkajou"
SEED = 1434
NAME = "I Am Only Having the One"
DESCRIPTION = "It isn't a monkey and it isn't a bear and it isn't a cat. It's got a tail that works as an arm, and it's hung itself up by it, and turned round so that its back feet are on backwards, that's something it can do, and let itself down. The flower only opens at night, and there's a good mouthful in each one, and it's got a tongue as long as a pencil for getting at the last bit. Now it's got yellow all over its face. It'll go to the next tree and put its yellow face in the next one. That's what the tree's been after. The tree thinks it's got a very cheap postman. It's had eleven. It says that it's only had the one, and it's got yellow in its eyebrows."
SUBJECT = "A kinkajou hanging by its tail drinking nectar from a balsa flower."
PARTS = {"nucleus": "Movealongplease", "membrane": "Wrongwayround", "cytoplasm": ("Teatime", "even"), "sky": "Somebodywillbethere"}
ORIGIN = {
    "maker": "living kinkajous, and living flowers that open at night",
    "today": "an animal that's a postman and doesn't know",
    "needs": "a big tree at night with somebody hanging in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOWER, TREE, KINKAJOU = W.TEAMS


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


def kinkajou(w):
    T = curve([ring(0.95 * math.pi / 2, 940, 0), ring(1.0, 900, 10), ring(0.68, 840, 20), ring(0.35, 770, 30)], 640, 1000, 22); tube_(w, T, [(0, 44), (0.6, 62), (1, 92)], "tail", 30, 14, lambda t, f, i, q: W.BLUE if i % 4 == 3 else KINKAJOU, Z)
    for i in range(46):                                                    # three times round the bough
        a = i / 46 * math.tau * 3; w.part = "tail"; w.plate(hold(at(70 - 2.6 * i, 960 + 96 * math.cos(a), 96 * math.sin(a)), 474, 1135), at(0, math.cos(a), math.sin(a)), X, (40, 30, 34), W.BLUE if i % 5 == 4 else KINKAJOU)
    P = curve([ring(0.35, 770, 30), ring(0.02, 730, 40), ring(-0.40, 720, 50), ring(-0.85, 725, 60), ring(-1.18, 735, 70)], 620, 900, 23); tube_(w, P, [(0, 92), (0.25, 150), (0.6, 142), (0.85, 122), (1, 84)], "kinkajou", 36, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else KINKAJOU, Z)
    c = ring(-1.42, 760, 110); f = W.unit(ring(-1.42 - math.pi / 2, 1) + ring(-1.42, 0.22) + Z * 0.38); u = W.unit(ring(-1.42, -1) - f * (ring(-1.42, -1) @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (108, 104, 112), 120, (31, 16, 31), lambda i, d: W.BLUE if i % 11 == 0 else KINKAJOU)
    w.part = "nose"; w.rod([hold(c + f * (104 + 19 * i) - u * 14, 474, 1140) for i in range(4)], 62, 54, 19, lambda i, *_: TREE if i == 3 else FLOWER, normal=u, taper=lambda t: 1.2 - 0.5 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.62 + u * 0.42 + f * 0.66) * 118; d = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1140), d, u, (46, 22, 46), FLOWER); w.plate(hold(e + d * 20, 474, 1140), d, u, (27, 18, 27), TREE)
        w.part = "ear"; g = W.unit(s * m * 0.8 + u * 0.45 - f * 0.35); w.rod([hold(c + g * (108 + 18 * i), 474, 1135) for i in range(3)], 58, 18, 18, lambda i, *_: W.BLUE if i == 2 else KINKAJOU, normal=W.unit(f + g * 0.1), taper=lambda t: 1.15 - 0.4 * t)
        for K, r in (([ring(-0.98, 800, 60 + 95 * m), ring(-1.12, 960, 90 + 110 * m), ring(-1.42, 1010, 130 + 90 * m), ring(-1.70, 960, 130 + 70 * m)], 40), ([ring(0.12, 800, 40 + 100 * m), ring(-0.02, 960, 50 + 130 * m), ring(-0.22, 1010, 50 + 120 * m)], 44)):
            leg_(w, K, [(0, r * 1.4), (0.5, r), (1, r * 0.8)], "leg", KINKAJOU, FLOWER, 27, 14)
    L = curve([c + f * 176 - u * 14, ring(-1.95, 790, 190), ring(-2.10, 800, 160)], 640, 1000, 15); w.part = "tongue"; w.rod(list(L), 22, 15, 15, lambda i, *_: W.BLUE if i % 4 == 3 else FLOWER)


def blossom(w, c, axis, k):
    """Five thick petals and a brush of threads."""
    e1 = W.unit(np.cross(axis, at(0.3, 0.2, 0.9))); e2 = np.cross(axis, e1)
    for q in range(5):
        a = q / 5 * math.tau; d = e1 * math.cos(a) + e2 * math.sin(a); s = np.cross(axis, d)
        for i in range(8):
            r = (20 + 32 * i) * k; p = c + d * r * 0.72 + axis * (r * 0.75 - 0.0016 * r * r); hw = 46 * k * math.sin(math.pi * min(1, 0.3 + 0.62 * i / 8)); w.part = "petal"
            for j in (-1, 1):
                v = p + s * j * hw * 0.5
                if 474 < np.linalg.norm(v) < 1125:
                    w.plate(v, W.unit(axis * 0.7 - d * 0.7 + s * j * 0.12), W.unit(d + axis * 0.8), (hw * 0.92, 15, 30 * k), W.BLUE if i == 7 else FLOWER)
    for q in range(9):
        a = q * 2.399; d = W.unit(axis + (e1 * math.cos(a) + e2 * math.sin(a)) * 0.42); w.part = "thread"; V = [v for v in [c + d * (40 + 20 * i) * k for i in range(6)] if 474 < np.linalg.norm(v) < 1125]
        if len(V) > 1:
            w.rod(V, 12, 12, 20 * k, lambda i, *_: W.BLUE if i == 5 else FLOWER)


def tree(w):
    P = curve([at(760, 760, -160), at(420, 910, -60), at(0, 965, 0), at(-420, 900, -30), at(-760, 640, -60), at(-890, 250, -90), at(-900, -150, -110), at(-820, -520, -120)], 700, 1075, 24); tube_(w, P, [(0, 40), (0.3, 62), (0.6, 88), (1, 128)], "bough", 32, 16, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else TREE, Z)
    for q in range(16):                                                    # leaves like dinner plates
        i = 3 + (q * 5) % (len(P) - 5); g = W.unit(P[i + 1] - P[i]); d = W.unit(W.unit(P[i]) * 0.55 + Z * (0.9 if q % 2 else -0.9) + g * 0.6 * math.sin(2 * q)); w.part = "leaf"; V = [v for v in [P[i] + d * (90 + 26 * j) for j in range(8)] if np.linalg.norm(v) < 1120]
        if len(V) > 2:
            w.rod(V, 96, 13, 26, lambda j, *_: W.BLUE if j == 3 else TREE, normal=W.unit(np.cross(d, g)), taper=lambda t: 0.35 + 0.9 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)))


def build(w):
    kinkajou(w)
    blossom(w, ring(-2.36, 860, 130), W.unit(ring(-2.36 + math.pi / 2, 1) + Z * 0.35), 1.15)                 # the one
    for a, r, z, k in ((3.6, 900, 140, 0.9), (2.75, 930, 120, 0.85), (2.1, 1000, 100, 0.7), (-2.75, 960, -40, 0.7), (0.55, 1010, -120, 0.7)):
        blossom(w, ring(a, r, z), W.unit(-ring(a, 0.5) + Z), k)                                               # and the ten others
    tree(w)
    B.first(w, "eye", "nose", "tongue", "ear", "head", "thread", "petal", "tail", "leg", "kinkajou", "leaf", "bough")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, -560, 980).tolist(), "target": at(-60, -740, 140).tolist(), "fov": 80},
    "tail": {"pos": at(160, 760, 900).tolist(), "target": at(60, 940, 40).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Hummingbird", "Time"), ("TreeFrog", "Charge"), ("Gecko", "Space"))]
HIVES = []
