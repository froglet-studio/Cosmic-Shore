"""A goat in a window cleaner's cradle, up a very tall building, and the core's in there for the bucket.

It likes a ledge.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatcradle"
SEED = 2125
NAME = "It Has Got to the Thirty First Floor and Had a Plant"
DESCRIPTION = "A goat stood in a window cleaner's cradle, a long way up the outside of a bank, with the core in there with it for the bucket. It likes a ledge. It'd been up on the bins, and it'd been up on the van, and then this came down past it with nobody in. And it's trodden on the button. And it's gone up lovely. It's looked in at every floor. It's looked in at a meeting. There was a man with a chart, and it was going down, and they've all turned round. And somebody's said, is that the auditor. And it's gone on up. And there's a window open on thirty-one, and there was a plant. And the window cleaner's on the pavement with a sandwich. And he's looked up, and he's counted. And they've got to do them all again, there's a nose on every one."
SUBJECT = "a goat in a window cleaner's cradle on the side of a tall office building"
PARTS = {"nucleus": "Scaffold", "membrane": "Cilia", "cytoplasm": ("Bubbles", "even"), "sky": "Downtown"}
ORIGIN = {
    "maker": "a living goat who likes a ledge",
    "today": "a window cleaner on the pavement with a sandwich",
    "needs": "a very tall building with a cradle",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BANK, CRADLE, GOAT = W.TEAMS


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



def goat(w):
    """it likes a ledge"""
    coat = lambda t, a, i, q: W.BLUE if (i * 2 + q * 5) % 13 == 0 else GOAT
    P = curve([at(-560, 210, -330), at(-420, 440, -330), at(-130, 560, -240), at(120, 640, -100)], 560, 1000, 18); tube_(w, P, [(0, 150), (0.4, 182), (1, 150)], "body", 50, 26, coat, Z)
    N = curve([at(100, 640, -90), at(180, 740, 0), at(200, 800, 70)], 560, 1000, 16); tube_(w, N, [(0, 142), (1, 98)], "neck", 40, 26, coat, Z)
    c = at(200, 820, 140); f = W.unit(at(0.50, -0.26, 0.82)); s, u = hd(w, c, f, (98, 98, 110), 120, (30, 26, 30), lambda i, d: GOAT); snout_(w, c, s, u, f, 78, 8, 5, 88, 26, 10, lambda g, i: W.BLUE if g > 2 else GOAT); lump(w, c + f * 214 - u * 44, s, u, f, (46, 38, 26), 14, 26, lambda i, d: BANK, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 88 + u * 30 + f * 46, W.unit(s * m + f * 0.5), u, 42, BANK); w.part = "horn"
        rd(w, [p for p in [c + s * m * (40 + 26 * k) + u * (92 + 50 * k - 9 * k * k) - f * (14 + 30 * k) for k in range(6)] if np.linalg.norm(p) < 1120], 46, 40, 44, lambda k, *_: BANK if k % 2 else W.BLUE, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "ear"; rd(w, [c + s * m * (108 + 34 * k) + u * (22 - 14 * k) for k in range(4)], 48, 26, 33, GOAT, taper=lambda t: 1.1 - 0.5 * t, normal=f)
        L = curve([at(110 + 120 * m, 560, 0), at(120 + 330 * m, 500, 220), at(130 + 330 * m, 330, 430), at(130 + 330 * m, 140, 520)], 520, 1000, 17); tube_(w, L, [(0, 88), (0.5, 50), (1, 42)], "leg", 32, 26, lambda t, a, i, q: W.BLUE if t > 0.88 else GOAT, Z)      # with its feet on the rail
        L = curve([at(-560, 180, -330 + 90 * m), at(-620, -60, -330 + 130 * m), at(-570, -300, -300 + 150 * m)], 540, 1000, 17); tube_(w, L, [(0, 104), (0.5, 56), (1, 46)], "leg", 32, 26, lambda t, a, i, q: W.BLUE if t > 0.88 else GOAT, Z)
    for k in range(5):
        w.part = "beard"; w.plate(c + f * 130 - u * (112 + 30 * k), W.unit(s + f * 0.2), u, (44 - 6 * k, 26, 30), W.BLUE)
    w.part = "plant"; rd(w, [c + f * (232 + 10 * k) + s * (40 + 34 * k) - u * (52 + 3 * k * k) for k in range(5)], 20, 26, 34, BANK)      # and there was a plant
    for k in range(4):
        lump(w, c + f * (246 + 10 * k) + s * (60 + 34 * k) - u * (30 + 40 * (k % 2)), s, u, f, (28, 28, 16), 6, 28, lambda i, d: BANK, "plant", 26)
    lump(w, at(-640, 290, -330), X, Y, Z, (46, 66, 40), 14, 30, lambda i, d: W.BLUE, "scut", 28)


def cradle(w):
    """it's trodden on the button"""
    for i in range(-8, 9):
        for g in range(-4, 5):
            p = at(104 * i, -520, 104 * g); w.part = "deck"
            if 520 < np.linalg.norm(p) < 1090:
                w.plate(p, Y, X, (92, 24, 94), W.BLUE if (i + g) % 6 == 0 else CRADLE)
    for y, C in ((60, CRADLE), (-160, W.BLUE), (-380, CRADLE)):
        for z in (-470, 540):
            w.part = "rail"; rd(w, [at(-840 + 84 * k, y, z) for k in range(21)], 50, 46, 78, C)
        for x in (-860, 860):
            w.part = "rail"; rd(w, [at(x, y, -440 + 88 * k) for k in range(12)], 50, 46, 80, C)
    for x in (-840, -420, 420, 840):
        for z in (-470, 540):
            w.part = "stave"; rd(w, [at(x, -470 + 84 * k, z) for k in range(7)], 40, 40, 72, CRADLE)
    for m in (-1, 1):                                                      # the wires
        w.part = "wire"; rd(w, [at((800 - 6 * k) * m, 120 + 74 * k, -60) for k in range(11)], 26, 30, 66, lambda k, *_: W.BLUE if k % 3 == 0 else CRADLE)
    lump(w, at(-640, -420, 380), X, Y, Z, (70, 60, 70), 26, 38, lambda i, d: W.BLUE, "sponge", 30)


def bank(w):
    for i in range(-6, 7):                                                 # it's looked in at every floor
        for j in range(-6, 7):
            o = at(168 * i, 168 * j, -640)
            if not 640 < np.linalg.norm(o) < 1090:
                continue
            w.part = "frame"; w.plate(o + X * 84, Z, Y, (26, 34, 160), BANK); w.plate(o + Y * 84, Z, X, (26, 34, 134), BANK)
            if (i * 5 + j * 3) % 4 == 0:
                w.part = "pane"; w.plate(o, Z, Y, (124, 14, 124), W.BLUE if (i + j) % 3 else BANK)
            elif (i * 3 + j) % 5 == 0:                                     # is that the auditor
                lump(w, o + at(0, 14, 20), X, Y, Z, (34, 40, 24), 11, 28, lambda i, d: BANK, "clerk", 26); w.part = "clerk"; w.plate(o + at(0, -50, 20), Z, X, (40, 26, 84), BANK)
    for q in range(9):                                                     # and the street, a long way down
        a = 0.7 * q; p = at(560 * math.cos(a), -900, 420 * math.sin(a) + 100); w.part = "taxi"
        if np.linalg.norm(p) < 1115:
            w.plate(p, Y, X, (46, 30, 90), W.BLUE if q % 2 else BANK); w.plate(p + Y * 34, Y, X, (38, 26, 44), BANK)


def build(w):
    goat(w)
    cradle(w)
    bank(w)
    big_(w, at(200, 820, 140), 1.14, "head", "eye", "ear", "horn", "muzzle", "nose", "beard", "plant")
    B.first(w, "eye", "nose", "plant", "horn", "muzzle", "ear", "beard", "head", "leg", "neck", "body", "scut", "sponge", "rail", "stave", "wire", "deck", "clerk", "pane", "frame", "taxi")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 360, 1440).tolist(), "target": at(20, 200, 0).tolist(), "fov": 82},
    "up": {"pos": at(-380, -520, 1300).tolist(), "target": at(40, 240, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Kestrel", "Space"))]
HIVES = []
