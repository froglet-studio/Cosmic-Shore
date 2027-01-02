"""Two swans making a nest out of what there is, and the core's the egg.

There's a traffic cone. They've used it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swanrubbish"
SEED = 2055
NAME = "They Have Done Very Well With What There Is"
DESCRIPTION = "Two swans making a nest out of what there is, and the core's the egg. It's a canal behind a retail park. There isn't a reed for two miles. And there's a crisp packet, and there's a bit of blue rope, and there's half a sign, and there's a traffic cone that somebody's thrown in, and he brings it. He brings it and she looks at it and she puts it where it goes. And he's gone for another. And they've been let down before. It was washed out last year, and the year before that it was boys. And it's got a cone at each corner. And she's sat down on it. And he's stood there with a straw."
SUBJECT = "Two mute swans building a nest from litter, rubbish and a traffic cone on a canal"
PARTS = {"nucleus": "Stillorsparkling", "membrane": "Millpond", "cytoplasm": ("Petal", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "two living swans who are not fussy",
    "today": "everybody who dropped something",
    "needs": "a canal behind some shops",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUBBISH, CANAL, SWAN = W.TEAMS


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



def swans(w):
    for m in (-1, 1):
        P = curve([at(960 * m, 10, -300), at(860 * m, -200, -180), at(700 * m, -290, 0), at(640 * m, -250, 200)], 640, 1080, 18); tube_(w, P, [(0, 30), (0.25, 120), (0.6, 176), (0.9, 150), (1, 96)], "body", 50, 11, fur(SWAN, 9), Y)
        N = curve([at(640 * m, -200, 260), at(700 * m, 60, 330), at(690 * m, 330, 250), at(560 * m, 560, 130), at(400 * m, 700, 100)], 600, 960, 17); tube_(w, N, [(0, 104), (0.35, 62), (1, 50)], "neck", 34, 16, lambda t, a, i, q: W.BLUE if i % 8 == 7 else SWAN, Z)
        c = at(330 * m, 730, 110); f = W.unit(at(-0.72 * m, -0.56, 0.40)); s, u = hd(w, c, f, (74, 72, 90), 110, (27, 22, 27), lambda i, d: SWAN)
        for k in range(5):
            w.part = "bill"; w.plate(c + f * (92 + 25 * k) - u * (4 + 5 * k), W.unit(u + f * 0.15), f, (52 - 5 * k, 46 - 5 * k, 26), RUBBISH if k else W.BLUE)
        for g in (-1, 1):
            eye_(w, c + s * g * 64 + u * 16 + f * 32, W.unit(s * g + f * 0.3), u, 32, RUBBISH)
        for r in range(4):
            for k in range(8 - r):
                p = at((900 - 62 * k) * m, 30 + 46 * r - 26 * k + 12 * abs(k - 3), 34 * r - 30 + 26 * k); w.part = "wing"
                if 560 < np.linalg.norm(p) < 1090:
                    w.plate(p + at(60 * m, 0, 0), W.unit(at(0.7 * m, 0.4, 0.8)), W.unit(at(0.6 * m, 1, 0)), (54, 22, 112), W.BLUE if (k + r) % 4 == 0 else SWAN)
        if m > 0:                                                          # he has found a straw
            w.part = "straw"; rd(w, [c + f * 196 - u * 20 + s * (36 * k - 144) for k in range(9)], 24, 24, 34, lambda k, *_: W.BLUE if k % 3 == 0 else RUBBISH)


def nest(w):
    for k in range(190):
        a = k * W.GOLDEN; q = (k * 0.7549) % 1; R = 470 + 150 * q; y = -210 - 230 * ((k * 0.5698) % 1); p = at(R * math.cos(a), y, R * math.sin(a)); t = W.unit(at(-math.sin(a), 0.35 * math.sin(7 * k), math.cos(a))); w.part = "twig"
        w.plate(p, W.unit(at(math.cos(a), 0.3, math.sin(a))), t, (32, 30, 116), W.BLUE if k % 6 == 0 else RUBBISH)
    for q in range(4):                                                     # one at each corner
        a = 0.62 + math.pi / 2 * q; b = at(700 * math.cos(a), -430, 700 * math.sin(a))
        for g in range(6):
            R = 92 - 14 * g
            for i in range(9):
                t = i / 9 * math.tau; w.part = "cone"; w.plate(b + X * R * math.cos(t) + Z * R * math.sin(t) + Y * 44 * g, W.unit(at(math.cos(t), 0.3, math.sin(t))), Y, (math.tau * R / 9 * 0.86, 24, 38), W.BLUE if g in (2, 4) else RUBBISH)
    L = [at((640 + 40 * math.sin(4 * a)) * math.cos(a), -200 + 34 * math.sin(5 * a), (640 + 40 * math.sin(4 * a)) * math.sin(a)) for a in [0.05 * k for k in range(112)]]; w.part = "rope"; rd(w, L, 34, 34, 30, lambda k, *_: W.BLUE if k % 4 == 0 else CANAL)
    c = at(60, -330, 800)                                                  # it says no something
    for i in range(18):
        a = i / 18 * math.tau; o = X * math.cos(a) + W.unit(at(0, 1, -0.4)) * math.sin(a); w.part = "sign"; w.plate(c + o * 104, W.unit(at(0, 0.4, 1)), o, (33, 26, 34), RUBBISH)
    w.part = "sign"; rd(w, [c + (X * 0.7 + W.unit(at(0, 1, -0.4)) * 0.7) * (32 * k - 64) for k in range(5)], 26, 26, 30, W.BLUE)


def canal(w):
    for r in range(6):
        R = 560 + 92 * r; n = int(math.tau * R / 130)
        for i in range(n):
            a = i / n * math.tau + 0.1 * r; p = at(R * math.cos(a), -520 + 14 * math.sin(4 * a + r), R * math.sin(a)); w.part = "canal"
            if np.linalg.norm(p) < 1130:
                w.plate(p, Y, W.unit(at(math.cos(a), 0, math.sin(a))), (118, 22, 84), W.BLUE if (i + 2 * r) % 9 == 0 else CANAL)


def build(w):
    swans(w)
    nest(w)
    canal(w)
    B.first(w, "eye", "bill", "straw", "head", "neck", "wing", "body", "sign", "cone", "rope", "twig", "canal")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 560, 1460).tolist(), "target": at(0, 240, 40).tolist(), "fov": 76},
    "nest": {"pos": at(620, -60, 1300).tolist(), "target": at(0, -60, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swan", "Mass"), ("Dragonfly", "Time"), ("Beetle", "Charge"), ("Minnow", "Space"))]
HIVES = []
