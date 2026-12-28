"""A cockerel in the dock on one side of the core and a judge in a big wig on the other.

It's been asked if it has got anything to say. It has.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "roostercourt"
SEED = 1602
NAME = "Has He Got Anything to Say"
DESCRIPTION = "They've bought a house in the country. They come at Easter and in August. And it's half past six in the morning and there's a noise. So they've written a letter. And then there's another letter, and there's a man comes with a little machine to see how loud it is, and it's in court. It's got its name on the list. It's between a fence and somebody's drains. And it's been in all the papers, there's a hundred and forty thousand people have signed a thing, there's other people brought theirs, there's a car park full of cockerels. She says he's a country cockerel, he's doing the country. They say could he not do it at nine. And the judge has a look at the paper and he has a look out of the window, and he says, well, what did you think was here? So he's let off. They had to give her a thousand euros. And he went home in his box, and he had his tea, and at half past six in the morning he told everybody."
SUBJECT = "Maurice the cockerel taken to court on the Ile d'Oleron in 2019 for crowing, judge in a wig, dock."
PARTS = {"nucleus": "Triceratops", "membrane": "Postroom", "cytoplasm": ("Crackofdawn", "even"), "sky": "Shafts"}
ORIGIN = {
    "maker": "a living cockerel, and some people on holiday",
    "today": "a judge with a window",
    "needs": "a court at Rochefort, in July 2019",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COURT, JUDGE, COCK = W.TEAMS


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


def cock(w):
    P = curve([at(850, 40, 60), at(700, -110, 90), at(560, -10, 130), at(530, 250, 150), at(480, 460, 170)], 545, 960, 20); tube_(w, P, [(0, 110), (0.25, 185), (0.5, 170), (0.75, 110), (1, 84)], "cock", 33, 13, lambda t, f, i, q: W.BLUE if (i + 2 * (q % 2)) % 6 == 5 else COCK, Z)
    c = at(465, 545, 190); f = W.unit(at(-0.72, 0.62, 0.30)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (92, 98, 112), 150, (29, 15, 29), lambda i, d: W.BLUE if i % 11 == 0 else COCK)
    for g, k in ((0.34, 6), (-0.42, 5)):                                   # it has got something to say
        w.part = "bill"; d = W.unit(f + u * g); w.rod([c + f * 92 + d * (12 + 24 * i) for i in range(k)], 48, 30, 24, JUDGE, taper=lambda t: 1.25 - 1.0 * t)
    for i in range(6):
        p = c + u * 104 + f * (76 - 36 * i); w.part = "comb"; rd(w, [p + u * 27 * j - f * 7 * j for j in range(3 if i in (1, 2, 3) else 2)], 32, 22, 26, JUDGE, normal=s)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 18 + f * 26, s * m, f, 36, JUDGE); w.part = "wattle"; rd(w, [c + f * 66 + s * m * 34 - u * (92 + 25 * i) for i in range(4)], 40, 22, 25, JUDGE)
        L = curve([at(680 + 50 * m, -280, 90 + 40 * m), at(690 + 50 * m, -420, 100 + 40 * m), at(670 + 50 * m, -545, 110 + 40 * m)], 640, 1000, 22); w.part = "leg"; w.rod(list(L), 34, 34, 22, JUDGE)
        for q in (-1, 0, 1):
            rd(w, [L[-1] + at(-(0.9) * 26 * i, -10, q * 17 * i) for i in range(1, 5)], 22, 18, 26, JUDGE)
    for q in range(9):                                                     # all his tail
        a = 1.75 - 0.24 * q; T = [at(840, 90, 40 - 9 * q) + at(math.cos(a - 0.11 * i), math.sin(a - 0.11 * i), 0) * (34 * i) for i in range(1, 12)]; w.part = "plume"; rd(w, T, 40, 18, 35, lambda i, *_: W.BLUE if i % 4 == 3 else COCK, normal=Z)
    for i in range(3):
        for j in range(7):
            p = at(640 + 34 * j, 30 - 52 * i - 9 * j, 285 - 10 * i); w.part = "wing"; w.plate(p, W.unit(Z + Y * 0.1), W.unit(at(1, -0.3)), (44, 16, 48), W.BLUE if i == 1 else COCK)


def judge(w):
    b = at(-690, -330, 60); f = W.unit(at(0.62, 0.10, 0.78)); s = W.unit(np.cross(Y, f))
    for j in range(12):
        r = 235 - 9 * j; y = 40 * j
        for i in range(22):
            a = i / 22 * math.tau; p = b + Y * y + (s * math.cos(a) + f * math.sin(a) * 0.8) * r; w.part = "gown"
            if 500 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(s * math.cos(a) + f * math.sin(a)), Y, (math.tau * r / 22 * 0.86, 17, 35), W.BLUE if abs(i - 5.5) < 1.6 else JUDGE)
    c = b + Y * 600 + f * 20; c = hold(c, 520, 960); w.part = "face"; ball(w, c, (s, Y, f), (124, 148, 124), 260, (31, 22, 31), lambda i, d: COCK)
    for m in (-1, 1):
        o = W.unit(f * 0.9 + s * m * 0.42 + Y * 0.12); eye_(w, c + o * 134, o, Y, 40, COURT); w.part = "wig"
        for k in range(8):                                                 # a very big wig
            for q in range(2):
                p = c + s * m * (138 + 26 * q) + Y * (130 - 50 * k) + f * (30 - 60 * q)
                for e in range(7):
                    g = e / 7 * math.tau; o1 = Y * math.cos(g) + f * math.sin(g); p1 = p + o1 * 27
                    if 484 < np.linalg.norm(p1) < 1120:
                        w.plate(p1, o1, s, (22, 13, 52), W.BLUE)
        G = curve([b + Y * 370 + s * m * 170, b + Y * 250 + s * m * 210 + f * 150, b + Y * 230 + s * m * 120 + f * 270], 520, 1080, 22); w.part = "sleeve"; w.rod(list(G), 92, 84, 22, lambda i, *_: W.BLUE if i > len(G) - 3 else JUDGE)
    for i in range(9):
        a = math.pi * i / 8; p = c + s * 128 * math.cos(a) + Y * (60 + 118 * math.sin(a)); w.part = "wig"; rd(w, [p - f * 100 + f * 40 * j for j in range(5)], 48, 34, 38, W.BLUE)
    w.part = "nosebit"; w.rod([c + f * (128 + 10 * i) - Y * (10 + 19 * i) for i in range(3)], 36, 32, 20, COURT)
    g = b + Y * 330 + f * 300 + s * 120; w.part = "gavel"; rd(w, [g + Y * 26 * i for i in range(5)], 20, 20, 26, COURT); rd(w, [g + Y * 140 + s * 27 * i for i in (-2, -1, 0, 1, 2)], 60, 60, 27, lambda i, *_: W.BLUE if i in (0, 4) else COURT)


def court(w):
    for m, x0, y0 in ((1, 690, -560), (-1, -690, -330)):                   # the dock, and the bench
        for i in range(-4, 5):
            for j in range(7 if m < 0 else 6):
                p = at(x0 + 70 * i, y0 - 52 - 56 * j, 330 if m < 0 else 300); w.part = "bench"
                if 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, Z, Y, (64, 10, 50), W.BLUE if j == 0 or i % 3 == 0 else COURT)
            for k in range(6):
                p = at(x0 + 70 * i, y0 - 24, 280 - 74 * k); w.part = "bench"
                if m > 0 and 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, Y, X, (64, 10, 68), W.BLUE if k == 0 else COURT)
    for i in range(300):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 300); p = at(r * math.cos(a), -830, r * math.sin(a)); w.part = "floor"
        if np.linalg.norm(p) < 1096:
            w.plate(p, Y, X, (66, 7, 66), W.BLUE if i % 9 == 0 else COURT)
    for q in range(9):                                                     # a window, and what did you think was here
        a = math.radians(20 + 17.5 * q); V = [at(r * math.cos(a), r * math.sin(a), -330) for r in range(560, 960, 44)]; w.part = "window"; rd(w, V, 34, 24, 40, lambda i, *_: W.BLUE if i % 4 == 0 else COURT)


def build(w):
    cock(w)
    judge(w)
    court(w)
    B.first(w, "bill", "eye", "comb", "wattle", "head", "nosebit", "wig", "face", "gavel", "sleeve", "plume", "wing", "leg", "cock", "gown", "bench", "window", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "cock": {"pos": at(560, 240, 1140).tolist(), "target": at(620, 120, 120).tolist(), "fov": 84},
    "judge": {"pos": at(-560, 300, 1140).tolist(), "target": at(-640, 140, 120).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Bee", "Space"))]
HIVES = []
