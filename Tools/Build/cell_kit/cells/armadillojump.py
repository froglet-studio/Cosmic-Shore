"""An armadillo straight up in the air over the core with all four legs out.

Somebody said good morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "armadillojump"
SEED = 1919
NAME = "Somebody Said Good Morning to It"
DESCRIPTION = "There's an armadillo in Texas and it's having its breakfast. It can't see and it can't hear, it's just got its nose in the leaves. It's got armour on, it's like a little tank. And there's a man come round the corner with his dog. And he's said, morning. And it's gone straight up in the air. Four foot. It's not run, it's not bitten anybody, it's just gone up. All four legs. And it's stopped up there for a bit. And the dog's sat down. And it's come down again exactly where it was. And it works on everything, it works on foxes. It's just it doesn't work on lorries. It goes up at just the right time to meet them."
SUBJECT = "nine-banded armadillo jumping straight up in the air when startled"
PARTS = {"nucleus": "Thatsafoul", "membrane": "Shewentupherself", "cytoplasm": ("Acorn", "even"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "a living armadillo who was having its breakfast",
    "today": "a man out with his dog",
    "needs": "a path in Texas with leaves on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, DOG, ARMADILLO = W.TEAMS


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

def armadillo(w):
    P = curve([at(560, 560, -40), at(380, 700, -10), at(100, 790, 10), at(-200, 770, 30), at(-420, 650, 60)], 640, 1000, 18); V = [(0, 90), (0.2, 206), (0.5, 236), (0.8, 196), (1, 110)]
    tube_(w, P, V, "body", 42, 15, lambda t, a, i, q: DOG if math.sin(a) < -9 else W.BLUE if 0.30 < t < 0.70 and i % 4 == 0 else ARMADILLO, Z)
    for g in range(9):                                                     # it's got armour on
        t = 0.30 + 0.05 * g; k = int(t * (len(P) - 1)); d = W.unit(P[k + 1] - P[k - 1]); n = W.unit(np.cross(d, Z)); n = n if n @ Y > 0 else -n; r = 262 - 40 * abs(t - 0.5)
        for i in range(15):
            a = math.radians(-14 + 208 * i / 14); o = Z * math.cos(a) + n * math.sin(a); w.part = "band"
            if np.linalg.norm(P[k] + o * r) < 1090:
                w.plate(P[k] + o * r, o, d, (50, 24, 34 if g % 2 else 26), W.BLUE if g % 2 == 0 else ARMADILLO)
    c = at(-590, 560, 130); f = W.unit(at(-0.72, -0.36, 0.60)); s, u = hd(w, c, f, (104, 100, 130), 180, (30, 27, 30), lambda i, d: ARMADILLO)
    snout_(w, c, s, u, f, 60, 6, 8, 112, 26, 20, lambda g, i: W.BLUE if g % 3 == 2 else ARMADILLO, k=10); lump(w, c + f * 326 - u * 40, s, u, f, (26, 22, 22), 9, 27, lambda i, d: LEAF, "nose", 34)
    for m in (-1, 1):
        ro_(w, "eye", c + s * m * 92 + u * 24 + f * 60, W.unit(s * m + f * 0.5), u, 30, 9, 28, 38, W.BLUE); w.part = "eye"; w.plate(c + s * m * 98 + u * 24 + f * 62, W.unit(s * m + f * 0.5), u, (30, 44, 30), LEAF)
        for j in (-1, 0, 1):
            w.part = "ear"; rd(w, [c + s * m * (52 + 8 * k) + u * (94 + 36 * k) + s * j * 32 - f * 40 for k in range(5 if j == 0 else 4)], 34, 32, 35, lambda k, *_, j=j: W.BLUE if j == 0 else ARMADILLO, normal=f)
    for q, (x, y, z, v) in enumerate(((400, 520, 170, (0.75, -0.62, 0.35)), (470, 540, -190, (0.95, -0.30, -0.25)), (-390, 480, 200, (-0.50, -0.80, 0.40)), (-420, 520, -170, (-0.95, -0.35, -0.2)))):   # all four legs out
        v = W.unit(at(*v)); b = at(x, y, z); L = [b + v * 18 * k for k in range(17)]; L = [p for p in L if 540 < np.linalg.norm(p) < 1010]; tube_(w, W.resample(np.array(L), 18), [(0, 88), (0.6, 54), (1, 50)], "leg", 30, 28, lambda t, a, i, qq: W.BLUE if i % 5 == 0 else ARMADILLO, Z)
        n = W.unit(np.cross(v, Z))
        for j in range(4):
            w.part = "claw"; rd(w, [L[-1] + W.unit(v + n * 0.36 * (j - 1.5)) * (28 + 28 * k) for k in range(4)], 22, 40, 27, lambda k, *_: W.BLUE if k else ARMADILLO)
    w.part = "tail"; rd(w, curve([at(620, 540, -50), at(780, 560, -60), at(900, 460, -60), at(990, 260, -60)], 700, 1060, 32), 60, 60, 31, lambda k, *_: W.BLUE if k % 3 == 0 else ARMADILLO, taper=lambda t: 1.3 - 0.9 * t)


def dog(w):
    P = curve([at(-840, -640, 60), at(-820, -460, 110), at(-770, -250, 180)], 620, 1050, 18); tube_(w, P, [(0, 170), (0.5, 140), (1, 96)], "dog", 38, 28, fur(DOG), Z)
    c = at(-740, -130, 260); f = W.unit(at(0.50, 0.55, 0.66)); s, u = hd(w, c, f, (112, 104, 112), 170, (31, 30, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.22 else DOG, "dhead")
    snout_(w, c, s, u, f, 58, 5, 4, 100, 26, 22, lambda g, i: W.BLUE if g % 2 else DOG, "dmuzzle", 9); lump(w, c + f * 208 - u * 14, s, u, f, (30, 24, 22), 9, 27, lambda i, d: LEAF, "dnose", 34)
    for m in (-1, 1):
        eye_(w, c + s * m * 56 + u * 34 + f * 92, W.unit(f + s * m * 0.4), u, 36, LEAF, "deye"); w.part = "dear"; rd(w, [c + s * m * (108 + 10 * k) + u * (64 - 36 * k) for k in range(5)], 60, 34, 35, lambda k, *_: W.BLUE if k == 4 else DOG, normal=W.unit(f + s * m))
        w.part = "dleg"; rd(w, [at(-760 + 70 * m, -400 - 42 * k, 330) for k in range(9)], 62, 60, 41, lambda k, *_: W.BLUE if k == 7 else DOG)
    man_(w, at(790, -660, 330), 470, W.unit(at(-0.6, 0.6, 0.4)), DOG, ARMADILLO, "man")


def path(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, -800 + 24 * math.sin(i * 1.3 + j * 0.8), 110 * j); w.part = "path"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.2 * math.cos(i * 1.3)), X, (104, 24, 104), W.BLUE if (3 * i + j) % 8 == 0 else LEAF)
    for q in range(74):                                                    # it's gone up, and so have they
        a = q * W.GOLDEN; h = (q * 0.7549) % 1; r = 330 + 400 * h; y = -640 + 760 * h * ((q * 0.5698) % 1); p = X * r * math.cos(a) * 1.3 + Z * r * math.sin(a) + Y * y; w.part = "leaf"; n = W.unit(at(math.cos(q), 0.8, math.sin(q * 1.7)))
        if 520 < np.linalg.norm(p) < 1060 and p @ Z < 640:
            w.plate(p, n, W.unit(np.cross(n, Z + X * math.sin(q))), (54, 38, 96), W.BLUE if q % 5 == 0 else LEAF)
    for q in range(9):                                                     # straight up
        a = q / 9 * math.tau; w.part = "whoosh"; rd(w, [at(470 * math.cos(a), -560 + 60 * k, 470 * math.sin(a)) for k in range(5 + q % 3)], 24, 34, 50, W.BLUE)


def build(w):
    armadillo(w)
    dog(w)
    big_(w, at(-740, -150, 260), 1.22, "dhead", "dmuzzle", "dnose", "deye", "dear")
    path(w)
    big_(w, at(-590, 560, 130), 1.16, "head", "muzzle", "nose", "eye", "ear")
    B.first(w, "nose", "eye", "ear", "muzzle", "head", "claw", "leg", "band", "body", "tail", "dnose", "deye", "dmuzzle", "dear", "dhead", "dleg", "dog", "manface", "man", "whoosh", "leaf", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-600, 760, 1280).tolist(), "target": at(-420, 580, 120).tolist(), "fov": 74},
    "dog": {"pos": at(-660, -60, 1240).tolist(), "target": at(-560, -240, 220).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Mouse", "Space"))]
HIVES = []
