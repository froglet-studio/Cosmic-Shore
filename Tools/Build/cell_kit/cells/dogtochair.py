"""A dog sat outside a shop under the core, tied to a chair, and the chair's come too.

It's gone about as far as it wanted to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogtochair"
SEED = 1800
NAME = "She Said Stay, So It Brought the Chair"
DESCRIPTION = "There's a dog tied up outside a cafe. She's put the lead round the leg of a chair, one of them metal ones, and she's said stay there, I'll be one minute. And there's been a pigeon. And it's set off, and the chair's come. And it makes a right noise, a metal chair, on a pavement. And the dog's heard that, and it's thought, there's something behind me. So it's gone faster. And so's the chair. And it's gone down the high street, past the bank and past the butcher's, with everybody stood back, and this chair after it, on its side, with sparks. And it's gone right the way round by the church and come back up to the cafe. And it's sat down. And she's come out with her coffee and it's just where she left it. She's said good boy. She's thought, that chair's seen better days."
SUBJECT = "a dog tied to a metal cafe chair that runs off dragging the chair"
PARTS = {"nucleus": "Itfoldsout", "membrane": "Abitoverdressed", "cytoplasm": ("Feather", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "a living dog who thought there was something behind it",
    "today": "somebody who said she would be one minute",
    "needs": "a high street with a cafe, a bank and a butcher's on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, CHAIR, DOG = W.TEAMS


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


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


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


def dog(w):                                                                # so it's gone faster
    P = curve([at(-430, 610, 60), at(-200, 660, 80), at(140, 650, 100), at(400, 640, 130)], 590, 900, 20); tube_(w, P, [(0, 122), (0.35, 124), (0.8, 160), (1, 126)], "body", 38, 24, lambda t, f, i, q: W.BLUE if 0.42 < t < 0.60 and i % 2 == 0 else DOG, Z)
    c = at(580, 700, 330); f = W.unit(at(0.42, -0.22, 0.88)); s, u = hd(w, c, f, (132, 128, 134), 230, (31, 26, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.24 and d[1] > -0.1 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 64 + u * 34 + f * 112, W.unit(f + s * m * 0.4), u, 50, STREET); w.part = "ear"
        rd(w, [c + s * m * (126 + 24 * k) + u * (74 + 12 * k - 7 * k * k) for k in range(6)], 72, 30, 28, lambda k, *_: W.BLUE if k == 5 else DOG, taper=lambda t: 0.8 + 0.4 * t, normal=f)
    for g in range(4):
        R = 66 - 4 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (118 + 27 * g) - u * 34 + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26), W.BLUE)
    lump(w, c + f * 232 - u * 8, s, u, f, (38, 28, 24), 14, 25, lambda i, d: STREET, "nose"); w.part = "tongue"; rd(w, [c + f * (196 + 6 * k) - u * (104 + 26 * k) + s * 14 for k in range(4)], 50, 24, 25, CHAIR, normal=f)
    for K in ((at(330, 560, 200), at(560, 300, 290), at(800, 170, 330), at(900, -40, 350)), (at(400, 560, 20), at(640, 330, -30), at(850, 330, -30), at(990, 180, -20)), (at(-400, 560, 190), at(-560, 280, 270), at(-740, 60, 280), at(-660, -190, 320)), (at(-460, 560, -20), at(-700, 360, -60), at(-880, 240, -60), at(-990, 60, -40))):
        L = curve(list(K), 540, 1080, 20); tube_(w, L, [(0, 116), (0.45, 74), (1, 46)], "leg", 32, 24, lambda t, f1, i, q: W.BLUE if t > 0.82 else DOG, Z)
        lump(w, L[-1] + at(16, -18, 10), X, Y, Z, (62, 34, 46), 20, 28, lambda i, d: W.BLUE, "paw")
    T = curve([at(-500, 660, 60), at(-660, 780, 70), at(-690, 900, 90)], 640, 1090, 20); tube_(w, T, [(0, 52), (1, 34)], "tail", 26, 24, lambda t, f, i, q: W.BLUE if t > 0.7 else DOG, Z)
    w.part = "collar"; e = at(470, 650, 180); d = W.unit(at(0.6, 0.1, 0.7)); g1 = W.unit(np.cross(d, Y)); g2 = np.cross(g1, d)
    for i in range(20):
        a = i / 20 * math.tau; o = g1 * math.cos(a) + g2 * math.sin(a); w.part = "collar"; w.plate(e + o * 150, o, d, (math.tau * 150 / 20 * 0.9, 40, 46), CHAIR)


def chair(w):                                                              # and so's the chair
    c = at(-360, -560, 330); a = W.unit(at(0.86, 0.50, 0.1)); b = W.unit(np.cross(Z, a)); n = Z
    def bar(p, q, k=34):
        m = max(4, int(np.linalg.norm(q - p) / 36)); w.part = "chair"; rd(w, [p + (q - p) * i / (m - 1) for i in range(m)], k * 1.2, 60, 36, lambda i, *_: W.BLUE if i % 6 == 5 else CHAIR)
    for j in range(5):
        for i in range(6):
            w.part = "seat"; w.plate(c + a * 52 * (i - 2.5) + b * 18 * (j - 2) + Z * 50 * (j - 2), b, a, (46, 34, 48), W.BLUE if j == 2 else CHAIR)
    for i in (-1, 1):
        for j in (-1, 1):
            r = c + a * 140 * i + Z * 110 * j; bar(r, r - b * 270 + a * 34 * i)
        bar(c + a * -140 + Z * 110 * i, c + a * -210 + b * 330 + Z * 110 * i)
    for k in range(4):
        bar(c + a * (-160 - 14 * k) + b * (120 + 66 * k) - Z * 110, c + a * (-160 - 14 * k) + b * (120 + 66 * k) + Z * 110, 44)
    L = [at(470, 510, 330), at(640, 200, 470), at(560, -220, 540), at(240, -480, 500), at(-160, -540, 420)]; w.part = "lead"; rd(w, W.resample(curve(L, 560, 900, 26), 36), 42, 50, 34, lambda k, *_: W.BLUE if k % 5 == 0 else CHAIR)
    for q in range(14):                                                    # with sparks
        d = W.unit(at(-0.9 + 0.05 * (q % 4), 0.1 + 0.11 * (q % 7), 0.3 * math.sin(q * 2.1))); w.part = "spark"; rd(w, [at(-600, -690, 330) + d * (50 + 34 * (q % 3) + 30 * k) for k in range(3)], 15, 15, 27, W.BLUE if q % 2 else CHAIR)


def street(w):
    slab(w, "pavement", at(60, -830, 60), X * 1300, Z * 900, 17, 12, ANY, lambda i, j: W.BLUE if (i + 2 * j) % 7 == 0 else STREET, 10)
    for q in range(5):                                                     # past the bank and past the butcher's
        x = -640 + 320 * q; H = (560, 660, 520, 700, 580)[q]
        slab(w, "shopfront", at(x, -640 + H / 2, -700), X * 290, Y * H, 5, int(H / 66), ANY, lambda i, j, q=q, H=H: W.BLUE if j in (2, 3) and i in (1, 2, 3) and q % 2 == 0 or j == 4 else STREET, 10)
        w.part = "awning"; rd(w, [at(x - 116 + 46 * k, -350, -640) for k in range(6)], 46, 90, 42, lambda k, *_: W.BLUE if k % 2 else STREET)
    for q, x in enumerate((-900, 860)):                                    # and everybody stood back
        man_(w, at(x, -560, -160), 260, W.unit(at(-x / 900, 0.1, 0.5)), STREET, STREET, "folk")


def build(w):
    dog(w)
    chair(w)
    street(w)
    B.first(w, "eye", "nose", "tongue", "muzzle", "ear", "head", "collar", "paw", "leg", "tail", "body", "lead", "seat", "chair", "spark", "folkface", "folk", "awning", "shopfront", "pavement")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 680, 1220).tolist(), "target": at(400, 560, 260).tolist(), "fov": 78},
    "chair": {"pos": at(-520, -380, 1140).tolist(), "target": at(-260, -420, 280).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Bee", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
