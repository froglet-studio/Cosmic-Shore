"""A pelican and a man at the two ends of a park bench with the core sat between them.

The pelican was there first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pelicanbench"
SEED = 1757
NAME = "There Is Plenty of Room, I Will Budge Up"
DESCRIPTION = "There's a park in London, with a lake, and there's been pelicans in it since 1664. A Russian gave them. And there's a man come out with his sandwich, he's got twenty minutes, and there's a bench with nobody on it. And he's sat down, he's got it open on his knee. And a pelican's come out of the water. It's had a shake. And it's walked over, it's got feet like it's borrowed them, and it's got up on the other end. It's sat down. It's looking straight ahead. And he's looked straight ahead. You don't like to say. And it's moved up a bit. He's had a bite. It's moved up a bit more, it's got its shoulder against him. And they've been there quarter of an hour now, the two of them. And he's told it something he's not told his wife. And it's opened its mouth, and he thought, here we go. It was a yawn."
SUBJECT = "a pelican sitting beside a man on a bench in St James's Park, London"
PARTS = {"nucleus": "Meetinthemiddle", "membrane": "Fronds", "cytoplasm": ("Feather", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living pelican on a bench",
    "today": "a man with twenty minutes and a sandwich",
    "needs": "a royal park in London, at dinner time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BENCH, MAN, PELICAN = W.TEAMS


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


def pelican(w):
    P = curve([at(760, -330, 60), at(720, -120, 90), at(700, 90, 110)], 590, 950, 20); tube_(w, P, [(0, 170), (0.4, 205), (1, 130)], "body", 42, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else PELICAN, Z)
    N = curve([at(700, 110, 130), at(800, 290, 150), at(750, 450, 160), at(610, 540, 190)], 600, 1000, 19); tube_(w, N, [(0, 92), (0.4, 62), (1, 64)], "neck", 32, 25, lambda t, f, i, q: PELICAN, Z)
    c = at(560, 580, 230); f = W.unit(at(-0.80, -0.42, 0.42)); s, u = hd(w, c, f, (98, 98, 118), 130, (32, 25, 32), lambda i, d: PELICAN)
    for m in (-1, 1):
        eye_(w, c + s * m * 96 + u * 28 + f * 34, W.unit(s * m + f * 0.2), u, 46, BENCH)
    w.part = "bill"; rd(w, [c + f * (120 + 34 * k) for k in range(16)], 74, 34, 32, lambda k, *_: W.BLUE if k % 5 == 4 else MAN, normal=u, taper=lambda t: 1.15 - 0.6 * t)
    for j in range(5):                                                     # and all that underneath it
        w.part = "pouch"; rd(w, [c + f * (120 + 34 * k) - u * (34 + 27 * j) for k in range(14 - 2 * j)], 58 - 6 * j, 34, 32, lambda k, *_, j=j: W.BLUE if (k + j) % 6 == 0 else MAN)
    for m in (-1, 1):
        for r in range(6):
            w.part = "wing"; rd(w, [at(735 + 175 * m + 6 * k * m, 60 - 38 * k - 14 * r, 60 + 34 * r) for k in range(10 - r % 2)], 42, 26, 36, lambda k, *_, r=r: W.BLUE if k > 7 else PELICAN, normal=X * m)
        w.part = "leg"; rd(w, [at(680 + 84 * m, -510 - 22 * k, 300 + 8 * k) for k in range(8)], 44, 44, 21, MAN)
        for g in (-1, 0, 1):
            w.part = "foot"; rd(w, [at(680 + 84 * m + 15 * g * k, -700, 350 + 24 * k) for k in range(6)], 42, 26, 23, lambda k, *_: MAN)
    for r in range(4):
        w.part = "crest"; rd(w, [c - f * (100 + 22 * k) + u * (50 - 24 * r - 5 * k) for k in range(5)], 24, 22, 21, W.BLUE)


def man(w):                                                                # you don't like to say
    P = curve([at(-760, -390, 60), at(-740, -120, 80), at(-720, 170, 100)], 590, 960, 21); tube_(w, P, [(0, 165), (0.5, 170), (0.85, 175), (1, 90)], "coat", 42, 26, lambda t, f, i, q: W.BLUE if q % 12 == 0 and i % 2 else MAN, Z)
    c = at(-700, 380, 140); f = W.unit(at(0.10, -0.2, 0.97)); s, u = hd(w, c, f, (108, 126, 112), 150, (33, 25, 33), lambda i, d: BENCH if d[1] > 0.5 or d[2] < -0.45 else PELICAN)
    for m in (-1, 1):
        w.part = "meye"; w.plate(c + s * m * 40 + u * 14 + f * 122, f, u, (26, 26, 26), BENCH); w.part = "mear"; w.plate(c + s * m * 122, s * m, u, (40, 24, 50), PELICAN)
        A = curve([at(-720 + 170 * m, 100, 100), at(-720 + 215 * m, -110, 230), at(-720 + 80 * m, -190, 400)], 570, 1000, 20); tube_(w, A, [(0, 66), (1, 46)], "sleeve", 34, 24, lambda t, f1, i, q: W.BLUE if t > 0.88 else MAN, Z)
        L = curve([at(-750 + 86 * m, -420, 180), at(-700 + 90 * m, -430, 420), at(-690 + 90 * m, -620, 460), at(-680 + 90 * m, -780, 450)], 570, 1090, 20); tube_(w, L, [(0, 84), (0.5, 70), (1, 52)], "trouser", 34, 24, lambda t, f1, i, q: W.BLUE if t > 0.92 else BENCH, Z)
    for j in range(3):                                                     # cheese and pickle
        slab(w, "sandwich", at(-715, -180 + 34 * j, 470), X * 170, Z * 110, 5, 3, ANY, lambda i, k, j=j: BENCH if j == 1 else W.BLUE, 30)
    for i in range(24):
        a = i / 24 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "hat"; w.plate(c + u * 96 + o * 158, u, o, (38, 24, 60), MAN)
    for j in range(3):
        for i in range(16):
            a = i / 16 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "hat"; w.plate(c + u * (124 + 36 * j) + o * 104, o, u, (36, 24, 33), W.BLUE if j == 0 else MAN)


def bench(w):
    for q in range(5):
        w.part = "plank"; rd(w, [at(-900 + 62 * k, -510, 10 + 78 * q) for k in range(30)], 66, 34, 58, lambda k, *_: W.BLUE if k in (3, 26) else BENCH, normal=Y)
    for q in range(4):
        for m in (-1, 1):
            V = [at((30 + 60 * k) * m, -330 + 120 * q, -120 - 26 * q) for k in range(16)]; w.part = "plank"; rd(w, [v for v in V if np.linalg.norm(v) > 500], 74, 30, 56, lambda k, *_: W.BLUE if k % 7 == 6 else BENCH, normal=Z)
    for m in (-1, 0, 1):
        for i in range(17):
            a = i / 16 * math.pi; w.part = "iron"; p = at(500 * m, -560 - 210 * math.sin(a), 175 + 210 * math.cos(a)); w.plate(p, X, W.unit(Y * math.sin(a) + Z * math.cos(a)), (40, 40, 38), W.BLUE)
    for q in range(6):                                                     # the lake, and a duck
        w.part = "water"; rd(w, [at(-560 + 48 * k, -690 - 50 * q, 60 - 130 * q + 18 * math.sin(k * 0.7 + q)) for k in range(24)], 34, 18, 46, lambda k, *_, q=q: W.BLUE if (k + 2 * q) % 4 else BENCH, normal=Y)


def build(w):
    pelican(w)
    man(w)
    bench(w)
    B.first(w, "meye", "mear", "eye", "bill", "pouch", "head", "crest", "foot", "leg", "wing", "neck", "body", "sandwich", "hat", "sleeve", "trouser", "coat", "iron", "plank", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pelican": {"pos": at(420, 520, 1200).tolist(), "target": at(600, 260, 180).tolist(), "fov": 80},
    "man": {"pos": at(-380, 240, 1200).tolist(), "target": at(-640, 60, 180).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Swan", "Time"), ("Minnow", "Charge"), ("Moth", "Space"))]
HIVES = []
