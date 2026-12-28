"""A goat with its chin down in the bride's flowers, and the core's the flowers.

It's had the white ones.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatbouquet"
SEED = 1946
NAME = "It Has Had All the White Ones and It Is on the Greenery"
DESCRIPTION = "There's a wedding and it's at a farm, because it's pretty. And they've come out for the photographs, and he's said, stand by the gate. And there's a goat. It's got its feet up on the gate. And he's said, that's nice, keep that. And she's holding her flowers like that, and she's looking at the camera. And it's had a rose. And it's had another one. And she's smiling. And he's taken forty pictures and there's less in it in every one. And her mother's coughed. And it's had all the white ones, and it's on the greenery, and it's got a bit of ribbon hanging out. So she's still got to throw it. So she's turned round and she's thrown it, it was some sticks. And the goat's caught it. So it's next."
SUBJECT = "goat eating a bride's bouquet of roses in the wedding photographs"
PARTS = {"nucleus": "Justtheone", "membrane": "Agoodlikeness", "cytoplasm": ("Petal", "lotus"), "sky": "Betteruphere"}
ORIGIN = {
    "maker": "a living goat who likes a rose",
    "today": "a bride who has not noticed",
    "needs": "a wedding at a farm",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VEIL, FLOWER, GOAT = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def goat(w):
    P = curve([at(0, 560, -60), at(0, 520, -330), at(0, 340, -620), at(0, 60, -760)], 610, 900, 18); tube_(w, P, [(0, 140), (0.4, 220), (1, 210)], "body", 50, 14, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 16 == 0 else GOAT, X)
    c = at(0, 730, 200); f = W.unit(at(0.16, -0.46, 0.87)); s, u = hd(w, c, f, (118, 132, 128), 210, (30, 27, 30), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > -0.2 else GOAT)
    snout_(w, c, s, u, f, 76, 5, 5, 112, 27, 24, lambda g, i: W.BLUE if g == 4 else GOAT, k=12); w.part = "nose"
    for m in (-1, 1):
        w.plate(c + f * 232 + s * m * 22 - u * 22, f, W.unit(u + s * m * 0.7), (24, 28, 46), FLOWER); eye_(w, c + s * m * 92 + u * 34 + f * 72, W.unit(s * m * 0.7 + f), u, 48, FLOWER)
        w.part = "ear"; rd(w, [c + s * m * (124 + 34 * k) + u * (26 - 9 * k) - f * 16 for k in range(6)], 76, 34, 35, lambda k, *_: W.BLUE if k in (1, 2, 3) else GOAT, normal=f, taper=lambda t: 1.15 - 0.6 * t)
        w.part = "horn"; rd(w, [p for p in (c + s * m * (50 + 7 * k + 2.4 * k * k) + u * (130 + 25 * k) - f * (4 + 4 * k * k) for k in range(8)) if np.linalg.norm(p) < 1085], 50, 50, 29, lambda k, *_: W.BLUE if k % 3 == 2 else VEIL, taper=lambda t: 1.2 - 0.7 * t)
        L = curve([at(180 * m, 540, -60), at(520 * m, 420, 60), at(690 * m, 160, 130), at(710 * m, -80, 150)], 560, 1000, 18); tube_(w, L, [(0, 120), (0.5, 76), (0.9, 64), (1, 76)], "leg", 38, 18, lambda t, a, i, q: VEIL if t > 0.9 else W.BLUE if i % 10 == 0 else GOAT, Z)
    w.part = "beard"; rd(w, [c + f * (130 - 6 * k) - u * (110 + 25 * k) for k in range(3)], 52, 36, 25, W.BLUE)
    w.part = "stalk"; rd(w, [c + f * 210 + s * (30 + 27 * k) - u * (70 + 6 * k * k * 0.5) for k in range(6)], 20, 28, 27, VEIL)
    ro_(w, "stalk", c + f * 210 + s * 200 - u * 100, W.unit(Z + s * 0.2), Y, 34, 7, 34, 28, FLOWER)


def bouquet(w):
    for i in range(11):                                                    # it's had a rose, and it's had another one
        a = math.radians(-226 + 272 * i / 10); c = ring_(a, 610, 90 + 40 * (i % 2)); o = W.unit(ring_(a, 1) * 0.75 + Z * 0.8); g = W.unit(np.cross(o, Y + X * 0.3)); h = np.cross(g, o)
        for q, (r, n) in enumerate(((92, 9), (56, 7), (22, 4))):
            for k in range(n):
                e = (k + 0.5 * (q % 2)) / n * math.tau; v = g * math.cos(e) + h * math.sin(e); w.part = "petal"; w.plate(c + v * r + o * (20 * q), W.unit(o + v * (0.9 - 0.3 * q)), v, (math.tau * r / n * 1.0, 28, 50), W.BLUE if q == 1 else FLOWER)
    for i in range(24):
        a = math.radians(-232 + 284 * i / 23); w.part = "leaf"; rd(w, [ring_(a, 700 + 50 * k, 10 - 12 * k) for k in range(4)], 62, 26, 48, lambda k, *_, i=i: W.BLUE if k == 1 and i % 2 else VEIL, normal=Z, taper=lambda t: 1.1 - 0.7 * t)
    for i in range(15):                                                    # some sticks
        a = i / 15 * math.tau; w.part = "stem"; rd(w, [at(math.cos(a) * r, y, 60 + math.sin(a) * r) for r, y in ((230, -500), (150, -570), (96, -640), (90, -710), (120, -780), (160, -850), (200, -920))], 40, 40, 66, lambda k, *_, i=i: W.BLUE if i % 5 == 0 else VEIL)
    for q in range(3):
        ro_(w, "ribbon", at(0, -645 - 34 * q, 60), Y, X, 142, 18, 48, 36, FLOWER)
    for m in (-1, 1):                                                      # and a bow
        w.part = "ribbon"; rd(w, [at((40 + 46 * k) * m, -690 - 16 * k - 5 * k * k, 230) for k in range(7)], 68, 32, 50, lambda k, *_: W.BLUE if k == 3 else FLOWER, normal=Z)


def wedding(w):
    h, s = man_(w, at(800, -740, 160), 560, W.unit(at(-0.35, 0.85, 0.3)), VEIL, GOAT, "bride")
    for k in range(9):
        for j in range(7):
            p = h + at(70 + 20 * j, 60 - 78 * j, (k - 4) * 44); w.part = "veil"
            if 560 < np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(at(1, 0.3, 0)), Z, (40, 22, 74), W.BLUE if (k + j) % 3 == 0 else VEIL)
    for m, y in ((1, -640), (1, -730)):
        A = [p for p in (at(640 - 48 * k, y + 150 - 15 * k, 250 - 10 * k) for k in range(11))]; w.part = "sleeve"; rd(w, A, 54, 54, 46, lambda k, *_: GOAT if k == 10 else VEIL)
    h, s = man_(w, at(-760, -740, 220), 480, W.unit(at(0.3, 0.9, 0.25)), FLOWER, GOAT, "groom")
    w.part = "tophat"; rd(w, [h + Y * (54 + 32 * k) for k in range(4)], 80, 80, 31, lambda k, *_: W.BLUE if k == 1 else FLOWER)
    for i in range(-8, 9):
        for j in range(-8, 9):
            p = at(114 * i, -960, 114 * j); w.part = "grass"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (108, 20, 108), W.BLUE if (i + j) % 4 == 0 else VEIL)


def build(w):
    goat(w)
    bouquet(w)
    wedding(w)
    B.first(w, "nose", "eye", "stalk", "beard", "horn", "ear", "muzzle", "head", "petal", "ribbon", "leaf", "leg", "stem", "body", "brideface", "bride", "sleeve", "veil", "groomface", "groom", "tophat", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 760, 1400).tolist(), "target": at(0, 640, 220).tolist(), "fov": 64},
    "bride": {"pos": at(820, -120, 1180).tolist(), "target": at(420, -420, 150).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
