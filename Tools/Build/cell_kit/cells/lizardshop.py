"""A very big lizard going up the shelves in a shop, round the core, and everything coming off them.

It's after something on the top one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lizardshop"
SEED = 1727
NAME = "It Is Looking for the Yoghurts"
DESCRIPTION = "It's Thailand, and it's a little shop, it's the sort that's never shut. And she's on the till. And there's a lizard come in. It's as long as a settee. It's walked in at the door like it's got a list. And it's gone down the end, past the crisps, and it's had a think, and it's gone up the shelves. It's just climbed. It's put its foot on the noodles, and there's noodles coming down, and there's cartons, there's all the milk gone. It's got its tail in the magazines. And it's got to the top, and it's put its arms along, and it's stopped there. It's got a view. And they've all got behind the counter. There's five of them behind a counter for two. And she's said, does it want anything. It'd been very hot out. It'd only come in for the cold."
SUBJECT = "An Asian water monitor lizard climbing the shelves of a convenience store in Thailand, groceries falling"
PARTS = {"nucleus": "Androundthechest", "membrane": "Youcantseehim", "cytoplasm": ("Petal", "even"), "sky": "Justcameinformilk"}
ORIGIN = {
    "maker": "a living water monitor, as long as a settee",
    "today": "five people behind a counter for two",
    "needs": "a little shop near Bangkok, in April 2021",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELF, TIN, LIZARD = W.TEAMS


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

def lizard(w):                                                             # it's put its foot on the noodles
    P = curve([at(-300, -820, 110), at(-560, -640, 110), at(-670, -260, 110), at(-630, 130, 120), at(-420, 480, 130), at(-60, 640, 140), at(300, 600, 150), at(470, 520, 160)], 540, 1000, 21); tube_(w, P, [(0, 24), (0.3, 72), (0.5, 104), (0.7, 142), (0.88, 128), (1, 84)], "lizard", 36, 24, lambda t, f, i, q: TIN if i % 9 == 4 and q % 2 else W.BLUE if i % 9 == 0 else LIZARD, Z)
    N = curve([at(470, 520, 160), at(600, 480, 190), at(700, 520, 220)], 540, 1000, 20); tube_(w, N, [(0, 84), (1, 72)], "neck", 34, 24, lambda t, f, i, q: W.BLUE if i % 5 == 4 else LIZARD, Z); c = at(740, 560, 260); f = W.unit(at(0.34, 0.42, 0.84)); s, u = hd(w, c, f, (84, 70, 96), 130, (28, 24, 28), lambda i, d: LIZARD); w.part = "snout"; w.rod([hold(c + f * (80 + 21 * k) - u * 8, 500, 1112) for k in range(5)], 100, 72, 21, lambda k, *_: W.BLUE if k == 3 else LIZARD, taper=lambda t: 1.1 - 0.4 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 38 + f * 36, W.unit(s * m + f * 0.6 + u * 0.4), u, 40, SHELF); w.part = "tongue"; rd(w, [c + f * (192 + 19 * k) + s * m * (8 + 9 * k) - u * 20 for k in range(4)], 20, 24, 20, TIN)
    for a0, d, m in ((at(-470, 420, 130), at(-0.75, 0.66, 0), 1), (at(-330, 560, 130), at(-0.35, 0.93, 0), 1), (at(330, 600, 150), at(0.25, 0.97, 0), -1), (at(390, 560, 150), at(0.55, -0.83, 0), 1)):
        d = W.unit(d); v = W.unit(np.cross(Z, d)); L = curve([a0 + d * 110, a0 + d * 230 + v * 60 * m, a0 + d * 340 + v * 10 * m], 510, 1070, 21); w.part = "leg"; w.rod(list(L), 72, 62, 21, lambda k, *_: W.BLUE if k % 5 == 4 else LIZARD, taper=lambda t: 1.25 - 0.4 * t)
        for g in range(-2, 3):
            e = W.unit(d + v * 0.42 * g); w.part = "claw"; rd(w, [L[-1] + e * (22 + 21 * k) for k in range(4)], 24, 28, 21, lambda k, *_: TIN if k == 3 else LIZARD)


def shop(w):
    for j in range(8):
        y = -790 + 220 * j; w.part = "shelf"
        for i in range(-14, 15):
            for k in (0, 1):
                p = at(76 * i, y, -230 - 66 * k)
                if 545 < np.linalg.norm(p) < 1100:
                    w.plate(p, Y, X, (71, 22, 61), W.BLUE if i % 6 == 0 else SHELF)
        for i in range(-7, 8):
            x = 128 * i + 40 * (j % 2); b = at(x, y + 70, -240)
            if 585 < np.linalg.norm(b) < 1050 and (i * 5 + j * 3) % 7:
                kind = (i + 2 * j) % 3; w.part = "tin"
                for g in range(3):
                    for q in range(8):
                        a = q / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(b + Y * 44 * (g - 1) + o * 42, o, Y, (29, 22, 41), W.BLUE if g == 1 and kind else SHELF if kind == 2 else TIN)
    for q in range(26):                                                    # there's noodles coming down
        x = 560 * math.sin(2.4 * q); y = 480 - 1240 * ((q * 0.7549) % 1); b = at(x, y, 330 + 130 * math.cos(1.7 * q)); d = W.unit(at(math.sin(q), math.cos(2 * q), math.sin(3 * q))); s = W.unit(np.cross(d, X + Y * 0.3)); t = np.cross(d, s)
        if 560 < np.linalg.norm(b) < 1050:
            for g in range(2):
                for k in range(7):
                    a = k / 7 * math.tau; o = s * math.cos(a) + t * math.sin(a); w.part = "falling"; w.plate(b + d * 40 * g + o * 36, o, d, (28, 24, 37), W.BLUE if g else TIN)
    slab(w, "floor", at(0, -880, 180), X * 1200, Z * 1000, 13, 11, ANY, lambda i, j: W.BLUE if (i + j) % 6 == 0 else SHELF, 14)


def build(w):
    lizard(w)
    shop(w)
    B.first(w, "eye", "tongue", "snout", "head", "neck", "claw", "leg", "lizard", "falling", "tin", "shelf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 640, 1000).tolist(), "target": at(480, 520, 140).tolist(), "fov": 80},
    "shelves": {"pos": at(-560, -360, 1060).tolist(), "target": at(-240, -160, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
