"""A frog on top of a telephone with the receiver up to its ear, and the core's the dial.

Somebody's put it on hold.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogphone"
SEED = 1949
NAME = "It Is Number Four in the Queue and It Is Not Hanging Up"
DESCRIPTION = "There's a house in Queensland, and it's been raining, and there's an old telephone in the hall. And there's a frog come in and got under the receiver, because it's cool and it's black and it's just the shape. And the phone's gone. And the lady's picked it up, and she's said, hello. And it's gone, wark. And it was her sister. And her sister's said, you want to get that seen to. And she's put it out in the garden. And it's come back. She's put it out eleven times. And it's on there now, it's got the thing up by its ear. And there's a bit of music playing, and there's a voice, it says it's important. And it's shut one eye. It can wait. It waited two years under a flower pot once."
SUBJECT = "green tree frog sitting on an old rotary dial telephone holding the receiver"
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Nearlyhadit", "cytoplasm": ("Drop", "even"), "sky": "Saysitagain"}
ORIGIN = {
    "maker": "a living frog who has been put out eleven times",
    "today": "a lady and her sister",
    "needs": "a hall in Queensland with a telephone in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TELEPHONE, CORD, FROG = W.TEAMS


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

def phone(w):
    ro_(w, "dial", at(0, 0, 200), Z, Y, 480, 44, 40, 40, TELEPHONE); ro_(w, "dial", at(0, 0, 170), Z, Y, 700, 60, 46, 60, lambda i: W.BLUE if i % 6 == 0 else TELEPHONE)
    for i in range(10):                                                    # one, two, three
        a = math.radians(-20 + 29 * i); ro_(w, "hole", ring_(a, 592, 190), Z, ring_(a, 1), 74, 13, 36, 48, W.BLUE); w.part = "number"; w.plate(ring_(a, 592, 150), Z, ring_(a, 1), (54, 26, 54), CORD)
    w.part = "stop"; rd(w, [ring_(math.radians(-52), 720 - 40 * k, 250) for k in range(5)], 56, 40, 40, CORD)
    O = [at(x, y, 0) for x, y in ((-330, 700), (-560, 560), (-740, 200), (-800, -300), (-830, -620), (0, -740), (830, -620), (800, -300), (740, 200), (560, 560), (330, 700))]; C = []
    for a, b in zip(O, O[1:]):
        C += [a + (b - a) * k / 8 for k in range(8)]
    C = W.resample(np.array(C + [O[-1]]), 70)
    for z, k in ((90, 1.0), (-20, 1.04), (-130, 1.05), (-240, 1.02), (-350, 0.96)):
        for a, b in zip(C, C[1:]):
            d = W.unit(b - a); p = (a + b) / 2 * k + Z * z; w.part = "case"
            if np.linalg.norm(p) < 1085:
                w.plate(p, np.cross(d, Z), d, (100, 15, 78), W.BLUE if z == 90 and int(np.linalg.norm(a)) % 5 == 0 else TELEPHONE)


def frog(w):
    c = at(40, 800, 100); f = W.unit(at(0.06, -0.30, 0.95)); s, u = hd(w, c, f, (220, 104, 150), 300, (34, 28, 34), lambda i, d: W.BLUE if d[1] < -0.45 else FROG)
    for m in (-1, 1):
        lump(w, c + s * m * 132 + u * 92 + f * 20, s, u, f, (70, 66, 66), 54, 28, lambda i, d: FROG, "brow", 27)
        e = c + s * m * 140 + u * 100 + f * 84
        if m > 0:
            ro_(w, "eye", e, W.unit(f + s * 0.4), u, 38, 9, 26, 28, CORD); w.part = "eye"; w.plate(e + f * 6, W.unit(f + s * 0.4), u, (26, 26, 52), W.BLUE)
        else:                                                              # it's shut one eye
            w.part = "eye"; rd(w, [e + s * 21 * k - u * (6 - 3 * k * k) for k in range(-2, 3)], 20, 30, 22, CORD)
        A = curve([at(40 + 190 * m, 690, 60), at(40 + 420 * m, 640, 180), at(40 + 590 * m, 470, 260), at(40 + 560 * m, 330, 320)] if m > 0 else [at(-150, 690, 60), at(-380, 700, 160), at(-560, 640, 210)], 590, 1000, 18)
        tube_(w, A, [(0, 80), (1, 48)], "arm", 32, 24, lambda t, a, i, q: W.BLUE if i % 6 == 0 else FROG, Z); d = W.unit(A[-1] - A[-3])
        for j in range(-1, 3):                                             # with a sticky bit on the end of each one
            v = W.unit(d + np.cross(d, Z) * 0.42 * (j - 0.5)); T = [A[-1] + v * (30 + 27 * k) + Z * 8 for k in range(4)]; w.part = "toe"; rd(w, T, 24, 34, 26, FROG); w.plate(T[-1] + v * 32 + Z * 4, W.unit(Z), v, (52, 34, 46), W.BLUE)
        H = curve([at(40 + 220 * m, 640, -160), at(40 + 520 * m, 720, -130), at(40 + 760 * m, 520, -20), at(40 + 720 * m, 300, 90)], 620, 1000, 18); tube_(w, H, [(0, 120), (0.5, 92), (1, 54)], "leg", 38, 20, lambda t, a, i, q: W.BLUE if i % 9 == 0 else FROG, Z)
    w.part = "mouth"; rd(w, [c + s * 34 * k + f * (150 - 2.2 * k * k) - u * (28 - 1.6 * k * k) for k in range(-5, 6)], 18, 34, 33, CORD)
    lump(w, at(20, 660, -170), X, Y, Z, (240, 150, 190), 240, 38, lambda i, d: W.BLUE if i % 9 == 0 else FROG, "body", 40)


def receiver(w):
    H = curve([at(-360, 960, 160), at(-520, 890, 190), at(-690, 730, 200), at(-790, 560, 200), at(-800, 420, 200)], 700, 1060, 18); tube_(w, H, [(0, 56), (1, 56)], "handle", 34, 34, lambda t, a, i, q: W.BLUE if i % 9 == 0 else TELEPHONE, Z)      # got the thing up by its ear
    for p, v in ((at(-340, 890, 210), at(0.75, -0.55, 0.3)), (at(-745, 400, 250), at(0.9, 0.1, 0.4))):
        v = W.unit(v)
        for g in range(3):
            ro_(w, "cup", p + v * 30 * g, v, Z, 70 + 12 * g, 12, 42, 29, W.BLUE if g == 2 else TELEPHONE)
    K = [at(-800 + 60 * math.cos(1.1 * k), 330 - 24 * k, 250 + 60 * math.sin(1.1 * k)) for k in range(46)]; K = [p for p in K if np.linalg.norm(p) < 1080]; w.part = "cord"; rd(w, W.resample(np.array(K), 40), 34, 38, 39, lambda k, *_: W.BLUE if k % 7 == 0 else CORD)


def hall(w):
    for i in range(-8, 9):
        for j in range(-7, 8):
            p = at(114 * i, -840, 114 * j); w.part = "table"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (108, 14, 108), W.BLUE if j % 3 == 0 else CORD)
    man_(w, at(890, -560, 260), 380, W.unit(at(-0.5, 0.8, 0.3)), CORD, FROG, "lady")


def build(w):
    frog(w)
    receiver(w)
    phone(w)
    hall(w)
    B.first(w, "eye", "mouth", "toe", "brow", "head", "arm", "cup", "handle", "leg", "hole", "number", "stop", "dial", "cord", "body", "case", "ladyface", "lady", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 900, 1260).tolist(), "target": at(0, 760, 100).tolist(), "fov": 66},
    "dial": {"pos": at(520, -160, 1260).tolist(), "target": at(80, -40, 150).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Dragonfly", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
