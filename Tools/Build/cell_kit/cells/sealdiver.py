"""A seal holding on to a diver by the flipper, the two of them right round the core, a long way down.

He's come to count the crabs. It isn't having it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealdiver"
SEED = 1892
NAME = "It Has Got Him by the Flipper Again"
DESCRIPTION = "There's a man goes down off the Farne Islands and he counts things. He's got a board and a pencil. And there's a seal. And he's writing on his board and he's stopped. He can't go forward. And he's looked round and it's got his flipper. It's got it in its mouth, not hard, and it's looking at him. And he's took it back. And he's done two more crabs. And it's got the other one. And it's let go, and it's gone round the front, and it's put its face right up to his glass and it's had a look at itself. And it's took hold of his hand. It's got nails on like a dog. It's holding his hand. And he's got forty minutes of air and he's got a square metre to do. And he's come up and they've said, how many crabs. And he's said, two."
SUBJECT = "grey seal holding a scuba diver by the flipper while he counts crabs, Farne Islands"
PARTS = {"nucleus": "Onlylooking", "membrane": "Threemoretogo", "cytoplasm": ("Bubbles", "even"), "sky": "Donotletgo"}
ORIGIN = {
    "maker": "a living seal who has nothing to do till four",
    "today": "a man with a board and a pencil",
    "needs": "forty feet down, off some islands",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, DIVER, SEAL = W.TEAMS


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

def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def seal(w):
    A = np.linspace(math.radians(-150), math.radians(28), 60); P = W.resample(np.array([ring_(a, 660, 90) for a in A]), 18)
    tube_(w, P, [(0, 40), (0.2, 124), (0.55, 214), (0.85, 170), (1, 140)], "body", 44, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else SEAL, Z)
    a = math.radians(42); c = ring_(a, 690, 150); f = W.unit(ring_(a + math.pi / 2, 0.70) + Z * 0.70); s, u = hd(w, c, f, (152, 144, 160), 280, (33, 26, 33), lambda i, d: SEAL)
    for m in (-1, 1):
        lump(w, c + s * m * 44 - u * 36 + f * 134, s, u, f, (62, 54, 46), 20, 30, lambda i, d: W.BLUE if i % 3 == 0 else SEAL, "cheek", 30); eye_(w, c + s * m * 82 + u * 38 + f * 118, W.unit(f + s * m * 0.6), u, 60, WEED)
        for g in range(3):
            w.part = "whisker"; rd(w, [c + f * 160 - u * (30 + 6 * g) + s * m * (92 + 34 * j) + u * (g - 1) * 17 * j for j in range(4)], 11, 32, 32, W.BLUE)
        e = math.radians(-66); b = ring_(e, 660, 90 + 150 * m); v = W.unit(ring_(e, 0.5) + Z * m * 0.8 + ring_(e - 1.5, 0.5)); w.part = "flipper"
        for j in range(4):
            rd(w, [b + (v + ring_(e - 1.5, 0.22) * (j - 1.5)) * (30 + 44 * k) for k in range(6)], 42, 34, 42, lambda k, *_: W.BLUE if k == 5 else SEAL, normal=Z)
        T = ring_(math.radians(-156), 680, 90); v = W.unit(ring_(math.radians(-156) - 1.4, 1) + ring_(math.radians(-156), 0.55 * m)); w.part = "tail"
        for j in range(3):
            rd(w, [T + (v + ring_(math.radians(-156), 0.2) * (j - 1)) * (30 + 42 * k) for k in range(5)], 40, 34, 40, lambda k, *_: W.BLUE if k == 4 else SEAL, normal=Z)
    lump(w, c + f * 190 - u * 6, s, u, f, (34, 26, 22), 11, 28, lambda i, d: WEED, "nose", 34)


def diver(w):
    A = np.linspace(math.radians(94), math.radians(166), 26); P = W.resample(np.array([ring_(a, 700, 60) for a in A]), 18)
    tube_(w, P, [(0, 104), (0.5, 128), (1, 116)], "suit", 40, 26, lambda t, a, i, q: W.BLUE if i % 6 == 5 else DIVER, Z)
    c = ring_(math.radians(184), 720, 130); f = W.unit(ring_(math.radians(184) + 1.57, 0.55) + Z * 0.8); s, u = hd(w, c, f, (108, 108, 112), 170, (31, 30, 31), lambda i, d: DIVER)
    for i in range(-2, 3):                                                 # it's had a look at itself
        for j in range(-1, 2):
            w.part = "glass"; w.plate(c + s * 42 * i + u * (28 + 40 * j) + f * (146 - 7 * i * i), W.unit(f + s * 0.2 * i), u, (39, 34, 37), DIVER if abs(i) == 2 else W.BLUE)
    H = curve([c + f * 120 - u * 70, ring_(math.radians(196), 960, 190), ring_(math.radians(170), 990, 100), ring_(math.radians(150), 930, 20)], 600, 1080, 26); w.part = "hose"; rd(w, H, 34, 34, 25, lambda k, *_: W.BLUE if k % 2 else DIVER)
    for m in (-1, 1):
        T = [ring_(math.radians(100 + 6.3 * k), 930, 60 + 62 * m) for k in range(9)]; tube_(w, W.resample(np.array(T), 18), [(0, 40), (0.1, 60), (0.9, 60), (1, 40)], "tank", 34, 28, lambda t, a, i, q: W.BLUE if i % 9 < 2 else WEED, Z)
        L = curve([ring_(math.radians(96), 700, 60 + 60 * m), ring_(math.radians(82), 760 + 40 * m, 60 + 80 * m), ring_(math.radians(70 if m > 0 else 74), 860 if m > 0 else 700, 130 + 90 * m)], 560, 1040, 18); tube_(w, L, [(0, 78), (1, 52)], "shin", 34, 28, lambda t, a, i, q: W.BLUE if i % 6 == 5 else DIVER, Z)
        v = W.unit(ring_(math.radians(64) - 1.57, 1) + Z * 0.2); w.part = "fin"
        for j in range(-1, 2):                                             # it's got his flipper
            rd(w, [L[-1] + (v + W.unit(np.cross(v, Z)) * 0.34 * j) * (60 + 38 * k) for k in range(5)], 44, 34, 35, lambda k, *_: W.BLUE if k == 0 else DIVER, normal=Z)
    G = curve([ring_(math.radians(160), 640, 170), ring_(math.radians(178), 560, 330), ring_(math.radians(196), 620, 420)], 520, 1040, 18); tube_(w, G, [(0, 62), (1, 46)], "sleeve", 32, 28, lambda t, a, i, q: DIVER, Z)
    b = ring_(math.radians(204), 660, 470); n = W.unit(at(0.35, 0.35, 0.87)); g = W.unit(np.cross(Y, n)); patch_(w, b, g, np.cross(n, g), n, 4, 5, 46, "board", lambda i, j: WEED if j % 2 and 0 < i < 3 else W.BLUE, 38)


def bottom(w):
    for q in range(26):
        a = math.radians(196 + 148 * ((q * 0.618) % 1)); z = -420 + 760 * ((q * 0.7549) % 1); b = at(900 * math.cos(a), 900 * math.sin(a), z); h = 5 + q % 5; w.part = "weed"
        for j in (-1, 1):
            rd(w, [b + at(30 * j + 34 * math.sin(k * 0.8 + q), 62 * k, 20 * math.cos(k * 0.7)) for k in range(h)], 58, 32, 60, lambda k, *_, q=q: W.BLUE if (k + q) % 5 == 0 else WEED, normal=Z)
    for q in range(6):                                                     # he counts things
        c = at(-520 + 210 * q, -830 + 30 * (q % 2), 330 + 60 * (q % 3))
        if np.linalg.norm(c) < 1040:
            lump(w, c, X, Y, Z, (76, 42, 54), 24, 32, lambda i, d: W.BLUE if i % 5 == 0 else DIVER, "crab", 32)
            for m in (-1, 1):
                w.part = "pincer"; rd(w, [c + at((74 + 26 * k) * m, 16 * k, 40) for k in range(3)], 40, 36, 27, DIVER)


def build(w):
    seal(w)
    diver(w)
    bottom(w)
    B.first(w, "nose", "eye", "whisker", "cheek", "head", "glass", "fin", "flipper", "tail", "board", "hose", "sleeve", "tank", "shin", "suit", "body", "pincer", "crab", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 660, 1230).tolist(), "target": at(420, 420, 160).tolist(), "fov": 74},
    "diver": {"pos": at(-760, 300, 1180).tolist(), "target": at(-560, 120, 140).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
