"""A dairy cow going over the core with her back legs in the air, on the first day that she's been let out.

She's eleven.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowspring"
SEED = 1396
NAME = "Somebody Has Opened the Door"
DESCRIPTION = "They've been indoors since October. It was all right, there was hay. There was a radio. This morning a man slid the big door back, and she stood there and looked, and it was all still there. It was green right up to the edge. She put one foot on it. She's eleven, she's had eight calves, she weighs three quarters of a ton, she's a serious person, and she's gone straight up in the air with all her feet in different directions and her bag swinging about like washing. They're all doing it. People drive out from the town with their children and stand along the fence to see. It lasts about four minutes. Then somebody puts her head down and has some, and it goes quiet, and you can hear them all tearing it up."
SUBJECT = "Dairy cows leaping when they are let out to grass in spring."
PARTS = {"nucleus": "Cucumberslices", "membrane": "Hehasgotoff", "cytoplasm": ("Lawn", "even"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "living cows, and a field that's been left alone all winter",
    "today": "a heavy sensible creature that has gone mad for four minutes",
    "needs": "a green place at the other side of a door",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PATCH, MEADOW, COW = W.TEAMS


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


def cow(w):
    P = curve([at(-560, 690, -70), at(-330, 780, -40), at(0, 740, 0), at(320, 680, 40), at(560, 560, 90)], 660, 930, 28); n = len(P); blot = lambda t, f: math.sin(9.0 * t + 1.3 * math.sin(2 * f)) * math.cos(1.6 * f + 5 * t)
    tube_(w, P, [(0, 142), (0.2, 180), (0.5, 196), (0.8, 178), (1, 124)], "cow", 40, 13, lambda t, f, i, q: W.BLUE if i % 9 == 8 else PATCH if blot(t, f) > 0.18 else COW)
    N = curve([P[-1], at(700, 560, 190), at(800, 590, 290)], 700, 1040, 25); tube_(w, N, [(0, 126), (1, 92)], "neck", 34, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else PATCH if f > 0.4 else COW)
    c = at(800, 570, 370); f = W.unit(at(0.12, -0.42, 0.90)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); face_(w, c, f, 1.08, "cow", COW, PATCH, 6, 1.0)
    for m in (-1, 1):
        w.part = "ear"; w.rod([hold(c + s * m * (104 + 23 * h) + u * (58 - 7 * h) - f * 24, 474, 1145) for h in range(5)], 48, 15, 22, lambda h, *_: W.BLUE if h == 1 else PATCH, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * min(1, t + 0.2))); w.part = "horn"; w.rod([hold(c + s * m * (52 + 15 * h) + u * (102 + 20 * h) - f * 20, 474, 1145) for h in range(4)], 22, 22, 22, MEADOW, taper=lambda t: 1.3 - 0.8 * t)
    for K in ([P[-3] + Z * 90, at(640, 330, 220), at(790, 150, 250), at(700, -40, 260), at(620, -170, 250)], [P[-3] - Z * 90, at(560, 340, -140), at(520, 60, -170), at(570, -190, -170), at(520, -400, -160)],
              [P[2] + Z * 100, at(-700, 620, 130), at(-790, 440, 170), at(-930, 520, 180), at(-1010, 400, 180)], [P[2] - Z * 100, at(-680, 760, -190), at(-850, 700, -210), at(-920, 540, -200), at(-1000, 420, -190)]):
        leg_(w, K, [(0, 116), (0.3, 66), (0.6, 42), (0.85, 40), (1, 54)], "leg", COW, PATCH, 29, 15)
    c = at(-250, 560, 20); w.part = "bag"; ball(w, c + at(-60, -24, 0), (X, Y, Z), (112, 82, 100), 66, (31, 17, 31), lambda i, d: MEADOW if i % 7 else W.BLUE)
    for x, z in ((-120, 46), (-20, 46), (-120, -46), (-20, -46)):
        w.rod([hold(c + at(x - 40 - 10 * i, -100 - 18 * i, z), 474, 1100) for i in range(2)], 21, 21, 19, MEADOW)
    T = curve([P[0] + at(-60, 90, 0), at(-650, 860, -60), at(-560, 960, -80), at(-430, 980, -70)], 760, 1095, 24); w.part = "tail"; w.rod(T, 25, 25, 23, lambda i, *_: W.BLUE if i % 5 == 4 else COW)
    for j in range(5):
        w.part = "tail"; w.rod([hold(T[-1] + W.unit(at(0.9, 0.30 - 0.22 * j, 0.1 * j)) * (20 + 22 * i), 474, 1115) for i in range(4)], 17, 17, 21, PATCH)


def others(w):
    for q, (x, z, m) in enumerate(((-560, -560, 1), (-150, -720, -1), (330, -650, 1), (740, -430, -1))):      # the rest of them, further off
        y = -470 + 60 * (q % 2); c = at(x, y, z); r = 0.35 * m * (1 if q % 2 else -1); f = at(m * math.cos(r), math.sin(r), 0); u = at(-math.sin(r) * m, math.cos(r), 0) if True else Y; w.part = "other"
        for i in range(-3, 4):
            for a in np.arange(7) / 7 * math.tau:
                o = u * math.cos(a) + Z * math.sin(a); w.plate(hold(c + f * 27 * i + o * (50 - 3 * i * i * 0.6), 500, 1112), o, f, (40, 14, 25), PATCH if (i + q + int(2 * a)) % 3 == 0 else W.BLUE if i == 0 and int(a * 2) % 4 == 0 else COW)
        w.rod([hold(c + f * (100 + 22 * i) + u * (24 + 12 * i), 500, 1112) for i in range(4)], 46, 44, 21, lambda i, *_: PATCH if i == 3 else COW)
        for x_, lean in ((-70, -0.7), (-50, -1.1), (66, 0.5), (84, 0.15)):
            d = W.unit(-u + f * lean); w.rod([hold(c + f * x_ - u * 50 + d * 24 * i, 500, 1112) for i in range(5)], 20, 20, 23, lambda i, *_: PATCH if i == 4 else COW)


def field(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -700 - 0.00013 * (x * x + z * z) + 18 * math.sin(0.5 * i), z); w.part = "field"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (66, 20, 66), W.BLUE if (i * 2 + j) % 8 == 0 else MEADOW)
    for q in range(90):
        a = q * W.GOLDEN; r = 220 + 680 * math.sqrt((q * 0.7549) % 1); L = 2 + q % 3; w.part = "grass"; w.rod([v for v in [at(r * math.cos(a) + 5 * i * math.sin(q), -676 - 0.00013 * r * r + 24 * i, r * math.sin(a)) for i in range(L)] if 500 < np.linalg.norm(v) < 1112] or [at(0, -900, 0)], 20, 13, 23, lambda i, *_, L=L, q=q: PATCH if i == L - 1 and q % 5 == 0 else MEADOW)
    for x in range(-3, 4):                                                 # a fence, with people's elbows on it
        w.part = "fence"; c = at(200 * x, -760, 560 + 0 * x); c = c if np.linalg.norm(c) < 1040 else c * 0.9; w.rod([c + Y * 24 * i for i in range(5)], 22, 22, 23, PATCH)
    for h in (30, 84):
        w.rod([hold(at(25 * i, -760 + h, 580), 500, 1100) for i in range(-24, 25)], 18, 14, 24, lambda i, *_: W.BLUE if i % 9 == 8 else PATCH)


def build(w):
    cow(w)
    others(w)
    field(w)
    B.first(w, "cow eye", "cow nose", "horn", "ear", "cow head", "neck", "bag", "leg", "cow", "tail", "other", "field", "grass", "fence")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 560, 1100).tolist(), "target": at(780, 540, 380).tolist(), "fov": 78},
    "others": {"pos": at(60, -240, 860).tolist(), "target": at(60, -460, -600).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
