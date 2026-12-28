"""A cat walking along a keyboard, over the core, and it's the tune.

It's put its foot on a very odd one. He's kept it in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catfugue"
SEED = 1652
NAME = "He Has Decided to Keep That Bit"
DESCRIPTION = "There's a man, he's got a harpsichord, he's got a cat called Pulcinella. And she goes along it. She isn't going anywhere, she's getting from the one end to the other, and it's plink, plonk, plank, and then there's one that's nowhere near. And he shouts at her. And he's in the next room with his dinner, and he hears it. G, B flat, E flat. F sharp. Well, nobody'd do that. You'd have to be a cat. And he's put his fork down. He says, do that again. She won't, of course. She's having a wash on the top octave. So he's written it down before it goes, and he's looked at it, and it's a dreadful tune, it goes up like somebody on a broken stair. And he's thought, I wonder. He was up all night. He's got it going against itself, he's got it upside down. It's the best one he ever wrote, everybody has to learn it. They say it isn't true. She got the skin off the chicken."
SUBJECT = "A living cat walking along the keys of a harpsichord, Scarlatti's Cat's Fugue."
PARTS = {"nucleus": "Fortuneteller", "membrane": "Witchhouse", "cytoplasm": ("Concerto", "streams"), "sky": "Harpists"}
ORIGIN = {
    "maker": "a living cat, and somebody with a pencil handy",
    "today": "a man with his dinner",
    "needs": "a music room in Madrid, some time after nine",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUSIC, KEYS, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(480, 600, 120), at(260, 740, 130), at(-60, 740, 150), at(-340, 640, 180)], 680, 860, 21); tube_(w, P, [(0, 128), (0.25, 160), (0.7, 142), (1, 112)], "cat", 38, 17, lambda t, f, i, q: W.BLUE if i % 5 == 4 else CAT, Z)
    c = at(-520, 660, 330); f = W.unit(at(-0.52, -0.22, 0.82)); s, u = hd(w, c, f, (156, 132, 130), 260, (35, 18, 35), lambda i, d: W.BLUE if d[1] < -0.35 and d[2] > 0 else CAT)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + f * 118 + s * m * 34 - u * 40, (s, u, f), (44, 36, 40), 34, (25, 14, 25), lambda i, d: W.BLUE); eye_(w, c + s * m * 66 + u * 24 + f * 116, W.unit(f + s * m * 0.4), u, 50, KEYS); w.part = "whisker"
        for q in range(3):
            rd(w, [c + f * (132 - 10 * i) + s * m * (72 + 23 * i) + u * (-34 + (q - 1) * (5 + 8 * i)) for i in range(6)], 9, 9, 23, W.BLUE)
        w.part = "ear"
        for i in range(5):
            for j in range(-1, 2):
                if abs(j) <= 1.9 * (1 - i / 5):
                    w.plate(hold(c + s * m * (98 + 7 * i) + u * (102 + 26 * i) + s * 30 * j, 500, 1125), f, u, (28, 22, 25), W.BLUE if j == 0 and i < 3 else CAT)
        for x0, x1, x2, y0, y1 in ((-330, -560, -700 + 90 * m, 580, -400), (470, 640, 610 + 100 * m, 540, -400)):
            lift = 170 if (x0 < 0 and m > 0) else 0; L = curve([at(x0, y0, 170 + 80 * m), at((x0 + x1) / 2 + 60 * np.sign(x1), 300, 190 + 100 * m), at(x1 + (60 if x1 > 0 else -40), 0 + lift * 0.4, 200 + 110 * m), at(x2, y1 + lift, 230 + 120 * m)], 560, 960, 23); w.part = "leg"; w.rod(list(L), 86, 80, 23, lambda i, *_: W.BLUE if i > len(L) - 4 else KEYS if i % 7 == 6 else CAT, taper=lambda t: 1.35 - 0.55 * t); w.part = "paw"; rd(w, [L[-1] + at(-12 - 22 * i, -8, 8) for i in range(3)], 66, 40, 24, W.BLUE)
    T = curve([at(540, 640, 100), at(740, 760, 60), at(880, 560, 60), at(960, 400, 80), at(1010, 260, 90)], 720, 1060, 22); T = curve([at(540, 640, 100), at(700, 700, 60), at(760, 860 - 60, 50), at(700, 880, 40), at(560, 930, 40)], 720, 1085, 22); tube_(w, T, [(0, 50), (0.7, 54), (1, 36)], "tail", 30, 16, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, Z)


def keys(w):
    N = 27                                                                 # from the one end to the other
    for i in range(N):
        a = math.radians(-64 + 128 * i / (N - 1)); o = at(math.sin(a), 0, math.cos(a)); dn = 34 if i in (5, 20) else 0
        for k in range(4):
            r = 560 + 84 * k; p = o * r + Y * (-520 - dn - 6 * k); w.part = "key"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, o, (math.radians(128) / (N - 1) * r * 0.88, 40, 80), W.BLUE)
        if i % 7 not in (2, 6) and i < N - 1:
            b = math.radians(-64 + 128 * (i + 0.5) / (N - 1)); o = at(math.sin(b), 0, math.cos(b)); w.part = "sharp"
            for k in range(3):
                p = o * (560 + 66 * k) + Y * (-456); w.plate(p, Y, o, (34, 54, 62), KEYS) if np.linalg.norm(p) < 1108 else None
        for h in range(3):
            p = at(math.sin(a), 0, math.cos(a)) * (870 - 10 * h) + Y * (-600 - 66 * h); w.part = "case"
            if np.linalg.norm(p) < 1108:
                w.plate(p, at(math.sin(a), 0, math.cos(a)), Y, (math.radians(128) / (N - 1) * 870 * 0.92, 24, 60), W.BLUE if h == 1 and i % 3 == 0 else MUSIC)
    for i in range(-9, 10):                                                # there's a picture on the lid
        for j in range(9):
            p = at(84 * i, -430 + 84 * j, -560 - 24 * j); w.part = "lid"
            if 600 < np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Z + Y * 0.28), Y, (79, 18, 79), W.BLUE if abs(i) == 9 or j in (0, 8) or (i + j) % 5 == 0 else MUSIC)
    for q in range(9):                                                     # G, B flat, E flat, F sharp
        t = q / 8; p = at(-860 + 90 * q + 0, -60 + 40 * q + 90 * math.sin(1.9 * q), 520 - 30 * abs(q - 4)) if False else ring(math.radians(205 + 16 * q), 800 + 90 * math.sin(2.1 * q), 380); w.part = "note"
        if q % 2 == 0 or q in (1, 7):
            p = ring(math.radians(150 + 30 * (q - 4) * 0.5 + (0 if q < 5 else 200)), 860, 260); disc = W.unit(Z + X * 0.1); rd(w, [p + Y * 32 * k + X * 30 for k in range(5)], 15, 15, 32, KEYS); w.plate(p - Y * 10, disc, W.unit(X + Y * 0.4), (54, 24, 76), KEYS); w.plate(p + Y * 140 + X * 54, disc, W.unit(X - Y * 0.6), (26, 18, 56), KEYS)
    b = at(840, -330, -120); h, s = man_(w, b, 330, W.unit(at(-0.8, 0.2, 0.55)), MUSIC, CAT, "man"); w.part = "wig"; ball(w, h + Y * 34 - W.unit(at(-0.8, 0.2, 0.55)) * 16, (X, Y, Z), (72, 60, 72), 50, (32, 20, 32), lambda i, d: W.BLUE if d[1] > -0.3 else KEYS); w.part = "page"; w.plate(h + at(-130, -110, 100), W.unit(at(0.4, 0.9, 0.3)), X, (96, 14, 120), W.BLUE)


def build(w):
    cat(w)
    keys(w)
    B.first(w, "eye", "whisker", "cheek", "ear", "head", "paw", "leg", "cat", "tail", "note", "page", "manface", "wig", "man", "sharp", "key", "case", "lid")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-700, 720, 1200).tolist(), "target": at(-420, 620, 260).tolist(), "fov": 80},
    "keys": {"pos": at(300, 120, 1160).tolist(), "target": at(60, -420, 420).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
