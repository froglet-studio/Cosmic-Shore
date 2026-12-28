"""A lizard asleep on a sundial, all the way round the core, which is the middle of it.

It's been twenty to four since the spring.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lizardsundial"
SEED = 2131
NAME = "It Is Lying on Half Past Two and Nobody Has Had Their Tea"
DESCRIPTION = "A lizard on a sundial, flat out, all the way round the core, with its tail on nine o'clock. It's stone and it faces south. It's the best place in the garden, it's been warm since 1740. And the shadow comes round, and it's cold, and the lizard moves up one. It's always just in front of it. So it's never seen it be any time at all. And the lady comes out with her glasses on, for the time, and she looks. And she says, it's lizard. And they have their dinner at lizard, and they've a sit down until just past. And a man came to mend the clock in the hall. And he's asked her what to set it to. And she's gone out to see, and she's come back in. And she's said, half past its foot."
SUBJECT = "a lizard basking on a garden sundial and hiding the time"
PARTS = {"nucleus": "Cone", "membrane": "Foam", "cytoplasm": ("Samara", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living lizard who's never seen it be any time at all",
    "today": "a lady who goes out to look",
    "needs": "a garden with one warm stone",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DIAL, GARDEN, LIZARD = W.TEAMS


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



def lizard(w):
    """it's always just in front of it"""
    def skin_(t, a, i, q):
        return W.BLUE if i % 9 in (0, 1) and math.cos(a) > -0.2 else LIZARD
    P = [at(690 * math.cos(a) * (1 + 0.06 * math.sin(3 * a)), -230 + 30 * math.sin(2 * a), 640 * math.sin(a) * (1 + 0.06 * math.sin(3 * a))) for a in np.linspace(math.radians(98), math.radians(98 + 318), 230)]
    P = curve(P, 520, 1000, 19); tube_(w, P, [(0, 86), (0.06, 78), (0.20, 128), (0.38, 118), (0.52, 70), (1, 14)], "body", 40, 34, skin_, Y)
    c = P[0] + at(30, 34, 60); f = W.unit(at(0.86, -0.04, 0.50)); s, u = hd(w, c + f * 40, f, (112, 78, 124), 140, (32, 28, 32), lambda i, d: W.BLUE if d[1] < -0.4 else LIZARD); c = c + f * 40
    snout_(w, c, s, u, f, 84, 13, 4, 96, 27, 6, lambda g, i: LIZARD); lump(w, c + f * 208 - u * 18, s, u, f, (40, 28, 20), 9, 26, lambda i, d: LIZARD, "muzzle", 26)
    for k in range(9):                                                     # a long smile
        for m in (-1, 1):
            w.part = "smile"; w.plate(c + f * (30 + 21 * k) + s * m * (118 - 7.5 * k) - u * (20 - 0.8 * k), W.unit(s * m + f * 0.2), f, (14, 28, 19), DIAL)
    for m in (-1, 1):
        for k in range(4):                                                 # flat out
            w.part = "eye"; w.plate(c + f * (26 + 17 * k) + s * m * (96 - 4 * k) + u * (38 - 7 * (k in (1, 2))), W.unit(s * m + u * 0.4), f, (19, 28, 16), DIAL)
    n = len(P)
    for t, L in ((0.13, 210), (0.42, 230)):
        k = int(t * n); d = W.unit(P[k + 1] - P[k]); g = W.unit(np.cross(Y, d))
        for m in (-1, 1):
            if (P[k] + g * m * 200) @ P[k] < P[k] @ P[k]:
                m2 = 0.55
            else:
                m2 = 1.0
            Q = curve([P[k] + g * m * 70, P[k] + g * m * (80 + L * 0.6 * m2) + Y * 30, P[k] + g * m * (80 + L * m2) - Y * 84 + d * 60], 470, 1090, 14); tube_(w, [q for q in Q if np.linalg.norm(q) > 520], [(0, 50), (1, 34)], "leg", 26, 30, lambda t, a, i, q: W.BLUE if i % 5 == 0 else LIZARD, Y); e = P[k] + g * m * (80 + L * m2) - Y * 100 + d * 80
            for j in range(4):
                v = W.unit(d + g * m * (0.55 * (j - 1.5))); w.part = "toe"; rd(w, [p for p in [e + v * (16 + 28 * h) for h in range(3)] if 490 < np.linalg.norm(p) < 1118], 18, 26, 27, LIZARD, normal=Y)


def dial(w):
    """it's been warm since 1740"""
    for r in range(6):
        R = 440 + 96 * r; n = int(math.tau * R / 116)
        for i in range(n):
            a = i / n * math.tau + 0.11 * r; o = at(math.cos(a), 0, math.sin(a)); w.part = "dial"; w.plate(o * R - Y * 430, Y, o, (math.tau * R / n * 0.90, 14, 84), W.BLUE if r == 3 else DIAL)
    for q in range(12):                                                    # the hours
        a = q / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); s = at(-math.sin(a), 0, math.cos(a)); w.part = "hour"
        for g in range(1 + q % 3):
            rd(w, [o * (880 + 34 * k) + s * 30 * (g - (q % 3) / 2) - Y * 380 for k in range(3)], 18, 30, 32, GARDEN, normal=Y)
    for k in range(9):                                                     # the bit that does the shadow
        x = -470 - 50 * k
        for j in range(11):
            y = -370 + 88 * j; p = at(0, y, x); w.part = "gnomon"
            if y < 640 + 1.9 * (x + 470) and 484 < np.linalg.norm(p) < 1100:
                w.plate(p, X, Y, (46, 40, 80), W.BLUE if j % 4 == 0 else DIAL)
    for k in range(6):                                                     # and what it stands on
        R = 330 - 26 * min(k, 3) + 60 * max(0, k - 3); n = 16
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R - Y * (520 + 92 * k); w.part = "stem"
            if np.linalg.norm(p) < 1112:
                w.plate(p, o, Y, (math.tau * R / n * 0.88, 28, 84), W.BLUE if k == 0 else DIAL)


def garden(w):
    for q in range(16):                                                    # it's the best place in the garden
        a = math.radians(176 + 12.5 * q); o = at(960 * math.cos(a), 0, 960 * math.sin(a)); h = 5 + (q * 5) % 6; w.part = "stalk"; rd(w, [o + Y * (-520 + 84 * k) for k in range(h)], 46, 46, 72, GARDEN); b = o * 0.98 + Y * (-520 + 84 * h)
        for i in range(8):
            t = i / 8 * math.tau; v = X * math.cos(t) * abs(math.sin(a)) + at(0, 0, 1) * math.cos(t) * abs(math.cos(a)) + Y * math.sin(t); v = W.unit(v); w.part = "bloom"; p = b + v * 62
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(-math.cos(a), 0, -math.sin(a))), v, (42, 60, 74), W.BLUE if i % 4 == 0 else GARDEN)
        for m in (-1, 1):
            w.part = "stalk"; w.plate(o + Y * (-420 + 40 * m) + at(-math.sin(a), 0, math.cos(a)) * 52 * m, at(math.cos(a), 0, math.sin(a)), W.unit(Y + at(-math.sin(a), 0, math.cos(a)) * m), (44, 50, 90), GARDEN)
    man_(w, at(-860, -560, 330), 420, W.unit(at(0.9, 0.1, 0)), GARDEN, W.BLUE, "lady")


def build(w):
    lizard(w)
    dial(w)
    garden(w)
    B.first(w, "eye", "smile", "muzzle", "head", "toe", "leg", "body", "hour", "gnomon", "dial", "stem", "ladyface", "lady", "bloom", "stalk")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 420, 1420).tolist(), "target": at(0, -60, 0).tolist(), "fov": 82},
    "above": {"pos": at(-200, 1080, 860).tolist(), "target": at(0, -120, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
