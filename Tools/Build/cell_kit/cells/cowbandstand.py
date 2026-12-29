"""A cow stood in a bandstand in the park, and the core's the big drum they left behind.

It's raining. She's got the only roof.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowbandstand"
SEED = 2149
NAME = "She Is Not in the Band but She Has Got the Only Roof"
DESCRIPTION = "A cow in the middle of the bandstand, in the rain, looking out, and the core's the big drum that they left. She'd got out of the field by the canal. It was coming down in stair rods. And she's walked through the roses, and she's gone up the steps, one at a time, and it's dry. And there's people under every tree. There's forty deckchairs with puddles in. And they've all looked at her. And she's looked at them. And she's mooed. It's got a lovely sound to it in there, it's the dome. And she's heard it. And she's done a longer one. And somebody's clapped. Then it stopped raining, and nobody went home. She did three quarters of an hour. The band came back for the drum, and they stood at the side. They've put her on the poster."
SUBJECT = "a cow sheltering from the rain in a park bandstand"
PARTS = {"nucleus": "Suds", "membrane": "Cilia", "cytoplasm": ("Drop", "even"), "sky": "Domes"}
ORIGIN = {
    "maker": "a living cow that's got out of the field by the canal",
    "today": "forty people under the trees",
    "needs": "a park with a bandstand in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, BANDSTAND, COW = W.TEAMS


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



def cow(w):
    """it's got a lovely sound to it in there"""
    cw = lambda t, a, i, q: W.BLUE if math.sin(0.35 * i + 1.3) + math.sin(0.9 * a * 2 + 0.2 * i) > 0.75 else COW
    P = curve([at(-520, 420, -200), at(-240, 510, -180), at(100, 510, -140), at(430, 440, -60)], 540, 860, 19); tube_(w, P, [(0, 176), (0.5, 196), (1, 160)], "body", 52, 20, cw, Y)
    N = curve([at(430, 440, -20), at(560, 480, 100), at(620, 520, 210)], 540, 1000, 18); tube_(w, N, [(0, 146), (1, 104)], "neck", 42, 26, cw, Z)
    c = at(630, 500, 310); f = W.unit(at(0.36, -0.16, 0.92)); s, u = hd(w, c, f, (106, 104, 112), 140, (31, 28, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.3 and d[1] > -0.2 else COW); snout_(w, c, s, u, f, 82, 2, 4, 106, 28, 22, lambda g, i: W.BLUE if g > 1 else COW)
    for m in (-1, 1):
        lump(w, c + f * 226 - u * 20 + s * m * 34, s, u, f, (18, 16, 12), 4, 22, lambda i, d: PARK, "nostril", 28)
        eye_(w, c + s * m * 98 + u * 22 + f * 44, W.unit(s * m + f * 0.6), u, 42, PARK); w.part = "ear"; rd(w, [c + s * m * (108 + 40 * k) + u * (52 - 10 * k) - f * 30 for k in range(4)], 66, 30, 39, COW, taper=lambda t: 1.15 - 0.6 * t, normal=f)
        w.part = "horn"; rd(w, [c + s * m * (64 + 22 * k) + u * (96 + 22 * k + 5 * k * k) - f * 24 for k in range(4)], 30, 30, 34, W.BLUE, taper=lambda t: 1.1 - 0.6 * t)
        for x in (-540, 480):
            z = 130 * m - 60; L = curve([at(x * 0.92, 330, z), at(x * 1.04, 30, z * 1.2), at(x * 1.02, -240, z * 1.2), at(x * 1.04, -440, z * 1.2)], 500, 1060, 19); tube_(w, L, [(0, 116), (0.4, 72), (0.85, 48), (1, 60)], "leg", 36, 24, lambda t, a, i, q: PARK if t > 0.92 else cw(t, a, i, q), Z)
    T = curve([at(-690, 480, -200), at(-760, 330, -190), at(-770, 100, -170), at(-760, -60, -160)], 560, 1050, 20); tube_(w, T, [(0, 36), (0.7, 26), (0.85, 50), (1, 30)], "tail", 28, 27, lambda t, a, i, q: W.BLUE if t > 0.75 else COW, Z)


def bandstand(w):
    """it's the dome"""
    for q in range(8):                                                     # eight posts and a frill
        a = (q + 0.5) / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "post"; rd(w, [p for p in [o * 900 + Y * (-450 + 74 * k) for k in range(13)] if np.linalg.norm(p) < 1095], 40, 40, 66, lambda k, *_: W.BLUE if k % 6 == 0 else BANDSTAND)
        b = (q + 1.5) / 8 * math.tau; o2 = at(math.cos(b), 0, math.sin(b))
        for k in range(8):
            t = (k + 0.5) / 8; p = (o * (1 - t) + o2 * t) * 900 + Y * (500 + 60 * math.sin(math.pi * t)); d = W.unit(o2 - o); w.part = "frill"
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(np.cross(d, Y)), Y, (76, 28, 72), W.BLUE if k % 2 else BANDSTAND)
            if o @ Z < 0.5 or o2 @ Z < 0.5:
                p = (o * (1 - t) + o2 * t) * 900 - Y * 260; w.part = "rail"; w.plate(p, Y, d, (34, 34, 80), W.BLUE)
                if k % 2:
                    rd(w, [p - Y * (40 + 50 * j) for j in range(4)], 22, 26, 42, BANDSTAND)
    for r in range(6):
        R = 850 - 140 * r; y = 610 + 370 * math.sin((r + 0.4) / 6 * 1.45); n = max(8, int(math.tau * R / 118))
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R + Y * y; w.part = "roof"
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o * (0.75 - 0.10 * r) + Y), W.unit(Y * (0.75 - 0.10 * r) - o), (math.tau * R / n * 0.9, 18, 138), W.BLUE if int(a / math.tau * 8) % 2 else BANDSTAND)
    for r in range(6):                                                     # and it's dry
        R = 380 + 104 * r; n = int(math.tau * R / 112)
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "stage"; w.plate(o * R - Y * 520, Y, o, (math.tau * R / n * 0.9, 16, 96), W.BLUE if r == 5 else BANDSTAND)
    for g in range(3):                                                     # up the steps, one at a time
        for i in range(-2, 3):
            w.part = "step"; w.plate(at(96 * i, -590 - 66 * g, 830 + 26 * g), Y, X, (72, 40, 88), W.BLUE if g % 2 else BANDSTAND)


def park(w):
    floor_(w, -780, PARK, "lawn", 790, 12)
    for q in range(8):                                                     # deckchairs with puddles in
        a = math.radians(24 + 19 * q); o = at(math.cos(a), 0, math.sin(a)); t = at(-math.sin(a), 0, math.cos(a)); b = o * 760 - Y * 700
        if abs(o @ X) < 0.25:
            continue
        for j in range(5):
            y = 8 + 4 * (j - 1.5) ** 2; w.part = "chair"; w.plate(b + o * (40 * j - 80) + Y * (y + 14 * j), W.unit(Y - o * 0.2 * (j - 1)), o, (92, 32, 40), W.BLUE if j % 2 else PARK)
        for m in (-1, 1):
            w.part = "chair"; rd(w, [b + t * 56 * m + o * (90 - 44 * k) + Y * (100 - 44 * k) for k in range(4)], 22, 26, 58, PARK)
    man_(w, at(-940, -560, 330), 260, W.unit(at(0.8, 0.3, 0)), PARK, W.BLUE, "him"); man_(w, at(960, -560, 280), 260, W.unit(at(-0.8, 0.3, 0)), PARK, W.BLUE, "her")


def drum(w):
    """that they left"""
    for m in (-1, 1):
        ro_(w, "drum", Z * 200 * m, Z, Y, 432, 34, 50, 62, lambda i: W.BLUE if i % 3 == 0 else PARK)
    for i in range(12):
        a = (i + 0.5) / 12 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "drum"; rd(w, [o * 452 + Z * (-130 + 52 * k) for k in range(6)], 22, 34, 48, W.BLUE if i % 2 else PARK)


def build(w):
    cow(w)
    drum(w)
    big_(w, at(630, 500, 310), 1.12, "head", "eye", "ear", "muzzle", "horn", "nostril")
    bandstand(w)
    park(w)
    B.first(w, "eye", "nostril", "muzzle", "horn", "ear", "head", "drum", "neck", "leg", "body", "tail", "frill", "post", "rail", "roof", "step", "stage", "himface", "him", "herface", "her", "chair", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 140, 1470).tolist(), "target": at(20, 80, 0).tolist(), "fov": 84},
    "side": {"pos": at(-1000, 120, 1000).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Bee", "Space"))]
HIVES = []
