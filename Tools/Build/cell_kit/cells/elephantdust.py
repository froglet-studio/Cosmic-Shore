"""An elephant over the core with its trunk thrown up over its own back, and a red cloud coming down on it.

It's only just had a wash.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantdust"
SEED = 1489
NAME = "It Has Only Just Had a Bath"
DESCRIPTION = "She's been in the river for an hour and she's come out black and shining and as clean as she's ever going to be. She walks up the bank. She stops. She puts the end of her trunk down, and has a feel about, and gets a good lot of it, and up it goes over her head and all down her back, and it sticks, because she's wet. That's the idea. It's sun cream. Then she does the other side. Then she blows some at her stomach. In five minutes she's the same red as the road and you can't see her against the bank, only her eyes. There's a small one stood underneath who hasn't got the hang of his trunk yet, he's had a go, and it's all gone up his nose. He's sat down. Every elephant's the colour of where it lives."
SUBJECT = "An elephant having a dust bath, throwing dust over its back with its trunk."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Hecametostay", "cytoplasm": ("Trunkcall", "clumps"), "sky": "Warmerbynow"}
ORIGIN = {
    "maker": "living elephants, and a red bank to throw about",
    "today": "somebody very big getting dressed",
    "needs": "a day that's the same colour as the elephants",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUSK, DUST, ELEPHANT = W.TEAMS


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


def cow(w):
    P = curve([at(-600, 440, 0), at(-380, 640, 0), at(-60, 700, 0), at(260, 660, 10), at(440, 590, 30)], 620, 800, 24); tube_(w, P, [(0, 150), (0.3, 240), (0.7, 246), (1, 176)], "hide", 44, 5, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
    for x, z in ((420, 150), (360, -150), (-560, 150), (-500, -150)):
        L = curve([at(x, 430, z), at(x * 1.15, 60, z * 1.1), at(x * 1.16, -270, z * 1.1), at(x * 1.12, -600, z * 1.1)], 500, 900, 23); tube_(w, L, [(0, 126), (0.5, 98), (1, 112)], "leg", 36, 5, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
        for j in range(4):
            w.part = "nail"; w.plate(hold(L[-1] + at((j - 1.5) * 48, 0, 124 if abs(j - 1.5) < 1 else 104), 500, 1110), Z, Y, (38, 20, 44), TUSK)
    c = at(630, 560, 130); f = W.unit(at(0.72, -0.10, 0.62)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (166, 186, 162), 340, (34, 11, 34), lambda i, d: W.BLUE if i % 14 == 0 else ELEPHANT)
    K = curve([c + f * 160 - u * 30, c + f * 280 + u * 60, at(930, 760, 330), at(760, 990, 330), at(430, 1040, 260), at(120, 1040, 180)], 500, 1090, 22); tube_(w, K, [(0, 84), (0.4, 58), (1, 34)], "trunk", 24, 9, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z)
    for m in (-1, 1):
        w.part = "tusk"; w.rod([hold(c + f * (130 + 21 * i) + s * m * (84 + 2 * i) - u * (104 - 2.0 * i * i * 0.5 + 6 * i), 484, 1140) for i in range(9)], 46, 46, 21, lambda i, *_: W.BLUE if i == 7 else TUSK, taper=lambda t: 1.2 - 0.7 * t)
        e = c + W.unit(s * m * 0.74 + u * 0.16 + f * 0.62) * 182; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (44, 26, 40), TUSK); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    for i in range(-5, 6):                                                 # the ear on this side
        for j in range(8):
            v = at(430 - 34 * j, 560 + 40 * i, 300 + 8 * j - 1.5 * i * i); w.part = "ear"
            if (i / 5.6) ** 2 + ((j - 2) / 6.0) ** 2 < 1:
                w.plate(v, W.unit(Z + X * 0.1), Y, (31, 34, 36), W.BLUE if j == 5 else TUSK if (i / 5.6) ** 2 + ((j - 2) / 6.0) ** 2 > 0.72 else ELEPHANT)
    w.part = "tail"; w.rod([hold(at(-740 - 8 * i, 430 - 25 * i, 0), 500, 1100) for i in range(14)], 26, 26, 25, lambda i, *_: W.BLUE if i > 11 else ELEPHANT)


def calf(w):
    b = at(-60, -640, 420); w.part = "calf"; ball(w, b, (X, Y, Z), (130, 116, 104), 150, (32, 26, 32), lambda i, d: W.BLUE if i % 10 == 0 else TUSK); c = b + at(140, 92, 20); w.part = "calfhead"; ball(w, c, (X, Y, Z), (84, 88, 82), 90, (28, 24, 28), lambda i, d: TUSK)
    w.part = "calftrunk"; w.rod([c + at(78 + 17 * i - 1.2 * i * i, -10 + 3 * i * i, 26) for i in range(8)], 38, 38, 19, lambda i, *_: W.BLUE if i % 3 == 2 else TUSK, taper=lambda t: 1.2 - 0.6 * t)
    for i in range(-2, 3):
        for j in range(4):
            w.part = "calfear"; w.plate(c + at(-20 - 25 * j, 28 * i, 94), Z, Y, (23, 15, 26), TUSK if j == 3 else W.BLUE if i == 0 else TUSK)
    w.part = "calfeye"; w.plate(c + at(44, 30, 78), W.unit(at(0.4, 0.2, 1)), Y, (18, 18, 18), W.BLUE)


def dust(w):
    for q in range(300):                                                   # down it comes
        t = (q + 0.5) / 300; a = q * W.GOLDEN; r = 70 + 420 * ((q * 0.5698) % 1) ** 0.7; c = at(60 - 620 * t + 0.5 * r * math.cos(a), 1030 - 330 * t + 0.35 * r * math.sin(a), 150 + 0.95 * r * math.sin(a + 1.2)); w.part = "cloud"
        if 500 < np.linalg.norm(c) < 1120:
            k = 26 + 22 * ((q * 0.7549) % 1); w.plate(c, W.unit(at(math.sin(q), math.cos(1.7 * q), 1)), W.unit(at(1, 0.3 * math.sin(q), 0)), (k, k * 0.95, k), W.BLUE if q % 9 == 0 else DUST)
    for i in range(420):
        a = i * W.GOLDEN; r = 52 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -790 + 26 * math.sin(0.008 * x) * math.cos(0.007 * z), z); w.part = "bank"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.14), at(math.cos(a), 0, math.sin(a)), (70, 10, 66), W.BLUE if i % 11 == 0 else DUST)


def build(w):
    cow(w)
    calf(w)
    dust(w)
    B.first(w, "eye", "tusk", "trunk", "head", "ear", "nail", "calfeye", "calfear", "calftrunk", "calfhead", "calf", "hide", "leg", "tail", "cloud", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, 620, 980).tolist(), "target": at(650, 620, 220).tolist(), "fov": 84},
    "calf": {"pos": at(260, -420, 1120).tolist(), "target": at(0, -580, 420).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Rhino", "Space"))]
HIVES = []
