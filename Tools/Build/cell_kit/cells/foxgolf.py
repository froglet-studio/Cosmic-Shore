"""A fox standing over a golf ball, and the core's the golf ball.

He's got forty-three of them at home.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxgolf"
SEED = 1487
NAME = "He Was Only Looking After It"
DESCRIPTION = "It's a very good shot. It goes up, it comes down, it runs on a bit and it stops about four feet from the flag, and you're still standing there with the stick over your shoulder, so that people can see, and a fox walks out. He isn't in a hurry. He has a look at it from one side. He puts his foot on it. It isn't an egg, he knows it isn't, he had one of those off them in March. He picks it up and he looks at you, and off he goes through the rough with his tail straight out. There's a rule about that. You put another one down, for nothing, and it's nobody's fault. It never lands as well. They found the place in the end, behind the eleventh, under the gorse. Forty-three. He'd got them in there with his children."
SUBJECT = "A fox stealing a golf ball on a golf course."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Marblerun", "cytoplasm": ("Rally", "even"), "sky": "Longears"}
ORIGIN = {
    "maker": "living foxes who collect",
    "today": "somebody small who's got something you want",
    "needs": "a golf course where the ball's as big as a hill",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLAG, GREEN, FOX = W.TEAMS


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
    P = curve([at(-600, 480, -20), at(-360, 610, -10), at(-60, 640, 0), at(260, 640, 20), at(470, 690, 60), at(590, 770, 110)], 600, 1000, 20); tube_(w, P, [(0, 120), (0.25, 158), (0.6, 164), (0.85, 118), (1, 92)], "fox", 30, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else FOX, Z)
    for x, z, K in ((430, 120, [(430, 560), (520, 300), (470, 60), (330, 370)]), (380, -130, [(380, 540), (520, 200), (520, -160), (540, -520)]), (-520, 130, [(-520, 440), (-600, 120), (-700, -140), (-620, -520)]), (-470, -130, [(-470, 440), (-540, 100), (-620, -170), (-520, -540)])):
        if x == 430:                                                       # he puts his foot on it
            K = [(470, 560), (640, 420), (560, 260), (400, 300)]; zz = [130, 230, 330, 330]
        else:
            zz = [z, z * 1.1, z * 1.15, z * 1.2]
        L = curve([at(a, b, c) for (a, b), c in zip(K, zz)], 484, 1000, 20); tube_(w, L, [(0, 92), (0.45, 56), (1, 48)], "leg", 25, 13, lambda t, f, i, q: W.BLUE if i % 6 == 5 else FLAG if t > 0.55 else FOX, Z); w.part = "paw"; ball(w, hold(L[-1] + at(36 if x != 430 else -30, -10, 14), 486, 1100), (X, Y, Z), (70, 40, 54), 40, (27, 15, 27), lambda i, d: FLAG)
    c = at(655, 722, 200); f = W.unit(at(0.50, -0.42, 0.76)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (146, 118, 126), 260, (30, 15, 30), lambda i, d: W.BLUE if i % 14 == 0 else FLAG if d[1] < -0.35 else FOX)
    tube_(w, [c + f * (92 + 21 * i) - u * (24 + 2 * i) for i in range(10)], [(0, 78), (0.5, 46), (1, 26)], "snout", 23, 12, lambda t, f1, i, q: W.BLUE if i == 5 else FOX, u); w.part = "nose"; w.plate(hold(c + f * 306 - u * 40, 484, 1150), f, u, (34, 28, 30), W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.58 + u * 0.36 + f * 0.76) * 140; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (44, 25, 28), FLAG); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (15, 17, 24), W.BLUE)
        for i in range(7):                                                 # ears
            for j in (-1, 0, 1):
                v = c + s * m * (92 + 5 * i) + u * (92 + 23 * i) + s * j * 30 * (1 - i / 7.5); w.part = "ear"
                if np.linalg.norm(v) < 1140:
                    w.plate(v, f, u, (max(12, 34 * (1 - i / 9)), 20, 21), W.BLUE if i == 5 else FOX)
    T = curve([at(-680, 470, 0), at(-840, 520, 60), at(-940, 360, 130), at(-960, 120, 180)], 640, 1080, 21); tube_(w, T, [(0, 50), (0.45, 116), (0.8, 96), (1, 26)], "tail", 30, 14, lambda t, f, i, q: FLAG if t > 0.76 else W.BLUE if i % 6 == 5 else FOX, Z)


def green(w):
    for i in range(420):                                                   # it's a very good shot
        a = i * W.GOLDEN; r = 50 * math.sqrt(i) + 20; p = at(r * math.cos(a), -590 - 0.00022 * r * r, r * math.sin(a)); w.part = "green"
        if np.linalg.norm(p) < 1096 and math.hypot(r * math.cos(a) - 640, r * math.sin(a) - 480) > 90:
            w.plate(p, W.unit(Y + p / np.linalg.norm(p) * 0.0 + at(math.cos(a), 0, math.sin(a)) * 0.0004 * r), at(math.cos(a), 0, math.sin(a)), (70, 15, 70), W.BLUE if int((r * math.cos(a) + 2000) / 120) % 3 == 0 else GREEN)
    b = at(640, -700, 480)                                                # four feet
    for i in range(14):
        a = i / 14 * math.tau; w.part = "hole"; w.plate(b + at(80 * math.cos(a), 0, 80 * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (32, 16, 44), W.BLUE)
    w.part = "pole"; w.rod([v for v in [b + Y * 30 * i for i in range(27)] if np.linalg.norm(v) > 484], 24, 24, 30, lambda i, *_: W.BLUE if i % 4 == 3 else FLAG)
    for i in range(9):
        for j in range(7):
            v = b + at(20 + 25 * i, 790 - 28 * j - (3 * i if j < 1 else 0), 18 * math.sin(0.7 * i)); w.part = "flag"
            if np.linalg.norm(v) < 1130 and abs(j - 3) <= 3.4 - 0.32 * i:
                w.plate(v, Z, Y, (23, 15, 26), FLAG if (i + j) % 7 else W.BLUE)
    m = at(-760, -650, 200); w.part = "you"                                # you, with the stick over your shoulder
    w.rod([m + Y * 26 * i for i in range(8)], 62, 50, 26, lambda i, *_: W.BLUE if i == 3 else FLAG); ball(w, m + Y * 236, (X, Y, Z), (40, 44, 40), 36, (24, 15, 24), lambda i, d: FOX); w.rod([m + at(30 + 17 * i, 190 + 12 * i, 30) for i in range(9)], 14, 14, 20, W.BLUE)
    for q in range(44):                                                    # rough
        a = q * W.GOLDEN; r = 760 + 90 * ((q * 0.7549) % 1); g = at(r * math.cos(a), -720, r * math.sin(a))
        for j in range(3):
            d = W.unit(at(0.4 * math.cos(2.1 * j + q), 1, 0.4 * math.sin(2.1 * j + q))); w.part = "rough"; V = [v for v in [g + d * (14 + 24 * i) for i in range(6)] if np.linalg.norm(v) < 1100]
            if len(V) > 2:
                w.rod(V, 20, 12, 24, GREEN, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    fox(w)
    green(w)
    B.first(w, "eye", "nose", "ear", "snout", "head", "paw", "fox", "leg", "tail", "flag", "pole", "hole", "you", "rough", "green")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 660, 1020).tolist(), "target": at(690, 650, 220).tolist(), "fov": 76},
    "flag": {"pos": at(-760, -120, 1080).tolist(), "target": at(-560, -200, 440).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Hare", "Time"), ("Kestrel", "Charge"), ("Mouse", "Space"))]
HIVES = []
