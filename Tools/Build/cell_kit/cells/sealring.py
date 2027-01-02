"""A seal lying right round underneath the core with its head up and somebody's frisbee stuck on its neck.

They've come with the scissors.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealring"
SEED = 1792
NAME = "Somebody Threw It and It Never Came Back"
DESCRIPTION = "There's a beach in Norfolk with seals on it, there's two thousand. And there's one with a frisbee on. It's one of them that's just a ring. She'll have put her head through it when she was little, for something to do. And she's grown. And it hasn't. So there's people been going down with binoculars every day for months, and every time they get near she's gone in the sea. And they've crept up on their tummies, they've got a net. And there's one with some big scissors. She's had a look at him, and she's had a look at the sea, and she was that tired. And they've got a towel over her head and it's gone snip. And that was it. She was in the hospital five months, she put a lot of weight on. And there were hundreds of people came when she went back. They've asked you not to bring them, the rings."
SUBJECT = "a grey seal with a flying ring frisbee stuck round its neck, cut free by rescuers"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Neverputmuchin", "cytoplasm": ("Drop", "even"), "sky": "Upwelling"}
ORIGIN = {
    "maker": "a living seal who put her head through it when she was little",
    "today": "somebody with some big scissors",
    "needs": "a beach in Norfolk with two thousand seals on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, RING, SEAL = W.TEAMS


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


def seal(w):
    P = curve([at(620, 380, 260), at(700, 80, 220), at(640, -260, 180), at(420, -560, 160), at(60, -690, 150), at(-320, -620, 130), at(-620, -400, 110), at(-780, -150, 100)], 600, 900, 20)
    tube_(w, P, [(0, 104), (0.1, 122), (0.35, 188), (0.6, 176), (1, 62)], "body", 41, 17, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else SEAL, Z)
    c = at(560, 600, 310); f = W.unit(at(-0.16, 0.10, 0.98)); s, u = hd(w, c, f, (150, 142, 146), 250, (32, 26, 32), lambda i, d: W.BLUE if i % 23 == 0 else SEAL)
    for m in (-1, 1):
        for r, n, k, C in ((46, 10, 40, W.BLUE), (15, 4, 42, SAND)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(c + s * m * 72 + u * 26 + f * 126 + o * r, W.unit(f + s * m * 0.4), W.unit(o), (math.tau * r / n * 0.88, 28, k), C)
        lump(w, c + s * m * 38 - u * 46 + f * 142, s, u, f, (52, 44, 42), 28, 28, lambda i, d: SEAL, "cheek")
        for g in range(4):
            e = c + s * m * 72 - u * (42 + 11 * g) + f * 170; d = W.unit(s * m - u * (0.05 + 0.2 * g) + f * 0.2); w.part = "whisker"; rd(w, [e + d * (18 + 25 * k) for k in range(6)], 13, 13, 25, W.BLUE)
    lump(w, c - u * 12 + f * 180, s, u, f, (34, 26, 24), 14, 24, lambda i, d: SAND, "nose")
    a0 = W.unit(P[3] - P[0]); e1 = W.unit(np.cross(a0, Z)); e2 = np.cross(a0, e1); b = P[1]      # it's one of them that's just a ring
    for j in range(3):
        for i in range(30):
            a = i / 30 * math.tau; o = e1 * math.cos(a) + e2 * math.sin(a); w.part = "ring"; r = 150 + 42 * j; w.plate(b + o * r - a0 * (10 * j), a0, o, (math.tau * r / 30 * 0.9, 64, 39), W.BLUE if j == 1 and i % 3 == 0 else RING)
    for K in ((at(700, -130, 380), at(860, -300, 430), at(900, -500, 400)), (at(430, -420, 330), at(330, -520, 500), at(170, -600, 590))):
        F = curve(list(K), 560, 1090, 24); w.part = "flipper"; rd(w, F, 130, 42, 23, lambda k, *_: W.BLUE if k % 6 == 5 else SEAL, taper=lambda t: 1.1 - 0.4 * t, normal=Z)
    for g in (-1, 1):
        d = W.unit(at(-0.45 - 0.35 * (g < 0), 0.85 - 0.45 * (g < 0), 0.05)); w.part = "flipper"; rd(w, [at(-790, -110, 100) + d * (30 + 26 * k) for k in range(9)], 96, 38, 25, lambda k, *_: W.BLUE if k > 6 else SEAL, taper=lambda t: 0.6 + 0.7 * t, normal=Z)


def beach(w):
    for j in range(11):
        for i in range(24):
            x, z = -1000 + 88 * i, -560 + 100 * j; p = at(x, -880 + 34 * math.sin(x * 0.008 + 0.6 * j), z); w.part = "sand"
            if np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Y - X * 0.27 * math.cos(x * 0.008 + 0.6 * j)), X, (82, 26, 92), W.BLUE if (i + 2 * j) % 8 == 0 else SAND)
    for q in range(4):                                                     # and she's had a look at the sea
        w.part = "sea"; rd(w, [at(-940 + 56 * k, 560 + 92 * q + 24 * math.sin(k * 0.7 + 1.5 * q), -560) for k in range(34)], 36, 26, 52, lambda k, *_, q=q: W.BLUE if (k + q) % 5 == 0 else SAND)
    for q, (x, y, k) in enumerate(((-820, 230, 0.8), (-640, 380, 0.6), (-900, 420, 0.55))):   # everybody else
        S = [at(x + 60 * k * g, y + 20 * k * math.sin(g * 0.8) + (60 * k if g > 4 else 0), -330) for g in range(7)]; w.part = "others"; rd(w, S, 110 * k, 90 * k, 56 * k, SEAL, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * (0.15 + 0.7 * t)))


def people(w):                                                             # it's gone snip
    h, s = man_(w, at(-560, 60, 330), 330, W.unit(at(0.9, 0.2, 0.4)), RING, SAND, "man")
    w.part = "arm"; rd(w, [at(-470 + 27 * k, 290 + 22 * k, 390) for k in range(10)], 50, 50, 34, lambda k, *_: W.BLUE if k > 8 else RING)
    for m in (-1, 1):
        d = W.unit(at(0.95, 0.10 + 0.24 * m)); b = at(-150, 560, 400); w.part = "scissors"; rd(w, [b + d * (20 + 31 * k) for k in range(11)], 46, 32, 30, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
        for i in range(12):
            a = i / 12 * math.tau; w.part = "scissors"; w.plate(b - d * 74 + (X * math.cos(a) + Y * math.sin(a)) * 52 + Y * -34 * m * 0, Z, X * math.cos(a) + Y * math.sin(a), (25, 36, 26), RING) if m > 0 else w.plate(b - X * 70 - Y * 112 + (X * math.cos(a) + Y * math.sin(a)) * 52, Z, X * math.cos(a) + Y * math.sin(a), (25, 36, 26), RING)


def build(w):
    seal(w)
    people(w)
    beach(w)
    B.first(w, "eye", "nose", "cheek", "whisker", "ring", "head", "scissors", "flipper", "manface", "arm", "man", "body", "others", "sand", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 560, 1260).tolist(), "target": at(440, 420, 280).tolist(), "fov": 78},
    "snip": {"pos": at(-420, 480, 1140).tolist(), "target": at(-120, 360, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Minnow", "Space"))]
HIVES = []
