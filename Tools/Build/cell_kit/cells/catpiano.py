"""A cat sat at a piano with the core underneath, and all the keys going past, and a tail that hasn't got anything to play.

It starts when it likes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catpiano"
SEED = 1796
NAME = "It Has Asked for Quiet From the Violins"
DESCRIPTION = "There's a cat gets on the piano when the lady's teaching. She'll have somebody there for their scales, and they've gone home, and it's got up on the stool. It'll press one. It puts its ear down, and it has a listen. And it'll press the one next to it. And it's not walking on it, it's sat there like a person. And somebody's seen the film of it, he's a conductor, and he's written all the rest. For an orchestra. So there's sixty people in black with their bows up, and there's a big screen come down, and there's a cat on it. And it does one note. And they've all got to wait. It's four minutes long. There was a feller on the cello said he's worked with worse. It got a standing ovation, and it was at home, asleep in the piano."
SUBJECT = "a cat playing the piano in a concerto with an orchestra"
PARTS = {"nucleus": "Lastoneleft", "membrane": "Itwaslikethat", "cytoplasm": ("Ring", "even"), "sky": "Mindthebannister"}
ORIGIN = {
    "maker": "a living cat who has a listen first",
    "today": "a lady who teaches the piano",
    "needs": "a front room, and then a concert hall with sixty people in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KEYS, WOOD, CAT = W.TEAMS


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
    P = curve([at(-20, 520, -330), at(-10, 640, -190), at(0, 740, -20), at(0, 790, 120)], 560, 1000, 20); tube_(w, P, [(0, 250), (0.5, 226), (1, 140)], "body", 42, 17, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, Z)
    c = at(0, 660, 330); f = W.unit(at(0.10, -0.42, 0.90)); s, u = hd(w, c, f, (172, 152, 150), 280, (33, 26, 33), lambda i, d: W.BLUE if d[1] > 0.35 and int((d[0] + 1) * 8) % 3 == 0 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 26 + f * 138, W.unit(f + s * m * 0.3), u, 72, KEYS)
        for g in range(4):
            for h in range(4 - g):
                w.part = "ear"; w.plate(c + s * (m * 104 + 34 * (h - (3 - g) / 2)) + u * (158 + 29 * g), f, u, (31, 34, 27), W.BLUE if g < 2 and 0 < h < 3 - g else CAT)
        for g in range(3):
            d = W.unit(s * m + u * (0.18 - 0.22 * g)); w.part = "whisker"; rd(w, [c + s * m * 84 - u * 44 + f * 152 + d * (12 + 25 * k) for k in range(7)], 13, 13, 25, W.BLUE)
    lump(w, c - u * 46 + f * 142, s, u, f, (66, 44, 34), 30, 25, lambda i, d: W.BLUE, "muzzle"); w.part = "nose"; w.plate(c - u * 18 + f * 190, f, u, (32, 26, 22), KEYS)
    for m, y in ((-1, -70), (1, 0)):                                       # it'll press one
        A = curve([at(200 * m, 700, 60), at(520 * m, 560, 180), at(600 * m, 220, 330), at(430 * m, y - 180, 480)], 560, 1000, 19); tube_(w, A, [(0, 96), (0.6, 74), (1, 64)], "arm", 31, 17, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else CAT, Z)
        lump(w, at(400 * m, y - 230, 510), X, Y, Z, (84, 48, 78), 36, 31, lambda i, d: W.BLUE if d[2] > 0.5 else CAT, "paw")
    T = curve([at(-120, 480, -420), at(-480, 300, -500), at(-780, 420, -420), at(-840, 680, -330)], 640, 1090, 20); tube_(w, T, [(0, 66), (1, 44)], "tail", 30, 24, lambda t, f, i, q: W.BLUE if i % 4 > 1 else CAT, Z)


def piano(w):
    for i in range(25):                                                    # and the one next to it
        a = math.radians(-72 + 6 * i); o = X * math.sin(a) + Z * math.cos(a); r = 640; p = (6, 17)
        for h in range(4):
            w.part = "key"; w.plate(o * (r + 60 * h) - Y * (380 + (26 if i in p else 0)), Y, o, (56, 48, 56), W.BLUE if h == 3 else KEYS)
        if i % 7 not in (2, 6):
            b = math.radians(-69 + 6 * i); v = X * math.sin(b) + Z * math.cos(b); w.part = "black"; rd(w, [v * (r - 10 + 46 * h) - Y * 334 for h in range(3)], 34, 58, 43, WOOD)
    for j in range(5):
        r = 870 - 34 * j; y = -440 - 82 * j; m = int(math.tau * r / 92)
        for i in range(m):
            a = i / m * math.tau; o = X * math.sin(a) + Z * math.cos(a); w.part = "case"; w.plate(o * r + Y * y, o, Y, (math.tau * r / m * 0.92, 20, 76), W.BLUE if j == 0 else WOOD)
    for m in (-1, 1):
        w.part = "case"; rd(w, [at(860 * m, -390 + 52 * k, 150 - 24 * k) for k in range(5)], 70, 60, 48, lambda k, *_: W.BLUE if k == 4 else WOOD)
    slab(w, "music", at(0, 40, -660), X * 1100, Y * 560, 15, 8, ANY, lambda i, j: W.BLUE if j % 2 == 0 else KEYS, 22)
    for q, (x, y) in enumerate(((-420, -60), (-250, 60), (-80, 130), (110, 20), (290, 150), (440, 40))):
        lump(w, at(x, y, -600), X, Y, Z, (34, 26, 22), 10, 24, lambda i, d: WOOD, "note", 24); w.part = "note"; rd(w, [at(x + 32, y + 26 * k, -600) for k in range(6)], 15, 20, 24, WOOD)
    for q in range(11):                                                    # and they've all got to wait
        a = math.radians(96 + 16.8 * q); p = X * math.sin(a) * 1010 + Z * math.cos(a) * 1010 + Y * -230; f = W.unit(-p + Y * -230)
        if abs(p @ X) > 640:
            man_(w, p + Y * -40, 150, f, WOOD, KEYS, "band"); w.part = "bow"; rd(w, [p + Y * (60 + 25 * k) + W.unit(np.cross(Y, f)) * (50 + 8 * k) for k in range(8)], 16, 16, 24, KEYS)


def build(w):
    cat(w)
    piano(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "head", "paw", "arm", "black", "key", "note", "bandface", "band", "bow", "body", "tail", "case", "music")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 640, 1220).tolist(), "target": at(40, 460, 280).tolist(), "fov": 80},
    "keys": {"pos": at(0, 60, 1180).tolist(), "target": at(0, -300, 520).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
