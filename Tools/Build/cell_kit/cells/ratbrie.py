"""A whole round of a brie with a slice out of it, and the core's the middle, and there's a rat in the gap with its hands on both sides.

It's not had that. It was going to say. It was like that when it got here.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ratbrie"
SEED = 2243
NAME = "He Has Only Come In to Hold the Two Halves Apart"
DESCRIPTION = "A great big cheese in a round, seen from on top, with a wedge gone, and the core in the middle, and a rat stood where the wedge was, holding it. It's a wedding. It was all laid out by four, with grapes. And the lady's come in with the flowers, and there's a rat. And it's not run off. It's put a hand on one side, and it's put a hand on the other side, and it's gone very red. And she's looked at it. And she's thought, well, it does go. It does run, a brie, once it's cut, somebody's got to. So she's put a napkin on its arm. It was there till midnight. It was asked for by name. It had a word with everybody and it never let go, not even for the dancing. They found it on the Sunday, asleep, with crumbs on it, and it had a card for the next one. It does stilton. It's got a cousin that stands on the lids."
SUBJECT = "A rat in a round of brie cheese with a wedge cut out, holding the halves apart."
PARTS = {"nucleus": "Pumice", "membrane": "Fronds", "cytoplasm": ("Leaf", "even"), "sky": "Pantry"}
ORIGIN = {
    "maker": "a living rat that was like that when it got here",
    "today": "a lady with the flowers",
    "needs": "a long table with grapes on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIND, GRAPE, RAT = W.TEAMS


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
        e = c + W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110 * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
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



def mask_(w, tag, look, zf, kx=1.0, ky=1.0, R0=452, R1=960, step=46, wide=48, th=24):
    """a great big face, all the way round the core: look(x, y) says the colour, or nothing at all; zf(r) how far it comes out"""
    r = R0
    while r <= R1:
        n = int(math.tau * r / wide)
        for i in range(n):
            a = (i + 0.5 * (int(r / step) % 2)) / n * math.tau; x, y = r * kx * math.cos(a), r * ky * math.sin(a); C = look(x, y)
            p = at(x, y, zf(r)); o = at(math.cos(a), math.sin(a), 0); w.part = tag
            if C is not None and 486 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(Z + o * (zf(r - 20) - zf(r + 20)) / 40), o, (math.tau * r / n * 0.90 * (kx + ky) / 2, th, step * 0.90), C)
        r += step


def bigeye_(w, c, r, ring, dark, tag="eye", squint=1.0):
    """one eye: a rim, a colour, and a dark middle with a light in it"""
    for rr, k, C, d in ((1.0, 22, ring, 0), (0.70, 15, dark, 12), (0.36, 8, dark, 20)):
        for i in range(k):
            a = i / k * math.tau; w.part = tag; w.plate(c + at(r * rr * math.cos(a), r * rr * squint * math.sin(a), d), Z, X * math.cos(a) + Y * math.sin(a), (math.tau * r * rr / k * 0.88, 30, r * 0.27), C)
    w.part = tag; w.plate(c + at(-r * 0.34, r * 0.40 * squint, 54), Z, Y, (r * 0.30, 22, r * 0.30), W.BLUE)

def grid_(w, tag, look, z=0, sx=54, sy=54, th=14, lim=1085, low=452):
    """row by row, and every one of them's straight"""
    for i in range(-21, 22):
        for j in range(-21, 22):
            x, y = i * sx, j * sy; r = math.hypot(x, y); C = look(x, y) if low < r < lim else None; w.part = tag
            if C is not None:
                w.plate(at(x, y, z), Z, Y, (sx * 0.91, th, sy * 0.91), C)


W0, W1 = math.radians(-8), math.radians(52)                                # and that's where the slice was


def brie(w):
    """it does run, once it's cut"""
    for t in range(8):
        R = 470 + 54 * t; n = int(math.tau * R / 54)
        for i in range(n):
            a = i / n * math.tau
            if W0 < a < W1 or a > math.tau + W0:
                continue
            o = at(math.cos(a), math.sin(a), 0); w.part = "cheese"; w.plate(o * R + Z * (60 - 24 * (t == 7)), Z, o, (math.tau * R / n * 0.9, 8, 49), RIND if t > 6 or (i * 7 + t * 5) % 11 == 0 else W.BLUE if (i + t) % 6 else RIND)
    for t in range(4):
        n = 96; R = 878
        for i in range(n):
            a = i / n * math.tau
            if W0 < a < W1 or a > math.tau + W0:
                continue
            o = at(math.cos(a), math.sin(a), 0); w.part = "rind"; w.plate(o * R + Z * (24 - 50 * t), o, Z, (52, 9, 46), RIND)
    for a, m in ((W0, 1), (W1, -1)):                                       # it runs down a bit
        o = at(math.cos(a), math.sin(a), 0); q = at(-math.sin(a), math.cos(a), 0)
        for t in range(8):
            for k in range(4):
                w.part = "cut"; w.plate(o * (490 + 50 * t) + q * m * 14 + Z * (10 - 50 * k), q, o, (46, 18, 46), W.BLUE)
            if t % 2:
                w.part = "drip"; w.plate(o * (490 + 50 * t) + q * m * 44 - Z * (100 + 30 * (t % 4)), q, Z, (40, 40, 120), RIND)
    G0 = [(-560, 850), (-650, 790), (-480, 910), (-740, 720), (-600, 930), (-700, 860), (-790, 640), (-810, 760), (-380, 950), (-860, 600), (-520, 990), (-500, 800)]
    for q, (x, y) in enumerate(G0):                                        # with grapes
        p = at(x, y, 90 + 50 * (q % 3))
        if np.linalg.norm(p) < 1060:
            for d in W.fibonacci(18):
                w.part = "grape"; w.plate(p + d * 46, d, W.unit(np.cross(d, X)), (27, 34, 27), GRAPE)
    for q in range(9):
        a = math.radians(196 + 13 * q); p = at(math.cos(a), math.sin(a), 0) * 980 + Z * (70 + 40 * (q % 2))
        for d in W.fibonacci(22):
            w.part = "bunch"; w.plate(p + d * 54, d, W.unit(np.cross(d, X)), (30, 34, 30), GRAPE)


def rat(w):
    a = (W0 + W1) / 2; o = at(math.cos(a), math.sin(a), 0); q = at(-math.sin(a), math.cos(a), 0); c = o * 760 + Z * 60
    lump(w, c - Y * 60, X, Y, Z, (122, 176, 110), 190, 42, lambda i, d: W.BLUE if d[2] > 0.6 and abs(d[0]) < 0.5 and d[1] < 0.4 else RAT, "body", 60)
    H = c + Y * 160 + Z * 90; f = W.unit(at(-0.25, -0.05, 1)); s, u = hd(w, H, f, (104, 100, 124), 120, (34, 80, 34), lambda i, d: RAT)
    for m in (-1, 1):
        eye_(w, H + s * m * 56 + u * 34 + f * 94, W.unit(f + s * m * 0.5), u, 40, GRAPE)
        for k in range(10):
            b = k / 10 * math.tau; w.part = "ear"; w.plate(H + s * m * 112 + u * 104 + (s * math.cos(b) + u * math.sin(b)) * 38, f, s * math.cos(b) + u * math.sin(b), (24, 40, 40), RAT)
        for k in range(3):
            w.part = "whisker"; rd(w, [H + f * 170 + s * m * (44 + 36 * j) - u * (20 + 22 * (k - 1) * (0.4 + 0.3 * j)) for j in range(5)], 13, 24, 34, GRAPE)
        tgt = o * 760 + (at(math.cos(W1 if m > 0 else W0), math.sin(W1 if m > 0 else W0), 0) * 800 - o * 760) * 0.86 + Z * 110
        A0 = c + Z * 110 + Y * 40; P = [A0 + (tgt - A0) * k / 5 for k in range(1, 6)]
        w.part = "arm"; rd(w, P, 44, 50, 46, RAT)                          # and it never let go
        for j in range(3):
            w.part = "hand"; w.plate(tgt + Z * (30 + 4 * j) + o * 30 * (j - 1), Z, W.unit(tgt - A0), (22, 40, 52), GRAPE)
    for k in range(4):
        w.part = "snout"; w.plate(H + f * (124 + 26 * k) - u * 14, u, f, (72 - 15 * k, 64 - 12 * k, 27), GRAPE if k == 3 else RAT)
    w.part = "tail"; rd(w, [c + at(-40 + 300 * math.sin(0.28 * k), -250 - 52 * k, 60 + 14 * k) for k in range(15)], 30, 40, 48, RAT)
    for i in range(3):                                                     # so she's put a napkin on its arm
        for j in range(4):
            w.part = "napkin"; w.plate(c + (at(math.cos(W0), math.sin(W0), 0) * 800 - o * 760) * 0.55 + X * 42 * (i - 1) - Y * (50 + 44 * j) + Z * 170, Z, Y, (38, 20, 40), GRAPE if (i + j) % 2 else W.BLUE)


def build(w):
    rat(w)
    brie(w)
    B.first(w, "eye", "snout", "ear", "whisker", "hand", "napkin", "head", "arm", "body", "tail", "grape", "bunch", "drip", "cut", "rind", "cheese")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 60, 1490).tolist(), "target": at(0, 0, 0).tolist(), "fov": 98},
    "side": {"pos": at(-940, 240, 1060).tolist(), "target": at(0, 0, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
