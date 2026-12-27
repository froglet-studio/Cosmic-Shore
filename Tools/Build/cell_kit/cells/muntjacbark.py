"""A muntjac curled round the core in a flower bed with its head up, barking.

It's half past two in the morning. There isn't anything there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "muntjacbark"
SEED = 1545
NAME = "It Has Been Going On Since Two"
DESCRIPTION = "You think it's a dog. It's very cross, it's just the one bark, and you lie there and you count, and it does it again. You think somebody'll let it in in a minute. And at ten to three you get up and you look out, and there isn't a dog. There's a thing like a pig on tiptoe standing in the tulips. It's got little horns and a tusk on each side, and lines down its face as if it'd been worrying, and it's looking at the shed, and it barks. It's not at anybody. It thought there was something, at about two, and it's telling it that it's been seen. They came over for a duke, in nineteen hundred, there was a wall round them. And in the morning it's gone, and so have all the tulips, every one, right down, and there's forty little stalks, and next door say they never heard a thing."
SUBJECT = "A muntjac deer barking at night in a garden of tulips."
PARTS = {"nucleus": "Shields", "membrane": "Flowerbed", "cytoplasm": ("Daisychain", "even"), "sky": "Vigil"}
ORIGIN = {
    "maker": "living muntjac, and a bed of tulips",
    "today": "somebody who thought they heard something",
    "needs": "a back garden in Bedford, at half past two",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BED, STALK, DEER = W.TEAMS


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


def deer(w):
    P = curve([ring(math.radians(-62 + 214 * t), 690 - 16 * math.sin(math.pi * t), 50) for t in np.linspace(0, 1, 16)], 600, 780, 21); tube_(w, P, [(0, 104), (0.15, 168), (0.5, 176), (0.8, 156), (1, 112)], "deer", 34, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 or t < 0.05 else DEER, Z)
    N = curve([ring(math.radians(150), 690, 50), ring(math.radians(156), 780, 110), ring(math.radians(152), 890, 190)], 640, 960, 21); tube_(w, N, [(0, 112), (1, 88)], "neck", 29, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DEER, Z)
    c = ring(math.radians(151), 930, 250); f = W.unit(at(0.72, 0.52, 0.42)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); ok = lambda v: 484 < np.linalg.norm(v) < 1165; c = c - f * 60
    w.part = "head"; ball(w, c, (s, u, f), (104, 98, 124), 180, (29, 15, 29), lambda i, d: W.BLUE if (abs(abs(d[0]) - 0.42) < 0.13 and d[1] > 0.1) or i % 15 == 0 else DEER)   # as if it'd been worrying
    for q in (-1, 1):                                                      # just the one bark
        w.part = "jaw"; w.rod([v for v in [c + f * (110 + 20 * i) + u * q * (16 + 11 * i) for i in range(6)] if ok(v)], 80 if q > 0 else 62, 32, 20, lambda i, *_: W.BLUE if i == 4 else DEER, normal=u, taper=lambda t: 1.15 - 0.4 * t)
        o = W.unit(s * q * 0.80 + u * 0.36 + f * 0.40); w.part = "eye"; w.plate(c + o * 122, o, f, (42, 22, 46), STALK); w.plate(c + o * 144, o, f, (18, 17, 22), W.BLUE)
        w.part = "horn"; w.rod([v for v in [c + u * (92 + 23 * i) + s * q * (36 + 9 * i) - f * (30 + 12 * i - (0 if i < 6 else 16 * (i - 5))) for i in range(8)] if ok(v)], 34, 32, 24, lambda i, *_: W.BLUE if i % 4 == 3 else STALK, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "ear"; w.rod([v for v in [c + s * q * (98 + 22 * i) + u * (30 + 9 * i) - f * (40 + 8 * i) for i in range(6)] if ok(v)], 74, 18, 23, lambda i, *_: W.BLUE if i == 5 else DEER, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
        w.part = "tusk"; w.rod([v for v in [c + f * 176 + s * q * 42 - u * (4 + 15 * i) for i in range(4)] if ok(v)], 15, 15, 15, W.BLUE)
    m0 = c + f * 200
    for k in range(5):                                                     # telling it that it's been seen
        for i in range(5 + 2 * k):
            b = (i - (4 + 2 * k) / 2) * 0.25 / (1 + 0.16 * k) * 1.3; p = m0 + (f * math.cos(b) + W.unit(np.cross(Z, f)) * math.sin(b)) * (56 + 46 * k); w.part = "bark"
            if 500 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(p - m0), np.cross(Z, W.unit(p - m0)), (30, 13, 34 + 3 * k), W.BLUE if k % 2 else STALK)
    for d0, sw, L in ((118, -24, 13), (96, 22, 12), (-32, -26, 13), (-52, 20, 12)):
        a = math.radians(d0); V = [ring(a + math.radians(sw) * math.sin(0.55 * math.pi * i / (L - 1)), 820 + 20 * i, 10 - 10 * i) for i in range(L)]; w.part = "leg"; w.rod(V, 58, 52, 24, lambda i, *_: STALK if i > L - 3 else W.BLUE if i % 5 == 4 else DEER, taper=lambda t: 1.35 - 0.65 * t)
    w.part = "tail"; w.rod([ring(math.radians(-68 - 2.4 * i), 700 + 9 * i, 60) for i in range(5)], 66, 40, 29, lambda i, *_: W.BLUE if i % 2 else DEER)


def tulips(w):
    for q in range(46):                                                    # and in the morning
        a = q * W.GOLDEN; r = 540 + 430 * math.sqrt((q + 0.5) / 46); eaten = q % 3 == 0; z0 = -430; L = 4 if eaten else 8; b = ring(a, r, z0); V = [b + Z * 30 * i + ring(a, 1) * 0.6 * i * i for i in range(L)]; w.part = "stalk"; w.rod(V, 22, 22, 30, lambda i, *_: W.BLUE if i == L - 1 and eaten else STALK)
        if not eaten:
            t = V[-1]
            for i in range(5):
                e = i / 5 * math.tau; o = X * math.cos(e) + Y * math.sin(e); w.part = "tulip"; w.plate(t + o * 26 + Z * 42, W.unit(o - Z * 0.15), Z, (34, 14, 58), W.BLUE if i == 0 else BED)
        for m in (-1, 1):
            w.part = "blade"; w.rod([b + Z * 24 * i + ring(a + 1.5, m * (12 + 9 * i)) for i in range(5)], 32, 12, 26, lambda i, *_: W.BLUE if i == 4 else STALK, taper=lambda t: 1.2 - 0.7 * t)
    for i in range(260):
        a = i * W.GOLDEN; r = 470 + 560 * math.sqrt((i + 0.5) / 260); p = ring(a, r, -480); b = 2.3 * a; w.part = "bed"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.3)), ring(b, 1), (46, 15, 54), W.BLUE if i % 9 == 0 else BED)


def build(w):
    deer(w)
    tulips(w)
    B.first(w, "eye", "tusk", "jaw", "horn", "ear", "head", "neck", "leg", "tail", "deer", "bark", "stalk", "tulip", "blade", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 420, 1000).tolist(), "target": at(-720, 400, 240).tolist(), "fov": 78},
    "tulips": {"pos": at(640, -560, 760).tolist(), "target": at(440, -420, -200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Moth", "Time"), ("Fox", "Charge"), ("Mouse", "Space"))]
HIVES = []
