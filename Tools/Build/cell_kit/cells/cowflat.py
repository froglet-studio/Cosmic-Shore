"""A cow stood out on a balcony over the core, on the third floor, looking down at everybody.

The lift only takes six.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowflat"
SEED = 1741
NAME = "She Came Up for the View"
DESCRIPTION = "It's a block of flats, and there's a lady on the ground floor hanging her washing out, and there's something dripped on her. And she's looked up. And there's a cow. It's on the third floor, on the balcony, it's got its chin on the rail. And she's gone in and she's come out again and it's still there. And it's got out of a field, and there's a door been left open, and it's gone up the stairs. They can do up. It's down they can't do. Their knees don't go that way. And there's a man lives there, and he's opened his door for the paper, and she's walked past him, she's gone through the front room, and out. She's had a look at the park. And there's forty people underneath now, and a fireman. And he's rung in, and he's said, you'll want the big one."
SUBJECT = "A cow that climbed the stairs of a block of flats and stood on a third floor balcony, fire brigade rescue"
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Nobodysawathing", "cytoplasm": ("Petal", "even"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "a living cow who can do up",
    "today": "everybody who lives there",
    "needs": "a block of flats at the edge of a town",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, FLATS, COW = W.TEAMS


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

def cow(w):
    P = curve([at(-440, 690, 60), at(-240, 700, 80), at(60, 700, 100), at(290, 690, 130)], 600, 900, 21); tube_(w, P, [(0, 130), (0.4, 148), (0.8, 140), (1, 116)], "cow", 42, 24, lambda t, f, i, q: W.BLUE if math.sin(i * 0.9 + 2.2 * math.sin(q * 0.8)) > 0.62 else COW, Z)
    N = curve([at(290, 700, 140), at(440, 700, 210), at(520, 660, 270)], 600, 1000, 21); tube_(w, N, [(0, 112), (1, 92)], "neck", 38, 24, lambda t, f, i, q: W.BLUE if i % 6 == 5 else COW, Z)
    c = at(580, 640, 340); f = W.unit(at(0.18, -0.38, 0.91)); s, u = hd(w, c, f, (122, 126, 126), 210, (31, 26, 31), lambda i, d: W.BLUE if i % 11 == 0 else COW); w.part = "snout"; w.rod([hold(c + f * (108 + 21 * k) - u * (18 + 3 * k), 500, 1112) for k in range(5)], 116, 98, 21, lambda k, *_: FLATS if k > 2 else W.BLUE if k == 1 else COW)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 34 + f * 62, W.unit(s * m + f * 0.9), u, 48, STREET); w.part = "ear"; rd(w, [c + s * m * (116 + 24 * k) + u * (52 - 6 * k) for k in range(5)], 58, 28, 24, lambda k, *_: W.BLUE if k == 4 else COW, normal=f); w.part = "horn"; rd(w, [c + s * m * (60 + 22 * k - 2.6 * k * k) + u * (112 + 19 * k) for k in range(5)], 32, 32, 20, STREET, taper=lambda t: 1.2 - 0.6 * t)
        for x in (-360, 210):
            w.part = "leg"; rd(w, [at(x, 570 - 22 * k, 90 + 78 * m) for k in range(5)], 62, 60, 22, lambda k, *_: FLATS if k == 4 else COW)
    w.part = "tail"; rd(w, list(curve([at(-560, 740, 60), at(-650, 640, 80), at(-640, 480, 100)], 560, 1000, 22)), 34, 34, 22, lambda k, *_: W.BLUE if k > 9 else COW)


def flats(w):                                                              # everybody who lives there
    for i in range(-8, 9):
        for j in range(-9, 10):
            p = at(108 * i, 108 * j, -290)
            if 560 < np.linalg.norm(p) < 1090:
                lit = (i % 4 in (1, 2)) and (j % 3 == 1); w.part = "window" if lit else "wall"; w.plate(p, Z, X, (98, 14, 98), (STREET if (i + j) % 2 else W.BLUE) if lit else FLATS)
    for m in (-1, 1):
        for y, z in ((330, 60), (-80, 60), (-490, 60)):
            slab(w, "ledge", at(740 * m, y, z - 60), X * 340, Z * 330, 5, 5, ANY, lambda i, j: W.BLUE if j == 4 else FLATS, 30)
            for k in range(7):
                w.part = "rail"; rd(w, [at((590 + 50 * k) * m, y + 28 + 25 * q, z + 100) for q in range(4)], 18, 20, 24, FLATS)
            w.part = "rail"; rd(w, [at((580 + 30 * k) * m, y + 134, z + 100) for k in range(12)], 30, 30, 29, lambda k, *_: W.BLUE if k % 5 == 4 else FLATS)
            if y < 300:
                man_(w, at(730 * m, y + 40, z), 190, W.unit(at(-0.5 * m, 0.6, 0.6)), STREET, COW, "man")
    slab(w, "ledge", at(-60, 452, 130), X * 1240, Z * 320, 18, 5, ANY, lambda i, j: W.BLUE if j == 4 else FLATS, 34)
    for k in range(24):
        w.part = "rail"; rd(w, [at(-640 + 52 * k, 482 + 25 * q, 282) for q in range(5)], 18, 20, 24, FLATS)
    w.part = "rail"; rd(w, [at(-650 + 30 * k, 618, 282) for k in range(35)], 34, 32, 29, lambda k, *_: W.BLUE if k % 5 == 4 else FLATS)


def street(w):                                                             # you'll want the big one
    slab(w, "street", at(0, -880, 130), X * 1150, Z * 1050, 13, 12, ANY, lambda i, j: W.BLUE if j == 6 and i % 2 else STREET, 12)
    for q in range(9):
        a = math.pi * (0.08 + 0.84 * q / 8); r = 420 + 90 * (q % 2); man_(w, at(r * math.cos(a), -840, 180 + r * 0.7 * math.sin(a)), 190, W.unit(at(-0.2 * math.cos(a), 0.9, 0.4)), STREET if q % 3 else FLATS, COW, "man")


def build(w):
    cow(w)
    flats(w)
    street(w)
    B.first(w, "eye", "horn", "snout", "ear", "head", "neck", "cow", "leg", "tail", "manface", "man", "rail", "ledge", "window", "wall", "street")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(480, 480, 1220).tolist(), "target": at(420, 660, 260).tolist(), "fov": 78},
    "down": {"pos": at(-200, -180, 1240).tolist(), "target": at(0, -560, 220).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
