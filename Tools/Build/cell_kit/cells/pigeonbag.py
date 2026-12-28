"""A pigeon on the top of a wall with a rucksack on, and the core's in the rucksack.

It's only got the one flight today.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeonbag"
SEED = 1747
NAME = "It Has Signed for It"
DESCRIPTION = "It's a big wall, there's wire on the top. And there's a man in a tower and he's got a flask. And there's a pigeon come over. Well, there's always pigeons. And there's another one come over, and it's walking a bit funny. And he's got his glasses on. It's got a rucksack. It's got a little rucksack on, with straps. And he's rung down, and he's said, there's a pigeon with a bag on. And they've said, how big a bag. And they've gone out to it with a bit of bread, and it's come over like it's done nothing. And they've undone it. There's a telephone in there. There's a whole telephone, and the wire to charge it. And somebody's sewn that. Somebody's sat and sewn a bag for a pigeon. It had a zip. And they've let it go, and it's gone straight back for another one."
SUBJECT = "A carrier pigeon smuggling a mobile phone in a tiny backpack over a prison wall"
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Geese", "cytoplasm": ("Feather", "even"), "sky": "Thelastoneup"}
ORIGIN = {
    "maker": "a living pigeon with a job",
    "today": "a man in a tower with a flask",
    "needs": "the wall of a prison, on a quiet morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WALL, BAG, PIGEON = W.TEAMS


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

def pigeon(w):
    N = curve([at(0, 500, 120), at(0, 610, 190), at(0, 690, 220)], 500, 900, 21); tube_(w, N, [(0, 150), (1, 96)], "neck", 34, 26, lambda t, f, i, q: WALL if i in (2, 3) else W.BLUE if (i + q) % 6 == 0 else PIGEON, Z)
    c = at(0, 780, 220); f = W.unit(at(0.30, -0.05, 0.95)); s, u = hd(w, c, f, (124, 118, 124), 200, (31, 26, 31), lambda i, d: PIGEON); w.part = "bill"; rd(w, [c + f * (122 + 21 * k) - u * (8 + 6 * k) for k in range(6)], 62, 50, 21, lambda k, *_: W.BLUE if k == 0 else WALL, taper=lambda t: 1.3 - 0.7 * t)
    for m in (-1, 1):
        for r, n, k, C in ((38, 9, 28, W.BLUE), (10, 3, 24, BAG)):
            for i in range(n):
                a = i / n * math.tau; e = W.unit(s * m + f * 0.75); g = W.unit(np.cross(Y, e)); o = g * math.cos(a) + Y * math.sin(a); w.part = "eye"; w.plate(c + e * 116 + u * 18 + o * r, e, o, (math.tau * r / n * 0.86, 26, k), C)
        for r in range(9):                                                 # wings, shut
            K = curve([at((560 + 24 * r) * m, 400 - 10 * r, 190 - 40 * r), at((690 + 24 * r) * m, 30, 190 - 40 * r), at((520 + 24 * r) * m, -430 - 20 * r, 60 - 40 * r)], 520, 960, 34); w.part = "wing"; rd(w, list(K), 40, 26, 32, lambda k, *_: WALL if k in (9, 10, 17, 18) else W.BLUE if k == len(K) - 1 else PIGEON, normal=W.unit(X * m + Z * 0.8))
        S = curve([at(190 * m, 560, 190), at(400 * m, 420, 330), at(460 * m, 120, 350), at(440 * m, -230, 310), at(330 * m, -480, 220)], 530, 800, 24); w.part = "strap"; rd(w, list(S), 72, 44, 24, lambda k, *_: W.BLUE if k % 6 == 0 else BAG, normal=W.unit(X * m * 0.6 + Z))
        w.part = "leg"; rd(w, [at(170 * m, -510 - 22 * k, 120) for k in range(5)], 46, 46, 22, BAG)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at(170 * m + 15 * g * k, -622, 150 + 23 * k) for k in range(6)], 30, 28, 23, BAG)
    for r, z, n in ((478, 150, 46), (500, 60, 48), (510, -30, 50)):
        for i in range(n):
            a = i / n * math.tau; w.part = "breast"; w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * 0.004 * z), Z, (math.tau * r / n * 0.9, 26, 80), W.BLUE if i % 7 == 0 else PIGEON)
    for k in range(7):
        w.part = "tail"; rd(w, [at((k - 3) * (30 + 5 * j), -470 - 26 * j, -200 - 22 * j) for j in range(10)], 40, 22, 30, lambda j, *_: WALL if j > 7 else PIGEON, normal=Z)


def bag(w):                                                                # it had a zip
    H = lambda a: (abs(math.cos(a)) ** 5 / 640 ** 5 + abs(math.sin(a)) ** 5 / 600 ** 5) ** (-1 / 5)
    for j in range(4):
        for i in range(64):
            a = i / 64 * math.tau; p = ring(a, H(a) - 14 * j, -170 - 62 * j); w.part = "bag"; w.plate(p, W.unit(ring(a, 1)), Z, (H(a) * math.tau / 64 * 0.92, 40, 56), W.BLUE if j == 1 and i % 2 else BAG)


def wall(w):
    for j in range(5):
        for i in range(-8, 9):
            for k in range(3 if j == 0 else 1):
                p = at(118 * i + 59 * (j % 2), -668 - 68 * j, 260 - 118 * k + (30 if j else 0)); w.part = "brick"; w.plate(p, Y if j == 0 else Z, X, (108, 34, 108) if j == 0 else (60, 34, 108), W.BLUE if (3 * i + 5 * j + k) % 13 == 0 else WALL) if np.linalg.norm(p) < 1104 else None
    for i in range(150):                                                   # there's wire on the top
        t = i / 150; x = -980 + 1960 * t; a = t * 13 * math.tau; p = at(x, -560 + 66 * math.sin(a), -250 + 66 * math.cos(a)); w.part = "wire"
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(at(0, math.sin(a), math.cos(a))), W.unit(at(0.35, math.cos(a), -math.sin(a))), (20, 20, 36), W.BLUE if i % 4 == 0 else WALL)
    for j in range(9):
        for q in range(4):
            for i in (-1, 1):
                g = q * math.pi / 2; o = X * math.cos(g) + Z * math.sin(g); e = X * -math.sin(g) + Z * math.cos(g); p = at(-790, -500 + 62 * j, -260) + o * 86 + e * 42 * i; w.part = "tower"; w.plate(p, o, Y, (76, 30, 55), W.BLUE if j == 7 else WALL) if np.linalg.norm(p) < 1100 else None


def build(w):
    pigeon(w)
    bag(w)
    wall(w)
    B.first(w, "eye", "bill", "head", "neck", "strap", "toe", "leg", "wing", "breast", "tail", "bag", "tower", "brick", "wire")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 860, 1140).tolist(), "target": at(0, 740, 200).tolist(), "fov": 78},
    "wall": {"pos": at(-620, -420, 1120).tolist(), "target": at(-200, -440, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Kestrel", "Time"), ("Mouse", "Charge"), ("Moth", "Space"))]
HIVES = []
