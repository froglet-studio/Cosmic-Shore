"""A dog that has been painted as a tiger, stood over the core, and two monkeys up a coffee bush who aren't sure.

Its tail's going. Tigers don't do that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tigerdog"
SEED = 1898
NAME = "It Has Been Told Not to Wag"
DESCRIPTION = "There's a man in India and he's got coffee. And there's monkeys, they come down in the morning and they have the lot. And he's put a toy tiger out, a big fluffy one, and it worked. It worked for a week, and then the sun got at it, it went pink. And he's looked at the dog. It's a yellow dog. And he's got some hair dye, his wife's, it's black. And he's done it stripes. It's held still, it's thought it was lovely, all that attention. And he's took it out in the coffee. And the monkeys have come down the tree, and they've seen it. And they've gone. All forty of them, straight back up. And it's seen them. And it's thought, friends. And its tail's going. And he's said, stop it, stop wagging. And they've stopped up there. And one of them's come down one branch."
SUBJECT = "dog painted with tiger stripes in hair dye to frighten monkeys off a coffee farm in India"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Shewentupherself", "cytoplasm": ("Leaf", "even"), "sky": "Heknowstheway"}
ORIGIN = {
    "maker": "a living dog who thinks that they are friends",
    "today": "a man with a bottle of his wife's hair dye",
    "needs": "a coffee farm in India, first thing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COFFEE, STRIPE, DOG = W.TEAMS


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


def dog_(w, c, f, k, DOG, DARK, long=5, ear=1):
    """a dog's head: c its middle, f where it looks, k how big, ear 1 hangs down and -1 stands up"""
    s, u = hd(w, c, f, (140 * k, 134 * k, 134 * k), int(230 * k), (31 * max(k, 0.8), 26, 31 * max(k, 0.8)), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 * k + u * 32 * k + f * 114 * k, W.unit(f + s * m * 0.4), u, 52 * k, DARK); w.part = "ear"
        rd(w, [c + s * m * (128 + 14 * j) * k + u * (70 - 30 * j) * k for j in range(7)] if ear > 0 else [c + s * m * (76 + 5 * j) * k + u * (138 + 27 * j) * k for j in range(5)], 72 * k, 32, 29 * k, lambda j, *_: W.BLUE if j % 3 == 2 else DOG, taper=(lambda t: 0.8 + 0.4 * t) if ear > 0 else (lambda t: 1.2 - 0.9 * t), normal=f)
    for g in range(long):
        R = (68 - 4 * g) * k
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (122 + 27 * g) * k - u * 34 * k + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26 * k), W.BLUE)
    lump(w, c + f * (112 + 27 * long) * k - u * 14 * k, s, u, f, (40 * k, 30 * k, 26 * k), 13, 25, lambda i, d: DARK, "nose"); return s, u

def tiger(w):
    P = [at(x, 640 + 22 * math.cos(x * 0.006), 0) for x in range(-470, 391, 20)]; tube_(w, W.resample(np.array(P), 18), [(0, 150), (0.35, 196), (0.8, 214), (1, 170)], "body", 44, 13, lambda t, a, i, q: STRIPE if (i + abs(q - 9) // 4) % 5 == 0 else DOG, Z)
    for x, z, k in ((-500, 130, 0), (-480, -170, 1), (485, 140, 1), (500, -160, 0)):
        n = 38; tube_(w, W.resample(np.array([at(x - 34 * math.sin(j * 0.17) * (x < 0), 520 - 30 * j, z) for j in range(n)]), 18), [(0, 96), (0.4, 58), (1, 62)], "leg", 32, 15, lambda t, a, i, q, k=k: W.BLUE if t > 0.9 else STRIPE if (i + k) % 7 == 0 else DOG, Z)
    N = curve([at(380, 690, 40), at(500, 760, 140), at(560, 760, 220)], 600, 1000, 18); tube_(w, N, [(0, 160), (1, 126)], "neck", 40, 13, lambda t, a, i, q: STRIPE if i % 4 == 0 else DOG, Z)
    c = at(570, 720, 320); f = W.unit(at(0.16, -0.32, 0.93)); s, u = dog_(w, c, f, 1.12, DOG, COFFEE)
    for q in range(3):                                                     # it's his wife's hair dye
        for m in (-1, 1):
            w.part = "mark"; rd(w, [c + s * m * (24 + 30 * k) + u * (112 + 24 * q - 8 * k) + f * (112 - 46 * q - 12 * k) for k in range(3)], 22, 46, 30, STRIPE, normal=W.unit(u + f))
            rd(w, [c + s * m * (138 - 4 * k) - u * (6 + 30 * q) + f * (30 + 28 * k - 6 * q) for k in range(3)], 20, 44, 27, STRIPE, normal=s * m)
    w.part = "tongue"; rd(w, [c + f * (226 - 6 * k) - u * (92 + 28 * k) for k in range(4)], 58, 30, 27, STRIPE, normal=f)
    T = curve([at(-520, 720, 0), at(-680, 800, 30), at(-760, 700, 90)], 600, 1060, 18); tube_(w, T, [(0, 64), (1, 34)], "tail", 28, 22, lambda t, a, i, q: STRIPE if i % 4 == 0 else DOG, Z)
    for m in (-1, 1):                                                      # its tail's going
        for q in range(2):
            w.part = "wag"; rd(w, [p for p in (at(-740 - 60 * math.cos(b), 690 + (150 + 50 * q) * math.sin(b) , 130 + 130 * m) for b in np.linspace(-0.9, 0.9, 9)) if np.linalg.norm(p) < 1105], 18, 30, 36, W.BLUE, normal=Z)


def monkey(w, b, k, f):
    s, u = hd(w, b, f, (88 * k, 84 * k, 84 * k), 90, (31, 28, 31), lambda i, d: W.BLUE if d[2] > 0.62 else STRIPE, "monkey")
    for m in (-1, 1):
        eye_(w, b + s * m * 34 * k + u * 12 + f * 92 * k, f, u, 32, COFFEE, "meye"); lump(w, b + s * m * 100 * k + u * 6, s, u, f, (32, 40, 22), 9, 28, lambda i, d: STRIPE, "mear", 28)
        A = curve([b + s * m * 60 - u * 130, b + s * m * 170 - u * 90, b + s * m * 180 + u * 90], 560, 1080, 18); tube_(w, A, [(0, 36), (1, 26)], "marm", 26, 28, lambda t, a, i, q: STRIPE, f)
    P = [b - u * (80 + 20 * j) for j in range(11)]; tube_(w, W.resample(np.array(P), 18), [(0, 60), (0.6, 96), (1, 60)], "mbody", 34, 28, lambda t, a, i, q: W.BLUE if i % 5 == 0 else STRIPE, f)
    w.part = "mtail"; rd(w, [b - u * (290 + 34 * j) + s * 40 * math.sin(j * 0.7) for j in range(9)], 28, 34, 34, STRIPE)


def farm(w):
    monkey(w, at(-860, 330, 330), 1.0, W.unit(at(0.55, 0.0, 0.83)))
    monkey(w, at(-640, -60, -640), 1.1, W.unit(at(0.35, 0.1, 0.93)))
    for q, (x, z, h) in enumerate(((-800, 120, 15), (820, -60, 16), (-300, -780, 17), (420, -760, 18), (880, 330, 9))):
        w.part = "trunk"; T = [at(x + 24 * math.sin(k * 0.5 + q), -640 + 62 * k, z) for k in range(h)]; rd(w, [p for p in T if np.linalg.norm(p) < 1085], 44, 44, 60, COFFEE)
        for k in range(2, h):
            for m in (-1, 1):
                for j in range(2):
                    a = k * 1.4 + q; v = W.unit(at(m * math.cos(a), 0.25, m * math.sin(a))); p = T[k] + v * (70 + 92 * j); w.part = "leaf"
                    if 540 < np.linalg.norm(p) < 1085 and np.linalg.norm(p - at(-860, 230, 330)) > 200:
                        w.plate(p, W.unit(Y + v * -0.4 + Z * 0.5), v, (64 - 12 * j, 28, 90), W.BLUE if (k + j) % 5 == 0 else COFFEE)
                b = T[k] + at(30 * m, 0, 52)
                if k % 2 and 540 < np.linalg.norm(b) < 1070:
                    lump(w, b, X, Y, Z, (27, 27, 27), 7, 26, lambda i, d: STRIPE, "berry", 28)
    floor_(w, -760, COFFEE, "earth", th=22)
    man_(w, at(560, -720, 620), 300, W.unit(at(-0.1, 0.8, 0.5)), COFFEE, DOG, "man")


def build(w):
    tiger(w)
    farm(w)
    B.first(w, "nose", "eye", "tongue", "mark", "muzzle", "ear", "head", "neck", "tail", "wag", "leg", "body", "meye", "mear", "monkey", "marm", "mbody", "mtail", "berry", "trunk", "leaf", "manface", "man", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 800, 1290).tolist(), "target": at(480, 620, 180).tolist(), "fov": 74},
    "monkey": {"pos": at(-560, 420, 1240).tolist(), "target": at(-760, 240, 300).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Macaw", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
