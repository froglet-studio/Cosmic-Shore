"""A small horse going up a hill over the core with a load on her back, and nobody leading her.

She knows the way. She's done it fifty times today.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "reckless"
SEED = 1745
NAME = "They Only Showed Her Once"
DESCRIPTION = "She's only little. She's a racehorse, or she was going to be, and the soldiers have bought her for two hundred and fifty dollars. And they've shown her the hill. They've walked her up it once, with the shells on. And then there's been the five days. And she's done it on her own. She's gone up with them on, and they've took them off, and she's come down, and they've put some more on. She's done it fifty one times in the one day. It's thirty five miles. There's things going off. She's been hit twice and she's not stopped. And they put their jackets on her, the lads did. They took their own ones off. And they made her a sergeant. And she got into the tent, after, and she had all the scrambled eggs, and nobody said a word."
SUBJECT = "Sergeant Reckless, the mare who carried recoilless rifle shells up a hill alone for the Marines in the Korean War"
PARTS = {"nucleus": "Allthetens", "membrane": "Roots", "cytoplasm": ("Ash", "even"), "sky": "Theyallwenthome"}
ORIGIN = {
    "maker": "a living mare called Reckless",
    "today": "the lads, with their jackets off",
    "needs": "a hill in Korea, in March 1953",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HILL, SHELL, HORSE = W.TEAMS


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

def mare(w):
    P = curve([at(-440, 480, 60), at(-240, 590, 80), at(60, 660, 110), at(270, 710, 140)], 580, 900, 21); tube_(w, P, [(0, 104), (0.35, 128), (0.75, 126), (1, 104)], "mare", 40, 24, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else HORSE, Z)
    N = curve([at(290, 720, 150), at(420, 810, 190), at(500, 890, 220)], 600, 1040, 21); tube_(w, N, [(0, 100), (1, 66)], "neck", 36, 24, lambda t, f, i, q: SHELL if math.sin(f) > 0.93 else W.BLUE if i % 7 == 6 else HORSE, Z)
    c = at(560, 850, 280) * 0.97; f = W.unit(at(0.40, -0.42, 0.82)); s, u = hd(w, c, f, (92, 100, 104), 160, (30, 26, 30), lambda i, d: HORSE); w.part = "snout"; w.rod([hold(c + f * (92 + 21 * k) - u * (12 + 3 * k), 500, 1114) for k in range(7)], 90, 80, 21, lambda k, *_: SHELL if k == 6 else W.BLUE if k in (1, 2) else HORSE, taper=lambda t: 1.1 - 0.35 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 26 + f * 48, W.unit(s * m + f * 0.7), u, 46, HILL); w.part = "ear"; rd(w, [c + s * m * (40 + 8 * k) + u * (88 + 22 * k) for k in range(4)], 42, 28, 22, HORSE, taper=lambda t: 1.2 - 0.7 * t)
        A = curve([at(290, 600, 130 + 62 * m), at(420 + 60 * m, 430 + 30 * m, 150 + 74 * m), at(520 + 80 * m, 280 + 60 * m, 160 + 78 * m), at(560 + 60 * m, 30 + 90 * m, 170 + 80 * m)], 530, 1000, 22); w.part = "leg"; rd(w, list(A), 62, 58, 22, lambda k, *_: SHELL if k > len(A) - 4 else W.BLUE if k > len(A) - 8 else HORSE, taper=lambda t: 1.45 - 0.7 * t)
        H = curve([at(-430, 430, 60 + 62 * m), at(-600 + 50 * m, 250, 80 + 74 * m), at(-560 + 60 * m, 0, 90 + 78 * m), at(-680 + 70 * m, -270, 100 + 80 * m)], 530, 1000, 22); rd(w, list(H), 68, 62, 22, lambda k, *_: SHELL if k > len(H) - 4 else W.BLUE if k > len(H) - 8 else HORSE, taper=lambda t: 1.6 - 0.85 * t)
        for q in range(4):                                                 # with the shells on
            o = at(-60 - 100 * (q % 2) + 40, 660 - 80 * (q // 2) - 40, 90 + 178 * m); d = W.unit(at(0.95, 0.30, 0))
            for k in range(9):
                r = 38 * (1 if k < 6 else 1.05 - 0.28 * (k - 5)); n = 8
                for i in range(n):
                    a = i / n * math.tau; v = np.cross(d, Z) * math.cos(a) + Z * math.sin(a); p = o + d * 27 * (k - 4) + v * r + Y * 4; w.part = "shell"; w.plate(p, v, d, (math.tau * r / n * 0.86, 28, 25), W.BLUE if k == 5 else SHELL) if np.linalg.norm(p) < 1104 else None
    w.part = "tail"; rd(w, list(curve([at(-500, 520, 60), at(-640, 480, 40), at(-740, 300, 40), at(-800, 120, 50)], 560, 1000, 22)), 62, 52, 22, lambda k, *_: W.BLUE if k % 6 == 5 else SHELL, taper=lambda t: 0.7 + 0.7 * math.sin(2.7 * t))


def hill(w):
    for i in range(1500):
        a = i * W.GOLDEN; r = 1060 * math.sqrt((i + 0.5) / 1500); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -330 + 0.46 * x - 330 * max(0, 1 - abs(z) / 700) * (1 if abs(x) < 420 else 0.25) + 24 * math.sin(x / 60) * math.cos(z / 75), z); w.part = "hill"
        if 540 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - X * 0.46), W.unit(X + Y * 0.46), (52, 14, 52), W.BLUE if math.sin(i * 1.7) > 0.93 else HILL)
    for q, (x, z) in enumerate(((760, -200), (-700, 420), (880, 260))):
        man_(w, at(x, -300 + 0.46 * x - 80, z), 260, W.unit(at(-0.4 * x / 700, 0.1, 0.8)), SHELL, HORSE, "man")
    for q in range(5):                                                     # there's things going off
        o = at((-880, -600, -330, 700, -960)[q], (430, 830, -960, -560, -60)[q], (-260, -220, 160, -330, -300)[q]) * 0.98
        for i in range(16):
            d = W.fibonacci(16)[i]; w.part = "burst"; rd(w, [o + d * (30 + 24 * k) for k in range(3 + i % 3)], 22, 24, 22, lambda k, *_: W.BLUE if k == 0 else SHELL)


def build(w):
    mare(w)
    hill(w)
    B.first(w, "eye", "snout", "ear", "head", "neck", "shell", "mare", "leg", "tail", "manface", "man", "hill", "burst")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 900, 1120).tolist(), "target": at(420, 720, 200).tolist(), "fov": 78},
    "shells": {"pos": at(-560, 560, 1120).tolist(), "target": at(-120, 520, 140).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
