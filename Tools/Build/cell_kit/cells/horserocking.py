"""A horse that has come in at the nursery and found a rocking horse, with the core between them.

It's said hello twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horserocking"
SEED = 2152
NAME = "It Has Said Hello Twice and It Only Nods"
DESCRIPTION = "A horse with its head in at the nursery window, over the core, looking at a rocking horse. It could see there was somebody in. It's been looking up at that window since the spring. And they've left it open, it was hot. It's said hello. And it's put its nose out, and it's just touched it. And it nodded. It went on nodding for quite a while. And it's told it about the field. It told it that there's a gate, and an apple tree, and a pony that bites. And it nodded. It's a very good listener. It's come every night for eleven years, and it says good night, and it gives it a push. When they moved the men couldn't find the rocking horse anywhere. It was in the field. It was under the tree. And there was a rug on it."
SUBJECT = "a real horse looking in at a nursery and meeting a wooden rocking horse"
PARTS = {"nucleus": "Zoetrope", "membrane": "Veins", "cytoplasm": ("Star", "even"), "sky": "Bedroom"}
ORIGIN = {
    "maker": "a living horse that could see there was somebody in",
    "today": "removal men with one thing missing",
    "needs": "a house with a nursery on the ground floor",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NURSERY, ROCKER, HORSE = W.TEAMS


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



def horse(w):
    """it's just touched it"""
    cw = lambda t, a, i, q: W.BLUE if i % 10 == 0 else HORSE
    N = curve([at(860, -420, 60), at(860, -60, 60), at(800, 300, 90), at(640, 560, 140), at(480, 660, 190)], 640, 1000, 19); tube_(w, N, [(0, 250), (0.35, 226), (0.7, 150), (1, 112)], "neck", 54, 18, cw, Z)
    c = at(390, 640, 260); f = W.unit(at(-0.86, -0.34, 0.38)); s, u = hd(w, c, f, (100, 108, 130), 140, (32, 27, 32), lambda i, d: HORSE); snout_(w, c, s, u, f, 92, 5, 7, 108, 30, 9, lambda g, i: W.BLUE if g == 6 or i == 3 else HORSE)
    e = c + f * 318 - u * 58
    for m in (-1, 1):
        eye_(w, c + s * m * 96 + u * 18 + f * 40, W.unit(s * m + f * 0.2), u, 46, NURSERY); w.part = "ear"
        lump(w, e + s * m * 50 + f * 6, s, u, f, (16, 22, 24), 5, 24, lambda i, d: NURSERY, "nostril", 28)
        for k in range(4):
            p = c + s * m * 52 + u * (112 + 32 * k) - f * (46 - 10 * k); w.part = "ear"; w.plate(p, W.unit(s * m * 0.4 + Z), u, (56 - 13 * k, 30, 31), W.BLUE if k == 1 else HORSE)
    for k in range(15):                                                    # a mane that wants a brush
        i = int((0.25 + 0.75 * k / 14) * (len(N) - 1)); d = W.unit(N[min(i + 1, len(N) - 1)] - N[i - 1]); o = W.unit(np.cross(Z, d) * -1); w.part = "mane"
        for j in range(2):
            p = N[i] + o * (232 - 130 * k / 14 + 46 * j) + Z * 30
            if 484 < np.linalg.norm(p) < 1112:
                w.plate(p, Z, W.unit(o - d * 0.5), (44, 30, 64), W.BLUE if (k + j) % 2 else HORSE)
    w.part = "forelock"; rd(w, [c + u * (118 - 26 * k) + f * (10 + 34 * k) for k in range(4)], 40, 26, 36, W.BLUE)


def rocker(w):
    """it's a very good listener"""
    b = at(-650, -60, 120); d = W.unit(at(0.96, 0.10, 0.25)); g = W.unit(np.cross(d, Y))
    P = curve([b - d * 210, b, b + d * 190 + Y * 20], 500, 1050, 17); tube_(w, P, [(0, 100), (0.5, 98), (1, 108)], "barrel", 40, 27, lambda t, a, i, q: W.BLUE if (i * 3 + q * 5) % 11 == 0 else ROCKER, Y)
    N = [b + d * (170 + 12 * k) + Y * (70 + 44 * k) for k in range(7)]; tube_(w, N, [(0, 92), (1, 58)], "nape", 34, 28, lambda t, a, i, q: ROCKER, Z)
    c = N[-1] + Y * 44 + d * 30; f = W.unit(d * 0.9 - Y * 0.44); s, u = hd(w, c, f, (58, 62, 74), 60, (26, 26, 26), lambda i, e: ROCKER, "face"); snout_(w, c, s, u, f, 54, 2, 4, 62, 24, 6, lambda k, i: W.BLUE if k == 3 else ROCKER, "nose", 9)
    for m in (-1, 1):
        eye_(w, c + s * m * 60 + u * 10 + f * 24, W.unit(s * m + Z * 0.2), u, 30, NURSERY, "bead"); w.part = "lug"; rd(w, [c + s * m * 30 + u * (62 + 25 * k) for k in range(3)], 30, 28, 27, ROCKER, taper=lambda t: 1.1 - 0.6 * t)
        for x in (-1, 1):
            w.part = "stick"; rd(w, W.resample(np.array([b + d * 170 * x - Y * 50 + g * 60 * m, b + d * 250 * x - Y * 190 + g * 92 * m, b + d * 330 * x - Y * 330 + g * 110 * m]), 32), 46, 42, 31, ROCKER, taper=lambda t: 1.3 - 0.5 * t)
        R = [b + d * 480 * math.sin(a) / math.sin(0.62) + g * 116 * m - Y * (350 - 250 * (1 - math.cos(a)) / (1 - math.cos(0.62)) * 0.7) for a in np.linspace(-0.62, 0.62, 25)]; w.part = "bow"; rd(w, R, 40, 50, 38, lambda k, *_: W.BLUE if k % 4 == 0 else ROCKER)
    for k in range(8):                                                     # wool, mostly gone
        w.part = "wool"; w.plate(N[min(k, 6)] - d * (84 - 5 * k) + Y * 10 * k, d, Y, (44, 30, 42), W.BLUE)
    for i in range(-2, 3):
        for j in range(-2, 3):
            a = 0.42 * i; o = Y * math.cos(a) + g * math.sin(a); w.part = "saddle"; w.plate(b + d * 44 * j + o * 134, o, d, (50, 28, 40), NURSERY if abs(i) < 2 else W.BLUE)
    w.part = "brush"; rd(w, curve([b - d * 220 + Y * 50, b - d * 320 + Y * 40, b - d * 350 - Y * 90], 500, 1100, 32), 50, 40, 31, W.BLUE)


def nursery(w):
    """they've left it open"""
    floor_(w, -560, NURSERY, "boards", 960, 14)
    for m in (-1, 1):                                                      # the window it's come in at
        for k in range(20):
            p = at(1000 - 60 * (m < 0), -480 + 70 * k, 330 * m - 20); w.part = "frame"
            if np.linalg.norm(p) < 1110:
                w.plate(p, X, Y, (56, 60, 64), W.BLUE if k % 5 == 0 else NURSERY)
    for q in range(9):                                                     # bricks that say something
        a = math.radians(210 + 14 * q); o = at(math.cos(a), 0, math.sin(a)); s0 = 84 - 4 * (q % 3)
        for j in range(1 + (q * 2) % 3):
            b = o * 800 + Y * (-506 + s0 * 1.08 * j)
            for n, v in ((X, Y), (-X, Y), (Y, X), (Z, Y), (-Z, Y)):
                w.part = "brick"; w.plate(b + n * s0 * 0.42, n, v, (s0 * 0.78, 24, s0 * 0.78), W.BLUE if (q + j) % 3 == 0 else NURSERY if (q + j) % 3 == 1 else ROCKER)
    lump(w, at(250, -470, 720), X, Y, Z, (76, 76, 76), 64, 32, lambda i, d: W.BLUE if abs(d[1]) < 0.25 else ROCKER, "ball", 26)


def build(w):
    horse(w)
    big_(w, at(390, 640, 260), 1.18, "head", "eye", "ear", "muzzle", "nostril", "forelock")
    rocker(w)
    nursery(w)
    B.first(w, "eye", "nostril", "muzzle", "forelock", "ear", "head", "mane", "neck", "bead", "nose", "lug", "face", "wool", "saddle", "nape", "barrel", "stick", "bow", "brush", "ball", "brick", "frame", "boards")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 200, 1470).tolist(), "target": at(0, 80, 0).tolist(), "fov": 84},
    "rocker": {"pos": at(-900, 220, 1050).tolist(), "target": at(-120, 40, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
