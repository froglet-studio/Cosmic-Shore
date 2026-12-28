"""A monkey at one of them telescopes on the front, with the core for the big end.

It's seen a boat. It's put its hand round to see if it's there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "monkeytelescope"
SEED = 2137
NAME = "There Is a Boat in It and It Is Not in the Other End"
DESCRIPTION = "A macaque on the box at one of them telescopes on the sea front, that you put twenty pence in, and the core's the big glass at the far end. It got out on the Friday. They've had the police, they've had a man with a net, they've had a banana on a string. And it's stood on the step, with its hands on it, like everybody's grandad. There was some time left on it. And it's looked, and there's a boat. And it's looked over the top, and there isn't. And it's gone round to the other end, to get it out, and there's a very small monkey in there a long way off. And it's waved. And the shutter's come down. And it's gone all the way along the front to where people were having their chips, and it's held its hand out. It doesn't want a chip. It wants twenty pence."
SUBJECT = "a macaque looking through a coin operated seaside telescope"
PARTS = {"nucleus": "Iris", "membrane": "Cilia", "cytoplasm": ("Gull", "even"), "sky": "Harbour"}
ORIGIN = {
    "maker": "a living macaque that wants twenty pence",
    "today": "a sea front with railings",
    "needs": "a small boat that takes its time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FRONT, TELESCOPE, MACAQUE = W.TEAMS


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



def monkey(w):
    """like everybody's grandad"""
    cw = lambda t, a, i, q: W.BLUE if (i * 2 + q * 5) % 13 == 0 else MACAQUE
    P = curve([at(700, -300, -330), at(800, -20, -240), at(780, 250, -120), at(690, 430, -20)], 560, 1000, 18); tube_(w, P, [(0, 170), (0.45, 158), (1, 116)], "body", 48, 28, cw, Z)
    c = at(620, 610, 110); f = W.unit(at(-0.72, -0.10, 0.68)); s, u = hd(w, c, f, (128, 126, 120), 160, (34, 28, 34), lambda i, d: MACAQUE); lump(w, c + f * 104 - u * 4, s, u, f, (92, 96, 40), 44, 32, lambda i, d: W.BLUE, "face", 27); lump(w, c + f * 146 - u * 48, s, u, f, (54, 42, 36), 22, 27, lambda i, d: W.BLUE, "muzzle", 27)
    for m in (-1, 1):
        eye_(w, c + s * m * 42 + u * 26 + f * 158, W.unit(f + s * m * 0.3), u, 36, FRONT); e = c + s * m * 144 + u * 14
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(e + o * 34, W.unit(f), o, (24, 28, 34), W.BLUE if i % 2 else MACAQUE)
        L = curve([at(740, 380, -40 + 170 * m), at(840 - 60 * m, 160, 60 + 190 * m), at(610, 60, 60 + 150 * m)], 540, 1040, 17); tube_(w, L, [(0, 78), (1, 46)], "arm", 32, 28, lambda t, a, i, q: W.BLUE if t > 0.86 or i % 8 == 0 else MACAQUE, Z); lump(w, L[-1] + at(-40, 6, 0), X, Y, Z, (46, 40, 46), 14, 27, lambda i, d: W.BLUE, "hand", 28)
        L = curve([at(720, -300, -220 + 100 * m), at(560, -330, 60 + 120 * m), at(690, -560, 60 + 150 * m)], 560, 1060, 18); tube_(w, L, [(0, 100), (0.5, 70), (1, 50)], "leg", 36, 28, lambda t, a, i, q: W.BLUE if t > 0.86 else MACAQUE, Z); lump(w, L[-1] + at(-40, -30, 0), X, Y, Z, (80, 34, 48), 16, 32, lambda i, d: W.BLUE, "foot", 28)
    T = curve([at(780, -330, -420), at(860, -200, -520), at(820, 40, -640), at(720, 200, -720)], 560, 1090, 24); tube_(w, T, [(0, 40), (1, 26)], "tail", 28, 27, cw, Z)


def telescope(w):
    """you put twenty pence in it"""
    for r in range(11):                                                    # the big end, and it goes down to a small one
        t = r / 10; R = 480 - 60 * t if r < 6 else 0; x = -330 + 106 * r
        if r < 6:
            n = int(math.tau * R / 96)
            for i in range(n):
                a = i / n * math.tau; o = at(0, math.cos(a), math.sin(a)); p = X * (x - 40) + o * R; w.part = "scope"
                if o @ Z > 0.30 and 0 < r or not 484 < np.linalg.norm(p) < 1112:
                    continue
                w.plate(p, o, X, (math.tau * R / n * 0.90, 24, 98), W.BLUE if r in (0, 5) or i % 7 == 0 else TELESCOPE)
        else:
            for i in range(12):
                a = i / 12 * math.tau; o = at(0, math.cos(a), math.sin(a)); p = at(430 + 60 * (r - 5), 30 + 16 * (r - 5), 110 + 6 * (r - 5)) + o * (112 - 9 * (r - 6)); w.part = "eyepiece"
                if 484 < np.linalg.norm(p):
                    w.plate(p, o, X, (48, 26, 54), W.BLUE if r == 10 else TELESCOPE)
    ro_(w, "glass", at(-440, 0, 0), -X, Y, 500, 40, 46, 70, lambda i: W.BLUE if i % 5 == 0 else TELESCOPE)
    for r in range(6):                                                     # stood on its post
        R = 118 + 26 * max(0, r - 3); n = 14
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "post"; w.plate(at(0, -540 - 68 * r, 0) + o * R, o, Y, (math.tau * R / n * 0.88, 28, 60), W.BLUE if r == 2 else TELESCOPE)
    for i in range(-2, 3):                                                 # and a slot to put it in
        for j in range(3):
            w.part = "box"; w.plate(at(62 * i, -560 - 62 * j, 190), Z, Y, (56, 30, 56), W.BLUE if j == 1 and i == 0 else TELESCOPE)


def front(w):
    for i in range(-8, 9):
        for g in range(-5, 7):
            p = at(120 * i, -870, 120 * g); w.part = "slab"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, Z, (110, 14, 110), W.BLUE if (i + g) % 5 == 0 else FRONT)
    for i in range(5):                                                     # a step for the little ones
        for g in range(4):
            w.part = "step"; w.plate(at(520 + 88 * i, -650, -120 + 100 * g), Y, Z, (80, 40, 92), W.BLUE if g == 3 else FRONT)
    for q in range(17):                                                    # railings
        a = math.radians(190 + 10 * q); o = at(math.cos(a), 0, math.sin(a)); w.part = "rail"; rd(w, [o * 920 + Y * (-600 + 68 * k) for k in range(6)], 26, 30, 58, W.BLUE if q % 4 == 0 else FRONT)
    for y in (-250, -420):
        w.part = "rail"; rd(w, [at(955 * math.cos(math.radians(a)), y, 955 * math.sin(math.radians(a))) for a in range(188, 354, 5)], 30, 30, 70, FRONT)
    b = at(-880, 60, 330)                                                  # and there's a boat
    for r in range(3):
        for i in range(-2 - r // 2, 3 + r // 2):
            for m in (-1, 1):
                w.part = "boat"; w.plate(b + at(19 * i, 38 * r, 0) + Z * 44 * i + X * m * (30 + 16 * r) * (1 - 0.10 * i * i), W.unit(X * m - Y * 0.5), Z, (40, 26, 42), W.BLUE if r == 2 else FRONT)
    for r in range(6):
        for i in range(6 - r):
            w.part = "sail"; w.plate(b + Y * (130 + 44 * r) + Z * (40 * i - 90 + 8 * r), X, Y, (40, 26, 38), W.BLUE if i == 0 else FRONT)


def build(w):
    monkey(w)
    telescope(w)
    front(w)
    big_(w, at(620, 610, 110), 1.14, "head", "eye", "ear", "muzzle", "face")
    B.first(w, "eye", "muzzle", "face", "ear", "head", "hand", "arm", "eyepiece", "foot", "leg", "body", "tail", "glass", "scope", "box", "post", "sail", "boat", "step", "rail", "slab")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 280, 1470).tolist(), "target": at(60, 60, 0).tolist(), "fov": 84},
    "end": {"pos": at(-1080, 240, 820).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Swallow", "Time"), ("Minnow", "Charge"), ("Crab", "Space"))]
HIVES = []
