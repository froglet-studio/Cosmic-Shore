"""A chimpanzee strapped into a rocket with the core for his middle, and two levers and a row of lights.

He's got the hang of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hamchimp"
SEED = 1751
NAME = "He Did Everything They Asked and Then He Had an Apple"
DESCRIPTION = "It's January, 1961, and there's a rocket going up from Florida, and they want to know if you can do anything when you're up there. So they've sent a chimpanzee. He's called Ham. He's three. And he's got a seat made to fit him, and there's a blue light, and when it's on he's to push a lever. And he's a bit quick. Well, it's gone up too fast and it's gone too high and it's come down in the wrong bit of the sea. And they've looked at the numbers, and he never missed. He was a bit slower at one point, by about a blink. So that's how they knew. A man went in the May. And they've opened the lid on the ship and there's a hand come out, and they've shaken it. And they gave him an apple. And they've asked him to get back in it for the photograph, and he would not."
SUBJECT = "Ham the chimpanzee in the Mercury-Redstone capsule, January 1961, pulling levers in space"
PARTS = {"nucleus": "Orrery", "membrane": "Firstclasspost", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
ORIGIN = {
    "maker": "a living chimpanzee called Ham",
    "today": "the men who wanted to know",
    "needs": "a small capsule over Florida, in January 1961",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAPSULE, LIGHTS, CHIMP = W.TEAMS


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

def chimp(w):
    c = at(0, 700, 220); f = W.unit(at(0, -0.50, 0.87)); s, u = hd(w, c, f, (205, 200, 150), 330, (37, 26, 37), lambda i, d: CHIMP)
    for m in (-1, 1):
        for r, n, k, C in ((52, 10, 44, LIGHTS), (14, 3, 38, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(c + s * m * 80 + u * 62 + f * 170 + o * r, W.unit(f + s * m * 0.2), W.unit(o), (math.tau * r / n * 0.88, 26, k), C)
        for r, n, C in ((88, 14, CHIMP), (46, 8, W.BLUE)):                 # you can't miss his ears
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; p = c + s * m * 286 + u * 12 + o * r; w.plate(p, f, o, (math.tau * r / n * 0.88, 26, 40), C) if np.linalg.norm(p) < 1112 else None
    for r, n in ((96, 16), (58, 10), (20, 4)):                             # a pale round mouth, pushed out
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) * 1.25 + u * math.sin(a) * 0.78; w.part = "muzzle"; w.plate(c - u * 92 + f * (244 - r * 0.7) + o * r, W.unit(f + W.unit(o) * r / 190), W.unit(o), (math.tau * r / n * 1.0, 40, 42), CHIMP if r == 58 and abs(math.sin(a)) < 0.3 else LIGHTS)
    w.part = "brow"; rd(w, [c + s * (26 * k) + u * (146 - 2.2 * k * k) + f * 160 for k in range(-4, 5)], 34, 34, 25, CHIMP)
    for m in (-1, 1):
        A = curve([at(180 * m, 520, 40), at(520 * m, 360, 130), at(590 * m, -20, 270), at(520 * m, -300, 430)], 540, 940, 21); tube_(w, A, [(0, 96), (0.6, 80), (1, 60)], "arm", 34, 14, lambda t, f1, i, q: W.BLUE if i % 9 == 8 else CHIMP, Z)
        for g in range(4):
            w.part = "hand"; rd(w, [at((520 - 30 * g + 30) * m, -330 - 20 * k, 480 + 12 * math.sin(k)) for k in range(5)], 25, 34, 20, lambda k, *_: W.BLUE if k == 4 else CHIMP)
        w.part = "lever"; rd(w, [at(500 * m, -370 - 25 * k, 440 + 4 * k) for k in range(13)], 36, 36, 26, W.BLUE); ball(w, at(500 * m, -335, 435), (X, Y, Z), (74, 74, 74), 40, (33, 50, 33), lambda i, d: LIGHTS)
        L = curve([at(260 * m, -470, -80), at(430 * m, -560, 160), at(300 * m, -640, 330)], 540, 900, 21); tube_(w, L, [(0, 92), (1, 66)], "leg", 36, 24, lambda t, f1, i, q: CAPSULE if i % 4 == 3 else CHIMP, Z)
        w.part = "strap"; rd(w, list(curve([at(150 * m, 480, 220), at(330 * m, 330, 330), at(470 * m, 120, 300)], 520, 700, 25)), 86, 60, 23, lambda k, *_: W.BLUE if k % 5 == 4 else LIGHTS, normal=Z)


def capsule(w):
    for j in range(9):                                                     # it narrows, and he's in the end of it
        z = -760 + 118 * j; R = 560 + 52 * j; n = int(math.tau * R / 118)
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; p = at(R * math.cos(a), R * math.sin(a), z); w.part = "wall"
            if 540 < np.linalg.norm(p) < 1108 and not (abs(math.cos(a)) > 0.9 and j in (6, 7)):
                w.plate(p, W.unit(at(math.cos(a), math.sin(a), -0.4)), W.unit(Z + at(math.cos(a), math.sin(a)) * 0.44), (math.tau * R / n * 0.9, 8, 106), W.BLUE if i % 7 == 0 else CAPSULE)
    for q in range(13):                                                    # the blue one is the one that matters
        x = -720 + 120 * q; p = at(x, -720 + 0.00016 * x * x, 480); w.part = "lamp"
        if np.linalg.norm(p) < 1060:
            disc_(w, p, Z, 54, W.BLUE if q % 3 == 1 else LIGHTS, "lamp", 9, 60)
    slab(w, "panel", at(0, -800, 440), X * 1100, Y * 100 + Z * 120, 15, 2, ANY, lambda i, j: W.BLUE if (i + j) % 5 == 0 else CAPSULE, 26)
    for m in (-1, 1):
        c = at(905 * m, 60, 170); o = at(-m, 0, 0.0)
        for r, n, C in ((130, 18, LIGHTS), (90, 13, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; g = Y * math.cos(a) + Z * math.sin(a); p = c + g * r; w.part = "port"; w.plate(p, o, g, (math.tau * r / n * 0.86, 60, 36), C) if np.linalg.norm(p) < 1112 else None


def build(w):
    chimp(w)
    capsule(w)
    B.first(w, "eye", "muzzle", "brow", "ear", "head", "hand", "lever", "strap", "arm", "leg", "lamp", "port", "panel", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 760, 1200).tolist(), "target": at(0, 650, 200).tolist(), "fov": 78},
    "lever": {"pos": at(760, -260, 1140).tolist(), "target": at(460, -320, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
