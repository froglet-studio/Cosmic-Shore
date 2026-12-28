"""A horse with its head over the stable door undoing the bolt with its lips, and the core's in the door, and the ones each side are watching how it's done.

It does its own first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsegate"
SEED = 1955
NAME = "It Does Its Own First and Then It Does Everybody's"
DESCRIPTION = "There's a stables and they lock up of a night. And in the morning they've come down and they're all out. There's eleven of them, they're all over the garden, and there's one looking in at the kitchen window. And they've said, who left the doors. And nobody has. So they've put a camera up. And it's half past two, and there's one put its head over, and it's had a look. And it's got hold of the bolt with its lips. And it's gone, wiggle, wiggle, clunk. And it's come out. And it's not gone off. It's gone next door and it's done that one. And it's gone all the way down, it's done every one. And there's one at the end that bites. And it's stood there and it's thought about it. And it's done that one and gone quite quick."
SUBJECT = "A clever horse undoing its stable door bolt with its lips and letting the other horses out at night."
PARTS = {"nucleus": "Pagefour", "membrane": "Threemoretogo", "cytoplasm": ("Barb", "even"), "sky": "Tophalfopen"}
ORIGIN = {
    "maker": "a living horse who can do bolts",
    "today": "ten more, watching",
    "needs": "a stable yard at half past two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOOR, BRIDLE, HORSE = W.TEAMS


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

def head(w, x, y, z, k, fx, fy, big):
    N = curve([at(x * 0.86, y * 0.86 - 60, z - 330), at(x, y + 30, z - 170), at(x, y, z)], 520, 1000, 18); tube_(w, N, [(0, 150 * k), (1, 104 * k)], "neck", 44 * k, 22, lambda t, a, i, q: W.BLUE if (i + 2 * q) % 15 == 0 else HORSE, X)
    c = at(x, y, z) + Z * 30; f = W.unit(at(fx, fy, 0.72)); s, u = hd(w, c, f, (108 * k, 124 * k, 116 * k), int(170 * k), (31, 27, 31), lambda i, d: W.BLUE if big and abs(d[0]) < 0.2 and d[1] > -0.4 else HORSE)
    snout_(w, c, s, u, f, 82 * k, 5 * k, 7 if big else 5, 88 * k, 28, 26 * k, lambda g, i: BRIDLE if g == 3 else W.BLUE if i == 3 and big else HORSE, k=12); e = 88 * k + 28 * (7 if big else 5)
    lump(w, c + f * (e + 10) - u * 42 * k, s, u, f, (64 * k, 56 * k, 42 * k), 30, 29, lambda i, d: W.BLUE if i % 3 else HORSE, "lip", 28)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * (e + 44 * k) + s * m * 30 * k - u * 22 * k, f, u, (26, 28, 32), BRIDLE)
        eye_(w, c + s * m * 90 * k + u * 34 * k + f * 40 * k, W.unit(s * m * 0.8 + f), u, 46 * k, BRIDLE)
        w.part = "ear"; rd(w, [c + s * m * (56 + 7 * j) * k + u * (112 + 28 * j) * k for j in range(5)], 48 * k, 34, 28 * k, lambda j, *_: W.BLUE if j in (1, 2) else HORSE, normal=f, taper=lambda t: 1.15 - 0.7 * t)
        w.part = "bridle"; rd(w, [c + s * m * 100 * k + u * (70 - 26 * j) * k + f * (20 + 16 * j) * k for j in range(6)], 28, 34, 30 * k, BRIDLE)
    for i in range(12):
        w.part = "mane"; rd(w, [p for p in (c + s * (i % 4 - 1.5) * 26 * k + u * (128 - 20 * j) * k + f * (20 - 30 * (i // 4) + 24 * min(j, 2)) * k for j in range(4)) if np.linalg.norm(p) < 1085], 23, 28, 26, lambda j, *_, i=i: W.BLUE if i % 4 == 0 else BRIDLE)
    return c + f * (e + 40)


def yard(w):
    for i in range(-5, 6):                                                 # the bottom half of the door
        for j in range(-6, 5):
            x, y = 104 * i, 106 * j; p = at(x, y, 60)
            if 515 < math.hypot(x, y) and np.linalg.norm(p) < 900:
                w.part = "door"; w.plate(p, Z, Y, (98, 34, 104), W.BLUE if j in (-5, 4) and i % 2 else DOOR)
    ro_(w, "hole", at(0, 0, 110), Z, Y, 496, 42, 46, 50, lambda i: W.BLUE if i % 6 == 0 else BRIDLE)
    w.part = "bolt"; rd(w, [at(330 + 40 * k, 480, 190) for k in range(9)], 56, 60, 39, lambda k, *_: W.BLUE if k % 3 == 1 else BRIDLE); rd(w, [at(410, 480 + 27 * k, 230) for k in range(3)], 46, 46, 27, BRIDLE)
    for m in (-1, 1):
        for g, x in enumerate((640, 1000)):
            w.part = "post"; rd(w, [p for p in (at(x * m, 84 * k, -30) for k in range(-9, 11)) if 640 < np.linalg.norm(p) < 1080], 86, 80, 79, lambda k, *_: W.BLUE if k % 5 == 0 else DOOR)
        for j in range(-6, 1):
            for i in range(3):
                p = at((740 + 90 * i) * m, 100 * j, -40); w.part = "nextdoor"
                if np.linalg.norm(p) < 1075:
                    w.plate(p, Z, Y, (84, 30, 94), W.BLUE if j == 0 else DOOR)
    for i in range(-8, 9):
        for j in range(-7, 9):
            p = at(114 * i, -850, 114 * j); w.part = "yard"
            if np.linalg.norm(p) < 1080:
                w.plate(p, Y, X, (100, 26, 100), W.BLUE if (3 * i + 5 * j) % 7 == 0 else BRIDLE)
    for q in range(2):                                                     # a bucket
        ro_(w, "bucket", at(-520, -790 + 62 * q, 430), Y, X, 84 + 10 * q, 14, 44, 56, W.BLUE if q else DOOR)


def build(w):
    head(w, -90, 760, 130, 1.12, 1.15, -0.62, True)
    for m in (-1, 1):
        head(w, 820 * m, 200, 120, 0.72, -0.62 * m, -0.05, False)
    yard(w)
    B.first(w, "nostril", "eye", "lip", "bolt", "ear", "bridle", "mane", "muzzle", "head", "neck", "hole", "bucket", "door", "post", "nextdoor", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 820, 1300).tolist(), "target": at(60, 620, 150).tolist(), "fov": 66},
    "next": {"pos": at(-960, 360, 960).tolist(), "target": at(-480, 200, 50).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
