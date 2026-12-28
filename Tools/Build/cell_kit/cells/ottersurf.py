"""An otter lying on somebody's surfboard over the top of the core, and the somebody's in the water.

It's not giving it back. It's waxed it with its tummy.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ottersurf"
SEED = 1867
NAME = "It Has Got a Better Board Than Him"
DESCRIPTION = "There's an otter in Santa Cruz and she steals surfboards. She just comes up at the side. And you're sat there, waiting for a wave, and there's a face. And she's got her hands on it. And she gets on. And you've to get off, because it's the law, you can't touch them. So there's a feller treading water, and it's his best board, and there's an otter on it. And she's had a bite out of the end. And there's a wave come. And she's looked over her shoulder. And she's gone with it. She's gone all the way in to the beach, she's lay there with her feet out. And they were all cheering. He was cheering. And he's swam in after it, and she'd turned it round, and she'd gone back out for another one. They sent some people from the government with a boat and a net, and they've been out nine times. She's had two off them."
SUBJECT = "sea otter that stole surfboards from surfers in Santa Cruz, lying on the board on a wave"
PARTS = {"nucleus": "Onlylooking", "membrane": "Fronds", "cytoplasm": ("Bubbles", "even"), "sky": "Donotletgo"}
ORIGIN = {
    "maker": "a living otter who looked over her shoulder",
    "today": "a feller treading water",
    "needs": "Santa Cruz, with a good swell on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, BOARD, OTTER = W.TEAMS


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



E1 = np.array([0.96, 0.26, 0.10]); E1 = E1 / np.linalg.norm(E1)


def otter(w):
    d = W.unit(at(*E1)); m0 = at(-10, 640, 60)
    P = [m0 + d * x + Y * (30 + 34 * math.sin(math.pi * (x + 420) / 760)) for x in range(-420, 341, 20)]; tube_(w, W.resample(np.array(P), 18), [(0, 92), (0.3, 158), (0.7, 140), (1, 112)], "body", 38, 9, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else OTTER, Z)
    c = m0 + d * 420 + Y * 84 + Z * 60; f = W.unit(at(0.48, -0.36, 0.80)); s, u = hd(w, c, f, (140, 116, 130), 240, (32, 23, 32), lambda i, e: W.BLUE if e[1] < -0.2 and abs(e[0]) > 0.4 else OTTER)
    lump(w, c + f * 124 - u * 26, s, u, f, (74, 52, 46), 30, 28, lambda i, e: W.BLUE, "muzzle", 26); lump(w, c + f * 172 - u * 6, s, u, f, (32, 24, 22), 9, 24, lambda i, e: SEA, "nose", 30)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 32 + f * 100, W.unit(f + s * m * 0.5), u, 42, SEA); lump(w, c + s * m * 126 + u * 54, s, u, f, (30, 34, 28), 9, 24, lambda i, e: OTTER, "ear", 28)
        for k in range(4):
            w.part = "whisker"; o = c + f * 140 + s * m * 66 - u * (20 + 14 * k); rd(w, [o + (s * m + f * 0.2 - u * 0.16 * k) * 32 * j for j in range(4)], 12, 34, 30, W.BLUE)
        A = curve([m0 + d * 290 + Z * 100 * m + Y * 10, m0 + d * 420 + Z * 160 * m - Y * 40, m0 + d * 540 + Z * 120 * m - Y * 56], 500, 1060, 20); w.part = "paw"; rd(w, A, 62, 44, 21, lambda k, *_, n=len(A): W.BLUE if k > n - 3 else OTTER, normal=Y)
        w.part = "foot"; rd(w, [m0 - d * (400 + 34 * k) + Z * (70 + 16 * k) * m - Y * 6 for k in range(6)], 84, 40, 32, lambda k, *_: W.BLUE if k > 3 else OTTER, normal=Y)
    T = [m0 - d * (440 + 26 * k) + Y * (30 + 0.9 * k * k) for k in range(15)]; w.part = "tail"; rd(w, [p for p in T if np.linalg.norm(p) < 1095], 92, 44, 25, lambda k, *_: W.BLUE if k % 5 == 4 else OTTER, normal=Y, taper=lambda t: 1.1 - 0.7 * t)


def board(w):
    d = W.unit(at(*E1)); n = W.unit(Y - d * (Y @ d)); m0 = at(0, 545, 60); z = W.unit(np.cross(d, n))
    for i in range(41):
        x = -800 + 40 * i; t = (i - 20) / 20; wd = 190 * math.sqrt(max(0, 1 - abs(t) ** 2.6))
        for j in range(-3, 4):
            if abs(j) * 56 > wd or (i > 36 and j > 0 and i % 2):            # she's had a bite out of the end
                continue
            p = m0 + d * x + z * 56 * j + n * 60 * t * t; w.part = "deck"
            if 455 < np.linalg.norm(p) < 1090:
                w.plate(p, n, d, (54, 38, 38), W.BLUE if j == 0 or abs(j) == 3 else BOARD)
    for q in range(4):
        w.part = "fin"; p = m0 - d * (640 + 30 * q) - n * (50 + 34 * q); w.plate(p, z, n, (110 - 20 * q, 40, 32), BOARD)


def sea(w):
    for r in range(13):                                                    # and there's a wave come
        for i in range(31):
            x = -930 + 62 * i; a = math.radians(-60 + 21 * r); y = -230 + 0.16 * x + 420 * math.sin(a) + 40 * math.sin(x * 0.01); p = at(x, y, -480 - 230 * math.cos(a)); w.part = "wave"
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(at(0, math.sin(a), -math.cos(a))), X, (98, 12, 56), W.BLUE if r > 10 or (i + 2 * r) % 9 == 0 else SEA)
    for i in range(29):
        for j in range(15):
            x = -980 + 70 * i; z = -300 + 88 * j; y = -520 + 46 * math.sin(x * 0.009 + z * 0.006) - 0.0002 * z * z; p = at(x, y, z); w.part = "water"
            if 500 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(at(-0.4 * math.cos(x * 0.009 + z * 0.006), 1, 0.05)), X, (80, 10, 62), W.BLUE if (i + 3 * j) % 8 == 0 else SEA)
    for i in range(46):
        x = -900 + 40 * i; a = math.radians(-60 + 21 * 12.6); p = at(x, -230 + 0.16 * x + 420 * math.sin(a) + 34 * math.sin(i * 1.9) - 30, -440 - 230 * math.cos(a)); w.part = "foam"
        if 560 < np.linalg.norm(p) < 1085:
            lump(w, p, X, Y, Z, (34, 34, 34), 6, 28, lambda k, e: W.BLUE, "foam", 30)
    c = at(-560, -330, 620)                                                 # a feller treading water
    lump(w, c, X, Y, Z, (86, 100, 86), 90, 30, lambda i, e: BOARD if e[1] > 0.35 or e[2] < -0.2 else (W.BLUE if i % 4 == 0 else OTTER), "feller", 28)
    for m in (-1, 1):
        w.part = "arm"; rd(w, [c + X * m * (130 + 14 * k) + Y * (-90 + 52 * k) for k in range(7)], 44, 44, 50, lambda k, *_: OTTER if k > 5 else BOARD)
        w.part = "look"; w.plate(c + X * 34 * m + Y * 14 + Z * 96, Z, Y, (26, 34, 30), SEA)


def build(w):
    otter(w)
    board(w)
    sea(w)
    B.first(w, "nose", "eye", "look", "whisker", "muzzle", "ear", "head", "paw", "foot", "body", "tail", "fin", "deck", "feller", "arm", "foam", "wave", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 860, 1220).tolist(), "target": at(300, 680, 160).tolist(), "fov": 74},
    "feller": {"pos": at(-640, -60, 1300).tolist(), "target": at(-420, -260, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Seahorse", "Space"))]
HIVES = []
