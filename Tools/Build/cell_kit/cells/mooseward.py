"""A moose with its head in at a hospital window, eating somebody's flowers, and the core's the vase.

It isn't visiting time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mooseward"
SEED = 1943
NAME = "It Is Not Visiting Time and It Has Not Brought Anything"
DESCRIPTION = "There's a lady in hospital, in Alaska. She's had her hip done, and she's got flowers. And it was stuffy so they've opened the window. And there's a head come in. It's as long as a door. And it's had the carnations. And it's had a look at her, and it's had the card. And she's thought, that's the tablets. So she's not said anything. And the nurse has come round with the tea and she's said, visiting's not till two. And it's gone to go. And it can't, because it came in sideways, with its antlers, and it's forgot how it did it. So they've had to have the window out. And it's stood in the car park with a bit of curtain on. And she's said to the nurse, can I have what she's having."
SUBJECT = "moose with its head through a hospital window in Alaska eating a patient's flowers"
PARTS = {"nucleus": "Visitinghours", "membrane": "Straightfromthesheep", "cytoplasm": ("Snowflake", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living moose who came in sideways",
    "today": "a lady who has had her hip done and a nurse",
    "needs": "a hospital in Alaska",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINDOW, CURTAIN, MOOSE = W.TEAMS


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

def moose(w):
    N = curve([at(0, 700, -120), at(0, 690, -360), at(0, 560, -620), at(0, 380, -780)], 640, 960, 18); tube_(w, N, [(0, 150), (0.5, 210), (1, 250)], "neck", 52, 14, fur(MOOSE, 15), X)
    c = at(20, 740, 60); f = W.unit(at(-0.62, -0.42, 0.66)); s, u = hd(w, c, f, (128, 134, 150), 230, (32, 28, 32), lambda i, d: MOOSE)
    snout_(w, c, s, u, f, 92, -7, 7, 104, 28, 30, lambda g, i: W.BLUE if g == 5 else MOOSE, k=13)
    lump(w, c + f * 306 - u * 58, s, u, f, (132, 92, 48), 60, 32, lambda i, d: MOOSE if i % 5 else W.BLUE, "nose", 30)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * 356 + s * m * 60 - u * 44, W.unit(f + s * m * 0.5), u, (40, 30, 48), CURTAIN)
        eye_(w, c + s * m * 104 + u * 44 + f * 76, W.unit(s * m * 0.8 + f), u, 66, WINDOW)
        w.part = "ear"; rd(w, [c + s * m * (108 + 28 * k) + u * (74 + 6 * k) - f * 30 for k in range(5)], 62, 34, 29, lambda k, *_: W.BLUE if k in (1, 2) else MOOSE, normal=f, taper=lambda t: 1.1 - 0.7 * t)
        S = curve([at(100 * m, 830, 30), at(300 * m, 830, 40), at(450 * m, 800, 60)], 700, 1040, 18); tube_(w, S, [(0, 48), (1, 54)], "antler", 32, 30, lambda t, a, i, q: W.BLUE if i % 6 == 0 else WINDOW, Z)
        for i in range(6):                                                 # with its antlers
            for j in range(5):
                p = at((470 + 70 * i) * m, 700 + 62 * j - 16 * i, 90 + 12 * i); w.part = "antler"
                if np.linalg.norm(p) < 1050 and (i > 0 or 0 < j < 4):
                    w.plate(p, W.unit(Z - X * m * 0.25), Y, (68, 60, 60), W.BLUE if (i + j) % 5 == 0 else WINDOW)
        for a0, b in (((880, 640), (1, 0.05)), ((880, 540), (0.9, -0.35)), ((760, 500), (0.45, -0.9)), ((620, 560), (0.1, -1))):
            v = W.unit(at(b[0] * m, b[1], 0.2)); w.part = "tine"; rd(w, [p for p in (at(a0[0] * m, a0[1], 140) + v * (10 + 30 * k) for k in range(5)) if np.linalg.norm(p) < 1085], 50, 40, 29, lambda k, *_: W.BLUE if k == 4 else WINDOW, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "beard"; rd(w, [c + f * 30 - u * (134 + 25 * k) for k in range(2)], 60, 40, 25, W.BLUE)


def ward(w):
    for x in (-590, 590):                                                  # they've had to have the window out
        w.part = "frame"; rd(w, [at(x, 78 * k, -150) for k in range(-6, 9) if math.hypot(x, 78 * k) < 1050], 92, 44, 73, lambda k, *_: W.BLUE if k % 5 == 0 else CURTAIN, normal=Z)
    w.part = "frame"; rd(w, [p for p in (at(84 * k, -500, -150) for k in range(-8, 9)) if np.linalg.norm(p) < 1080], 92, 80, 79, lambda k, *_: W.BLUE if k % 5 == 0 else CURTAIN, normal=Z)
    for i in range(-9, 10):
        for j in range(-8, 9):
            p = at(114 * i, 112 * j + 10, -190); w.part = "bricks"
            if 700 < np.linalg.norm(p) < 1075 and not (abs(i) < 6 and j > -5):
                w.plate(p, Z, Y, (108, 9, 104), W.BLUE if (i + 2 * j) % 6 == 0 else CURTAIN)
    for m in (-1, 1):                                                      # a bit of curtain on
        for i in range(4):
            K = [at((650 + 62 * i + 10 * math.sin(k)) * m, 470 - 92 * k, -60 + 40 * (i % 2)) for k in range(11)]; w.part = "curtain"; rd(w, [p for p in K if np.linalg.norm(p) < 1080], 58, 20, 86, lambda k, *_, i=i: W.BLUE if (i + k) % 5 == 0 else CURTAIN, normal=Z)
    for i in range(9):                                                     # it's had the carnations
        a = math.radians(24 + 132 * i / 8)
        if 60 < math.degrees(a) < 120:
            continue
        c = ring_(a, 560, 200); w.part = "stem"; rd(w, [ring_(a, 480 + 27 * k, 150 + 10 * k) for k in range(3)], 22, 28, 26, WINDOW); lump(w, c + Z * 20, X, Y, Z, (50, 50, 46), 22, 30, lambda i, d: CURTAIN if i % 3 else W.BLUE, "flower", 27)
    for g, r in enumerate((300, 340, 300)):
        ro_(w, "stand", at(0, -470 - 60 * g, 120), Y, X, r, int(r / 11), 70, 26, lambda i, g=g: W.BLUE if i % 4 == 0 else WINDOW)


def bed(w):
    for i in range(-3, 4):                                                 # she's had her hip done
        for j in range(-6, 7):
            p = at(-430 + 82 * j, -790 + 14 * math.cos(1.1 * i), 330 + 84 * i); w.part = "blanket"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (78, 11, 78), W.BLUE if j % 3 == 0 else CURTAIN)
    c = at(-560, -600, 330); lump(w, c, X, Y, Z, (72, 76, 70), 60, 32, lambda i, d: MOOSE, "lady", 28); lump(w, c + Y * 34 - X * 20, X, Y, Z, (86, 72, 82), 40, 34, lambda i, d: W.BLUE if d[1] > 0 else MOOSE, "hair", 28)
    tube_(w, np.array([at(-470 + 18 * k, -700, 330) for k in range(26)]), [(0, 66), (1, 50)], "lady", 40, 26, lambda t, a, i, q: W.BLUE if i % 5 == 0 else CURTAIN, Y)
    h, s = man_(w, at(740, -730, 220), 470, W.unit(at(-0.35, 0.85, 0.3)), WINDOW, MOOSE, "nurse"); ro_(w, "cap", h + Y * 62, Y, X, 66, 9, 44, 34, W.BLUE)
    w.part = "tray"; rd(w, [at(480 + 44 * k, -470, 380) for k in range(5)], 130, 30, 42, WINDOW, normal=Y)
    for k in range(2):
        ro_(w, "cup", at(520 + 90 * k, -430, 380), Y, X, 30, 8, 28, 44, W.BLUE)


def build(w):
    moose(w)
    big_(w, at(0, 680, 80), 1.12, "head", "muzzle", "nose", "nostril", "eye", "ear", "beard")
    ward(w)
    bed(w)
    B.first(w, "nostril", "eye", "nose", "muzzle", "ear", "beard", "head", "tine", "antler", "neck", "flower", "stem", "stand", "frame", "curtain", "hair", "lady", "blanket", "nurseface", "nurse", "cap", "cup", "tray", "bricks")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 820, 1460).tolist(), "target": at(0, 640, 160).tolist(), "fov": 64},
    "ward": {"pos": at(420, -300, 1300).tolist(), "target": at(-80, -460, 250).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Fox", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
