"""A hornbill sat on the window ledge of an office, with its bill right across the core, knocking.

It's half past nine. It wants whoever's in there to come out.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hornbillwindow"
SEED = 1913
NAME = "It Has Got an Appointment with Itself"
DESCRIPTION = "There's an office in South Africa and it's on the fourth floor. And there's a man and he's got a telephone and he's trying to sell somebody some insurance. And it's gone, tock. And he's looked up and there's a hornbill. It's got a beak on it like a banana that's been to university. And it's looking at the window, and there's one in the window. It's been coming since March. It goes, tock tock tock. And the woman on the telephone's said, do you want to get that. And he's said, it's not for me. So he's put a bit of paper up on the glass so it can't see. And it's gone round to the next window, and it's in there as well."
SUBJECT = "ground hornbill attacking its own reflection in an office window"
PARTS = {"nucleus": "Justtheone", "membrane": "Youmissedthecorner", "cytoplasm": ("Feather", "even"), "sky": "Saysitagain"}
ORIGIN = {
    "maker": "a living hornbill who has found somebody rude",
    "today": "a man on the telephone",
    "needs": "an office on the fourth floor",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
OFFICE, GLASS, HORNBILL = W.TEAMS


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

def bird(w):
    P = curve([at(860, -560, -140), at(800, -250, -90), at(740, 60, -20), at(660, 330, 60), at(560, 560, 110)], 600, 1010, 18); tube_(w, P, [(0, 90), (0.3, 190), (0.55, 206), (0.82, 124), (1, 104)], "body", 42, 13, lambda t, a, i, q: W.BLUE if math.cos(a) < -0.6 and i % 2 else HORNBILL, Z)
    c = at(520, 680, 160); f = W.unit(at(-0.86, 0.05, 0.42)); s, u = hd(w, c, f, (128, 128, 140), 230, (31, 27, 31), lambda i, d: HORNBILL)
    N = 23                                                                 # like a banana that's been to university
    for k in range(N):
        t = k / (N - 1); p = c + f * (132 + 38 * k) + at(0, 60 * math.sin(t * math.pi) - 300 * t * t, 0) + Z * 90 * math.sin(t * math.pi); g = W.unit(f * 38 + at(0, (60 * math.pi * math.cos(t * math.pi) - 600 * t) / (N - 1), 0)); n = W.unit(np.cross(s, g)); h = 92 * (1 - t) ** 0.6 + 14
        if np.linalg.norm(p) < 1060 and np.linalg.norm(p) - h > 470:
            for m, C in ((1, GLASS), (-1, GLASS)):
                w.part = "bill"; w.plate(p + n * m * h * 0.5, Z, g, (h * 0.86, 78 * (1 - 0.6 * t), 36), W.BLUE if k % 6 == 5 else C)
        if k < 12:                                                         # and a hat on it
            w.part = "casque"; w.plate(p + n * (h * 0.95 + 36 * math.sin(math.pi * (k + 1.5) / 13)), Z, g, (62 * math.sin(math.pi * (k + 1.5) / 13) + 10, 70, 36), W.BLUE if k % 4 == 1 else OFFICE)
    e = c + Z * 128 + f * 10 + u * 24
    ro_(w, "eye", e, Z, u, 42, 12, 28, 40, W.BLUE); w.part = "eye"; w.plate(e, Z, u, (42, 46, 42), OFFICE); w.plate(e + Z * 27, Z, u, (16, 20, 16), W.BLUE)
    for j in range(7):
        w.part = "crest"; v = W.unit(u + at(0.16 * j, -0.10 * j, 0)); rd(w, [c + v * (124 + 32 * k) + at(16 * k, 0, 0) for k in range(5)], 26, 36, 31, lambda k, *_: W.BLUE if k == 4 else HORNBILL, normal=Z)
    for q in range(7):                                                     # a wing with a white bar
        v = W.unit(at(0.10 + 0.05 * q, -1, -0.05)); b = at(590 + 44 * q, 300 - 14 * q, 190 - 14 * q); w.part = "wing"; rd(w, [p for p in (b + v * 48 * k for k in range(13 - abs(q - 3))) if np.linalg.norm(p) < 1070], 42, 34, 46, lambda k, *_: W.BLUE if k in (6, 7) else HORNBILL, normal=Z)
    for j in range(5):
        w.part = "tail"; rd(w, [p for p in (at(830 - 30 * j, -620 - 46 * k, -40 + 20 * j) for k in range(9)) if np.linalg.norm(p) < 1080], 36, 34, 44, lambda k, *_: W.BLUE if k in (5, 6) else HORNBILL, normal=Z)
    for m in (-1, 1):
        for j in range(3):
            w.part = "foot"; rd(w, [at(660 + 70 * m + 26 * (j - 1), -520 - 6 * k * k, 60 + 40 * k) for k in range(4)], 28, 40, 38, GLASS)


def window(w):
    for x in (-900, -470, 470, 900):                                       # the fourth floor
        w.part = "frame"; rd(w, [p for p in (at(x, 60 * k, -330) for k in range(-16, 17)) if np.linalg.norm(p) < 1085], 74, 50, 57, lambda k, *_: W.BLUE if k % 7 == 0 else OFFICE, normal=Z)
    for y in (-600, 0, 600):
        w.part = "frame"; rd(w, [p for p in (at(60 * k, y, -330) for k in range(-16, 17)) if 560 < np.linalg.norm(p) < 1085], 74, 50, 57, lambda k, *_: OFFICE, normal=Z)
    for i in range(-5, 6):
        for j in range(-5, 6):
            p = at(172 * i + 86 * (j % 2), 172 * j, -420); w.part = "pane"
            if 540 < np.linalg.norm(p) < 1075 and (i + j) % 2 == 0:
                w.plate(p, Z, Y, (150, 14, 150), GLASS)
    for i in range(-9, 10):
        for j in range(2):
            p = at(106 * i, -600 - 40 * j, 40 + 108 * j); w.part = "ledge"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (104, 44, 102), W.BLUE if (i + j) % 5 == 0 else OFFICE)
    h, s = man_(w, at(-700, -520, -120), 480, W.unit(at(0.6, 0.35, 0.65)), OFFICE, HORNBILL, "man")
    w.part = "phone"; rd(w, [h + at(100, 60 - 34 * k, 40) for k in range(4)], 44, 50, 33, GLASS)
    for q in range(3):                                                     # a bit of paper up on the glass
        patch_(w, at(-650 + 60 * q, 330 + 130 * q, -250), X, Y, Z, 3, 3, 58, "paper", lambda i, j: W.BLUE if j != 1 else GLASS, 34)


def build(w):
    bird(w)
    window(w)
    B.first(w, "eye", "bill", "casque", "crest", "head", "foot", "wing", "body", "tail", "phone", "paper", "manface", "man", "ledge", "frame", "pane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 700, 1310).tolist(), "target": at(200, 560, 160).tolist(), "fov": 76},
    "man": {"pos": at(-660, -40, 1160).tolist(), "target": at(-500, -220, -60).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Gecko", "Space"))]
HIVES = []
