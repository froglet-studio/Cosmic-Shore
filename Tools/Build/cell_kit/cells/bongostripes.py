"""A bongo coming out of the trees over the core, orange with stripes that somebody seems to have dripped on it.

It was sure it was being quiet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bongostripes"
SEED = 1420
NAME = "It Thinks That It Is Hidden"
DESCRIPTION = "It's bright orange. It's got about twelve white stripes that look as if they were poured on from above, and white socks, and a white moustache, and two big horns with a twist in them, and it lives in the dark and it believes that you can't see it. You can't, is the funny thing. There were people who'd lived in that forest all their lives and had only ever seen where it'd been. When it runs it puts its horns down flat along its back so that they don't catch, and the old ones have got two bald patches where they've done it. It likes a tree that's been hit by lightning. It eats the burnt bits. If you stroke one the orange comes off on your hand, though you'd have to be introduced."
SUBJECT = "A bongo, striped forest antelope."
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Musicfestival", "cytoplasm": ("Oakfall", "even"), "sky": "Hehashadthecake"}
ORIGIN = {
    "maker": "living bongos, and a forest dark enough to hide something orange",
    "today": "a very loud coat on a very quiet animal",
    "needs": "a wood that nobody has seen the owner of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRIPE, WOOD, COAT = W.TEAMS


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


def bongo(w):
    P = curve([at(-640, 420, -80), at(-470, 640, -50), at(-80, 720, 0), at(300, 760, 30), at(540, 700, 70)], 640, 930, 21); tube_(w, P, [(0, 118), (0.25, 172), (0.55, 166), (0.85, 182), (1, 132)], "bongo", 40, 10, lambda t, f, i, q: STRIPE if i % 5 == 4 and 0.08 < t < 0.95 and abs(f) < 2.2 else COAT)
    N = curve([P[-1], at(690, 740, 160), at(770, 690, 260)], 720, 1060, 23); tube_(w, N, [(0, 128), (1, 84)], "neck", 34, 8, lambda t, f, i, q: STRIPE if t > 0.9 else COAT)
    c = at(790, 610, 320); f = W.unit(at(0.10, -0.62, 0.78)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (92, 98, 104), 84, (30, 9, 30), lambda i, d: COAT)
    w.part = "face"; w.rod([hold(c + f * (92 + 24 * i), 474, 1140) for i in range(7)], 88, 76, 23, lambda i, *_: WOOD if i > 5 else STRIPE if i == 1 else COAT, taper=lambda t: 1.1 - 0.35 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.80 + u * 0.40 + f * 0.42) * 104; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (36, 24, 34), WOOD); w.plate(hold(e + W.unit(e - c) * 22, 474, 1145), W.unit(e - c), u, (17, 17, 17), W.BLUE); w.part = "spot"; w.plate(hold(c + s * m * 62 + u * 6 + f * 150, 474, 1145), s * m, f, (34, 17, 26), STRIPE)
        H = [c + u * (84 + 24 * i) + s * m * (34 + 17 * i - 2.1 * i * i + 0.10 * i ** 3) - f * (12 + 9 * i) for i in range(13)]; w.part = "horn"; w.rod([hold(v, 474, 1145) for v in H], 42, 40, 26, lambda i, *_: STRIPE if i > 10 else W.BLUE if i % 4 == 3 else WOOD, taper=lambda t: 1.3 - 0.8 * t)
        for k in range(1, 6):
            for q in range(-2, 3):
                o = W.unit(s * m * 0.90 + u * 0.28 - f * 0.20); w.part = "ear"; w.plate(hold(c + o * (74 + 27 * k) + W.unit(np.cross(o, f)) * q * 19 * math.sin(math.pi * k / 6), 474, 1140), f, o, (19, 14, 25), STRIPE if q == 0 else W.BLUE if k == 5 else COAT)
    for K, j0 in (([P[-4] + Z * 80, at(500, 420, 200), at(530, 150, 210), at(500, -110, 210), at(520, -400, 220)], 1), ([P[-5] - Z * 90, at(500, 420, -140), at(650, 190, -110), at(560, -20, -90), at(620, -210, -60)], 0),
                  ([P[2] + Z * 90, at(-560, 330, 170), at(-560, 60, 170), at(-650, -150, 170), at(-590, -400, 190)], 1), ([P[2] - Z * 90, at(-520, 320, -180), at(-500, 60, -190), at(-600, -160, -200), at(-540, -400, -200)], 0)):
        Q = curve(K, 500, 1090, 25); n = len(Q); tube_(w, Q, [(0, 112), (0.3, 62), (0.6, 42), (1, 40)], "leg", 30, 10.5, lambda t, f1, i, q: WOOD if t > 0.93 else STRIPE if 0.62 < t < 0.80 else W.BLUE if i % 6 == 5 else COAT, Z)
    w.part = "mane"; w.rod([hold(P[i] + W.unit(P[i]) * 184, 474, 1110) for i in range(3, len(P) - 3, 1)], 24, 22, 19, WOOD); T = [P[0] + at(-104 - 5 * i, 40 - 25 * i, 0) for i in range(13)]; w.part = "tail"; w.rod([hold(v, 474, 1110) for v in T], 24, 24, 24, lambda i, *_: WOOD if i > 9 else W.BLUE if i % 4 == 3 else COAT)


def wood(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 72 * i + 36 * (j % 2), 74 * j; p = at(x, -520 + 24 * math.sin(0.5 * i) * math.cos(0.45 * j) - 0.00026 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (62, 5, 62), W.BLUE if (2 * i + j) % 9 == 0 else STRIPE if (3 * i + 5 * j) % 13 == 0 else WOOD)
    for q, (x, z, k) in enumerate(((-900, 60, 1.0), (930, -160, 1.0), (-520, -760, 1.2), (480, -820, 1.1), (30, -900, 1.0), (-800, -420, 0.9), (800, -540, 0.9))):
        K = [at(x + 14 * math.sin(0.3 * i + q), -640 + 27 * i, z) for i in range(56)]; K = [v for v in K if 480 < np.linalg.norm(v) < 1100]; w.part = "tree"
        if len(K) > 3:
            P = B.path(K); b = B.Body(P, [(0, 74 * k), (0.2, 48 * k), (1, 34 * k)], [(0, 74 * k), (0.2, 48 * k), (1, 34 * k)], back=Z); skin(w, b, len(K), 36, 5, lambda t, f1, i, qq: ("tree", W.BLUE if (i + qq) % 9 == 0 else WOOD))
    for q in range(30):                                                    # leaves big enough to hide behind
        a = q * W.GOLDEN; r = 520 + 330 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -520 - 0.00026 * r * r, r * math.sin(a)); g = W.unit(at(math.cos(a + q), 1.0, math.sin(a + q))); s = W.unit(np.cross(g, at(0.3, 0.2, 0.9))); w.part = "leaf"
        for k in range(7):
            for j in (-1, 0, 1):
                p = c + g * (30 + 26 * k) - Y * 1.6 * k * k + s * j * 24 * math.sin(math.pi * (k + 0.7) / 7.4)
                if np.linalg.norm(p) < 1105 and (abs(p @ X) > 330 or p @ Z < 0):
                    w.plate(hold(p, 480, 1110), np.cross(g, s), g, (23, 13, 25), STRIPE if j == 0 else WOOD)


def build(w):
    bongo(w)
    wood(w)
    B.first(w, "eye", "spot", "horn", "ear", "face", "head", "neck", "mane", "leg", "bongo", "tail", "tree", "leaf", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 620, 1000).tolist(), "target": at(740, 650, 240).tolist(), "fov": 76},
    "side": {"pos": at(-700, 300, 800).tolist(), "target": at(-300, 420, 0).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Butterfly", "Time"), ("Macaw", "Charge"), ("Beetle", "Space"))]
HIVES = []
