"""A cat walking over a typewriter, and the core's the ball with the letters on.

She's done four pages. He's only done the title.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catkeys"
SEED = 2123
NAME = "She Has Done Four Pages and He Has Done the Title"
DESCRIPTION = "A cat walking along the keys of a typewriter, with the core underneath her for the ball that's got the letters on. He's writing a novel. He's been writing it since the spring. He's got the title, and he's got a pipe, and he's gone to look out of the window. And she's got up. She only wanted to be on the other side. And she's gone ggggg, and she's gone 7777, and she's stood on the long one for a bit and thought. And the bell's gone. And she's come back the other way. And he's sat down, and he's looked at it. And he's read it twice. And he's looked at the cat, and he's put his pipe down, and he's said, who's Gggggy. And it won a prize. It's a very sad bit where she stands on the long one."
SUBJECT = "a cat sitting on a typewriter keyboard while a writer tries to work"
PARTS = {"nucleus": "Kusudama", "membrane": "Veins", "cytoplasm": ("Ash", "even"), "sky": "Library"}
ORIGIN = {
    "maker": "a living cat who only wanted to be on the other side",
    "today": "a man with a pipe and a title",
    "needs": "a desk by a window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MACHINE, PAPER, CAT = W.TEAMS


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



G5 = {"G": (".XXX", "X...", "X.XX", "X..X", ".XXX"), "7": ("XXXX", "...X", "..X.", ".X..", ".X..")}


def cat(w):
    """she only wanted to be on the other side"""
    fur_ = lambda t, a, i, q: W.BLUE if i % 6 == 0 else CAT
    P = curve([at(-540, 600, 10), at(-280, 690, 10), at(60, 660, 10), at(380, 680, 10), at(540, 730, 20)], 560, 1060, 18); tube_(w, P, [(0, 138), (0.3, 164), (0.7, 150), (1, 112)], "body", 48, 24, fur_, Z)
    c = at(640, 740, 150); f = W.unit(at(0.44, -0.24, 0.86)); s, u = hd(w, c, f, (128, 112, 112), 150, (32, 27, 32), lambda i, d: CAT)
    lump(w, c + f * 104 - u * 34, s, u, f, (56, 38, 32), 18, 26, lambda i, d: W.BLUE, "muzzle", 28); w.part = "nose"; w.plate(c + f * 142 - u * 16, f, s, (20, 26, 30), PAPER)
    for m in (-1, 1):
        eye_(w, c + s * m * 56 + u * 20 + f * 98, W.unit(f + s * m * 0.3), u, 42, MACHINE)
        for k in range(4):
            w.part = "ear"; w.plate(c + s * m * (78 + 5 * k) + u * (94 + 26 * k), W.unit(f + s * m * 0.2), u, (84 - 22 * k, 30, 25), W.BLUE if k in (0, 1) else CAT)
        for k in range(3):
            w.part = "whisker"; rd(w, [c + f * 112 + s * m * (66 + 34 * j) + u * (-32 + 13 * (k - 1) * (1 + 0.5 * j)) for j in range(4)], 11, 18, 33, W.BLUE)
    for x, z, y1, b in ((-560, 130, -330, -90), (-500, -170, -260, 60), (500, 140, -170, 110), (560, -150, -300, -40)):
        L = curve([at(x * 0.94, 560, z), at(x + 0.3 * b, 300, z * 1.1), at(x + b, 60, z * 1.3), at(x + b, y1, z * 1.5)], 520, 1060, 17); tube_(w, L, [(0, 96), (0.4, 62), (1, 46)], "leg", 36, 24, lambda t, a, i, q: W.BLUE if t > 0.86 or i % 7 == 0 else CAT, Z)
        lump(w, L[-1] + at(20, -14, 26), X, Y, Z, (60, 32, 70), 16, 34, lambda i, d: W.BLUE, "paw", 28)
    T = curve([at(-600, 640, 0), at(-740, 740, 10), at(-830, 640, 20), at(-900, 480, 30), at(-960, 560, 40)], 560, 1090, 20); tube_(w, T, [(0, 52), (1, 24)], "tail", 28, 26, fur_, Z)


def machine(w):
    for r in range(4):                                                     # and the long one
        y = -330 - 84 * r; z = 470 + 128 * r; n = 11 - (r == 3) * 10
        for i in range(n):
            x = (i - (n - 1) / 2) * 124 + 24 * (r % 2); p = at(x, y, z)
            if r == 3:
                w.part = "key"; rd(w, [at(-330 + 82 * k, y, z) for k in range(9)], 72, 44, 78, PAPER, normal=Y); continue
            if np.linalg.norm(p) > 1080:
                continue
            for q in range(6):
                a = q / 6 * math.tau; w.part = "key"; v = at(math.cos(a), 0, math.sin(a)); w.plate(p + v * 28, W.unit(Y + Z * 0.2), v, (30, 44, 34), PAPER if (i + r) % 4 else W.BLUE)
            w.part = "bar"; w.plate(p - Y * 62, Z, Y, (20, 22, 62), MACHINE)
    for i in range(-7, 8):                                                 # the front of it, and the sides
        for j in range(4):
            p = at(112 * i, -640 - 78 * j, 700 - 90 * j); w.part = "case"
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(Y * 0.7 + Z), X, (90, 22, 104), W.BLUE if (i + 2 * j) % 9 == 0 else MACHINE)
    for m in (-1, 1):
        for i in range(9):
            for j in range(9):
                p = at(780 * m, 260 - 104 * j, -460 + 104 * i); w.part = "case"
                if np.linalg.norm(p) < 1105 and (p @ Y) < 250 - 0.62 * ((p @ Z) + 460):
                    w.plate(p, X, Y, (96, 22, 96), W.BLUE if (i * 3 + j) % 9 == 0 else MACHINE)
    for k in range(-8, 9):                                                 # the roller, with a knob at each end
        for i in range(12):
            a = i / 12 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "roller"; w.plate(at(86 * k, 330, -500) + o * 98, o, X, (46, 26, 78), W.BLUE if k % 5 == 0 else MACHINE)
    for m in (-1, 1):
        ro_(w, "roller", at(850 * m, 330, -500), X, Y, 84, 12, 84, 44, MACHINE)
    for a0 in range(-6, 7):                                                # a fan of little arms, up to the ball
        a = math.radians(90 + 12.5 * a0); w.part = "arm"; rd(w, [at(math.cos(a) * (490 + 58 * k), -math.sin(a) * (490 + 58 * k) * 0.55 - 150, 300 - 60 * abs(a0)) for k in range(4)], 18, 30, 54, MACHINE)


def page(w):
    """he's got the title"""
    rows = ["GGGGG", "7777 ", "GG7GG"]
    for i in range(-7, 8):
        for j in range(12):
            p = at(86 * i, 420 + 60 * j, -610 - j * j); w.part = "page"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Z, X, (54, 14, 80), PAPER)
    for q, word in enumerate(rows):                                        # who's Gggggy
        for n, ch in enumerate(word):
            for r, row in enumerate(G5.get(ch, ())):
                for k, x in enumerate(row):
                    p = at(-((n - 2) * 210 + (k - 1.5) * 40), 900 - 250 * q - 40 * r, -540); w.part = "letter"
                    if x == "X" and 540 < np.linalg.norm(p) < 1118:
                        w.plate(p, Z, X, (36, 26, 36), W.BLUE)
    man_(w, at(-860, -330, -420), 400, W.unit(at(0.7, 0.1, 0.6)), PAPER, W.BLUE, "him")


def build(w):
    cat(w)
    machine(w)
    page(w)
    big_(w, at(640, 740, 150), 1.06, "head", "eye", "ear", "muzzle", "nose", "whisker")
    B.first(w, "eye", "nose", "whisker", "muzzle", "ear", "head", "paw", "leg", "body", "tail", "key", "arm", "bar", "letter", "roller", "himface", "him", "page", "case")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 300, 1450).tolist(), "target": at(40, 160, 0).tolist(), "fov": 82},
    "keys": {"pos": at(-300, -60, 1420).tolist(), "target": at(0, -160, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
