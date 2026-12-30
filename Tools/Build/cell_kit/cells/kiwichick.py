"""A kiwi chick being weighed in a bag, all fluff, with the core for its tummy and its feet sticking out of the bottom.

It's put on nine grams. It's furious.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kiwichick"
SEED = 1909
NAME = "It Has Put on Nine Grams and It Is Furious"
DESCRIPTION = "There's a man in a wood in New Zealand and it's the middle of the night. He's got a light on his head and he's got a chick. And he's to weigh it, it's every month, and when it's a kilo they'll stop worrying. Because there's stoats. And you can't put it on a scale, it walks off. So he's got a little bag and he's put it in the bag and he's hung it on a hook. And there's a beak come out of the top. And there's two feet come out of the bottom and they're running. It's not going anywhere, it's just going round. And he's trying to read the number. And he's said, stand still. And it's kicked him."
SUBJECT = "kiwi chick being weighed in a bag on a spring balance by a ranger"
PARTS = {"nucleus": "Pollen", "membrane": "Fronds", "cytoplasm": ("Leaf", "even"), "sky": "Laidthismorning"}
ORIGIN = {
    "maker": "a living kiwi who would like to be put down",
    "today": "a man with a light on his head",
    "needs": "a wood in New Zealand in the middle of the night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FERN, SCALE, KIWI = W.TEAMS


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

def ring_(a, r, z=0.0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def kiwi(w):
    n = 330
    for i, d in enumerate(W.fibonacci(n)):                                 # all fluff
        d = np.asarray(d); x, y, z = d; o = at(*d)
        if z > 0.60 or y > 0.86:
            continue
        r = 545 + 26 * ((i * 0.618) % 1); w.part = "fluff"; g = W.unit(np.cross(np.cross(o, -Y), o)); w.plate(o * r, W.unit(o + g * 0.25), g, (74, 40, 128), W.BLUE if i % 6 == 0 else KIWI)
    for i in range(54):                                                    # and it sticks out at the edge
        a = i / 54 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "tuft"
        if o @ Y < 0.80:
            rd(w, [o * (590 + 40 * k) + Z * 60 - Y * 8 * k * k for k in range(3 + i % 2)], 34, 32, 38, lambda k, *_: W.BLUE if k == 2 else KIWI, normal=Z)
    c = at(30, 720, 130); f = W.unit(at(0.52, -0.40, 0.76)); s, u = hd(w, c, f, (166, 156, 172), 320, (33, 26, 33), lambda i, d: W.BLUE if i % 9 == 0 else KIWI)
    for k in range(15):                                                    # there's a beak come out of the top
        w.part = "bill"; b = c + f * (168 + 28 * k) - u * (24 + 0.9 * k * k)
        for m in (-1, 1):
            w.plate(b + u * m * (17 - 0.6 * k), u * m, f, (52 - 2.0 * k, 32, 27), W.BLUE if k % 5 == 4 else SCALE)
    for m in (-1, 1):
        eye_(w, c + s * m * 138 + u * 26 + f * 74, W.unit(s * m + f * 0.6), u, 48, FERN)
        for g in range(4):
            w.part = "whisker"; rd(w, [c + f * 176 - u * 30 + s * m * (44 + 30 * k) + f * 12 * k + u * (g - 1.5) * 16 * k for k in range(5)], 7, 12, 29, W.BLUE)
        L = curve([at(210 * m, -500, 130), at((330 + 30 * m) * m, -660, 240), at((290 - 60 * m) * m, -790, 330 - 90 * m)], 520, 1040, 18); tube_(w, L, [(0, 96), (0.4, 72), (1, 62)], "leg", 32, 44, lambda t, a, i, q: W.BLUE if i % 4 == 0 else SCALE, Z)
        for j in range(3):                                                 # they're running
            v = W.unit(at(0.55 * (j - 1) + 0.2 * m, -0.30, 0.85)); w.part = "toe"; rd(w, [L[-1] + v * (30 + 36 * k) - Y * 4 * k * k for k in range(5)], 56, 64, 35, lambda k, *_: W.BLUE if k == 4 else SCALE)


def bag(w):
    for m in (-1, 1):                                                      # so he's got a little bag
        for q in range(3):
            a = math.radians((22, 50, 78)[q]); K = [at(620 * math.cos(t) * math.cos(a) * m, 620 * math.sin(t) - 30, 620 * math.cos(t) * math.sin(a) * (1 if q < 2 else -1)) for t in np.linspace(-1.2, 0.5, 26)]; w.part = "strap"
            if q != 1:
                rd(w, K, 66, 28, 42, lambda k, *_: W.BLUE if k % 5 == 0 else FERN)
        w.part = "cord"; rd(w, [at((590 - 46 * k) * m, 330 + 58 * k, -60) for k in range(12)], 60, 60, 72, lambda k, *_: W.BLUE if k % 4 == 0 else SCALE)
    hoop_(w, at(0, 960, -100), X, Y, 110, "dial", 100, 64, lambda i: SCALE, 600, 1100)
    w.part = "needle"; rd(w, [at(-12 * k, 930 + 24 * k, -40) for k in range(4)], 26, 40, 26, W.BLUE)
    for t in range(12):
        a = t / 12 * math.tau; w.part = "needle"; w.plate(at(0, 960, -60) + ring_(a, 66), Z, ring_(a, 1), (18, 34, 26), SCALE if t % 3 else W.BLUE)


def wood(w):
    h, s = man_(w, at(-800, -420, 330), 460, W.unit(at(0.7, 0.2, 0.55)), FERN, SCALE, "ranger"); f = W.unit(at(0.7, 0.2, 0.55)); w.part = "torch"; w.plate(h + f * 92 + Y * 56, f, Y, (54, 38, 54), W.BLUE)
    A = curve([at(-700, -60, 330), at(-640, 240, 330), at(-420, 540, 170)], 610, 1000, 18); w.part = "sleeve"; rd(w, [p for p in A if np.linalg.norm(p - at(0, 720, 130)) > 300], 62, 62, 18, lambda k, *_: W.BLUE if k % 8 == 0 else FERN)
    for q in range(13):                                                    # ferns
        a = math.radians((196, 218, 240, 262, 284, 306, 328, 350, 12, 34, 170, 148, 56)[q]); o = X * math.cos(a) + Y * math.sin(a); b = o * 640 - Z * 430 if q % 2 else o * 760 - Z * 120; v = W.unit(o + Y * 0.3 + Z * 0.16); n = W.unit(np.cross(v, Z))
        C = [b + v * 46 * k + Z * 7 * k * k - Y * 2 * k * k for k in range(11)]; C = [p for p in C if np.linalg.norm(p) < 1075]; w.part = "frond"; rd(w, C, 26, 30, 46, FERN)
        for k, p in enumerate(C):
            for m in (-1, 1):
                L = 150 * math.sin(math.pi * (k + 1.4) / 12); w.part = "leaf"; w.plate(p + n * m * (20 + L * 0.5), W.unit(Z - v * 0.3), W.unit(n * m + v * 0.45), (36, 12, L), W.BLUE if (k + q) % 6 == 0 else FERN)
    floor_(w, -880, FERN, "earth", th=10)


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def build(w):
    kiwi(w)
    big_(w, at(30, 690, 130), 1.28, "head", "bill", "eye", "whisker")
    bag(w)
    wood(w)
    B.first(w, "eye", "whisker", "bill", "head", "toe", "leg", "torch", "needle", "dial", "strap", "cord", "tuft", "fluff", "sleeve", "rangerface", "ranger", "frond", "leaf", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 760, 1300).tolist(), "target": at(140, 560, 220).tolist(), "fov": 76},
    "feet": {"pos": at(-260, -520, 1180).tolist(), "target": at(0, -620, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Mouse", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
