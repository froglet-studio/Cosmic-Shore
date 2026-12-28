"""A sheep under the dryer at the hairdresser's, and the core's in the middle of all the wool.

She's having it curly.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepperm"
SEED = 2128
NAME = "She Wants It the Same as It Was but on Purpose"
DESCRIPTION = "A sheep sat under the dryer at Maureen's, in the chair, with rollers in, and the core's in the middle of all that wool. She's having a perm. She's got a wedding. And Maureen's gone round her twice, and she's said, what did you have in mind. And she's got a picture with her. It's of a sheep. And Maureen's looked at the picture, and she's looked at her. And she's got the rollers out, she's got a hundred and forty rollers, and she's borrowed some from the shop in the next village. And that was Tuesday. And she's been under there since dinner time with a magazine. She's eaten the crossword. And they've took them all out, and they've combed it through. And it's just the same. And she's looked in the mirror, and she's cried. She's never liked it before."
SUBJECT = "a sheep under a hood dryer at a hairdresser's having a perm"
PARTS = {"nucleus": "Windings", "membrane": "Foam", "cytoplasm": ("Pappus", "even"), "sky": "Leadlight"}
ORIGIN = {
    "maker": "a living ewe with a wedding on Saturday",
    "today": "a hairdresser who's got a hundred and forty rollers",
    "needs": "a hairdresser's with a chair by the window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SALON, ROLLERS, SHEEP = W.TEAMS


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



def sheep(w):
    """in the middle of all that wool"""
    for i, d in enumerate(W.fibonacci(150)):                               # she's having it curly
        o = at(*d); k = 84 if i % 3 else 70
        if o @ Z > 0.56 or o @ Y > 0.86 or o @ Y < -0.86:
            continue
        p = at(o @ X * 640, o @ Y * 560 - 10, o @ Z * 560); s = W.unit(np.cross(o, Y + X * 0.1)); u = np.cross(s, o)
        for j in range(7):                                                 # a curl
            a = j * 0.95; r = 22 + 7.4 * j; w.part = "wool"; w.plate(p + s * r * math.cos(a) + u * r * math.sin(a), o, -s * math.sin(a) + u * math.cos(a), (26, 42, 20 + 5.6 * j), W.BLUE if i % 5 == 0 else SHEEP)
    c = at(0, 660, 190); f = W.unit(at(0.18, -0.30, 0.94)); s, u = hd(w, c, f, (112, 124, 116), 140, (32, 28, 32), lambda i, d: SHEEP); snout_(w, c, s, u, f, 82, 8, 5, 92, 27, 12, lambda g, i: W.BLUE if g > 2 else SHEEP); lump(w, c + f * 220 - u * 56, s, u, f, (40, 30, 24), 12, 26, lambda i, d: SALON, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 34 + f * 72, W.unit(s * m + f * 0.8), u, 42, SALON); w.part = "ear"
        rd(w, [c + s * m * (122 + 38 * k) + u * (8 - 14 * k) for k in range(4)], 58, 28, 37, SHEEP, taper=lambda t: 1.1 - 0.5 * t, normal=f)
        L = curve([at(420 * m, -250, 330), at(400 * m, -330, 480), at(300 * m, -260, 600)], 520, 1000, 15); tube_(w, L, [(0, 60), (1, 44)], "arm", 28, 30, lambda t, a, i, q: SALON if t > 0.78 else SHEEP, Z)
        L = curve([at(250 * m, -560, 300), at(270 * m, -640, 500), at(270 * m, -800, 560)], 540, 1050, 16); tube_(w, L, [(0, 80), (1, 48)], "leg", 32, 28, lambda t, a, i, q: SALON if t > 0.8 else SHEEP, Z)
        for g in range(3):                                                 # with a magazine
            for h in range(3):
                w.part = "mag"; w.plate(at(m * (44 + 78 * g), -300 + 84 * h, 640 - 26 * g + 20 * h), W.unit(Z - X * 0.3 * m + Y * 0.3), Y, (70, 22, 76), W.BLUE if (g + h) % 2 else ROLLERS)
    for q in range(9):                                                     # with rollers in
        a = math.radians(-64 + 16 * q); v = s * math.sin(a) + u * math.cos(a); b = c + v * 162 - f * 26; x = np.cross(f, v)
        for j in range(6):
            t = j / 6 * math.tau; e = v * math.cos(t) + x * math.sin(t); w.part = "roller"; w.plate(b + e * 27, e, f, (25, 22, 76), ROLLERS if q % 3 else W.BLUE)


def dryer(w):
    c = at(0, 800, -40)                                                    # under the dryer
    for r in range(4):
        e = math.radians(6 + 24 * r); n = max(6, int(math.tau * 290 * math.cos(e) / 84))
        for i in range(n):
            a = i / n * math.tau + 0.2 * r; o = at(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)); p = c + at(o @ X * 330, o @ Y * 250, o @ Z * 270); w.part = "dome"
            if np.linalg.norm(p) < 1118 and not (o @ Z > 0.5 and r == 0):
                w.plate(p, o, W.unit(Y - o * (o @ Y)), (math.tau * 290 * math.cos(e) / n * 0.86, 30, 108), W.BLUE if r == 0 or i % 6 == 0 else ROLLERS)
    w.part = "pipe"; rd(w, [p for p in curve([at(0, 960, -300), at(0, 880, -520), at(0, 600, -760), at(0, 200, -860), at(0, -300, -860), at(0, -640, -780)], 600, 1100, 62)], 56, 56, 56, lambda k, *_: W.BLUE if k % 4 == 0 else ROLLERS)
    for i in range(-6, 7):                                                 # in the chair
        for j in range(8):
            p = at(112 * i, -560 + 108 * j, -640 + 6 * i * i); w.part = "chair"
            if 610 < np.linalg.norm(p) < 1090 and abs(i) < 7 - max(0, j - 5):
                w.plate(p, W.unit(Z - X * 0.1 * i), Y, (100, 26, 96), W.BLUE if (i + j) % 7 == 0 else ROLLERS)
    for m in (-1, 1):
        for k in range(9):
            w.part = "chair"; w.plate(at(740 * m, -300, -420 + 92 * k), Y, Z, (110, 48, 82), W.BLUE if k == 8 else ROLLERS)
            for h in range(3):
                w.plate(at(740 * m, -380 - 92 * h, -420 + 92 * k), X, Z, (82, 24, 82), ROLLERS)


def salon(w):
    floor_(w, -860, SALON, "lino", 660, 9)
    for q in range(5):                                                     # a mirror at every place
        a = math.radians(200 + 35 * q); o = at(math.cos(a), 0, math.sin(a)); s = at(-math.sin(a), 0, math.cos(a)); c = o * 960 + Y * (120 if q != 2 else 400)
        for i in range(18):
            t = i / 18 * math.tau; v = s * math.cos(t) * 150 + Y * math.sin(t) * 210; w.part = "mirror"; p = c + v
            if np.linalg.norm(p) < 1118:
                w.plate(p, o, W.unit(v), (62, 34, 44), W.BLUE if i % 3 == 0 else SALON)
        w.part = "shelf"; rd(w, [o * 950 + s * 62 * k - Y * 200 for k in range(-3, 4)], 70, 26, 56, SALON, normal=Y)
        for k in (-2, 0, 1):
            lump(w, o * 940 + s * 62 * k - Y * 140, X, Y, Z, (22, 38, 22), 7, 28, lambda i, d: W.BLUE if d[1] > 0.4 else SALON, "bottle", 26)
    man_(w, at(-800, -760, 330), 400, W.unit(at(0.8, 0.2, -0.1)), SALON, W.BLUE, "maureen")


def build(w):
    sheep(w)
    dryer(w)
    salon(w)
    big_(w, at(0, 660, 190), 1.16, "head", "eye", "ear", "muzzle", "nose", "roller")
    B.first(w, "eye", "nose", "muzzle", "roller", "ear", "head", "mag", "arm", "leg", "wool", "dome", "pipe", "chair", "maureenface", "maureen", "bottle", "mirror", "shelf", "lino")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 240, 1450).tolist(), "target": at(0, 140, 0).tolist(), "fov": 82},
    "side": {"pos": at(980, 240, 1020).tolist(), "target": at(40, 120, 0).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
