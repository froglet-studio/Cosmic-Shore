"""An elephant painting a flower with the core for the middle of it.

It's not sure about the leaves.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantpaint"
SEED = 1925
NAME = "It Wants to Know What You Think About the Leaves"
DESCRIPTION = "There's an elephant in Thailand and somebody's given it a brush. And it's got a big bit of paper and it's done a line, and it's gone all the way round. And it's stood back. And it's done a petal. And there's people, and they've stopped eating their sandwiches. And it's done another one, and it's stuck its tongue out a bit. It's done nine, and they're all the same, and it's blown on it. And a man's said, my daughter did art and she can't do that. And it's looked at him. And it's held the brush out. And he's come up in front of everybody, and he's done a leaf. And it's looked at the leaf. And it's very gently took the brush back off him."
SUBJECT = "elephant holding a paintbrush in its trunk and painting a flower"
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Isitstillthere", "cytoplasm": ("Petal", "lotus"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "a living elephant who has been given a brush",
    "today": "a man whose daughter did art",
    "needs": "a bit of shade in Thailand",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAINT, EASEL, ELEPHANT = W.TEAMS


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

def elephant(w):
    P = curve([at(640, 200, -250), at(700, -60, -330), at(640, -330, -420), at(480, -460, -560)], 680, 900, 18); tube_(w, P, [(0, 170), (0.4, 226), (1, 200)], "body", 52, 12, fur(ELEPHANT, 19), Z)
    c = at(650, 400, 60); f = W.unit(at(-0.62, -0.10, 0.78)); s, u = hd(w, c, f, (184, 200, 190), 380, (36, 26, 36), lambda i, d: W.BLUE if i % 13 == 0 else ELEPHANT)
    T = curve([c + f * 170 - u * 40, at(470, 480, 400), at(250, 620, 390), at(-20, 700, 300), at(-260, 640, 230), at(-400, 520, 230)], 560, 960, 18)
    tube_(w, T, [(0, 116), (0.3, 86), (0.7, 58), (1, 46)], "trunk", 36, 18, lambda t, a, i, q: W.BLUE if i % 5 == 0 else ELEPHANT, Z)
    for m in (-1, 1):
        eye_(w, c + s * m * 130 + u * 46 + f * 124, W.unit(s * m * 0.8 + f), u, 50, EASEL)
        w.part = "tusk"; rd(w, curve([c + s * m * 96 + f * 150 - u * 90, c + s * m * 120 + f * 230 - u * 190, c + s * m * 100 + f * 330 - u * 200], 520, 1080, 28), 48, 48, 27, W.BLUE, taper=lambda t: 1.1 - 0.6 * t)
        for g, r in enumerate((60, 122, 184)):                              # the ears are for listening to what they think
            for i in range(5 + 3 * g):
                a = math.radians(-105 + 190 * i / (4 + 3 * g)); q = s * m * math.cos(a) + u * math.sin(a); p = c + s * m * 190 + u * 20 - f * 20 + q * r; w.part = "ear"
                if 500 < np.linalg.norm(p) < 1090:
                    w.plate(p, W.unit(f + s * m * 0.25), q, (56, 26, 58), W.BLUE if g == 2 and i % 3 == 0 else ELEPHANT)
    for x, z, y0 in ((800, 90, 60), (560, 160, -170), (720, -480, -340)):
        n = [at(x - 30, y0 - 24 * k, z) for k in range(34)]; n = [p for p in n if 560 < np.linalg.norm(p) < 1000]; tube_(w, W.resample(np.array(n), 18), [(0, 104), (0.6, 88), (1, 98)], "leg", 40, 16, lambda t, a, i, q: W.BLUE if t > 0.93 or i % 9 == 0 else ELEPHANT, Z)
    v = W.unit(at(-0.55, -0.82, 0.05)); e = T[-1]; w.part = "brush"; rd(w, [e - v * 110 + v * 34 * k for k in range(9)], 34, 44, 33, lambda k, *_: PAINT if k > 6 else W.BLUE)


def picture(w):
    for i in range(9):                                                     # it's done nine and they're all the same
        a = math.radians(90 + 40 * i); o = X * math.cos(a) + Y * math.sin(a); q = -X * math.sin(a) + Y * math.cos(a)
        for g in range(4):
            r = 530 + 84 * g; b = (92, 88, 96, 66)[g]; w.part = "petal"
            for m in ((-1, 0, 1) if g else (-0.5, 0.5)):
                if np.linalg.norm(o * r + q * m * b) < 1060:
                    w.plate(o * (r - 12 * abs(m)) + q * m * b - Z * 60, Z, o, (b * 0.94, 34, 78), W.BLUE if m == 0 and g < 3 else PAINT)
    for k in range(6):
        w.part = "stem"; rd(w, [at(20 + 14 * math.sin(j), -800 - 40 * j, -90) for j in range(6)], 62, 26, 38, PAINT, normal=Z)
        break
    for m, L in ((1, 6), (-1, 6)):                                         # one of them's his
        for j in (-1, 0, 1):
            w.part = "leaf"; rd(w, [at((60 + 58 * k) * m, -880 + (26 if m > 0 else 9) * k + j * 40 * math.sin(math.pi * (k + 0.6) / 6), -90) for k in range(L)], 38, 26, 52, lambda k, *_, j=j: W.BLUE if j == 0 else PAINT, normal=Z)
    for i in range(-7, 8):
        for j in range(-9, 9):
            p = at(118 * i - 60, 118 * j, -230); r = math.hypot(p @ X, p @ Y); w.part = "paper"
            if abs(p @ X + 60) < 760 and r > 890 and 520 < np.linalg.norm(p) < 1060:
                w.plate(p, Z, Y, (112, 18, 112), W.BLUE if (i + 2 * j) % 5 else EASEL)
    for m in (-1, 1):                                                      # and a thing to stand it on
        w.part = "easel"; rd(w, [p for p in (at(m * (300 + 34 * k) - 60, 900 - 100 * k, -330) for k in range(19)) if np.linalg.norm(p) < 1085], 84, 70, 94, lambda k, *_: W.BLUE if k % 5 == 0 else EASEL)


def man(w):
    man_(w, at(-790, -640, 330), 440, W.unit(at(0.55, 0.55, 0.5)), EASEL, ELEPHANT, "man")
    for q, (x, z) in enumerate(((-420, 620), (-250, 680), (-80, 700))):    # pots
        for j in range(4):
            ro_(w, "pot", at(x, -640 + 32 * j, z), Y, X, 58, 9, 30, 27, W.BLUE if j == 2 else (PAINT, EASEL, PAINT)[q])


def build(w):
    elephant(w)
    picture(w)
    man(w)
    B.first(w, "brush", "eye", "tusk", "trunk", "head", "ear", "petal", "stem", "leaf", "leg", "body", "manface", "man", "pot", "easel", "paper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 640, 1200).tolist(), "target": at(470, 440, 120).tolist(), "fov": 74},
    "brush": {"pos": at(-460, 760, 1180).tolist(), "target": at(-260, 560, 120).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Beetle", "Charge"), ("Macaw", "Space"))]
HIVES = []
