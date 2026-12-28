"""A very small horse in a harness and four trainers, stood over the core, and somebody holding the handle.

It's waiting for the lights.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "guidehorse"
SEED = 1788
NAME = "It Has Got Trainers On So It Will Not Slip"
DESCRIPTION = "There's a man and he can't see, and he's allergic to dogs. So they've got him a horse. It's a little one, it comes up to your pocket. And it's been to school for it. It's done kerbs, it's done lifts, it's done when to go to the toilet, it knocks. And it's got two pairs of trainers on, for toddlers, because they've got a hard floor in the supermarket. And he's got hold of the handle and they've come to the road. And he's said forward. And it's not gone. And he's said it again, forward. And it's stood there like it was nailed down. And there's a car gone past, an electric one, you can't hear them. And it's waited, and it's had a look, and it's gone. They'll go till they're forty, them. You'd get through five dogs. It's got its own seat on the plane."
SUBJECT = "a miniature guide horse in trainers leading a blind man"
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Nobodysaidanything", "cytoplasm": ("Star", "even"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "a living horse that comes up to your pocket",
    "today": "a man who was allergic to dogs",
    "needs": "the edge of a road, outside a supermarket",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, MAN, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(-520, 520, 60), at(-300, 610, 70), at(40, 600, 90), at(340, 610, 110)], 580, 900, 20); tube_(w, P, [(0, 150), (0.4, 182), (1, 160)], "body", 40, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 31 == 0 else HORSE, Z)
    N = curve([at(400, 620, 130), at(520, 690, 190), at(580, 720, 230)], 620, 1060, 18); tube_(w, N, [(0, 150), (1, 108)], "neck", 36, 26, lambda t, f, i, q: HORSE, Z)
    c = at(640, 640, 320); f = W.unit(at(0.50, -0.56, 0.66)); s, u = hd(w, c, f, (110, 112, 130), 190, (31, 26, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > -0.2 else HORSE)
    w.part = "muzzle"
    for g in range(6):
        R = 84 - 4 * g
        for i in range(11):
            a = i / 11 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (116 + 29 * g) - u * 16 + o * R, o, f, (math.tau * R / 11 * 0.88, 26, 28), W.BLUE if g > 3 else ROAD if g == 1 else HORSE)
    for m in (-1, 1):
        eye_(w, c + s * m * 94 + u * 34 + f * 52, W.unit(s * m + f * 0.5), u, 50, ROAD)
        w.part = "nostril"; w.plate(c + f * 278 - u * 10 + s * m * 30, f, u, (24, 28, 28), ROAD)
        for g in range(4):
            w.part = "ear"; rd(w, [c + s * (m * 62 + 22 * (h - 0.5)) + u * (118 + 26 * g) - f * 20 for h in range(2 if g < 3 else 1)], 26, 36, 21, HORSE, normal=f)
    for g in range(9):                                                     # there's a lot of hair on it, for the size
        t = g / 8; b = at(560 - 230 * t, 865 - 60 * t, 290 - 40 * t); w.part = "mane"; rd(w, [b + at(-6 * k, -30 * k + 6, 26 + 6 * k) for k in range(6 + g % 3)], 30, 28, 31, lambda k, *_: W.BLUE if k % 3 == 2 else HORSE)
    for g in range(4):
        w.part = "mane"; rd(w, [c + s * 22 * (g - 1.5) + u * (118 - 30 * k) + f * (60 + 22 * k) for k in range(3)], 20, 28, 31, W.BLUE)
    for x, z in ((-560, 190), (-450, -90), (430, -70), (540, 230)):
        L = curve([at(x, 420, z * 0.7), at(x, 60, z), at(x, -300, z), at(x, -520, z)], 490, 900, 22); tube_(w, L, [(0, 118), (0.4, 72), (1, 56)], "leg", 32, 25, lambda t, f1, i, q: HORSE if t < 0.86 else W.BLUE, Z)
        c1 = at(x + 34, -606, z + 26)                                      # two pairs, for toddlers
        lump(w, c1, X, Y, Z, (116, 62, 78), 70, 34, lambda i, d: W.BLUE if d[1] > 0.55 or abs(d[0] - 0.1) < 0.12 else MAN, "shoe", 30)
        w.part = "sole"; rd(w, [at(x - 74 + 36 * k, -684, z + 26) for k in range(7)], 150, 34, 33, W.BLUE, normal=Y)
    T = curve([at(-630, 580, 40), at(-790, 480, 40), at(-840, 200, 50), at(-800, -80, 70)], 620, 1000, 20); tube_(w, T, [(0, 50), (0.4, 78), (1, 40)], "tail", 30, 25, lambda t, f1, i, q: W.BLUE if q % 3 == 0 else HORSE, Z)


def harness(w):
    for x in (-60, 250):
        for i in range(20):
            a = i / 20 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "strap"; w.plate(at(x, 604, 86 + 0.05 * x) + o * 214, o, X, (math.tau * 214 / 20 * 0.9, 24, 62), W.BLUE if i % 5 == 0 else ROAD)
    for m in (-1, 1):                                                      # and that's what you hold
        w.part = "handle"; rd(w, [at(220 - 34 * k, 700 + 13 * k, 90 + 200 * m - 0 * k) for k in range(22)], 40, 40, 34, lambda k, *_: W.BLUE if k % 6 == 5 else ROAD)
    w.part = "handle"; rd(w, [at(-520, 985, 90 + 40 * (k - 5)) for k in range(11)], 44, 44, 38, W.BLUE)


def man(w):
    b = at(-880, -640, 250); h, s = man_(w, b, 720, W.unit(at(0.5, 0, 0.87)), MAN, ROAD, "man")
    A = curve([at(-840, 60, 330), at(-760, 330, 340), at(-620, 560, 300)], 620, 1060, 20); tube_(w, A, [(0, 56), (1, 42)], "arm", 30, 25, lambda t, f, i, q: W.BLUE if t > 0.86 else MAN, Z)
    w.part = "glasses"
    for m in (-1, 1):
        w.plate(h + s * m * 48 + W.unit(at(0.5, 0, 0.87)) * 132, W.unit(at(0.5, 0, 0.87)), Y, (66, 28, 46), W.BLUE)
    for j in range(12):                                                    # the kerb, and what's going past
        w.part = "kerb"; w.plate(at(-700 + 128 * j, -760, 470), Z, X, (70, 60, 116), W.BLUE if j % 2 else ROAD)
    slab(w, "path", at(0, -735, 60), X * 1420, Z * 700, 20, 9, ANY, lambda i, j: W.BLUE if (i + j) % 4 == 0 else ROAD, 18)


def build(w):
    horse(w)
    harness(w)
    man(w)
    B.first(w, "nostril", "eye", "muzzle", "ear", "head", "sole", "shoe", "handle", "strap", "glasses", "manface", "arm", "mane", "neck", "leg", "body", "tail", "man", "kerb", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(740, 680, 1220).tolist(), "target": at(420, 560, 240).tolist(), "fov": 80},
    "shoes": {"pos": at(420, -760, 1100).tolist(), "target": at(60, -520, 120).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Equus", "Time"), ("Butterfly", "Charge"), ("Bee", "Space"))]
HIVES = []
