"""An elephant stood over the core with its trunk up at one side, and a man at the end of it who's getting all of it.

He'd asked it to do something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantspray"
SEED = 1736
NAME = "He Said Just Act Natural"
DESCRIPTION = "There's a man with a camera, he's got the hat, he's got the waistcoat with all the pockets. And there's an elephant having a drink. And he wants it a bit to the left. And it's not doing anything, it's just stood there filling up. It takes ages. It's about two gallons, it goes in the nose. And he's lying down, he's kneeling up, he's gone right in close. He's said, come on, give us something. And it's put its trunk up. And he's thought, oh, that's lovely, that. That's the one. And it's got him. It's gone right through him. It's gone in all the pockets. And he's stood there with his arms out. And it's looked at him, and it's gone back down for the other half. And it is a lovely picture. It's all grey, and there's a bit of an eye."
SUBJECT = "An elephant squirting a trunkful of water over a wildlife photographer and his tripod"
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Hecametostay", "cytoplasm": ("Rain", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living elephant who had been asked",
    "today": "a man with a lot of pockets",
    "needs": "a water hole, about four in the afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, MAN, ELEPHANT = W.TEAMS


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
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 48, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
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

def elephant(w):
    c = at(190, 690, 110); f = W.unit(at(-0.10, -0.04, 1)); s, u = hd(w, c, f, (212, 206, 176), 380, (35, 26, 35), lambda i, d: ELEPHANT)
    for m in (-1, 1):
        eye_(w, c + s * m * 130 + u * 22 + f * 128, W.unit(f + s * m * 0.6), u, 46, WATER); w.part = "lash"; rd(w, [c + s * m * (96 + 24 * k) + u * (74 - 5 * k * k) + f * 140 for k in range(4)], 24, 28, 23, W.BLUE)
        for j in range(8):                                                 # ears, flat to you
            r0 = 236 + 44 * j; n = 11 - (j > 5)
            for i in range(n):
                g = (0.50 - 1.62 * (i + 0.5) / n) * (1 - 0.03 * j); p = c + s * m * r0 * math.cos(g) + u * r0 * math.sin(g) - f * (40 + 5 * j); w.part = "ear"
                if 505 < np.linalg.norm(p) < 1104:
                    w.plate(p, W.unit(f - s * m * 0.12), W.unit(s * m * math.cos(g) + u * math.sin(g)), (1.62 * r0 / n * 0.9, 13, 40), W.BLUE if j == 7 or (i == 4 and j % 2) else ELEPHANT)
        w.part = "tusk"; rd(w, list(curve([c + s * m * 104 - u * 130 + f * 130, c + s * m * 170 - u * 250 + f * 240, c + s * m * 190 - u * 270 + f * 370], 500, 1090, 21)), 44, 44, 21, MAN, taper=lambda t: 1.2 - 0.7 * t)
        for x, z in ((430, 60), (400, -330)):
            K = curve([at(x * m, 420, z - 50), at((x + 60) * m, 60, z), at((x + 40) * m, -720, z)], 515, 960, 23); tube_(w, K, [(0, 130), (0.7, 104), (1, 124)], "leg", 42, 8, lambda t, f1, i, q: MAN if i > len(K) - 3 and q % 4 == 0 else W.BLUE if i % 8 == 7 else ELEPHANT, Z)
    N = curve([c + f * 160 - u * 70, at(110, 490, 370), at(-90, 420, 420), at(-330, 480, 400), at(-540, 640, 340), at(-660, 780, 290)], 520, 1090, 21); tube_(w, N, [(0, 96), (0.5, 66), (1, 46)], "trunk", 32, 12, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else ELEPHANT, Y)


def wet(w):                                                                # it's about two gallons
    for q in range(17):
        a = (q % 5 - 2) * 0.10; b = (q // 5 - 1.5) * 0.12; P = [at(-690 - 60 * t - 40 * a * 10 * t + 130 * b * t, 820 + 190 * t - 780 * t * t + 70 * b, 290 + 160 * a * 10 * t * 0.25 + 60 * b) for t in np.linspace(0.05, 1.28, 30)]
        w.part = "spray"; rd(w, [p for k, p in enumerate(P) if np.linalg.norm(p) < 1100], 22, 26, 21, lambda k, *_: W.BLUE if (k + q) % 4 == 0 else WATER)
    for q in range(12):
        r = 60 + 74 * q; n = max(8, int(math.tau * r / 62))
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -810, r * math.sin(a)); w.part = "pool"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, W.unit(at(math.cos(a), 0, math.sin(a))), (54, 34, 48), W.BLUE if q % 3 == 1 else WATER)


def man(w):                                                                # it's gone in all the pockets
    h, s = man_(w, at(-720, -560, 330), 420, W.unit(at(0.25, 0.3, 0.95)), MAN, ELEPHANT, "man"); f = W.unit(at(0.25, 0, 0.95)); w.part = "hat"
    for r, y, n in ((104, 46, 16), (66, 56, 10), (54, 88, 9)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = h + Y * y + o * r; w.plate(p, Y if y < 80 else o, o if y < 80 else Y, (math.tau * r / n * 0.88, 26, 36), W.BLUE if y == 56 else MAN) if np.linalg.norm(p) < 1110 else None
    for m in (-1, 1):
        w.part = "his arm"; S = at(-720, -230, 330) + s * m * 92; rd(w, [S + (s * m + Y * 0.12) * 24 * k for k in range(8)], 52, 46, 23, lambda k, *_: ELEPHANT if k == 7 else MAN)
    for g in range(3):
        a = g * math.tau / 3; w.part = "tripod"; rd(w, [at(-470, -420, 560) + at(0.30 * math.cos(a), -1, 0.30 * math.sin(a)) * 26 * k for k in range(14)], 30, 30, 25, MAN)
    slab(w, "camera", at(-470, -372, 600), X * 150, Y * 100, 3, 2, ANY, lambda i, j: W.BLUE if i == 1 else MAN, 74); slab(w, "camera", at(-470, -372, 520), X * 150, Y * 100, 3, 2, ANY, lambda i, j: MAN, 70)


def build(w):
    elephant(w)
    man(w)
    wet(w)
    B.first(w, "eye", "lash", "tusk", "trunk", "head", "ear", "manface", "hat", "his arm", "man", "camera", "tripod", "leg", "spray", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 700, 1200).tolist(), "target": at(110, 640, 160).tolist(), "fov": 78},
    "man": {"pos": at(-420, -80, 1220).tolist(), "target": at(-620, -260, 380).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
