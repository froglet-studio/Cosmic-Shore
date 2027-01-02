"""Looking down on a leopard asleep in somebody's bed, right round the core, under the mosquito net.

The children are in it as well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leopardbed"
SEED = 2058
NAME = "She Counted the Feet and There Were Too Many"
DESCRIPTION = "Looking down on a leopard asleep in somebody's bed, right round the core, under the mosquito net. It was raining. It'd found the door. And she's got up at half past five to do the fire, and she's come back in to do the net, and there's the two boys, and there's something else. It's between them. It's got its chin on the pillow. And she didn't shout. She thought about it. And she's lifted the net up, and she's lifted one boy, and she's lifted the other, and she's put the net down again, and she's shut the door. And then she shouted. It slept till ten."
SUBJECT = "A leopard asleep in a bed with children under a mosquito net in a village house"
PARTS = {"nucleus": "Justrestinghiseyes", "membrane": "Onlyasfarasthewall", "cytoplasm": ("Drop", "even"), "sky": "Window"}
ORIGIN = {
    "maker": "a living leopard who came in out of the rain",
    "today": "a woman who does not shout",
    "needs": "one room, on the edge of the hills, at half past five",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BED, BLANKET, LEOPARD = W.TEAMS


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



def leopard(w):
    P = [at((655 + 20 * math.cos(2 * a)) * math.cos(a), (655 + 20 * math.cos(2 * a)) * math.sin(a), -60 + 90 * math.sin(a * 0.5)) for a in [1.15 + 0.055 * k for k in range(82)]]; P = W.resample(np.array(P), 19)
    tube_(w, P, [(0, 110), (0.12, 142), (0.4, 164), (0.62, 176), (0.76, 120), (0.80, 46), (1, 34)], "body", 44, 13, lambda t, a, i, q: W.BLUE if t > 0.80 and i % 5 > 2 else LEOPARD, Z)
    for k in range(64):                                                    # that isn't the blanket
        i = int(len(P) * (0.05 + 0.70 * ((k * 0.7549) % 1))); a = -1.1 + 2.2 * ((k * 0.5698) % 1); d = W.unit(P[i + 1] - P[i - 1]); o = W.unit(at(P[i] @ X, P[i] @ Y, 0)); n = W.unit(Z * math.cos(a) + o * math.sin(a)); t = W.unit(np.cross(n, d)); R = 120 + 60 * math.sin(math.pi * min(1, i / len(P) / 0.76)) + 20
        for j in range(5):
            b = j / 5 * math.tau; w.part = "rosette"; w.plate(P[i] + n * R + (d * math.cos(b) + t * math.sin(b)) * 30, n, d, (17, 40, 17), W.BLUE)
    c = P[0] + at(110, 20, 60); f = W.unit(at(0.70, -0.42, 0.58)); s, u = hd(w, c, f, (122, 116, 126), 190, (31, 24, 31), lambda i, d: LEOPARD); snout_(w, c, s, u, f, 70, 4, 7, 104, 26, 10, lambda g, i: W.BLUE if g > 1 else LEOPARD); e = c + f * 200 - u * 26; lump(w, e, s, u, f, (40, 30, 26), 14, 25, lambda i, d: BLANKET, "nose", 24)
    for m in (-1, 1):
        for k in range(-3, 4):                                             # shut
            w.part = "eye"; w.plate(c + s * (58 * m + 12 * k) + u * (36 - 2.4 * k * k) + f * (106 - 2 * abs(k)), W.unit(f + s * m * 0.4 + u * 0.2), u, (13, 40, 14), BED)
        lump(w, c + s * m * 100 + u * 96 - f * 10, s, u, f, (40, 46, 26), 14, 26, lambda i, d: W.BLUE if d[2] > 0.3 else LEOPARD, "ear", 24)
        A = curve([P[6] + at(0, -40, 40 * m), P[2] + at(150, -120, 90 + 50 * m), P[0] + at(330, -110, 60 + 60 * m)], 480, 1000, 17); tube_(w, A, [(0, 70), (1, 48)], "paw", 34, 18, lambda t, a, i, q: W.BLUE if t > 0.8 else LEOPARD, Z)


def bed(w):
    for i in range(-7, 8):
        for j in range(-8, 9):
            p = at(108 * i, 108 * j, -420 - 0.00016 * (108 * i) ** 2); w.part = "sheet"
            if 520 < np.linalg.norm(p) < 1090:
                w.plate(p, Z, Y, (102, 14, 102), W.BLUE if i % 4 == 0 else BED)
    for m in (-1, 1):
        for i in range(-3, 4):                                             # his pillow and his brother's
            for j in range(-2, 3):
                p = at(390 * m + 78 * i, 760 + 70 * j, -270 - 9 * i * i - 16 * j * j); w.part = "pillow"
                if 560 < np.linalg.norm(p) < 1090:
                    w.plate(p, W.unit(at(0.10 * i, 0.16 * j, 1)), Y, (72, 48, 64), W.BLUE if abs(i) == 3 else BED)
        for q in range(4):                                                 # one, two, three, four
            c = at((330 + 130 * (q // 2)) * m, -760, -240 + 20 * (q % 2))
            if q % 2 == 0:
                for k in range(5):
                    w.part = "toe"; w.plate(c + X * (22 * k - 44) + Y * (14 - 5 * k), Y, Z, (18, 40, 26), BED)
                w.part = "toe"; w.plate(c + Z * 50, W.unit(at(0, -1, 0.4)), Z, (92, 44, 76), W.BLUE)


def blanket(w):
    for i in range(-6, 7):
        for j in range(5):
            p = at(112 * i, -500 - 96 * j, -330 + 50 * math.sin(i * 0.9 + j) - 40 * (abs(i) > 5)); w.part = "blanket"
            if 560 < np.linalg.norm(p) < 1050 and np.linalg.norm(at(112 * i, -500 - 96 * j, 0)) > 860:
                w.plate(p, W.unit(at(-0.3 * math.cos(i * 0.9 + j), 0, 1)), Y, (108, 40, 92), W.BLUE if (i + j) % 3 == 0 else BLANKET)
    for q in range(22):                                                    # she's put it down again
        a = q / 22 * math.tau; L = [at(R * math.cos(a), R * math.sin(a), z) for R, z in [(1000 + 30 * math.sin(k), -260 + 52 * k) for k in range(11)]]; w.part = "net"; rd(w, [p for p in L if np.linalg.norm(p) < 1120], 34, 34, 50, lambda k, *_: W.BLUE if k % 5 == 4 else BLANKET)
    for g in range(3):
        n = 70
        for i in range(n):
            a = i / n * math.tau; w.part = "net"; w.plate(at(1010 * math.cos(a), 1010 * math.sin(a), -180 + 190 * g), W.unit(at(math.cos(a), math.sin(a), 0)), Z, (math.tau * 1010 / n * 0.86, 30, 34), W.BLUE if i % 7 == 0 else BLANKET)


def build(w):
    leopard(w)
    bed(w)
    blanket(w)
    B.first(w, "eye", "nose", "muzzle", "head", "ear", "paw", "rosette", "body", "toe", "pillow", "blanket", "net", "sheet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 520, 1440).tolist(), "target": at(60, 160, -40).tolist(), "fov": 72},
    "feet": {"pos": at(-260, -760, 1160).tolist(), "target": at(0, -80, -60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gecko", "Charge"), ("Butterfly", "Space"))]
HIVES = []
