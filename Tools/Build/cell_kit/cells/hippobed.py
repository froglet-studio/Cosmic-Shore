"""A hippopotamus asleep on the bottom of the river, round the core, about to go up for a breath without waking.

It does that all day.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hippobed"
SEED = 1484
NAME = "It Will Not Remember"
DESCRIPTION = "It can't swim. It's the shape of a hippo, it goes down like one. So it walks along the bottom, on its toes, it looks as if it's on the moon, and when it's had enough of that it lies down there and goes to sleep. It's still got to breathe. Every five minutes it goes up. It goes up like a lift with its eyes shut, and its nose comes out, and it goes pfff, and the ears go round, and down it comes and it settles in the mud and it's never woken up. It doesn't know. If you told it, it'd be annoyed, and you don't want that. There's fish on it, little ones, they do its feet and its teeth, there's one who does nothing but the tail. It isn't sweating, that pink. It makes its own sun cream."
SUBJECT = "A hippopotamus asleep under water on the river bed."
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Heneedstogo", "cytoplasm": ("Reef", "even"), "sky": "Nottired"}
ORIGIN = {
    "maker": "living hippos, and small fish who do feet",
    "today": "a very heavy sleeper",
    "needs": "a riverbed with somebody in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, MUD, HIPPO = W.TEAMS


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


def hippo(w):
    P = curve([at(-600, -330, 0), at(-760, -40, 0), at(-650, 330, 0), at(-300, 600, 0), at(120, 660, 0), at(480, 510, 20), at(690, 220, 60)], 660, 800, 23); tube_(w, P, [(0, 110), (0.2, 214), (0.45, 246), (0.7, 226), (1, 158)], "hippo", 42, 8, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HIPPO, Z)
    c = at(720, 20, 150); f = W.unit(at(-0.02, -0.90, 0.44)); s = W.unit(np.cross(at(-0.6, 0.35, 0.7), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (170, 156, 190), 330, (34, 12, 34), lambda i, d: W.BLUE if i % 14 == 0 else HIPPO)
    M = [hold(c + f * (150 + 27 * i) - u * 14, 490, 1120) for i in range(10)]; tube_(w, M, [(0, 150), (0.4, 164), (0.75, 206), (1, 176)], "muzzle", 34, 9, lambda t, f1, i, q: W.BLUE if i == 3 else HIPPO, u)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(c + f * 398 + s * m * 70 + u * 140, 490, 1140), W.unit(u + f * 0.6), s, (44, 26, 30), W.BLUE); e = c + s * m * 112 + u * 138 + f * 10; w.part = "eye"; ball(w, e, (s, u, f), (44, 42, 46), 34, (24, 15, 24), lambda i, d: HIPPO); w.rod([hold(e + s * m * 34 + u * 24 + f * 15 * i, 490, 1140) for i in range(-2, 3)], 17, 24, 15, W.BLUE, normal=W.unit(s * m + u * 0.5))   # shut
        w.part = "ear"; g = W.unit(-f * 0.55 + u * 0.7 + s * m * 0.5); w.rod([hold(c + s * m * 118 + u * 84 - f * 110 + g * 20 * i, 490, 1140) for i in range(4)], 50, 20, 20, lambda i, *_: W.BLUE if i == 2 else HIPPO, normal=f, taper=lambda t: 0.9 + 0.3 * math.sin(math.pi * t))
        w.part = "tusk"; w.rod([hold(c + f * (380 + 17 * i) + s * m * 104 - u * (90 - 8 * i), 490, 1130) for i in range(3)], 30, 30, 17, lambda i, *_: W.BLUE)
    for x, y, z in ((430, 300, 150), (390, 300, -150), (-560, -110, 170), (-520, -110, -160)):
        L = curve([at(x, y, z), at(x * 1.10, y * 0.2 - 160, z * 1.15), at(x * 1.02, -480, z * 1.2)], 500, 900, 21); tube_(w, L, [(0, 116), (0.6, 94), (1, 108)], "leg", 32, 7, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else HIPPO, Z)
        for j in range(4):
            w.part = "toe"; w.rod([hold(L[-1] + at((j - 1.5) * 46, -26, 70 + 22 * i), 490, 1110) for i in range(2)], 40, 40, 22, lambda i, *_: W.BLUE if i else FISH)
    w.part = "tail"; w.rod([hold(P[0] + at(-40 - 9 * i, 60 - 24 * i, 0), 490, 1110) for i in range(7)], 46, 24, 24, lambda i, *_: W.BLUE if i == 5 else HIPPO, taper=lambda t: 1.1 - 0.5 * t)


def fishes(w):
    for q in range(46):                                                    # feet, teeth, tail
        a = q * W.GOLDEN; t = (q * 0.7549) % 1
        if q % 3 == 0:
            c = at(800 + 120 * math.cos(a), -330 + 200 * math.sin(a), 330 + 60 * math.sin(2 * q))
        elif q % 3 == 1:
            c = at((-560 if q % 2 else 430) + 170 * math.cos(a), -470 + 90 * math.sin(a), 330 + 90 * math.sin(3 * q))
        else:
            c = at(-800 + 1600 * t, 850 + 60 * math.sin(a) - 0.00035 * (-800 + 1600 * t) ** 2, 260 * math.cos(a))
        g = W.unit(at(math.cos(2.3 * q), 0.5 * math.sin(1.7 * q), 0.4 * math.sin(q))); w.part = "fish"; V = [c + g * 21 * i for i in range(-2, 3)]
        if all(490 < np.linalg.norm(v) < 1115 for v in V):
            for i, v in enumerate(V):
                w.plate(v, W.unit(Z - g * (Z @ g)), g, ((26, 24, 46, 54, 30)[i], 42, 19), W.BLUE if i == 3 else FISH)


def bed(w):
    for k in range(13):
        r = 90 + 74 * k; n = max(6, int(math.tau * r / 68))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(r * math.cos(a), -640 - 0.00012 * r * r + 18 * math.sin(0.9 * k + 2 * a), r * math.sin(a)); w.part = "bed"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.9, 14, 66), W.BLUE if (i + 2 * k) % 9 == 0 else MUD)
    for q in range(26):                                                    # weed
        a = q * W.GOLDEN; r = 560 + 260 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -700, r * math.sin(a) - 100); w.part = "weed"; w.rod([v for v in [b + at(22 * math.sin(0.5 * i + q), 27 * i, 14 * math.cos(0.4 * i + q)) for i in range(8 + q % 8)] if 520 < np.linalg.norm(v) < 1108] or [b * 0.95] * 2, 32, 13, 28, lambda i, *_: W.BLUE if i % 5 == 4 else MUD, taper=lambda t: 1.15 - 0.6 * t)
    for q in range(16):                                                    # pfff
        w.part = "bubble"; c = at(860 + 40 * math.sin(2.2 * q), 160 + 40 * q, 360 - 18 * q); k = 10 + 1.4 * q
        if np.linalg.norm(c) < 1105:
            for i in range(8):
                y = 1 - 2 * (i + 0.5) / 8; b = i * W.GOLDEN; h = math.sqrt(1 - y * y); d = at(h * math.cos(b), y, h * math.sin(b)); w.plate(c + d * k, d, W.unit(np.cross(d, at(0.3, 0.2, 0.9))), (k * 0.9, 9, k * 0.9), W.BLUE)


def build(w):
    hippo(w)
    fishes(w)
    bed(w)
    B.first(w, "eye", "nostril", "tusk", "toe", "ear", "muzzle", "head", "leg", "hippo", "tail", "fish", "bubble", "weed", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 60, 1080).tolist(), "target": at(720, -120, 220).tolist(), "fov": 78},
    "feet": {"pos": at(-420, -420, 1080).tolist(), "target": at(-520, -440, 250).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Mass"), ("Minnow", "Time"), ("Egret", "Charge"), ("Krill", "Space"))]
HIVES = []
