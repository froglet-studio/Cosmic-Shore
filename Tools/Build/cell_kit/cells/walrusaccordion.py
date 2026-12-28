"""A walrus with an accordion, going right round underneath the core, and it's nearly out of puff.

It's the slow one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "walrusaccordion"
SEED = 2101
NAME = "It Only Knows the Slow One but It Knows All of It"
DESCRIPTION = "A walrus with an accordion, pulled right out, going all the way round underneath the core. It's the harbour. It's a Sunday. There's a man who sits on the steps and plays, he's got a tin. And he's gone for a pie. And he's come back and it's got it on. It's got the straps on and everything. It's got its eyes shut. And it's pulled it out as far as it goes, and it's a very long way, it's got long arms for it, and it's pushed it in. And it was a tune. It was the slow one, it was the one his dad did. And there's people stopped. And he's not eaten his pie. And there's eleven pounds in the tin, and a fish."
SUBJECT = "A walrus playing an accordion"
PARTS = {"nucleus": "MusicBox", "membrane": "Ithasalwaysleaned", "cytoplasm": ("Ring", "even"), "sky": "Harbour"}
ORIGIN = {
    "maker": "a living walrus with its eyes shut",
    "today": "a man who'd only gone for a pie",
    "needs": "a harbour on a Sunday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUNE, HARBOUR, WALRUS = W.TEAMS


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



def walrus(w):
    B_ = curve([at(0, -300, -600), at(0, 60, -680), at(0, 420, -500), at(0, 580, -250)], 600, 960, 18); tube_(w, B_, [(0, 330), (0.5, 340), (1, 210)], "body", 66, 9, lambda t, a, i, q: W.BLUE if (i * 2 + q * 5) % 13 == 0 else WALRUS, Z)
    c = at(0, 690, 40); f = W.unit(at(0.18, -0.30, 0.94)); s, u = hd(w, c, f, (168, 140, 140), 210, (39, 28, 39), lambda i, d: WALRUS)
    for m in (-1, 1):
        lump(w, c + s * m * 66 - u * 50 + f * 122, s, u, f, (88, 74, 66), 44, 32, lambda i, d: W.BLUE if (i + 1) % 3 else TUNE, "muzzle", 26)
        w.part = "tusk"; rd(w, [c + s * m * (58 + 5 * k) - u * (112 + 40 * k) + f * (150 + 16 * k - 2 * k * k) for k in range(6)], 42, 42, 42, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
        for k in range(4):                                                 # it's the one his dad did
            w.part = "eye"; w.plate(c + s * m * (56 + 20 * k) + u * (44 - 10 * (k in (0, 3))) + f * (134 - 9 * k), W.unit(f + s * m * 0.3), s, (22, 26, 18), TUNE)
        for k in range(4):
            w.part = "whisker"; rd(w, [c + s * m * (150 + 32 * j) - u * (30 + 22 * k + 7 * j) + f * (130 - 16 * j) for j in range(3)], 15, 19, 31, W.BLUE)
        A = curve([at(270 * m, 500, -230), at(560 * m, 420, -60), at(790 * m, 260, 90), at(850 * m, 90, 210)], 520, 1080, 18); tube_(w, A, [(0, 160), (0.5, 112), (1, 78)], "arm", 48, 12, lambda t, a, i, q: WALRUS, Z)
        w.part = "flipper"
        for g in range(-2, 3):
            rd(w, [p for p in [at((872 + 4 * k) * m, 74 - 32 * k, 232 + g * 34 * (0.6 + 0.12 * k)) for k in range(5)] if np.linalg.norm(p) < 1120], 32, 32, 31, lambda k, *_: W.BLUE if k == 4 else WALRUS)
    lump(w, c - u * 20 + f * 176, s, u, f, (40, 28, 22), 14, 26, lambda i, d: TUNE, "nose", 24)
    w.part = "cap"; ro_(w, "cap", c + u * 118, W.unit(u + s * 0.1), f, 96, 14, 56, 26, HARBOUR); ro_(w, "cap", c + u * 150, W.unit(u + s * 0.1), f, 44, 8, 60, 26, HARBOUR)


def accordion(w):
    """as far as it goes"""
    n = 33
    for i in range(n):                                                     # the bellows, in a long smile
        a = math.radians(-172 + 164 * i / (n - 1)); o = at(math.cos(a), math.sin(a), 0); g = at(-math.sin(a), math.cos(a), 0); R = 700; h = (150 if i % 2 else 108); d = (215 if i % 2 else 172); c = o * R + Z * 190; w.part = "bellows"; wide = R * math.radians(164 / (n - 1)) * 0.80
        for q, (v, half, depth) in enumerate(((o, h, d), (-o, h, d), (Z, d, h), (-Z, d, h))):
            e = np.cross(v, g)
            for j in range(-1, 2):
                p = c + v * half + e * depth * 0.66 * j
                if 470 < np.linalg.norm(p) < 1118:
                    w.plate(p, v, g, (depth * 0.60, 20, wide), W.BLUE if i % 4 == 1 or j and i % 2 == 0 and q == 2 else TUNE)
    for m in (-1, 1):                                                      # and a box on each end with the buttons on
        c = at(705 * m, 30, 190)
        for i in range(-2, 3):
            for j in range(-1, 2):
                for v, e, x, y in ((Z, X, 230, 0), (-Z, X, 230, 0)):
                    p = c + v * x + X * 84 * j + Y * (62 * i + 40); w.part = "case"
                    if 480 < np.linalg.norm(p) < 1115:
                        w.plate(p, v, Y, (78, 28, 56), HARBOUR if (i + j) % 2 else W.BLUE)
            for z in (-150, -50, 50, 150):
                for v in (-1, 1):
                    p = c + X * v * 140 + Z * z + Y * (62 * i + 40); w.part = "case"
                    if 480 < np.linalg.norm(p) < 1115:
                        w.plate(p, X, Y, (88, 26, 56), HARBOUR if v * m < 0 or (i + z // 50) % 2 else W.BLUE)
        for j in range(3):
            for i in range(4):
                p = c + Z * 262 + X * 62 * (j - 1) + Y * (62 * i - 50); w.part = "button"
                if np.linalg.norm(p) < 1118:
                    w.plate(p, Z, Y, (34, 26, 34), WALRUS if (i + j) % 3 == 0 else TUNE)


def harbour(w):
    for r in range(4):
        R = 560 + 116 * r; n = int(math.tau * R / 126)
        for i in range(n):
            a = i / n * math.tau; p = at(R * math.cos(a), -760 - 0.0 * r, R * math.sin(a)); w.part = "quay"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * R / n * 0.88, 24, 104), W.BLUE if (i * 3 + r) % 9 == 0 else HARBOUR)
    for q in range(6):                                                     # and there's people stopped
        a = math.radians((200, 226, 252, 292, 318, 344)[q]); p = at(880 * math.cos(a), -560 + 30 * (q % 2), 800 * math.sin(a))
        if np.linalg.norm(p) < 1060:
            man_(w, p, 300 + 30 * (q % 3), W.unit(at(-math.cos(a), 0.6, -math.sin(a))), HARBOUR if q % 2 else TUNE, W.BLUE, "p%d" % q)
    t = at(-330, -640, 800)                                                # eleven pounds, and a fish
    for h in range(2):
        ro_(w, "tin", t + Y * 46 * h, Y, X, 82, 14, 40, 40, TUNE)
    w.part = "fish"; rd(w, [t + at(-90 + 42 * k, 106 + 12 * math.sin(k), 0) for k in range(6)], 66, 34, 38, lambda k, *_: W.BLUE if k == 0 else WALRUS, taper=lambda t: 0.5 + 2.2 * t * (1 - t) + 0.5 * (t > 0.9), normal=Z)
    for q in range(11):                                                    # and it was a tune
        a = math.radians(28 + 12.4 * q); p = at(930 * math.cos(a), 330 + 560 * math.sin(a) * 0.9, 330 + 60 * (q % 3))
        if not 600 < np.linalg.norm(p) < 1090 or abs(p @ X) < 260:
            continue
        lump(w, p, X, Y, Z, (36, 28, 22), 12, 26, lambda i, d: TUNE, "note", 26); w.part = "note"; rd(w, [e for e in [p + at(-32, 34 + 34 * k, 0) for k in range(4)] if np.linalg.norm(e) < 1120], 18, 24, 32, TUNE)


def build(w):
    walrus(w)
    accordion(w)
    harbour(w)
    big_(w, at(0, 690, 40), 1.12, "head", "eye", "muzzle", "nose", "tusk", "whisker", "cap")
    B.first(w, "eye", "nose", "tusk", "whisker", "muzzle", "cap", "head", "flipper", "button", "case", "bellows", "arm", "body", "fish", "tin", "note", *["p%dface" % q for q in range(6)], *["p%d" % q for q in range(6)], "quay")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 420, 1480).tolist(), "target": at(0, 160, 40).tolist(), "fov": 80},
    "tune": {"pos": at(-900, -120, 1160).tolist(), "target": at(-60, -80, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Crab", "Charge"), ("Tern", "Space"))]
HIVES = []
