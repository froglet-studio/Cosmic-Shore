"""A hamster with everything in its cheeks, and the core's the one that won't go in.

It'll go in. Give it a minute.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hamstercheeks"
SEED = 1666
NAME = "That Is Everything, That Is All of It"
DESCRIPTION = "It's half past two in the morning and somebody's moving house. It's in a plastic bowl, it had been filled right up, it was meant to be till Thursday. And he's got it all. He's sat there and he's put it in his face. It goes back past his ears. It goes all down to his hips, does that, it's two bags, he's got more in there than he weighs. He looks like the Prime Minister. And he's got the one left. It's the big one, it's the whole nut, and he's got it in both hands and he's turning it round. He's trying it that way. He's thinking about it. And then he's got to get through the tube. Well, he's got wider than the tube. He's in it to about there. He puts his hands behind and he pushes, and it all comes out the front like a fruit machine. And he takes it to the back of the cupboard and he puts it with the rest. They found it when they moved the sofa. There was eleven pounds. There was an earring."
SUBJECT = "hamster with full cheek pouches hoarding seeds"
PARTS = {"nucleus": "Onlyahat", "membrane": "Veins", "cytoplasm": ("Grain", "even"), "sky": "Vigil"}
ORIGIN = {
    "maker": "a living hamster, and a bowl somebody filled too full",
    "today": "whoever moves the sofa",
    "needs": "a bedroom, at half past two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEDDING, SEEDS, HAMSTER = W.TEAMS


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


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def hamster(w):
    c = at(0, 700, 200); f = W.unit(at(0.06, -0.14, 0.98)); s, u = hd(w, c, f, (320, 272, 230), 560, (44, 19, 44), lambda i, d: W.BLUE if i % 16 == 0 else HAMSTER)
    for m in (-1, 1):                                                      # it goes back past his ears
        ball_c = at(m * 645, 270, 180); w.part = "cheek"; ball(w, ball_c, (X, Y, Z), (300, 330, 270), 620, (48, 19, 48), lambda i, d: W.BLUE if (i % 11 == 0) else HAMSTER)
        for q in range(9):                                                 # you can see the shapes of them
            a = 2.4 * q; r = 90 + 13 * q; o = W.unit(at(r * math.cos(a) + m * 60, r * math.sin(a), 250)); w.part = "lump"; p = ball_c + at((o @ X) * 318, (o @ Y) * 348, (o @ Z) * 288); w.plate(p, o, W.unit(Y + X * math.sin(q)), (62, 32, 96), SEEDS)
        eye_(w, c + s * m * 172 + u * 84 + f * 184, W.unit(f + s * m * 0.5), u, 78, SEEDS); w.part = "ear"
        for i in range(11):
            a = math.radians(-15 + 21 * i); o = s * m * math.cos(a) + u * math.sin(a); w.plate(hold(c + s * m * 226 + u * 225 + o * 78, 500, 1118), f, o, (32, 32, 72), W.BLUE if i % 3 == 1 else HAMSTER)
        for g in range(-1, 3):
            w.part = "whisker"; rd(w, [c + f * 236 - u * (70 + 26 * g) + s * m * (150 + 36 * i) - u * 5 * g * i for i in range(5)], 10, 10, 34, W.BLUE)
        A = curve([at(m * 520, 20, 330), at(m * 600, -200, 330), at(m * 540, -300, 420), at(m * 400, -260, 520)], 560, 820, 21); tube_(w, A, [(0, 86), (1, 66)], "arm", 32, 16, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else HAMSTER, Z)
        for g in range(4):                                                 # he's got it in both hands
            w.part = "finger"; b = A[-1] + at(-m * 30, 60 - 40 * g, 20); rd(w, [hold(b + at(-m * 26 * k, 0, 12 * k), 500, 1000) for k in range(5)], 26, 28, 26, lambda k, *_: SEEDS if k == 4 else HAMSTER)
        for q in range(3):
            w.part = "foot"; rd(w, [at(m * (300 + 56 * q), -620, 430 + 32 * k) for k in range(6)], 46, 44, 32, lambda k, *_: W.BLUE if k == 5 else HAMSTER)
    w.part = "muzzle"; ball(w, c + f * 212 - u * 92, (s, u, f), (126, 80, 62), 76, (33, 16, 33), lambda i, d: W.BLUE); w.part = "nose"; w.plate(c + f * 292 - u * 52, f, s, (84, 26, 48), SEEDS); w.part = "tooth"
    for m in (-1, 1):
        w.plate(c + f * 256 + s * m * 21 - u * 194, f, u, (32, 28, 72), SEEDS)
    P = curve([at(0, -420, -230), at(0, -560, 40), at(0, -580, 250)], 480, 700, 24); tube_(w, P, [(0, 330), (1, 250)], "belly", 46, 18, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else HAMSTER, X)


def seeds(w):
    for q in range(54):                                                    # there was eleven pounds
        a = q * W.GOLDEN; r = 420 + 560 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -690 + 30 * (q % 3), r * math.sin(a) * 0.8 + 60); d = W.unit(at(math.cos(2.1 * q), 0.25, math.sin(2.1 * q))); w.part = "seed"
        rd(w, [b + d * 30 * k for k in range(-2, 3)], 62, 42, 30, lambda k, *_: W.BLUE if k % 2 else SEEDS, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * t))
    for j in range(5):                                                     # it's in a plastic bowl
        r = 210 + 16 * j
        for i in range(24):
            a = i / 24 * math.tau; p = at(-690, -640 + 44 * j, 470) + at(r * math.cos(a) * 0.8, 0, r * math.sin(a) * 0.8); w.part = "bowl"
            if np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r * 0.8 / 24 * 0.86, 20, 40), W.BLUE if j == 4 else SEEDS)
    for i in range(680):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 680); p = at(r * math.cos(a), -780 + 26 * math.sin(1.7 * i), r * math.sin(a)); w.part = "bedding"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + ring(1.9 * i, 0.5)), W.unit(X * math.cos(i) + Z * math.sin(i)), (36, 22, 84), W.BLUE if i % 7 == 0 else BEDDING)
    for j in range(9):                                                     # and then he's got to get through the tube
        for i in range(22):
            a = i / 22 * math.tau; p = at(800, 0, -330) + at(-30 * j * 0, 150 * math.sin(a), 0) + at(0, -430, 0) + at(150 * math.cos(a), 0, 66 * j); w.part = "tube"
            if np.linalg.norm(p) < 1108:
                w.plate(p, at(math.cos(a), math.sin(a), 0), Z, (37, 18, 60), W.BLUE if j in (0, 8) else BEDDING)


def build(w):
    hamster(w)
    seeds(w)
    B.first(w, "nose", "tooth", "eye", "finger", "whisker", "ear", "muzzle", "lump", "head", "arm", "cheek", "foot", "belly", "bowl", "tube", "seed", "bedding")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 760, 1250).tolist(), "target": at(0, 600, 150).tolist(), "fov": 80},
    "hands": {"pos": at(-520, -260, 1180).tolist(), "target": at(-120, -240, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
