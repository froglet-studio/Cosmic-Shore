"""Looking down on a cat asleep round the core in the returns box of a library, with all of the books on their shelves.

It's due back on Thursday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catlibrary"
SEED = 1769
NAME = "He Is Not Overdue, He Lives Here"
DESCRIPTION = "There's a library in Iowa, and it's January, it's the coldest night there's been. And they've come in to open up. And there's a slot in the wall for the books, you post them through, and there's a noise coming out of it. And the lady's lifted the lid. And there's a kitten at the bottom, under a book about cars. Somebody's posted him. His feet were frozen. And he's stood up, and he's gone round and thanked them all, one at a time, with his head. So they've had a meeting, it went to the council, and he's on the staff. He's got a job, it's written down. He's to sit on people. And he did it nineteen years. He'd know who wanted it. You'd come in on your own and you'd get your paper, and you'd sit down. And there'd be a cat on the paper. And you'd not got to the crossword, and you didn't mind."
SUBJECT = "Dewey, the library cat of Spencer, Iowa, found as a kitten in the book returns box"
PARTS = {"nucleus": "Dontwakehim", "membrane": "Thisoneisoverdue", "cytoplasm": ("Paw", "even"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "a living cat on the staff",
    "today": "a lady who heard a noise in the box",
    "needs": "a public library in Iowa, from January 1988",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOOK, SHELF, CAT = W.TEAMS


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


def cat(w):
    A = np.radians(np.linspace(58, -170, 40)); P = curve([ring(a, 640, 170) for a in A[::4]], 600, 720, 21); n = len(P)
    tube_(w, P, [(0, 108), (0.2, 134), (0.6, 158), (0.85, 146), (1, 86)], "body", 40, 26, lambda t, f, i, q: W.BLUE if i % 8 == 5 and 0.1 < t and math.cos(f) > -0.4 else CAT, Z)
    c = ring(math.radians(84), 690, 230); f = W.unit(ring(math.radians(190), 1) + Z * 1.5 - Y * 0.5); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); lump(w, c, s, u, f, (150, 128, 126), 210, 34, lambda i, d: W.BLUE if abs(d[0]) < 0.12 and d[1] > 0.3 else CAT, "head")
    for m in (-1, 1):
        lump(w, c + s * m * 34 - u * 44 + f * 116, s, u, f, (44, 34, 34), 20, 27, lambda i, d: W.BLUE, "cheek"); w.part = "eye"
        for k in range(5):                                                 # shut
            p = c + s * m * (62 + 19 * (k - 2)) + u * (14 + 5 * (k - 2) ** 2) + f * (128 - 3 * abs(k)); w.plate(p, f, u, (19, 28, 17), BOOK)
        w.part = "ear"
        for j in range(5):
            for i in range(5 - j):
                p = c + s * m * (92 + 5 * j) + u * (112 + 26 * j) + s * (i - (4 - j) / 2) * 28; w.plate(p, f, u, (25, 30, 24), BOOK if 0 < i < 4 - j and j < 3 else CAT) if np.linalg.norm(p) < 1108 else None
        for g in range(3):
            d = W.unit(s * m + u * (0.16 - 0.17 * g)); w.part = "whisker"; rd(w, [c + s * m * 72 - u * (40 + 11 * g) + f * 134 + d * (16 + 24 * k) for k in range(7)], 12, 12, 24, W.BLUE)
    w.part = "nose"; w.plate(c + f * 150 - u * 16, f, u, (30, 28, 22), BOOK)
    tube_(w, [ring(math.radians(a), r, 330) for a, r in zip(np.linspace(188, 330, 40), np.linspace(620, 560, 40))], [(0, 52), (0.9, 44), (1, 26)], "tail", 30, 24, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else CAT, Z)
    for g in (0, 1):
        w.part = "paw"; rd(w, [ring(math.radians(112 + 26 * g + 2.4 * k), 570 + 50 * g, 330 - 14 * k) for k in range(5)], 62, 50, 24, lambda k, *_: W.BLUE if k == 4 else CAT)


def shelves(w):
    for q, y in enumerate((980, 690, 400, 110, -180, -470, -760)):         # and all of them back where they go
        x = -1000.0; i = 0
        while x < 1000:
            wd = 40 + 26 * ((i * 0.618 + q * 0.37) % 1); h = 168 + 60 * ((i * 0.7549 + q * 0.21) % 1); p = at(x + wd / 2, y - 100 + h / 2, -120)
            if 640 < math.hypot(p @ X, p @ Y) and np.linalg.norm(p) + h * 0.4 < 1108:
                for j in range(3):
                    r = p + Y * h * (j - 1) / 3; w.part = "book"; w.plate(r, Z, Y, (wd * 0.88, 40, h / 3 * 0.92), W.BLUE if j == 1 and i % 3 == 0 else SHELF if (i * 5 + q) % 4 == 0 else BOOK)
            x += wd; i += 1
        for m in (-1, 1):
            V = [at(m * (30 + 60 * k), y - 134, -120) for k in range(18)]; V = [v for v in V if math.hypot(v @ X, v @ Y) > 640 and np.linalg.norm(v) < 1085]; w.part = "shelf"; rd(w, V, 30, 130, 56, lambda k, *_: W.BLUE if k % 6 == 5 else SHELF, normal=Y)


def build(w):
    cat(w)
    shelves(w)
    B.first(w, "eye", "nose", "cheek", "whisker", "ear", "head", "paw", "tail", "body", "book", "shelf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 760, 1240).tolist(), "target": at(20, 660, 220).tolist(), "fov": 74},
    "books": {"pos": at(-820, 660, 1000).tolist(), "target": at(-600, 560, -200).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
