"""A tiger lying in the water with the core in the middle of it, seen from above, one paw on a coconut.

It went in backwards. It doesn't like it in its eyes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tigerbath"
SEED = 1575
NAME = "He Goes In Backwards"
DESCRIPTION = "You'd think he wouldn't. He's a cat. But it's forty-one degrees and he's got a coat on, and there's a pool, and he turns round and he goes in bottom first. He lets himself down. That's so he can see who's coming, and it's so he doesn't get it in his eyes, he can't be doing with that. And he stops when it's up to his neck. He lies there like somebody's uncle. He'll be in there till five. And something's come down the river, it's a coconut, and he puts out a paw, and it goes under. It comes up again. He gives it another. He weighs as much as three of you and he's eaten a buffalo, and he's got both arms round it and he's on his back. He's looked up. There's a deer on the bank that'd come down for a drink, and it's seen all of that. He's put it down. He's looking at something in the other direction."
SUBJECT = "Bengal tiger bathing in a pool backwards in the heat, playing with a floating coconut, Sundarbans."
PARTS = {"nucleus": "Itfits", "membrane": "Swimmingbaths", "cytoplasm": ("Bubbles", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "living tigers, and a coconut",
    "today": "somebody with a coat on in May",
    "needs": "a pool in the Sundarbans, at two in the afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, COCONUT, TIGER = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def tiger(w):
    P = curve([ring(math.radians(140 - 240 * t), 720 - 14 * math.sin(math.pi * t), 30) for t in np.linspace(0, 1, 18)], 620, 800, 19); tube_(w, P, [(0, 128), (0.12, 158), (0.45, 162), (0.8, 170), (1, 96)], "tiger", 32, 2.8, lambda t, f, i, q: W.BLUE if (i + int(1.6 * math.cos(2 * f))) % 5 < 2 else TIGER, Z)   # striped
    c = ring(math.radians(160), 700, 330); f = W.unit(ring(math.radians(163 + 62), 0.30) + Z * 0.95); u = Y * 1.0; u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (214, 190, 180), 460, (33, 12, 33), lambda i, d: W.BLUE if (abs(d[0]) > 0.45 and int((d[1] + 1) * 6) % 2) or (d[1] > 0.55 and abs(d[0]) < 0.3 and int((d[1] + 1) * 12) % 2) else TIGER)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + f * 172 - u * 62 + s * m * 52, (s, u, f), (60, 48, 46), 40, (25, 15, 25), lambda i, d: TIGER if i % 7 == 0 else W.BLUE)
        o = W.unit(s * m * 0.44 + u * 0.24 + f * 0.86); w.part = "eye"; w.plate(c + o * 196, o, u, (50, 22, 40), COCONUT); w.plate(c + o * 218, o, u, (22, 17, 24), W.BLUE)
        for k in range(8):
            a = math.pi * k / 7
            for rr in (24, 54):
                w.part = "ear"; w.plate(hold(c + s * m * 160 + u * 148 - f * 26 + (s * math.cos(a) + u * math.sin(a)) * rr, 484, 1140), W.unit(f + u * 0.2), s * -math.sin(a) + u * math.cos(a), (27, 18, rr * 0.38), COCONUT if rr < 40 else W.BLUE if k == 3 else TIGER)
        for j in (-1, 0, 1):
            w.part = "whisker"; rd(w, [c + f * 206 + s * m * (110 + 25 * i) - u * (48 - 14 * j - 4 * i * j) for i in range(6)], 11, 11, 25, W.BLUE)
    w.part = "nose"; w.plate(c + f * 240 - u * 18, f, s, (34, 24, 52), COCONUT)
    T = [ring(math.radians(-100 - 4.4 * i), 790 + 40 * math.sin(0.4 * i), 40 + 6 * i) for i in range(18)]; w.part = "tail"; w.rod(T, 70, 28, 60, lambda i, *_: W.BLUE if i % 2 else TIGER)
    b = ring(math.radians(204), 860, 250); w.part = "coconut"; ball(w, b, (X, Y, Z), (112, 112, 112), 200, (30, 42, 30), lambda i, d: W.BLUE if d[2] > 0.86 and i % 2 else COCONUT)
    for d0, K in ((128, [ring(math.radians(150), 800, 40), ring(math.radians(172), 960, 70), ring(math.radians(192), 975, 170), ring(math.radians(199), 930, 270)]), (100, [ring(math.radians(108), 860, 10), ring(math.radians(120), 980, 0), ring(math.radians(134), 1010, 20), ring(math.radians(146), 1000, 60)]), (-60, [ring(math.radians(-60), 850, 0), ring(math.radians(-44), 980, 0), ring(math.radians(-28), 1000, 20), ring(math.radians(-14), 960, 40)])):
        A = curve(K, 700, 1050, 24); w.part = "leg"; w.rod(list(A), 96, 34, 24, lambda i, *_: COCONUT if i > len(A) - 4 else W.BLUE if i % 4 == 3 else TIGER, taper=lambda t: 1.2 - 0.25 * t)


def pool(w):
    for k in range(9):
        r = 452 + 72 * k; n = int(math.tau * r / 86)
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau; p = ring(a, r, -110 + 13 * math.sin(6 * a + 1.3 * k)); w.part = "pool"
            if np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(Z + ring(a, 0.28 * math.cos(1.3 * k + 6 * a))), ring(a + math.pi / 2, 1), (50, 7, math.tau * r / n * 0.84), W.BLUE if (i + 2 * k) % 8 == 0 else POOL)
    a = math.radians(52); c = ring(a, 1000, 60); f = -ring(a, 1); s = np.cross(Z, f)   # there's a deer on the bank
    w.part = "deer"; rd(w, [c - f * 46 + f * 22 * i + Z * (0 if i < 4 else 16 * (i - 3)) for i in range(6)], 58, 60, 22, lambda i, *_: W.BLUE if i % 3 == 2 else COCONUT); rd(w, [c + f * 88 + Z * (60 + 22 * i) for i in range(4)], 32, 32, 22, COCONUT); rd(w, [c + f * (96 + 18 * i) + Z * 150 for i in range(4)], 34, 32, 18, lambda i, *_: W.BLUE if i == 3 else COCONUT)
    for m in (-1, 1):
        rd(w, [c + f * 84 + s * m * (16 + 15 * i) + Z * (160 + 12 * i) for i in range(3)], 26, 13, 18, COCONUT, normal=f)
        for x in (-34, 50):
            rd(w, [c + f * x + s * m * 22 - Z * (40 + 24 * i) for i in range(5)], 16, 16, 24, COCONUT)


def build(w):
    tiger(w)
    pool(w)
    B.first(w, "nose", "eye", "ear", "whisker", "cheek", "head", "coconut", "leg", "tail", "tiger", "deer", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-880, 160, 1010).tolist(), "target": at(-700, 160, 180).tolist(), "fov": 82},
    "deer": {"pos": at(300, 900, 640).tolist(), "target": at(560, 720, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Egret", "Charge"), ("Crocodile", "Space"))]
HIVES = []
