"""A dog behind an open suitcase with the core in it, and it's got half a passport in its mouth.

The taxi's outside.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogpassport"
SEED = 1824
NAME = "They Would Not Take the Other Half"
DESCRIPTION = "They were going to Tenerife at six in the morning. The cases were in the hall, and he'd put the passports on the top so nobody'd forget them. And he's come down and there's a corner of one on the rug. And there's his wife's face, on its own, by the piano. And the dog's sat there with her mouth shut. And he said, open. And she's looked at the wall. And he got a bit more out. And they went anyway, they'd got it in a sandwich bag. And there's a young lad on the desk at the airport and he's tipped it out, and he's moved it round with a pen. He's very nearly had it. And he said, where's the rest? And they said, she'll be done with it by Thursday. And they'd to go to Rhyl. And the dog came with them. And she had a lovely time. She thought that was what they'd wanted."
SUBJECT = "a dog that chewed up a passport before a holiday, with an open suitcase"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Foam", "cytoplasm": ("Eggshell", "even"), "sky": "Fifteenlove"}
ORIGIN = {
    "maker": "a living dog who is looking at the wall",
    "today": "a man who put them where nobody would forget",
    "needs": "a hall, with a taxi outside it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SUITCASE, PASSPORT, DOG = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True


def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)


def dog_(w, c, f, k, DOG, DARK, long=5, ear=1):
    """a dog's head: c its middle, f where it looks, k how big, ear 1 hangs down and -1 stands up"""
    s, u = hd(w, c, f, (140 * k, 134 * k, 134 * k), int(230 * k), (31 * max(k, 0.8), 26, 31 * max(k, 0.8)), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 * k + u * 32 * k + f * 114 * k, W.unit(f + s * m * 0.4), u, 52 * k, DARK); w.part = "ear"
        rd(w, [c + s * m * (128 + 14 * j) * k + u * (70 - 30 * j) * k for j in range(7)] if ear > 0 else [c + s * m * (76 + 5 * j) * k + u * (138 + 27 * j) * k for j in range(5)], 72 * k, 32, 29 * k, lambda j, *_: W.BLUE if j % 3 == 2 else DOG, taper=(lambda t: 0.8 + 0.4 * t) if ear > 0 else (lambda t: 1.2 - 0.9 * t), normal=f)
    for g in range(long):
        R = (68 - 4 * g) * k
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (122 + 27 * g) * k - u * 34 * k + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26 * k), W.BLUE)
    lump(w, c + f * (112 + 27 * long) * k - u * 14 * k, s, u, f, (40 * k, 30 * k, 26 * k), 13, 25, lambda i, d: DARK, "nose"); return s, u

def dog(w):
    for m in (-1, 1):                                                      # with her arms on it
        S = curve([at(120 * m, 640, -60), at(430 * m, 560, -60), at(660 * m, 300, -20), at(700 * m, 0, 60)], 580, 900, 20); tube_(w, S, [(0, 160), (0.4, 170), (1, 90)], "body", 39, 18, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 19 == 0 else DOG, Z)
        A = curve([at(690 * m, 20, 90), at(640 * m, -190, 240), at(520 * m, -300, 400)], 560, 900, 20); tube_(w, A, [(0, 86), (1, 60)], "arm", 32, 22, lambda t, a, i, q: DOG, Z); lump(w, at(490 * m, -300, 460), X, Y, Z, (86, 56, 74), 40, 32, lambda i, d: W.BLUE if d[2] > 0.6 else DOG, "paw", 26)
    c = at(0, 790, 150); f = W.unit(at(0.34, -0.28, 0.90)); s, u = dog_(w, c, f, 1.65, DOG, SUITCASE, long=3, ear=1)
    b = c + f * 300 - u * 110                                              # and she's got the rest of it in here
    for i in range(7):
        for j in range(5):
            if j < 4 or i % 2 == 0:
                pic = i in (4, 5) and j in (1, 2); w.part = "pass"; w.plate(b + s * 36 * (i - 3) - u * 36 * (j - 0.5) + f * 5 * (i % 2), f, u, (33, 38, 33), W.BLUE if pic or (j == 0 and i < 3) else PASSPORT)


def bits(w):
    for q in range(26):                                                    # his wife's face, on its own, by the piano
        a = q * W.GOLDEN; r = 660 + 330 * ((q * 0.7549) % 1); y = -560 + 900 * ((q * 0.5698) % 1); p = at(r * math.cos(a), y * 0.9, 260 + 240 * abs(math.sin(a)))
        if 560 < np.linalg.norm(p) < 1080:
            n0 = W.unit(at(math.sin(q), math.cos(2 * q) * 0.6, 1.2)); e = W.unit(np.cross(Y, n0)); g = np.cross(n0, e)
            for i in range(3):
                for j in range(3):
                    if (i * 2 + j + q) % 5:
                        w.part = "bit"; w.plate(p + e * 34 * (i - 1) + g * 34 * (j - 1), n0, g, (31, 34, 31), W.BLUE if i == j == 1 else PASSPORT)


def case(w):
    for sx, ln in ((0, 1),):
        for i in range(15):
            for j in range(4):
                for z in (-1, 1):
                    w.part = "case"; w.plate(at(-560 + 80 * i, -430 - 66 * j, 470 * z), Z, Y, (75, 16, 62), W.BLUE if i in (3, 11) or j == 0 else SUITCASE)
        for i in range(11):
            for j in range(4):
                for x in (-1, 1):
                    w.part = "case"; w.plate(at(610 * x, -430 - 66 * j, -400 + 80 * i), X, Y, (75, 16, 62), W.BLUE if j == 0 else SUITCASE)
        for i in range(15):
            for j in range(11):
                w.part = "base"; w.plate(at(-560 + 80 * i, -690, -400 + 80 * j), Y, X, (74, 13, 74), W.BLUE if i in (3, 11) else SUITCASE)
    e = W.unit(Y * 0.96 - Z * 0.28)
    for i in range(15):                                                    # the lid
        for j in range(9):
            p = at(-560 + 80 * i, -360, -500) + e * 80 * j; w.part = "lid"; w.plate(p, W.unit(np.cross(X, e)), e, (74, 13, 74), W.BLUE if i in (3, 11) or j == 8 else SUITCASE)
    for q in range(11):                                                    # his good shirts
        w.part = "shirt"; a = q / 11 * math.pi; rd(w, [at(-430 + 86 * q, -600 + 30 * (q % 2), -260 + 74 * k) for k in range(8)], 74, 38, 70, lambda k, *_, q=q: W.BLUE if q % 3 == 1 else PASSPORT, normal=Y)
    w.part = "handle"; rd(w, [at(170 * math.cos(a), -560 - 0 * a, 500 + 90 * math.sin(a)) for a in np.linspace(0, math.pi, 11)], 40, 44, 38, W.BLUE)


def build(w):
    dog(w)
    bits(w)
    case(w)
    B.first(w, "pass", "eye", "nose", "muzzle", "ear", "head", "paw", "arm", "body", "handle", "bit", "shirt", "case", "lid", "base")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 800, 1260).tolist(), "target": at(60, 620, 160).tolist(), "fov": 80},
    "case": {"pos": at(-520, -120, 1160).tolist(), "target": at(-120, -320, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Fox", "Charge"), ("Butterfly", "Space"))]
HIVES = []
