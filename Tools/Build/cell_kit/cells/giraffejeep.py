"""A giraffe with its neck right over the core and its head in at the top of a jeep, and the people in the jeep sat very still.

The core's in the back seat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffejeep"
SEED = 1784
NAME = "Do Not Wind the Window Up"
DESCRIPTION = "There's a park you can drive round and it says on the board to keep your windows shut. And there's a man, he's got a lettuce. And he's got the top off. And there's a giraffe come over, and it's looked at the lettuce, it's a long way down. And it's put its head in. And it's a big head. You don't see how big it is, it's normally up there. It's as long as your arm. And it's got a tongue on it, it's purple, it's gone all round the dashboard. It's had the lettuce. It's had the map. And she's said, wind the window up, and he's said, I can't, it's in. And it's looked at the baby. And the baby's looked at it, and put its hand on its nose. So they sat there. They were very good. It went when it was ready, and it took the air freshener with it."
SUBJECT = "a giraffe putting its head into an open safari jeep for lettuce"
PARTS = {"nucleus": "Rowsixtytwo", "membrane": "Youmissedthecorner", "cytoplasm": ("Leaf", "even"), "sky": "Loweryet"}
ORIGIN = {
    "maker": "a living giraffe who was after the lettuce",
    "today": "a man with the top off his jeep",
    "needs": "a park you can drive round, with a board that says not to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JEEP, FAMILY, GIRAFFE = W.TEAMS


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


def giraffe(w):
    P = curve([at(-840, -560, -60), at(-820, -200, -20), at(-700, 200, 20), at(-480, 560, 70), at(-120, 760, 130), at(260, 760, 210), at(470, 660, 270)], 600, 1080, 20)
    tube_(w, P, [(0, 200), (0.25, 172), (0.6, 128), (1, 100)], "neck", 40, 27, lambda t, f, i, q: W.BLUE if i % 5 == 0 or (q + 3 * (i // 5)) % 5 == 0 else GIRAFFE, Z)
    for k in range(5, len(P) - 3, 2):                                      # its hair
        o = W.unit(P[k] - Z * (P[k] @ Z)); t = k / len(P); R = 190 - 80 * t; w.part = "mane"; rd(w, [P[k] + o * (R + 26 * g) for g in range(2)], 30, 26, 25, W.BLUE)
    c = at(570, 520, 310); f = W.unit(at(0.30, -0.76, 0.58)); s, u = hd(w, c, f, (116, 104, 150), 210, (31, 26, 31), lambda i, d: GIRAFFE)
    w.part = "muzzle"
    for g in range(6):
        R = 88 - 5 * g
        for i in range(12):
            a = i / 12 * math.tau; o = s * math.cos(a) + u * math.sin(a) * 0.8; w.part = "muzzle"; w.plate(c + f * (138 + 29 * g) - u * 8 + o * R, o, f, (math.tau * R / 12 * 0.88, 26, 28), W.BLUE if g > 3 else GIRAFFE)
    w.part = "tongue"; rd(w, [c + f * (318 + 22 * k) + s * (10 * k) - u * 26 + Z * 5 * k * k * 0.4 for k in range(6)], 50, 26, 24, FAMILY)
    for m in (-1, 1):
        eye_(w, c + s * m * 98 + u * 34 + f * 24, W.unit(s * m + u * 0.35 + f * 0.2), u, 56, JEEP)
        w.part = "ear"; rd(w, [c + s * m * (108 + 25 * k) + u * (40 + 8 * k) - f * (70 + 5 * k) for k in range(6)], 60, 26, 27, GIRAFFE, normal=u, taper=lambda t: 1.1 - 0.7 * t)
        w.part = "horn"; rd(w, [c + s * m * 44 + u * (102 + 27 * k) - f * (50 + 8 * k) for k in range(5)], 38, 38, 27, lambda k, *_: FAMILY if k > 2 else GIRAFFE)


def jeep(w):
    slab(w, "grille", at(60, -640, 440), X * 460, Y * 190, 9, 4, ANY, lambda i, j: W.BLUE if i % 2 else JEEP, 40)
    slab(w, "bumper", at(60, -790, 430), X * 980, Y * 66, 18, 1, ANY, lambda i, j: W.BLUE if i in (3, 14) else JEEP, 48)
    slab(w, "bonnet", at(60, -520, 330), X * 660, Z * 250, 12, 5, ANY, lambda i, j: W.BLUE if i in (0, 11) else JEEP, 34)
    for m in (-1, 1):
        for r, k, C in ((74, 12, JEEP), (44, 7, W.BLUE), (16, 3, W.BLUE)):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "lamp"; w.plate(at(60 + 330 * m, -640, 440) + o * r, Z, o, (math.tau * r / k * 0.86, 30, 28), C)
        for r, k, C in ((140, 20, FAMILY), (100, 15, JEEP), (62, 9, W.BLUE)):
            for i in range(k):
                a = i / k * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "wheel"; p = at(60 + 560 * m, -760, 150) + o * r
                w.plate(p, o if r > 130 else X, X if r > 130 else o, (math.tau * r / k * 0.86, 36, 90 if r > 130 else 34), C)
        w.part = "side"
        for j in range(3):
            w.part = "side"; rd(w, [at(60 + 560 * m, -560 + 62 * j, 380 - 64 * k) for k in range(12)], 56, 36, 60, lambda k, *_, j=j: W.BLUE if j == 2 and k % 3 == 0 else JEEP)
    for m in (-1, 1):                                                      # and the windscreen's stood up at the front of it
        w.part = "frame"; rd(w, [at(60 + m * 470, -440 + 38 * k, 420) for k in range(7)], 38, 38, 36, JEEP)
    w.part = "frame"; rd(w, [at(-390 + 50 * k, -165, 455) for k in range(19)], 34, 34, 47, lambda k, *_: W.BLUE if k % 6 == 0 else JEEP)


def people(w):                                                             # they were very good
    for x, z, k, on in ((820, 210, 300, 1), (-560, 470, 230, 1)):
        h, s = man_(w, at(x, -480 if x > 0 else -420, z), k, W.unit(at(-0.25 if x > 0 else 0.3, 0.3, 0.9)), FAMILY, JEEP, "man")
        if x > 0:                                                          # and what's left of the lettuce
            w.part = "arm"; rd(w, [at(800 - 14 * k1, -250 + 26 * k1, 330 + 14 * k1) for k1 in range(8)], 44, 44, 31, FAMILY)
            for g in range(9):
                a = g / 9 * math.tau; o = X * math.cos(a) + Z * math.sin(a) * 0.7 + Y * 0.6; w.part = "lettuce"; w.plate(at(690, -20, 430) + o * 38, W.unit(o), Y, (30, 26, 38), W.BLUE if g % 2 else JEEP)
    slab(w, "road", at(0, -930, 60), X * 1000, Z * 880, 15, 13, ANY, lambda i, j: W.BLUE if i == 7 and j % 3 else FAMILY, 22)


def build(w):
    giraffe(w)
    jeep(w)
    people(w)
    B.first(w, "eye", "tongue", "horn", "muzzle", "ear", "head", "lettuce", "arm", "manface", "man", "mane", "neck", "lamp", "grille", "bumper", "frame", "wheel", "bonnet", "side", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 440, 1200).tolist(), "target": at(420, 360, 260).tolist(), "fov": 80},
    "jeep": {"pos": at(-300, -640, 1080).tolist(), "target": at(60, -520, 200).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Swallow", "Time"), ("Dragonfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
