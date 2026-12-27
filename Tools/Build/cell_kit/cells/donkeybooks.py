"""A donkey standing over the core with two shelves of books on its back, and three children sitting on the ground.

It's Saturday. It's four hours up here.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeybooks"
SEED = 1612
NAME = "One Is Called Alfa and One Is Called Beto"
DESCRIPTION = "He's a teacher. And he'd noticed that the ones who were behind were the ones who hadn't got a book in the house, there wasn't a book in the village, there wasn't a road to it. He'd got seventy. And he'd got a donkey. So he made a thing to go over its back out of wood, with shelves in. It's four hours. It goes through a river, it goes up the side of a hill, it stops, donkeys do stop. They were held up once, by a man with a gun, and he hadn't got any money, so the man took a book. And they come round the last corner and they're all already there. They've been there since eight. They've got hats on made out of paper. And he sits down and he reads them one, and nobody does anything, there's one with her mouth open. It's about a girl who's got a rabbit. And they can keep one till next time. And the donkey has a look over somebody's shoulder. It's heard it before."
SUBJECT = "A living donkey carrying a library of books to village children in Colombia, the biblioburro."
PARTS = {"nucleus": "Paintedwagon", "membrane": "Newspaperoffice", "cytoplasm": ("Firstline", "even"), "sky": "Nurserywindow"}
ORIGIN = {
    "maker": "a living donkey, and seventy books",
    "today": "a teacher with some wood",
    "needs": "a hill above La Gloria, on a Saturday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HILL, BOOKS, DONKEY = W.TEAMS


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


def donkey(w):
    P = curve([at(-760, 440, -40), at(-480, 620, -30), at(0, 640, 0), at(380, 600, 40), at(640, 640, 90), at(780, 740, 150)], 620, 1010, 22); tube_(w, P, [(0, 110), (0.15, 165), (0.5, 160), (0.72, 145), (0.88, 105), (1, 90)], "donkey", 36, 9, lambda t, f, i, q: W.BLUE if i % 8 == 7 else DONKEY, Z)
    c = at(800, 640, 230); f = W.unit(at(0.10, -0.78, 0.62)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"
    for i in range(14):                                                    # it's having a look over somebody's shoulder
        t = i / 13; R = 98 - 36 * min(1, t * 1.4) + 18 * max(0, t - 0.75) * 4
        for j in range(13):
            b = j / 13 * math.tau; o = u * math.cos(b) + s * math.sin(b) * 0.86; p = c + f * (25 * i - 60) + o * R
            if np.linalg.norm(p) < 1122:
                w.plate(p, o, f, (math.tau * R / 13 * 0.84, 12, 22), W.BLUE if i > 10 else DONKEY)
    for m in (-1, 1):
        eye_(w, c + f * 40 + s * m * 86 + u * 34, W.unit(s * m + u * 0.4), f, 40, BOOKS); w.part = "ear"; rd(w, [hold(c - f * (56 + 29 * i) + s * m * (50 + 15 * i) + u * (46 + 5 * i), 500, 1112) for i in range(9)], 62, 20, 29, lambda i, *_: W.BLUE if i in (2, 3, 4, 5) else DONKEY, normal=W.unit(u + s * m * 0.2), taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))
        for x in (-650, 470):
            L = curve([at(x, 440, 74 * m), at(x + (-30 if x < 0 else 40), 40, 80 * m), at(x + (0 if x < 0 else 20), -400, 80 * m), at(x + 6, -640, 84 * m)], 530, 960, 24); w.part = "leg"; w.rod(list(L), 70, 44, 24, lambda i, *_: BOOKS if i > len(L) - 3 else W.BLUE if i % 8 == 7 else DONKEY, taper=lambda t: 1.35 - 0.55 * t)
    for i in range(3, len(P) - 1):
        if P[i] @ X > 380:
            w.part = "mane"; rd(w, [P[i] + Y * (118 + 24 * j) - X * 12 * j for j in range(3)], 20, 26, 26, W.BLUE if i % 2 else BOOKS)
    w.part = "tail"; rd(w, [at(-880 - 7 * i, 420 - 38 * i, -40) for i in range(11)], 30, 28, 38, lambda i, *_: BOOKS if i > 7 else DONKEY)


def books(w):
    for m in (-1, 1):                                                      # two shelves, one to each side
        for k in range(2):
            y = 915 - 160 * k; x0 = -110
            for i in range(-4, 5):
                pass
            for i in range(17 if k else 15):
                hgt = (112, 96, 124, 104, 116)[(3 * i + k) % 5]; p = at(x0 - 256 + 32 * i, y - 70 + hgt / 2, m * (212 + 26 * k)); w.part = "book"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, Z * m, Y, (27, 84, hgt), W.BLUE if (i + 2 * k) % 5 == 0 else HILL if i % 7 == 3 else BOOKS)
    b = at(-470, -640, 330); h, s = man_(w, b, 330, W.unit(at(0.7, -0.05, 0.7)), HILL, DONKEY, "teacher"); w.part = "hat"
    for r, y in ((112, 40), (62, 60), (56, 88)):
        for i in range(16):
            a = i / 16 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(h + Y * y + o * r, Y if r > 80 else o, o if r > 80 else Y, (math.tau * r / 16 * 0.86, 15, 60 if r > 80 else 26), W.BLUE if r > 80 and i % 2 else BOOKS)
    k = b + at(170, 200, 130); w.part = "open"
    for m in (-1, 1):
        for i in range(3):
            w.plate(k + X * m * (24 + 40 * i) + Y * 10 * i, W.unit(Y * 0.8 + Z * 0.5 - X * m * 0.25), Z, (38, 18, 100), W.BLUE if i < 2 else BOOKS)
    for q, (x, z) in enumerate(((-90, 640), (150, 660), (380, 560))):      # they've been there since eight
        g = at(x, -650, z); f = W.unit(at(-0.6, 0.35, 0.5)); w.part = "child"; ball(w, g, (X, Y, Z), (72, 74, 66), 64, (34, 16, 34), lambda i, d: W.BLUE if i % 6 == 0 else (BOOKS, HILL, BOOKS)[q]); c = g + Y * 118; w.part = "childface"; ball(w, c, (X, Y, Z), (52, 54, 52), 40, (26, 16, 26), lambda i, d: DONKEY); w.part = "paper"
        for j in range(3):
            for i in range(8):
                a = i / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(c + Y * (44 + 26 * j) + o * (46 - 15 * j), W.unit(o + Y * 0.6), Y, (30 - 8 * j, 14, 24), W.BLUE)
    for i in range(520):
        a = i * W.GOLDEN; r = 850 * math.sqrt((i + 0.5) / 520); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -735 + 30 * math.sin(0.006 * x + 0.5) * math.cos(0.005 * z), z); w.part = "hill"
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(Y + at(math.sin(2.1 * i), 0, math.cos(2.1 * i)) * 0.25), X, (56, 9, 56), W.BLUE if i % 7 == 0 else HILL)


def build(w):
    donkey(w)
    books(w)
    B.first(w, "eye", "ear", "head", "open", "hat", "paper", "childface", "child", "teacherface", "teacher", "book", "mane", "leg", "tail", "donkey", "hill")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "shelves": {"pos": at(0, 820, 1120).tolist(), "target": at(-60, 740, 100).tolist(), "fov": 82},
    "children": {"pos": at(160, -380, 1120).tolist(), "target": at(0, -560, 400).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Macaw", "Charge"), ("Beetle", "Space"))]
HIVES = []
