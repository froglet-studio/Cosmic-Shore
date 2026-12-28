"""Looking straight at a telephone with a gecko going round the core on the glass, and a list of everybody it has rung.

It didn't say anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "geckophone"
SEED = 1763
NAME = "It Has Rung Everybody and Not Said a Word"
DESCRIPTION = "There's a hospital in Hawaii and it's for seals. And the vet's having her dinner and the phone's gone. And there's nobody there. And it's gone again, it's gone nine times, and it's her own hospital ringing her up. And she's thought, there's a seal in trouble. So she's come running in. And everybody's ringing now, they're all saying, did you want me. And she's rung the phone people, and they've said, it's coming from the one line, love, it's the one in the lab. And she's gone in the lab. And there's a gecko sat on the telephone. He's got his little feet on the glass. And he's put one down, and he's rung somebody up, he's rung the last man who called. And he's looked at her. So she's taken him outside and put him on a leaf. She's kept the number."
SUBJECT = "a gecko sitting on a touchscreen telephone making calls at a monk seal hospital in Hawaii"
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Youcantseehim", "cytoplasm": ("Spark", "even"), "sky": "Vigil"}
ORIGIN = {
    "maker": "a living gecko on a telephone",
    "today": "a vet who thought it was a seal",
    "needs": "a hospital for monk seals in Hawaii",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, NUMBERS, GECKO = W.TEAMS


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


def gecko(w):
    A = [math.radians(a) for a in np.linspace(228, 6, 26)]; R = [600 + 60 * math.sin(3.1 * i / 26 * math.tau * 0.5) for i in range(26)]
    P = curve([ring(a, r, 250) for a, r in zip(A, R)], 560, 900, 20); tube_(w, P, [(0, 14), (0.25, 48), (0.42, 66), (0.5, 104), (0.72, 118), (0.88, 82), (1, 74)], "body", 33, 25, lambda t, f, i, q: W.BLUE if (i % 7 == 3 and t < 0.46) or (t > 0.46 and (3 * i + 5 * q) % 11 == 0) else GECKO, Z)
    e = P[-1]; f = W.unit(P[-1] - P[-4]); s = W.unit(np.cross(Z, f)); c = e + f * 84 + Z * 14
    lump(w, c, s, Z, f, (112, 72, 140), 130, 33, lambda i, d: GECKO, "head")
    for m in (-1, 1):
        p = c + s * m * 84 + Z * 52 + f * 24; lump(w, p, s, Z, f, (44, 42, 46), 24, 26, lambda i, d: W.BLUE, "eye"); w.part = "eye"; w.plate(p + W.unit(Z + s * m * 0.5) * 60, W.unit(Z + s * m * 0.5), f, (18, 24, 62), NUMBERS)
    n = len(P)
    for t, back in ((0.86, 1), (0.53, -1)):                                # his little feet on the glass
        i0 = int(n * t); b = P[i0]; g = W.unit(P[min(n - 1, i0 + 2)] - P[i0 - 2]); o = W.unit(np.cross(Z, g))
        for m in (-1, 1):
            K = b + o * m * 205 + g * 40 * back - Z * 20; F = b + o * m * (268 if o @ b * m > 0 else 150) + g * (190 if back > 0 else -170) - Z * 70
            if np.linalg.norm(F) < 520:
                F = F * 530 / np.linalg.norm(F)
            if np.linalg.norm(K) < 520:
                K = K * 530 / np.linalg.norm(K)
            w.part = "leg"; rd(w, list(curve([b + o * m * 96, K, F], 505, 1090, 22)), 52, 46, 20, lambda k, *_: W.BLUE if k % 5 == 4 else GECKO)
            d0 = W.unit(F - K)
            for h in range(5):
                a = (h - 2) * 0.55; d = d0 * math.cos(a) + np.cross(Z, d0) * math.sin(a); w.part = "toe"; rd(w, [F + d * (22 + 21 * k) for k in range(4)], 24, 24, 19, GECKO); q = F + d * 104; w.plate(q, Z, d, (46, 26, 40), W.BLUE) if 500 < np.linalg.norm(q) < 1108 else None


def phone(w):
    def edge(a, hx=660, hy=900, p=7):
        return 1 / ((abs(math.cos(a)) / hx) ** p + (abs(math.sin(a)) / hy) ** p) ** (1 / p)
    for j, (k, z, C) in enumerate(((1.0, 90, NUMBERS), (1.0, 10, W.BLUE), (1.0, -70, NUMBERS), (0.93, 120, GLASS))):
        m = 92
        for i in range(m):
            a = i / m * math.tau; r = edge(a) * k; b = edge(a + 0.03) * k; p = ring(a, r, z); t = W.unit(ring(a + 0.03, b, z) - p); o = np.cross(t, Z); w.part = "case"; w.plate(p, o if j < 3 else Z, Z if j < 3 else o, (56, 26, 72 if j < 3 else 50), C) if np.linalg.norm(p) < 1108 else None
    for q in range(11):                                                    # who he's rung
        y = 790 - 158 * q
        for i in range(12):
            x = -540 + 98 * i; p = at(x, y, -40); w.part = "glass"
            if 560 < np.linalg.norm(p) < 1100 and abs(y) < 830:
                w.plate(p, Z, X, (146, 12, 90), W.BLUE if (q + i) % 9 == 0 else GLASS)
        if abs(y) > 380 and abs(y) < 830:
            disc_(w, at(470, y, 26), Z, 58, NUMBERS, "person", 10, 44)
            w.part = "name"; rd(w, [at(350 - 52 * k, y + 20, 20) for k in range(6 + (q * 5) % 5)], 34, 40, 49, NUMBERS, normal=Z); rd(w, [at(350 - 52 * k, y - 30, 20) for k in range(3 + (q * 3) % 4)], 22, 30, 49, W.BLUE, normal=Z)
    for q in range(4):                                                     # and it's ringing
        for m in (-1, 1):
            w.part = "ringing"; rd(w, [at(m * (770 + 70 * q) * math.cos(b), 660 * math.sin(b) * (0.5 + 0.12 * q), 40) for b in np.linspace(-0.6, 0.6, 9 + 2 * q)], 32, 36, 50, lambda k, *_, q=q: W.BLUE if q % 2 else NUMBERS, normal=Z)


def build(w):
    gecko(w)
    phone(w)
    B.first(w, "eye", "head", "toe", "leg", "body", "person", "name", "case", "ringing", "glass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "gecko": {"pos": at(300, 460, 1180).tolist(), "target": at(420, 260, 200).tolist(), "fov": 80},
    "names": {"pos": at(-160, 820, 1080).tolist(), "target": at(60, 600, 0).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
