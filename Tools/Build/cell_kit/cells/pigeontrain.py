"""A pigeon stood on the core in an underground train, holding on, with everybody looking at their feet.

It gets on at one and it gets off at the other. It's for the crumbs.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeontrain"
SEED = 1907
NAME = "It Changes at the Next One for the Buns"
DESCRIPTION = "There's a pigeon on the train. It got on, it didn't flap, it waited for people to get off first. And it's stood there by the doors. And nobody's said anything. There's a man and he's looking at the map, and there's a woman and she's looking at her shoe. And they've gone past one and the doors have opened, and it's had a look and it's stopped where it is. It wasn't that one. And the next one, it's walked to the door before it's stopped. They've got a bun shop on the platform. And it's got off. And it's stood to one side for a pushchair. And the woman's said, well, it's got better manners than him. And they've all gone back to their feet."
SUBJECT = "pigeon riding an underground train and getting off at its station"
PARTS = {"nucleus": "Roomforonemore", "membrane": "Sitattheback", "cytoplasm": ("Feather", "even"), "sky": "Laidthismorning"}
ORIGIN = {
    "maker": "a living pigeon who knows which one it wants",
    "today": "a woman who is looking at her shoe",
    "needs": "an underground train with nobody saying anything",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEAT, TRAIN, PIGEON = W.TEAMS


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
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 34, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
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

def pigeon(w):
    P = curve([at(520, 470, -60), at(330, 590, -20), at(60, 660, 20), at(-220, 690, 60), at(-370, 790, 90)], 560, 1000, 18); tube_(w, P, [(0, 80), (0.3, 170), (0.65, 214), (0.9, 150), (1, 104)], "body", 40, 24, lambda t, a, i, q: W.BLUE if t > 0.80 and i % 2 else W.BLUE if (3 * i + 5 * q) % 15 == 0 else PIGEON, Z)
    c = at(-430, 860, 130); f = W.unit(at(-0.80, -0.16, 0.58)); s, u = hd(w, c, f, (100, 98, 108), 170, (29, 27, 29), lambda i, d: PIGEON)
    for k in range(5):
        for m in (-1, 1):
            w.part = "bill"; w.plate(c + f * (112 + 24 * k) + u * (m * 11 - 16 - 1.4 * k * k), u * m, f, (42 - 6 * k, 32, 24), SEAT)
    for m in (-1, 1):
        lump(w, c + f * 112 + s * m * 16 + u * 12, s, u, f, (20, 16, 24), 7, 27, lambda i, d: W.BLUE, "cere", 30); e = c + s * m * 86 + u * 16 + f * 40; o = W.unit(s * m + f * 0.4)
        for i in range(8):
            a = i / 8 * math.tau; v = u * math.cos(a) + np.cross(o, u) * math.sin(a); w.part = "eye"; w.plate(e + v * 26 + o * 8, o, v, (20, 36, 22), W.BLUE)
        w.part = "eye"; w.plate(e + o * 18, o, u, (24, 36, 24), SEAT)
    for q in range(8):                                                     # its wing, with the two bars
        a = math.radians(6 - 5 * q); v = W.unit(at(math.cos(a), math.sin(a) - 0.12, -0.10)); b = at(-150 + 12 * q, 760 - 34 * q, 214 - 3 * q); w.part = "wing"
        rd(w, [b + v * 50 * k for k in range(13 - abs(q - 2))], 37, 34, 48, lambda k, *_: W.BLUE if k in (4, 7) else PIGEON, normal=Z)
    for j in range(-3, 4):
        w.part = "tail"; v = W.unit(at(0.93, -0.34 + 0.07 * j, 0)); rd(w, [at(540, 450 + 15 * j, -40 + 22 * j) + v * 48 * k for k in range(9)], 40, 30, 46, lambda k, *_: W.BLUE if k == 7 else PIGEON, normal=Z)
    for m in (0, 1):
        L = [at(-30 + 130 * m, 560 - 13 * k, 230 + 20 * k) for k in range(5)]; w.part = "leg"; rd(w, L, 44, 44, 26, SEAT)
        for j in range(4):
            v = W.unit(at((-0.9, -0.6, -0.1, 0.8)[j], -0.24, (0.4, 0.9, 1, 0.2)[j])); w.part = "foot"; rd(w, [L[-1] + v * (24 + 33 * k) for k in range(4)], 30, 36, 32, lambda k, *_: W.BLUE if k == 3 else SEAT)


def train(w):
    for q in range(9):
        z = -760 + 185 * q; A = []
        for i in range(37):
            a = math.radians(-34 + 248 * i / 36); r = 1 / ((abs(math.cos(a)) / 980) ** 3.2 + (abs(math.sin(a)) / 940) ** 3.2) ** (1 / 3.2); A.append(at(r * math.cos(a), r * math.sin(a), z))
        w.part = "roof"; rd(w, [p for p in W.resample(np.array(A), 74) if np.linalg.norm(p) < 1090], 160 if q % 2 else 70, 9, 68, lambda k, *_, q=q: W.BLUE if q % 2 == 0 or k % 9 == 4 else TRAIN, normal=None)
    for x, z in ((-690, 420), (690, 420), (-560, -560), (560, -560)):      # the poles
        w.part = "pole"; rd(w, [p for p in (at(x, -620 + 52 * k, z) for k in range(26)) if np.linalg.norm(p) < 1075], 44, 44, 50, lambda k, *_: W.BLUE if k % 6 == 0 else SEAT)
    for m in (-1, 1):
        for q in range(5):
            z = -460 + 200 * q; b = at(330 * m, 900 - 0.0002 * z * z, z)
            if np.linalg.norm(b) < 1050 and abs(z) > 150:
                w.part = "strap"; rd(w, [b - Y * 30 * k for k in range(4)], 28, 34, 29, TRAIN)
                for i in range(9):
                    a = i / 9 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "strap"; w.plate(b - Y * 150 + o * 44, o, Z, (28, 32, 34), SEAT)
    floor_(w, -780, TRAIN, "floor", th=22)


def people(w):
    for m in (-1, 1):
        for g in range(4):                                                 # everybody's looking at their feet
            for q in range(6):
                p = at((760 + 40 * (g > 1)) * m, (-560, -560, -440, -330)[g], -520 + 190 * q) + X * m * (0 if g else -90); w.part = "seat"
                if 560 < np.linalg.norm(p) < 1085:
                    w.plate(p, Y if g < 2 else X * m, Z, (96, 40, 176), W.BLUE if (g + q) % 3 == 0 else SEAT)
        for q in range(3):
            h, s = man_(w, at((760 - 30 * q) * m, -470, -420 + 330 * q), 360, W.unit(at(-0.7 * m, -0.55, 0.45)), (SEAT, TRAIN)[(q + (m > 0)) % 2], PIGEON, "rider")
            for t in (-1, 1):
                w.part = "shoe"; rd(w, [at((600 - 30 * q) * m, -690, -400 + 330 * q + 60 * t) - X * m * 34 * k for k in range(3)], 44, 44, 34, lambda k, *_: W.BLUE if k == 0 else SEAT)
    for q in range(9):
        a = q * W.GOLDEN; lump(w, at(330 * math.cos(a), -700, 330 * math.sin(a)), X, Y, Z, (30, 26, 30), 7, 26, lambda i, d: PIGEON, "crumb", 26)


def build(w):
    pigeon(w)
    train(w)
    people(w)
    B.first(w, "eye", "cere", "bill", "head", "foot", "leg", "wing", "body", "tail", "crumb", "riderface", "rider", "shoe", "strap", "pole", "seat", "floor", "roof")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 820, 1260).tolist(), "target": at(-240, 700, 120).tolist(), "fov": 70},
    "people": {"pos": at(420, -160, 1220).tolist(), "target": at(560, -380, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
