"""A peacock with its tail up behind the core, stood on a luggage trolley in the middle of an airport.

It's got a ticket. It's got its own seat, by the window.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "peacockplane"
SEED = 1738
NAME = "They Have Said It Can Go in Two Halves"
DESCRIPTION = "There's a lady and she's going to Los Angeles, and she's got a peacock. He's called Dexter. He's for her nerves. And she's bought him a ticket and everything. And they've come in with the trolley, and he's stood on the top of the cases like he owns it. And the lady on the desk has looked, and she's said, is he under the seat or in the lockers. And he's put his tail up. It's six foot across. He's taken out a stand of perfume. And they've had a manager, and they've had another manager. They've said it's his weight, and it's his size, and it's the noise. And she's said, what noise. And he's done the noise. So they've gone by car. It took them six days. He had his head out of the window, and he's been in every photograph."
SUBJECT = "Dexter the emotional support peacock at Newark airport, refused boarding, standing on a luggage trolley"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Foam", "cytoplasm": ("Petal", "even"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living peacock called Dexter, with a boarding card",
    "today": "a lady on a desk, and two managers",
    "needs": "an airport in New Jersey, in January 2018",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DESK, CASE, PEACOCK = W.TEAMS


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

def peacock(w):
    for q in range(35):                                                    # it's six foot across
        a = math.radians(-14 + 208 * q / 34); d = at(math.cos(a), math.sin(a), 0); R = 1010 if q % 2 else 890; z = 40 - 34 * (q % 2); w.part = "feather"
        rd(w, [d * r + Z * z for r in range(535, R - 40, 27)], 30, 22, 27, lambda k, *_: W.BLUE if k % 6 == 5 else PEACOCK, normal=Z)
        c = d * R + Z * (z + 12)
        for r, n, k, C in ((44, 9, 34, PEACOCK), (13, 3, 28, DESK)):
            for i in range(n):
                e = i / n * math.tau; o = d * math.cos(e) + np.cross(Z, d) * math.sin(e); w.part = "eye of it"; w.plate(c + o * r + Z * (10 if r < 20 else 0), Z, o, (math.tau * r / n * 0.86, 20, k), C)
        for r in range(560, R - 60, 54):
            for m in (-1, 1):
                p = d * r + np.cross(Z, d) * m * 25 + Z * z; w.part = "barb"; w.plate(p, Z, W.unit(d + np.cross(Z, d) * m * 0.8), (13, 13, 34), PEACOCK) if r > 650 else None
    N = curve([at(0, 470, 190), at(40, 600, 270), at(-30, 720, 270), at(10, 820, 250)], 500, 1000, 21); tube_(w, N, [(0, 120), (0.5, 72), (1, 58)], "neck", 32, 26, lambda t, f, i, q: DESK if i % 4 else W.BLUE, Z)
    c = at(20, 880, 270); f = W.unit(at(0.42, 0, 0.9)); s, u = hd(w, c, f, (96, 88, 96), 150, (29, 26, 29), lambda i, d: W.BLUE if d[1] > 0.5 else DESK); w.part = "beak"; rd(w, [c + f * (90 + 20 * k) - u * 4 * k for k in range(4)], 36, 34, 20, PEACOCK, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 14 + f * 54, W.unit(f * 0.8 + s * m), u, 42, PEACOCK)
        w.part = "shin"; rd(w, [at(150 * m, -490 - 24 * k, 60) for k in range(7)], 36, 36, 24, PEACOCK)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at(150 * m + 13 * g * k, -655, 80 + 22 * k) for k in range(5)], 26, 28, 22, PEACOCK)
    w.part = "crest"
    for g in range(5):
        d = W.unit(u + s * (g - 2) * 0.24); rd(w, [c + d * (84 + 21 * k) for k in range(5)], 15 if g % 2 else 20, 18, 20, lambda k, *_: PEACOCK if k > 2 else W.BLUE)
    for r, z, n in ((470, 170, 48), (484, 100, 50), (490, 30, 50), (486, -40, 50)):
        for i in range(n):
            a = i / n * math.tau; w.part = "breast"; w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * 0.003 * z), Z, (math.tau * r / n * 0.9, 28, 62), W.BLUE if (i + z // 70) % 7 == 0 else DESK)


def trolley(w):
    for q, (y, a, b, z, C) in enumerate(((-725, 330, 90, 60, CASE), (-830, 390, 105, 60, CASE))):
        H = lambda e: (abs(math.cos(e)) ** 8 / a ** 8 + abs(math.sin(e)) ** 8 / 230 ** 8) ** (-1 / 8)
        for j in range(2):
            for i in range(38):
                e = i / 38 * math.tau; p = at(H(e) * math.cos(e), y + 46 * (j - 0.5), z + H(e) * math.sin(e)); w.part = "case"; w.plate(p, W.unit(at(math.cos(e), 0, math.sin(e))), Y, (H(e) * math.tau / 38 * 0.9, 40, 42), W.BLUE if i in (9, 10, 28, 29) else C)
        slab(w, "case", at(0, y + 52, z), X * 2 * a * 0.93, Z * 400, 12, 7, ANY, lambda i, j: W.BLUE if i in (3, 8) else C, 18) if q == 0 else None
    for m in (-1, 1):
        w.part = "bar"; rd(w, list(curve([at(470 * m, -870, 60), at(560 * m, -560, -120), at(590 * m, -250, -170)], 520, 1080, 25)), 44, 44, 25, lambda k, *_: W.BLUE if k % 6 == 5 else CASE)
        for i in range(9):
            a = i / 9 * math.tau; w.part = "castor"; w.plate(at(400 * m, -930, 160) + (Y * math.cos(a) + Z * math.sin(a)) * 40, Y * math.cos(a) + Z * math.sin(a), X, (25, 34, 44), CASE)
    slab(w, "floor", at(0, -985, 0), X * 900, Z * 900, 10, 10, ANY, lambda i, j: W.BLUE if (i + j) % 2 else DESK, 10)


def desk(w):
    for m in (-1, 1):
        slab(w, "desk", at(730 * m, -560, 420), X * 290, Y * 230, 6, 5, ANY, lambda i, j: W.BLUE if j == 4 else DESK, 34)
        slab(w, "desk", at(730 * m, -432, 370), X * 310, Z * 130, 6, 3, ANY, lambda i, j: DESK, 26)
        man_(w, at(760 * m, -470, 230), 290, W.unit(at(-0.6 * m, 0.4, 0.7)), CASE, PEACOCK, "man")


def build(w):
    peacock(w)
    trolley(w)
    desk(w)
    B.first(w, "eye", "beak", "crest", "head", "neck", "toe", "shin", "eye of it", "feather", "barb", "breast", "manface", "man", "bar", "castor", "case", "desk", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 900, 1120).tolist(), "target": at(10, 760, 220).tolist(), "fov": 78},
    "desk": {"pos": at(-560, -260, 1180).tolist(), "target": at(-120, -440, 160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Minnow", "Space"))]
HIVES = []
