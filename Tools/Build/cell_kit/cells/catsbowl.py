"""A hedgehog with both its front feet in the cat's bowl, which is the core, and the cat's watching.

She's not going near it. She did that once.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catsbowl"
SEED = 2079
NAME = "It Comes In Through Her Door and It Eats Her Tea"
DESCRIPTION = "A hedgehog with its front feet in the cat's bowl, which is the core, and the cat sat behind it. It comes in at ten. It comes in through her door, it's got her name on. It doesn't look at anybody. It makes a noise like a small man eating soup. And she's watching. She's had a go at it, in June, she put her foot on it. She won't be doing that again. And they've bought it its own bowl, they've put it outside, and it's walked past that. It's salmon in this one. And it's finished, and it's gone round the edge with its tongue. And it's gone out again, and the door's gone flap. And she's looked in the bowl."
SUBJECT = "A hedgehog eating a cat's food from its bowl while the cat watches."
PARTS = {"nucleus": "Alreadyprovided", "membrane": "Veins", "cytoplasm": ("Grain", "even"), "sky": "Window"}
ORIGIN = {
    "maker": "a living hedgehog, at ten every night",
    "today": "a cat who has learned something",
    "needs": "a kitchen with a small door in the big one",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOWL, HEDGEHOG, CAT = W.TEAMS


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



def hedgehog(w):
    c0 = at(-560, 40, 150)                                                 # like a small man eating soup
    for i, d in enumerate(W.fibonacci(230)):
        d = at(*d); face = d @ W.unit(at(0.86, -0.1, 0.5))
        if face > 0.62:
            continue
        o = W.unit(d + W.unit(at(-0.6, 0.5, -0.2)) * 0.35); p = c0 + at(d @ X * 260, d @ Y * 220, d @ Z * 230); w.part = "spine"
        if 480 < np.linalg.norm(p + o * 60) < 1120:
            w.plate(p + o * 40, W.unit(np.cross(o, Y + Z * 0.3)), o, (22, 24, 108), W.BLUE if i % 3 == 0 else HEDGEHOG)
    for i, d in enumerate(W.fibonacci(120)):
        d = at(*d); p = c0 + at(d @ X * 206, d @ Y * 172, d @ Z * 180); w.part = "body"
        if np.linalg.norm(p) > 470:
            w.plate(p, W.unit(d), W.unit(np.cross(d, Z + X * 0.2)), (44, 28, 44), HEDGEHOG)
    c = at(-420, 150, 390); f = W.unit(at(0.80, -0.06, 0.58)); s, u = hd(w, c, f, (100, 96, 100), 110, (30, 28, 30), lambda i, d: W.BLUE if d[1] < 0 else HEDGEHOG)
    L = [c + f * (80 + 30 * k) - u * 3 * k for k in range(5)]; tube_(w, L, [(0, 66), (1, 30)], "muzzle", 28, 24, lambda t, a, i, q: W.BLUE if t < 0.5 and q % 2 else HEDGEHOG, u); lump(w, L[-1] + f * 26, s, u, f, (34, 32, 28), 12, 24, lambda i, d: BOWL, "nose", 24)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 32 + f * 66, W.unit(s * m + f * 0.8), u, 38, BOWL); w.part = "ear"; w.plate(c + s * m * 80 + u * 78, W.unit(f + s * m * 0.4), u, (62, 34, 62), W.BLUE)
    for K in ([at(-480, 20, 380), at(-380, -110, 480), at(-250, -230, 520)], [at(-660, -120, 280), at(-640, -300, 330), at(-600, -400, 370)]):
        A = curve(K, 540, 960, 16); tube_(w, A, [(0, 54), (1, 40)], "foot", 28, 26, lambda t, a, i, q: W.BLUE if t > 0.8 else HEDGEHOG, Z)


def cat(w):
    """she won't be doing that again"""
    B_ = curve([at(330, -400, -560), at(400, -60, -620), at(390, 300, -530), at(340, 560, -340)], 600, 960, 19); tube_(w, B_, [(0, 250), (0.4, 220), (1, 120)], "cat", 52, 13, fur(CAT, 7), Z)
    c = at(330, 760, -160); f = W.unit(at(-0.42, -0.42, 0.80)); s, u = hd(w, c, f, (166, 144, 140), 220, (37, 28, 37), lambda i, d: W.BLUE if abs(d[0]) < 0.12 and d[1] > 0.3 or abs(abs(d[0]) - 0.42) < 0.08 and d[1] > 0.45 else CAT, "cathead")
    for m in (-1, 1):
        eye_(w, c + s * m * 70 + u * 22 + f * 116, W.unit(f + s * m * 0.35), u, 52, BOWL, "cateye"); lump(w, c + s * m * 36 - u * 46 + f * 122, s, u, f, (48, 38, 34), 18, 27, lambda i, d: W.BLUE, "cheek", 25)
        for k in range(5):
            w.part = "catear"; w.plate(c + s * m * (98 + 7 * k) + u * (118 + 31 * k), f, u, (106 - 21 * k, 38, 29), W.BLUE if k == 4 else CAT)
        for g in range(3):
            o = W.unit(s * m + u * (0.26 - 0.26 * g) + f * 0.2); w.part = "whisker"; rd(w, [c + s * m * 76 - u * (40 + 9 * g) + f * 128 + o * (28 + 34 * j) for j in range(5)], 12, 12, 31, W.BLUE)
        L = curve([at(480 + 80 * m, 330, -400), at(570 + 60 * m, 0, -240), at(590 + 60 * m, -340, -120)], 560, 1000, 18); tube_(w, L, [(0, 80), (1, 60)], "catleg", 36, 16, lambda t, a, i, q: W.BLUE if t > 0.86 else CAT, Z)
    w.part = "catnose"; w.plate(c - u * 12 + f * 166, f, u, (36, 24, 25), HEDGEHOG)
    T = curve([at(500, -470, -520), at(800, -460, -380), at(900, -430, -80), at(780, -440, 220)], 640, 1080, 18); tube_(w, T, [(0, 60), (1, 36)], "cattail", 32, 17, lambda t, a, i, q: W.BLUE if i % 6 == 5 else CAT, Y)


def kitchen(w):
    for r in range(4):                                                     # it's salmon in this one
        R = 470 + 34 * r; n = 40
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "bowl"; w.plate(o * R - Y * (280 + 62 * r), W.unit(o + Y * 0.4), W.unit(Y - o * 0.4), (math.tau * R / n * 0.87, 26, 58), W.BLUE if r == 1 and i % 4 < 2 else BOWL)
    floor_(w, -540, BOWL, "floor", 860, 8)
    for x in range(-3, 4):                                                 # it's got her name on
        for y in range(8):
            if abs(x) < 2 and y < 3:
                continue
            p = at(-560 + 96 * x, -480 + 112 * y, -640); w.part = "door"
            if 640 < np.linalg.norm(p) < 1115:
                w.plate(p, Z, Y, (88, 12, 104), W.BLUE if (x + 2 * y) % 7 == 0 else BOWL)
    for k in range(6):
        w.part = "flap"; w.plate(at(-560, -440 + 50 * k, -470 - 26 * k), W.unit(at(0, 0.5, 1)), X, (46, 34, 250), W.BLUE if k == 5 else HEDGEHOG)


def build(w):
    hedgehog(w)
    cat(w)
    kitchen(w)
    big_(w, at(330, 760, -160), 1.15, "cathead", "cateye", "cheek", "catear", "whisker", "catnose")
    B.first(w, "eye", "nose", "ear", "muzzle", "head", "foot", "cateye", "catnose", "whisker", "cheek", "catear", "cathead", "catleg", "cat", "cattail", "body", "spine", "bowl", "flap", "door", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-460, 420, 1380).tolist(), "target": at(-40, 200, 0).tolist(), "fov": 80},
    "cat": {"pos": at(420, 420, 1380).tolist(), "target": at(120, 260, -100).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
