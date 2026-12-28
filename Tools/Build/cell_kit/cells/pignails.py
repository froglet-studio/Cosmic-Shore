"""A pig in a beauty parlour having its trotters painted, and the core's the hood of the hairdryer.

It's gone for the red. It'll only show when it's walking away.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pignails"
SEED = 2163
NAME = "It Would Like Them Dry before It Goes Back In"
DESCRIPTION = "A pig sat back in the big chair with its trotters out on a towel each, and the core's the lamp that dries them. It's got a show on the Saturday. It's walked past that window every day with its nose on the glass, and there was a gap at ten past two. She's not done a pig. She's asked it if it's going anywhere nice. And it's told her, it told her all of it. It said about the farmer, and it said about the gate, and what the goose had said. And she's stopped with the brush in the air, and she's said, no. She never. There's two under the dryers have took their magazines down. It's gone back up the lane walking on its heels. It got second. The judge said that it lost it on the ears, but he'd never seen a turn like it."
SUBJECT = "a pig having its trotters painted in a beauty parlour, a manicure"
PARTS = {"nucleus": "Parasols", "membrane": "Fronds", "cytoplasm": ("Petal", "even"), "sky": "Leadlight"}
ORIGIN = {
    "maker": "a living pig that's got a show on Saturday",
    "today": "a lady that's not done a pig before",
    "needs": "a parlour with a gap at ten past two",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARLOUR, TOWEL, PIG = W.TEAMS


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



def sit_(w, C, m0=1.0, foot=None, wide=600, low=-480, sh=470, th=11):
    """somebody sat up behind the core with an arm down each side of it"""
    P = curve([at(0, -380, -560), at(0, 60, -700), at(0, 420, -520), at(0, 590, -250)], 620, 900, 18); tube_(w, P, [(0, 250 * m0), (0.5, 250 * m0), (1, 170 * m0)], "body", 54, 9, fur(C, 17), Z)
    for m in (-1, 1):
        L = curve([at(180 * m, sh + 30, -300), at((wide - 90) * m, sh - 110, -20), at(wide * m, 0, 200), at((wide - 50) * m, low, 330)], 540, 980, 18)
        tube_(w, L, [(0, 136 * m0), (0.4, 92 * m0), (0.8, 74 * m0), (1, 84 * m0)], "leg", 40, th, lambda t, a, i, q: (W.BLUE if foot is None else foot) if t > 0.88 else W.BLUE if i % 8 == 0 else C, Z)
        w.part = "paw"; w.plate(L[-1] + W.unit(L[-1] - L[-2]) * 26, W.unit(L[-1] - L[-2]), Z, (110 * m0, 26, 110 * m0), W.BLUE)



def pig(w):
    """it told her all of it"""
    sit_(w, PIG, 1.2, None, 660, -140, 450, 11)
    c = at(0, 680, 180); f = W.unit(at(-0.14, -0.26, 0.95)); s, u = hd(w, c, f, (176, 168, 156), 260, (37, 28, 37), lambda i, d: PIG); snout_(w, c, s, u, f, 96, -2, 4, 130, 30, 14, lambda g, i: PIG if g < 3 else W.BLUE, "muzzle", 13); e = c + f * 246 - u * 44
    for i in range(20):                                                    # a plate for a nose
        r = 78 * math.sqrt((i + 0.5) / 20); a = i * W.GOLDEN; p = e + s * r * math.cos(a) + u * r * 0.86 * math.sin(a); hole = abs(abs((p - e) @ s) - 28) < 17 and abs((p - e) @ u) < 26; w.part = "nose"; w.plate(p, f, u, (31, 28, 31), PARLOUR if hole else W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 46 + f * 124, W.unit(s * m * 0.6 + f), u, 44, PARLOUR)
        for g in range(3):
            w.part = "lash"; w.plate(c + s * m * (80 + 22 * g) + u * 86 + f * (128 - 8 * g), W.unit(f + s * m * 0.4), W.unit(u + s * m * 0.3 * g), (13, 26, 32), PARLOUR)
        for k in range(5):                                                 # flopped over
            t = k / 4; hw = 88 * (1 - 0.72 * t)
            for g in (-1, 0, 1):
                w.part = "ear"; p = c + s * m * (112 + 58 * t) + u * (134 + 60 * math.sin(t * 2.6) - 40 * t) + f * (6 + 84 * t) + s * g * hw * 0.62
                if np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(f + u * 0.5 * (t - 0.4)), W.unit(u - f * t), (hw * 0.58, 28, 40), W.BLUE if g == 0 and 0 < k < 4 else PIG)
        w.part = "smile"; rd(w, [c + f * (182 - 9 * k) + s * m * (14 + 24 * k) - u * (112 - 3 * k * k) for k in range(5)], 14, 26, 24, PARLOUR)
        b = at(620 * m, -190, 430)                                         # one on a towel each
        for d in (-1, 1):
            for r in range(4):
                for i in range(9):
                    a = i / 9 * math.tau; o = X * math.cos(a) + Z * math.sin(a); R = 48 - 5 * r; w.part = "nail"; w.plate(b + X * d * (44 + 5 * r) + o * R - Y * (20 + 34 * r) + Z * 14 * r, W.unit(o + Y * -0.2), Y, (math.tau * R / 9 * 0.9, 28, 34), PARLOUR if r > 0 else W.BLUE)
        for i in range(-3, 4):
            for j in range(-2, 3):
                w.part = "cushion"; w.plate(b + at(54 * i, -196 - 7 * i * i * 0.6 - 9 * j * j, 58 * j + 20), W.unit(Y + X * 0.10 * i), X, (50, 52, 54), W.BLUE if abs(i) == 3 or j == 0 else TOWEL)
        for k in range(5):
            w.part = "cushion"; w.plate(b + at(0, -270 - 62 * k, 0), Z, Y, (60, 60, 54), W.BLUE if k % 2 else TOWEL)


def parlour(w):
    floor_(w, -620, PARLOUR, "lino", 900, 12)
    man_(w, at(890, -600, 420), 420, W.unit(at(-0.8, 0.2, -0.1)), TOWEL, W.BLUE, "her"); w.part = "brush"; rd(w, [at(800 - 26 * k, -250 - 6 * k, 470) for k in range(5)], 24, 28, 27, lambda k, *_: PARLOUR if k == 4 else W.BLUE)
    for q in range(5):                                                     # bottles, it's gone for the red
        for r in range(3):
            for i in range(7):
                a = i / 7 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "bottle"; b = at(-190 + 95 * q, -590, 830 - 12 * (q - 2) ** 2)
                w.plate(b + o * 26 + Y * 34 * r, o, Y, (24, 24, 32), W.BLUE if r == 2 else (PARLOUR, TOWEL)[q % 2])
        w.part = "bottle"; rd(w, [b + Y * (106 + 26 * k) for k in range(3)], 24, 24, 25, PARLOUR if q % 2 else TOWEL)
    for m, x in ((-1, -760), (1, 760)):                                    # two under the dryers
        man_(w, at(x, -560, -420), 420, W.unit(at(-0.5 * m, 0.2, 0.8)), TOWEL, W.BLUE, "lady")
        for r in range(4):
            n = 16 - 3 * r; e = 0.2 + 0.36 * r
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)); w.part = "hood"; p = at(x, -80, -420) + o * 130
                if np.linalg.norm(p) < 1112:
                    w.plate(p, o, Y, (130 * math.tau * math.cos(e) / n * 0.86, 26, 48), W.BLUE if r == 0 else TOWEL)


def build(w):
    pig(w)
    big_(w, at(0, 680, 180), 1.1, "head", "eye", "ear", "muzzle", "nose", "lash", "smile")
    parlour(w)
    B.first(w, "eye", "nose", "lash", "smile", "muzzle", "ear", "head", "nail", "paw", "leg", "body", "cushion", "herface", "brush", "her", "ladyface", "lady", "hood", "bottle", "lino")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 200, 1470).tolist(), "target": at(0, 80, 0).tolist(), "fov": 84},
    "side": {"pos": at(960, 260, 1000).tolist(), "target": at(60, 0, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
