"""The front of an open car, with a lion sitting up in the back of it, and the core where the passenger goes.

He's from Harrods. They live over a furniture shop.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lioncar"
SEED = 1668
NAME = "He Is Just Going Down to the Shops"
DESCRIPTION = "There's two chaps from Australia, they've got hair down to here, they'd gone into the big shop for a tie. And there's a lion. It's in a cage about like that, it's three months old, it's two hundred and fifty guineas. So they've bought it. They've not got anywhere to put it. There's a shop, it's pine tables, and there's a basement, so he has that. He comes up in the evening and he sits in the window among the chairs. And there's a lady opposite, she's gone past, she's gone, what a lovely stuffed lion, and he's yawned. They've got a Bentley. He goes in the back. He's got his arms on the two front seats like your nan, he likes to see where he's going. The vicar lets him run about in the graveyard. Well, he got big. So they took him to Africa and he went off. And they went back, a year on, and there's one comes down a hill and he stops, and he looks, and he comes at a run. And he put both his arms round their necks."
SUBJECT = "Christian the lion, bought at Harrods, King's Road furniture shop, riding in an open Bentley"
PARTS = {"nucleus": "Thismaysting", "membrane": "Foam", "cytoplasm": ("Petal", "even"), "sky": "Theycantseeme"}
ORIGIN = {
    "maker": "a living young lion, and a department store",
    "today": "two chaps with a furniture shop",
    "needs": "the King's Road, on a Saturday in 1970",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, TRIM, LION = W.TEAMS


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


def lion(w):
    c = at(0, 740, 170); f = W.unit(at(0.10, -0.16, 0.98)); s, u = hd(w, c, f, (168, 160, 150), 260, (38, 17, 38), lambda i, d: W.BLUE if i % 15 == 0 else LION); w.part = "muzzle"
    for m in (-1, 1):
        ball(w, c + f * 146 + s * m * 48 - u * 56, (s, u, f), (62, 50, 62), 60, (29, 14, 29), lambda i, d: W.BLUE if i % 5 else LION); eye_(w, c + s * m * 76 + u * 32 + f * 134, W.unit(f + s * m * 0.4), u, 52, TRIM); w.part = "ear"
        for i in range(8):
            a = math.radians(-10 + 25 * i); o = s * m * math.cos(a) + u * math.sin(a); w.plate(hold(c + s * m * 150 + u * 150 + o * 50 + f * 30, 500, 1120), f, o, (28, 32, 48), W.BLUE if i % 3 == 1 else LION)
        A = curve([at(m * 260, 560, 60), at(m * 520, 400, 90), at(m * 620, 120, 130), at(m * 600, -120, 260), at(m * 560, -210, 440)], 570, 820, 22); tube_(w, A, [(0, 122), (0.4, 116), (0.8, 96), (1, 104)], "arm", 38, 16, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else LION, Z)
        for g in range(-1, 3):                                             # like your nan
            w.part = "paw"; w.plate(A[-1] + at(44 * g - 22, 20, 100), Z, Y, (40, 34, 72), W.BLUE if g % 2 else LION)
    w.part = "nose"; w.plate(c + f * 214 - u * 24, f, s, (74, 24, 44), TRIM)
    for r, n, L, z in ((196, 26, 110, 40), (270, 34, 120, -10), (345, 42, 120, -70)):   # and he's just starting to get one
        for i in range(n):
            a = (i + 0.5 * (r == 270)) / n * math.tau; o = s * math.cos(a) + u * math.sin(a); p = c + o * r + f * z; w.part = "mane"
            if 492 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(f + o * 0.5), W.unit(o + s * 0.2 * math.sin(5 * i)), (math.tau * r / n * 0.78, 22, L * 0.86), W.BLUE if i % 4 == 0 else LION)


def car(w):
    for i in range(-9, 10):                                                # it's a Bentley
        for j in range(8):
            x = 66 * i; y = -470 - 56 * j; z = 560 - 0.00035 * x * x - 8 * j; p = at(x, y, z)
            if np.linalg.norm(p) < 1112:
                g = abs(i) <= 3; w.part = "grille" if g else "wing"; w.plate(p, Z, Y, (30 if g else 61, 40 if g else 20, 52), W.BLUE if g else CAR)
    for i in range(-10, 11):
        for j in range(8):
            x = 74 * i; z = 520 - 74 * j; y = -420 - 0.00028 * x * x + 6 * j; p = at(x, y, z); w.part = "bonnet"
            if 494 < np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Y + X * 0.0005 * x), X, (69, 15, 69), W.BLUE if i == 0 or abs(i) == 7 else CAR)
    for m in (-1, 1):
        c = at(m * 430, -540, 640); w.part = "lamp"
        for r, n, k, C in ((118, 20, 34, TRIM), (74, 13, 40, W.BLUE), (32, 6, 36, TRIM)):
            for i in range(n):
                a = i / n * math.tau; w.plate(c + ring(a, r) + Z * (24 if r < 100 else 0), W.unit(Z + ring(a, 0.25)), ring(a, 1), (math.tau * r / n * 0.85, 34, k), C)
        for k in range(9):                                                 # and wheels, with whitewalls
            pass
        for r, n, C in ((190, 24, CAR), (138, 18, W.BLUE), (84, 11, TRIM)):
            for i in range(n):
                a = i / n * math.tau; p = at(m * 800, -560, 300) + at(0, r * math.sin(a), r * math.cos(a)); w.part = "wheel"
                if np.linalg.norm(p) < 1108:
                    w.plate(p, X, at(0, math.sin(a), math.cos(a)), (math.tau * r / n * 0.86, 60, 46), C)
        w.part = "screen"; rd(w, [at(m * (30 + 58 * i), 505 - 0.0009 * (30 + 58 * i) ** 2 + 0, 330) for i in range(10)], 34, 34, 56, TRIM); rd(w, [at(m * (560 + 3 * k), 210 - 58 * k, 330 + 4 * k) for k in range(10)], 34, 34, 56, TRIM)
    for i in range(-11, 12):
        w.part = "bumper"; p = at(62 * i, -930 + 20 * abs(i % 2), 500 - 0.0005 * (62 * i) ** 2); rd(w, [p + X * 30 * k for k in (-1, 0, 1)], 52, 40, 30, W.BLUE if i % 3 == 0 else TRIM) if np.linalg.norm(p) < 1080 else None
    for x, C in ((-820, TRIM), (830, CAR)):                                # with hair down to here
        h, s = man_(w, at(x, -140, 120), 300, W.unit(at(-np.sign(x) * 0.45, 0, 0.9)), C, LION, "man"); w.part = "hair"
        for i in range(13):
            a = i / 13 * math.tau; o = at(math.cos(a), 0, math.sin(a))
            if o[2] < 0.5:
                w.plate(h + o * 64 - Y * 26, o, Y, (30, 20, 112), W.BLUE if i % 3 == 0 else C)
    w.part = "badge"; rd(w, [at(0, -380 + 26 * k, 560 - 10 * k) for k in range(3)], 26, 40, 25, TRIM)
    for m in (-1, 1):
        rd(w, [at(m * (22 + 24 * k), -330 + 16 * k, 540 - 12 * k) for k in range(5)], 34, 16, 25, TRIM, normal=Z)


def build(w):
    lion(w)
    car(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "mane", "paw", "arm", "badge", "lamp", "screen", "manface", "hair", "man", "grille", "bumper", "wheel", "wing", "bonnet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 820, 1230).tolist(), "target": at(0, 680, 200).tolist(), "fov": 80},
    "car": {"pos": at(-560, -260, 1220).tolist(), "target": at(-80, -520, 400).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
