"""A crocodile coming straight at you with a tyre stuck round its neck, and the core's in the tyre.

It's had it on for six years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "croctyre"
SEED = 1952
NAME = "It Has Grown and the Tyre Has Not"
DESCRIPTION = "There's a river in Indonesia and there's a crocodile in it, and it's got a motorbike tyre on. It had its head through it when it was little and it's never got it off. So they've all had a go. There was a man came with a drone. There was a man off the television. And there was a prize, and nobody won it, because you had to be stood next to a crocodile. It's been six years. And there's a man lives by there, he sells birds. And he's got some rope and he's tied it to a log, and he's sat there three weeks with a chicken. And he's got it. And they've all sat on it. And they've got a saw and they've sawed it off. And they've let it go again. And the man's said, I just didn't like to see it."
SUBJECT = "A Siamese crocodile in Palu, Indonesia, that lived six years with a motorcycle tyre stuck round its neck until a bird seller freed it."
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Sitattheback", "cytoplasm": ("Leaf", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living crocodile with a tyre on",
    "today": "a man who sells birds",
    "needs": "a river in Indonesia",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, TYRE, CROC = W.TEAMS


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

def croc(w):
    B_ = curve([at(0, 580, -140), at(0, 560, -420), at(120, 360, -700), at(420, 60, -800), at(700, -240, -560), at(860, -420, -160), at(880, -480, 160)], 620, 1010, 18)
    tube_(w, B_, [(0, 210), (0.35, 240), (0.6, 150), (0.8, 90), (1, 36)], "body", 54, 15, lambda t, a, i, q: W.BLUE if i % 8 == 0 else CROC, X)
    for i in range(2, len(B_) - 3, 4):                                     # it's got points down its back
        o = W.unit(B_[i]); w.part = "ridge"; rd(w, [p for p in (B_[i] + o * ((232 - 3.1 * i) + 26 * k) for k in range(3)) if np.linalg.norm(p) < 1085], 44, 50, 25, CROC, taper=lambda t: 1.2 - 0.8 * t)
    c = at(0, 770, 110); f = W.unit(at(-0.52, -0.30, 0.80)); s, u = hd(w, c, f, (190, 116, 170), 260, (36, 30, 36), lambda i, d: W.BLUE if i % 13 == 0 else CROC)
    for j in range(17):                                                    # a very long face
        t = j / 16; r = 128 - 62 * t + 16 * math.exp(-((t - 0.95) / 0.08) ** 2); b = c + f * (120 + 24.5 * j)
        for q, (dy, k0, k1) in enumerate(((26 - 10 * t, -10, 190), (-52 - 30 * t, 170, 370))):
            for e in range(6):
                a = math.radians(k0 + (k1 - k0) * e / 5); o = s * math.cos(a) + u * math.sin(a) * 0.45; w.part = "jaw"; w.plate(b + u * dy + o * r, W.unit(s * math.cos(a) * 0.45 + u * math.sin(a)), f, (r * 0.62, 27, 23), W.BLUE if (j + e) % 9 == 0 else CROC)
        if j % 2:
            for m in (-1, 1):
                w.part = "tooth"; w.plate(b + s * m * (r + 16) - u * (14 + 20 * t), W.unit(s * m), u, (26, 27, 46), W.BLUE)
    for m in (-1, 1):
        lump(w, c + s * m * 96 + u * 106 + f * 50, s, u, f, (52, 54, 56), 26, 30, lambda i, d: CROC, "brow", 28); eye_(w, c + s * m * 118 + u * 114 + f * 82, W.unit(s * m * 0.7 + f), u, 46, TYRE)
        w.part = "nostril"; w.plate(c + f * 505 + s * m * 34 + u * 46, u, f, (30, 28, 34), TYRE)
        L = curve([at(200 * m, 540, -220), at(560 * m, 480, -120), at(780 * m, 180, 40), at(740 * m, -160, 200), at(700 * m, -330, 300)], 600, 1000, 18); tube_(w, L, [(0, 130), (0.6, 82), (1, 66)], "leg", 40, 17, lambda t, a, i, q: W.BLUE if i % 8 == 0 else CROC, Z)
        for j in range(5):
            w.part = "claw"; rd(w, [L[-1] + at((26 * (j - 2) * (1 + 0.25 * k)), -34 - 20 * k, 20 + 27 * k) for k in range(5)], 30, 34, 31, lambda k, *_: W.BLUE if k == 4 else CROC)


def tyre(w):
    T = [ring_(a, 590, 130) for a in np.linspace(0, math.tau, 170)]; tube_(w, W.resample(np.array(T), 22), [(0, 92), (1, 92)], "tyre", 46, 32, lambda t, a, i, q: W.BLUE if q == 0 and i % 3 == 0 or (i + q) % 9 == 0 else TYRE, Z)
    for i in range(44):
        a = i / 44 * math.tau; w.part = "tread"; w.plate(ring_(a, 704, 130 + 30 * (-1) ** i), W.unit(ring_(a, 1)), Z, (44, 44, 84), TYRE)


def river(w):
    sea_(w, -780, RIVER, "river", 24, 26)
    for x, z, k in ((-700, 330, 400), (560, 560, 330)):
        man_(w, at(x, -760, z), k, W.unit(at(-0.2 if x > 0 else 0.3, 0.95, 0)), RIVER, CROC, "man")
    R = curve([at(-640, -420, 380), at(-560, -260, 520), at(-520, -60, 520), at(-560, 130, 370), at(-560, 300, 250)], 560, 1000, 26); w.part = "rope"; rd(w, R, 34, 38, 25, lambda k, *_: W.BLUE if k % 5 == 0 else TYRE)
    for i in range(22):                                                    # roots and reeds
        a = math.radians(188 + 164 * ((i * 0.7549) % 1)); b = X * 920 * math.cos(a) + Z * 860 * math.sin(a) - Y * 540; w.part = "reed"; rd(w, [p for p in (b + Y * 50 * k + X * 4 * k * k * (-1) ** i for k in range(9)) if np.linalg.norm(p) < 1085], 34, 34, 49, lambda k, *_: W.BLUE if k in (3, 7) else RIVER)


def build(w):
    croc(w)
    tyre(w)
    river(w)
    B.first(w, "nostril", "tooth", "eye", "brow", "jaw", "head", "claw", "tread", "tyre", "ridge", "leg", "body", "rope", "manface", "man", "reed", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 880, 1260).tolist(), "target": at(-80, 600, 200).tolist(), "fov": 70},
    "tyre": {"pos": at(620, -240, 1180).tolist(), "target": at(120, 60, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Egret", "Time"), ("Minnow", "Charge"), ("Krill", "Space"))]
HIVES = []
