"""A donkey coming down a mountain straight at you, over the core, with two lambs in each side of its coat.

It used to carry firewood. That didn't say anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeylambs"
SEED = 1926
NAME = "They Are Not Heavy, They Are Just All Talking at Once"
DESCRIPTION = "It's spring and it's Italy, and the sheep are going up the mountain for the summer. And the lambs were only born last week, they've not got the legs for it. So there's a donkey. And somebody's made it a coat with pockets in. And there's two in one side and two in the other, and they've got their heads out. And they've not shut up since Thursday. And the donkey's got its ears back. And at every corner it stops, and the man lifts them out, and he gives them back to their mothers for a drink. And then they've all got to go back in the right pocket. And there's always one gets in twice. And the donkey's stood there. It's looking at the view. It's thinking about firewood."
SUBJECT = "donkey carrying newborn lambs in the pockets of a saddle coat, Italian shepherds moving the flock up the mountain in spring"
PARTS = {"nucleus": "Pagefour", "membrane": "Straightfromthesheep", "cytoplasm": ("Clover", "even"), "sky": "Tophalfopen"}
ORIGIN = {
    "maker": "a living donkey with four lambs in its coat",
    "today": "a shepherd with a stick",
    "needs": "a mountain in Italy in the spring",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, SHEPHERD, DONKEY = W.TEAMS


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

def donkey(w):
    P = curve([at(0, 560, 130), at(0, 610, -100), at(0, 640, -380), at(0, 520, -640)], 640, 900, 18); tube_(w, P, [(0, 150), (0.4, 186), (1, 180)], "body", 48, 14, fur(DONKEY), Y)
    N = curve([at(0, 600, 160), at(0, 700, 240), at(0, 760, 290)], 640, 960, 18); tube_(w, N, [(0, 140), (1, 116)], "neck", 40, 18, fur(DONKEY), Y)
    c = at(30, 770, 330); f = W.unit(at(0.24, -0.56, 0.80)); s, u = hd(w, c, f, (124, 122, 150), 220, (32, 27, 32), lambda i, d: DONKEY)
    snout_(w, c, s, u, f, 88, 2, 7, 128, 28, 20, lambda g, i: W.BLUE if g > 3 else DONKEY, k=12); lump(w, c + f * 336 - u * 22, s, u, f, (76, 58, 26), 24, 31, lambda i, d: W.BLUE, "nose", 30)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * 366 + s * m * 34 - u * 14, f, u, (26, 30, 34), SHEPHERD)
        eye_(w, c + s * m * 104 + u * 34 + f * 66, W.unit(s * m * 0.8 + f + u * 0.4), u, 52, SHEPHERD)
        b = c + s * m * 66 + u * 104 - f * 30; v = W.unit(u * 0.8 + s * m * 0.85 - f * 0.1)      # it's got its ears back
        for j in (-1, 0, 1):
            w.part = "ear"; rd(w, [b + v * 36 * k + np.cross(f, v) * j * 44 * math.sin(math.pi * (k + 1.2) / 9.4) for k in range(8 if j == 0 else 7)], 46, 32, 35, lambda k, *_, j=j: W.BLUE if j == 0 and k < 6 else DONKEY, normal=f)
        L = curve([at(150 * m, 600, 60), at(330 * m, 480, 120), at(520 * m, 250, 200), at(560 * m, 0, 230), at(550 * m, -300, 250), at(540 * m, -640, 260)], 560, 1000, 18)
        tube_(w, L, [(0, 130), (0.3, 100), (0.55, 76), (0.6, 86), (0.7, 66), (0.92, 66), (1, 92)], "leg", 38, 16, lambda t, a, i, q: SHEPHERD if t > 0.93 else W.BLUE if i % 9 == 0 else DONKEY, Z)
        post_(w, 500 * m, -470, 420, -600, 150, 66, DONKEY, W.BLUE)
    for k in range(10):                                                    # its hair's stood up
        w.part = "mane"; p = c + u * (128 - 1.5 * k) - f * (20 + 34 * k) + Y * 8 * k * 0; rd(w, [p + u * 28 * j for j in range(3)], 30, 40, 27, lambda j, *_: W.BLUE if j else SHEPHERD)


def lamb(w, c, f, k, tag="lamb"):
    s, u = hd(w, c, f, (84 * k, 84 * k, 92 * k), 100, (30 * k, 28, 30 * k), lambda i, d: W.BLUE if i % 3 and d[2] < 0.35 else DONKEY, tag)
    for g in range(3):
        ro_(w, tag + "nose", c + f * (92 + 26 * g) * k - u * 14, f, u, (50 - 7 * g) * k, 8, 28 * k, 27, lambda i, g=g: SHEPHERD if g == 2 else DONKEY)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 * k + u * 22 * k + f * 58 * k, W.unit(s * m + f), u, 34, SHEPHERD, tag + "eye")
        w.part = tag + "ear"; rd(w, [c + s * m * (92 + 26 * q) * k + u * (16 - 6 * q) * k for q in range(4)], 44 * k, 30, 25 * k, lambda q, *_: W.BLUE if q == 1 else DONKEY, normal=f)


def coat(w):
    for m in (-1, 1):                                                      # somebody's made it a coat with pockets in
        for q, (z, y) in enumerate(((130, 400), (-230, 420))):
            b = at(760 * m, y - 130, z); lump(w, b, X, Y, Z, (150, 190, 160), 190, 42, lambda i, d: W.BLUE if d[1] > 0.62 else COAT, "pocket", 30)
            lamb(w, at(790 * m, y + 150, z + 20), W.unit(at((0.45, 0.75)[q] * m, (0.1, 0.35)[q], (0.9, 0.55)[q])), 1.0)
        for k in range(4):
            K = curve([at(120 * m, 800 - 10 * k, -20 - 110 * k), at(420 * m, 720, -20 - 110 * k), at(620 * m, 520, -20 - 110 * k)], 700, 1060, 40); w.part = "blanket"; rd(w, K, 104, 26, 38, lambda j, *_, k=k: W.BLUE if j % 4 == 1 else COAT, normal=W.unit(at(0.6 * m, 0.8, 0)))


def path(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 110 * i, 110 * j; p = at(x, -740 - 0.10 * z + 0.24 * abs(x) * (0.5 + 0.4 * math.sin(z * 0.006)), z); w.part = "path" if abs(i) < 4 else "grass"
            if 600 < np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(at(-0.2 * np.sign(x), 1, 0.1)), X, (104, 20, 104), W.BLUE if (3 * i + 5 * j) % 11 == 0 else SHEPHERD if abs(i) < 4 else COAT)
    h, s = man_(w, at(-840, -520, 330), 390, W.unit(at(0.5, 0.35, 0.6)), SHEPHERD, DONKEY, "shepherd")
    for g, r in enumerate((104, 60)):
        ro_(w, "hat", h + Y * (52 + 34 * g), Y, X, r, (12, 8)[g], 52, 30, W.BLUE if g else SHEPHERD)
    w.part = "stick"; rd(w, [at(-690, -640 + 48 * k, 470) for k in range(13)], 30, 36, 47, lambda k, *_: W.BLUE if k == 12 else SHEPHERD)
    w.part = "sheep"; e = at(770, -450, 380); lump(w, e, X, Y, Z, (110, 110, 160), 150, 40, lambda i, d: W.BLUE if i % 4 else COAT, "sheep", 28); lamb(w, e + at(-60, 130, 170), W.unit(at(-0.3, 0.55, 0.7)), 0.9, "ewe")      # and he gives them back to their mothers


def build(w):
    donkey(w)
    coat(w)
    path(w)
    B.first(w, "nostril", "nose", "eye", "muzzle", "ear", "mane", "head", "lambeye", "lambnose", "lambear", "lamb", "eweeye", "ewenose", "eweear", "ewe", "neck", "leg", "pocket", "blanket", "body", "hat", "shepherdface", "shepherd", "stick", "sheep", "path", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 720, 1420).tolist(), "target": at(30, 640, 250).tolist(), "fov": 64},
    "lambs": {"pos": at(1050, 700, 900).tolist(), "target": at(700, 420, 0).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
