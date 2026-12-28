"""A giraffe with its tongue round a street lamp, and the core's the lamp.

It does the whole road.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffelamp"
SEED = 2105
NAME = "It Does the Whole Road and It Has Never Sent a Bill"
DESCRIPTION = "A giraffe with its tongue right round a street lamp, and the core's the lamp. The town's come out this far. There's a road, and there's lamps on it, and nobody'd told her. And it's got salt on, or it's got moths on, it's got something. And she's come along at about eleven, and she's done the one by the garage, and she's done the one by the school. She does it properly, she does behind. It takes her four minutes a lamp. And a man's rung the council. He's said it's never been so bright in his bedroom. And they've said have you got a name, sir. And he's said no, but it's about eighteen foot, and it's got lovely eyes."
SUBJECT = "A giraffe licking a street lamp at night"
PARTS = {"nucleus": "Fourtowatch", "membrane": "Shehasntnoticed", "cytoplasm": ("Moth", "even"), "sky": "Streetlamps"}
ORIGIN = {
    "maker": "a living giraffe on her rounds",
    "today": "a man who's rung the council",
    "needs": "a road at the edge of a town",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAMP, ROAD, GIRAFFE = W.TEAMS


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

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



def patch(t, a, i, q):
    return W.BLUE if i % 4 == 0 or (q + i // 4 * 2) % 5 == 0 else GIRAFFE


def giraffe(w):
    B_ = curve([at(960, -430, -330), at(900, -340, -40), at(800, -290, 190)], 540, 1085, 18); tube_(w, B_, [(0, 130), (0.5, 170), (1, 140)], "body", 50, 13, patch, Y)
    N = curve([at(820, -300, 170), at(840, -20, 180), at(800, 300, 160), at(690, 560, 130), at(560, 720, 110)], 560, 1085, 18); tube_(w, N, [(0, 140), (0.4, 92), (1, 72)], "neck", 40, 20, patch, Z)
    c = at(470, 760, 130); f = W.unit(at(-0.80, -0.50, 0.34)); s, u = hd(w, c, f, (94, 92, 104), 110, (31, 27, 31), lambda i, d: GIRAFFE); snout_(w, c, s, u, f, 74, 5, 6, 90, 26, 16, lambda g, i: W.BLUE if g > 3 else GIRAFFE); lump(w, c + f * 246 - u * 28, s, u, f, (56, 42, 26), 16, 26, lambda i, d: LAMP if abs(d[0]) > 0.6 else W.BLUE, "nose", 24)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 30 + f * 44, W.unit(s * m + f * 0.4), u, 54, LAMP)
        for k in range(4):
            w.part = "lash"; w.plate(c + s * m * 96 + u * 70 + f * (18 + 20 * k), W.unit(s * m + u * 0.6), u, (12, 20, 30), LAMP)
        w.part = "horn"; rd(w, [p for p in [c + s * m * 32 + u * (92 + 30 * k) - f * (20 + 6 * k) for k in range(4)] if np.linalg.norm(p) < 1125], 30, 30, 29, lambda k, *_: LAMP if k == 3 else GIRAFFE)
        w.part = "ear"; rd(w, [c + s * m * (92 + 32 * k) + u * (52 + 8 * k) - f * 40 for k in range(4)], 48, 28, 33, lambda k, *_: W.BLUE if k in (1, 2) else GIRAFFE, normal=W.unit(f + u * 0.3), taper=lambda t: 1.1 - 0.7 * t)
    for x, z, m in ((900, 90, 1), (740, 210, 1), (960, -300, 1), (830, -350, 1)):
        P = [at(x - 6 * k, -400 - 58 * k, z) for k in range(11)]; w.part = "leg"; rd(w, [p for p in P if np.linalg.norm(p) < 1112], 62, 62, 55, lambda k, *_: LAMP if np.linalg.norm(P[k]) > 1075 else W.BLUE if k % 3 == 1 else GIRAFFE)
    for k in range(17):                                                    # the hair up the back of it
        p = N[min(len(N) - 1, 1 + k * (len(N) - 2) // 17)] + at(66 + 40 * (1 - k / 17), 34 * (k > 10), -30); w.part = "mane"
        if np.linalg.norm(p) < 1120:
            w.plate(p, Z, W.unit(at(1, 0.4, 0)), (30, 28, 50), LAMP)
    t0 = c + f * 262 - u * 60; T = [t0]                                    # she does behind
    for k in range(40):
        a = math.radians(62 + 9.2 * k); T.append(at(math.cos(a) * 470, 330 - 8.5 * k, math.sin(a) * 470) * (1.0 if k else 1.02))
    T = [p for p in curve(T, 455, 1000, 30)]; w.part = "tongue"; rd(w, T, 88, 54, 29, lambda k, *_: W.BLUE if k % 5 == 0 else LAMP, normal=Y, taper=lambda t: 1.15 - 0.5 * t)


def lamp(w):
    for r in range(3):                                                     # a hat on it
        R = 440 - 150 * r; n = max(8, int(math.tau * R / 84))
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R + Y * (430 + 62 * r); w.part = "hat"
            if np.linalg.norm(p) > 470 and not (o @ X > 0.55 and r == 0):
                w.plate(p, W.unit(o * 0.5 + Y), W.unit(o - Y * 0.5), (math.tau * R / n * 0.87, 30, 140), W.BLUE if i % 4 == 0 else ROAD)
    w.part = "finial"; rd(w, [at(0, 620 + 46 * k, 0) for k in range(4)], 60, 60, 44, lambda k, *_: W.BLUE if k == 3 else ROAD, taper=lambda t: 1.2 - 0.7 * t)
    for q in range(6):
        a = math.radians(30 + 60 * q); o = at(math.cos(a), 0, math.sin(a)); w.part = "strut"; rd(w, [o * (490 - 0.12 * abs(y)) + Y * y for y in range(-330, 1, 60) if np.linalg.norm(o * (490 - 0.12 * abs(y)) + Y * y) > 470], 26, 34, 58, ROAD)
    for r, (y, R) in enumerate(((-400, 250), (-456, 170), (-520, 96))):
        ro_(w, "collar", at(0, y, 0), Y, X, R, 18 - 4 * r, 90, 36, lambda i: W.BLUE if i % 3 == 0 else ROAD)
    for k in range(9):
        for i in range(8):
            a = i / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * (62 + 30 * (k > 6)) + Y * (-590 - 58 * k); w.part = "post"
            if np.linalg.norm(p) < 1110:
                w.plate(p, o, Y, (46, 34, 52), W.BLUE if k % 4 == 0 else ROAD)


def road(w):
    for i in range(-4, 5):
        for j in range(-8, 9):
            p = at(114 * i, -840, 110 * j); w.part = "tarmac"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, Z, (106, 9, 102), W.BLUE if i == 0 and j % 2 else ROAD)
    for q in range(4):                                                     # it's never been so bright in his bedroom
        o = at((-840, -880, -790, -560)[q], (-420, -330, -400, -420)[q], (300, -40, -390, -700)[q]); h = (5, 6, 5, 5)[q]
        for j in range(h):
            for i in range(-1, 2):
                for v, e in ((Z, X), (X, Z)):
                    p = o + e * 88 * i + v * 134 + Y * (92 * j - 180); w.part = "house"
                    if 560 < np.linalg.norm(p) < 1112:
                        w.plate(p, v, Y, (80, 14, 84), LAMP if i == 0 and j in (1, 3) else W.BLUE if j == h - 1 else ROAD)
    lump(w, at(-706, -124, 300), X, Y, Z, (36, 42, 36), 14, 28, lambda i, d: W.BLUE, "caller", 28)
    for i in range(16):                                                    # moths
        a = i * W.GOLDEN; R = 560 + 130 * ((i * 0.7549) % 1); p = at(R * math.cos(a), 330 - 560 * ((i * 0.5698) % 1), R * math.sin(a))
        if p @ X > 330:
            continue
        for m in (-1, 1):
            w.part = "moth"; w.plate(p + X * 26 * m, W.unit(Z + X * 0.5 * m), W.unit(X * m + Y * 0.6), (44, 22, 48), LAMP if m > 0 else W.BLUE)


def build(w):
    giraffe(w)
    lamp(w)
    road(w)
    big_(w, at(470, 760, 130), 1.14, "head", "eye", "muzzle", "nose", "ear", "lash")
    B.first(w, "eye", "lash", "nose", "tongue", "muzzle", "horn", "ear", "head", "mane", "neck", "body", "leg", "finial", "hat", "strut", "collar", "post", "moth", "caller", "house", "tarmac")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 520, 1460).tolist(), "target": at(180, 280, 40).tolist(), "fov": 80},
    "road": {"pos": at(-560, -160, 1380).tolist(), "target": at(60, -60, 0).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Hare", "Time"), ("Beetle", "Charge"), ("Kestrel", "Space"))]
HIVES = []
