"""A lion lying down with its chin up having its mane combed, and the core's the knot.

There's half a tree in there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lionmane"
SEED = 2143
NAME = "There Is Half a Tree in There and Somebody Who Lives in It"
DESCRIPTION = "A lion with its eyes shut having its mane combed, and the core's in the middle of its face where the purr comes out. There's a man up a ladder on one side, and he's got a garden rake. It's the photograph on Saturday. And it's not let anybody near it since it was a cub. It's had two combs off him, and the sleeve. And he's got to the bit behind its ear. And its back leg's going. And he's got out a branch, and a tennis ball, and a ranger's hat from 1998. And a very small bird's come out, and she's not pleased, she's got eggs in there. And he's stopped. And he's done all of the rest, and it looks a picture, it's all fluffed up. And there's just the one bit over the left ear that he's gone round."
SUBJECT = "a lion having its mane combed by a man on a ladder"
PARTS = {"nucleus": "Swings", "membrane": "Cilia", "cytoplasm": ("Grain", "even"), "sky": "Sundown"}
ORIGIN = {
    "maker": "a living lion that's not let anybody near it since it was a cub",
    "today": "a man up a ladder with a garden rake",
    "needs": "a plain with one tree on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLAIN, COMBED, LION = W.TEAMS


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



def lion(w):
    """it's all fluffed up"""
    for r in range(6):                                                     # a mane like the sun, right round
        for i in range(44):
            a = (i + 0.5 * (r % 2)) / 44 * math.tau; o = at(math.sin(a), math.cos(a), 0); R = 620 + 78 * r; z = 190 - 36 * r + 26 * math.sin(5 * a); p = o * R + Z * z + Y * 40; w.part = "mane"
            if not 500 < np.linalg.norm(p) < 1112 or p @ Y < -640:
                continue
            w.plate(p, W.unit(Z * 0.8 + o * 0.5), W.unit(o * 0.85 - Z * 0.5 + at(math.cos(a), -math.sin(a), 0) * 0.35 * math.sin(4 * a + r)), (math.tau * R / 44 * 0.80, 20, 82), (COMBED if a > math.pi and r % 2 == 0 else W.BLUE if (i * 3 + r) % 8 == 0 else LION))
    for r in range(4):                                                     # and the face of it, with a hole for the purr
        for i in range(34):
            a = (i + 0.5 * (r % 2)) / 34 * math.tau; o = at(math.sin(a), math.cos(a), 0); R = 440 + 42 * r; p = o * R + Z * (310 - 46 * r); w.part = "face"
            w.plate(p, W.unit(Z + o * 0.7), W.unit(o - Z * 0.7), (math.tau * R / 34 * 0.88, 27, 56), W.BLUE if o @ Y < -0.35 and r < 2 else LION)
    for m in (-1, 1):
        for k in range(9):                                                 # its eyes shut
            t = k / 8 - 0.5; w.part = "eye"; w.plate(at(250 * m + 210 * t, 380 - 260 * t * t, 400), W.unit(Z + Y * 0.7), W.unit(X - Y * 0.55 * t), (30, 40, 28), PLAIN)
        e = at(560 * m, 640, 190)
        for r in range(3):
            for i in range(10):
                a = i / 9 * math.pi * 1.15 - 0.2; o = at(math.cos(a), math.sin(a), 0); w.part = "ear"; w.plate(e + o * (34 + 40 * r), Z, o, ((34 + 40 * r) * 0.33, 34, 38), LION if r == 2 else W.BLUE)
        for k in range(3):
            w.part = "whisker"; rd(w, [at((340 + 58 * j) * m, -190 - 58 * k - 9 * j * (k - 1), 470 - 22 * j) for j in range(8)], 13, 24, 52, W.BLUE)
    for r in range(4):                                                     # a nose
        for i in range(-3 + r, 4 - r):
            w.part = "nose"; w.plate(at(58 * i, 210 - 50 * r, 470), Z, Y, (54, 40, 46), PLAIN)
    for m in (-1, 1):                                                      # and a smile
        w.part = "smile"; rd(w, [at(m * (12 + 44 * k), -330 - 70 * math.sin(k / 5 * math.pi), 400 - 8 * k) for k in range(6)], 26, 36, 44, PLAIN)
        L = curve([at(420 * m, -560, -200), at(520 * m, -640, 160), at(460 * m, -690, 520)], 620, 1080, 19); tube_(w, L, [(0, 130), (1, 112)], "leg", 46, 14, lambda t, a, i, q: W.BLUE if t > 0.9 or i % 9 == 0 else LION, Z)
        for k in range(4):
            lump(w, L[-1] + at(-84 + 56 * k, -10, 70), X, Y, Z, (30, 50, 44), 9, 30, lambda i, d: W.BLUE, "paw", 28)


def combing(w):
    """he's got a garden rake"""
    for m in (-1, 1):                                                      # a ladder on one side
        w.part = "ladder"; rd(w, [at(-880, -640 + 78 * k, 300 + 70 * m - 6 * k) for k in range(14)], 36, 36, 70, COMBED)
    for k in range(9):
        w.part = "ladder"; w.plate(at(-880, -560 + 116 * k, 292 - 8 * k), Y, Z, (44, 40, 104), W.BLUE if k % 3 == 0 else COMBED)
    h, s = man_(w, at(-830, 120, 400), 330, W.unit(at(0.9, 0.2, -0.1)), COMBED, W.BLUE, "him")
    R = [at(-740 + 52 * k, 330 + 28 * k, 440 - 6 * k) for k in range(6)]; w.part = "rake"; rd(w, R, 32, 32, 50, COMBED)
    for i in range(-3, 4):
        for j in range(3):
            w.part = "rake"; w.plate(at(-420 + 6 * i, 490 + 44 * i, 400) + W.unit(at(0.8, -0.1, -0.4)) * 40 * j + Z * 30, W.unit(at(0.3, 0.1, 0.9)), W.unit(at(0.8, -0.1, -0.4)), (22, 32, 36), W.BLUE)
    n = at(470, 850, 130)                                                  # somebody who lives in it
    for r in range(3):
        for i in range(14):
            a = i / 14 * math.tau + 0.3 * r; o = at(math.cos(a), 0, math.sin(a)); w.part = "nest"; w.plate(n + o * (62 + 14 * r) + Y * 30 * r, o, W.unit(np.cross(Y, o) + Y * 0.3), (30, 36, 44), W.BLUE if (i + r) % 4 == 0 else COMBED)
    lump(w, n + Y * 88, X, Y, Z, (46, 40, 60), 18, 30, lambda i, d: W.BLUE, "bird", 28); lump(w, n + at(0, 132, 50), X, Y, Z, (28, 28, 28), 8, 24, lambda i, d: COMBED, "bird", 26)
    for q in range(5):                                                     # what's come out of it
        p = at(-760 + 90 * q, -600, 560 - 40 * (q % 2)); lump(w, p, X, Y, Z, (36, 36, 36), 9, 32, lambda i, d: W.BLUE if q % 2 else COMBED, "found", 28)


def plain(w):
    floor_(w, -780, PLAIN, "grass", 800, 12)
    T = curve([at(860, -700, -330), at(840, -330, -360), at(880, 20, -300)], 640, 1080, 20); tube_(w, T, [(0, 70), (1, 40)], "trunk", 36, 28, lambda t, a, i, q: W.BLUE if i % 6 == 0 else PLAIN, Z)
    for i in range(40):
        a = i * 2.39996; k = math.sqrt((i + 0.5) / 40); p = at(850 + 250 * k * math.cos(a), 120 + 40 * (1 - k), -300 + 240 * k * math.sin(a)); w.part = "leaf"
        if np.linalg.norm(p) < 1110:
            w.plate(p, Y, X, (66, 40, 66), W.BLUE if i % 5 == 0 else PLAIN)


def build(w):
    lion(w)
    combing(w)
    plain(w)
    B.first(w, "nose", "eye", "smile", "whisker", "face", "rake", "himface", "him", "bird", "nest", "ear", "mane", "paw", "leg", "ladder", "found", "leaf", "trunk", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-180, 160, 1480).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "man": {"pos": at(-1040, 420, 900).tolist(), "target": at(-40, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
