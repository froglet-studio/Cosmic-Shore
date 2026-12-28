"""A hen sat on the core in the middle of a sailing boat, with the sails up behind her and ice going by.

She's been to the North Pole. She didn't think much of it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hensail"
SEED = 1725
NAME = "There Was an Egg Every Day Except the Tuesday"
DESCRIPTION = "He's French, he's called Guirec, he's going round the world in a boat, on his own. And he'd thought about a cat. And somebody's said, get a hen, you'll get an egg off a hen. And they said she won't lay, she'll be frightened, it's the sea. And she laid one the first day. She's walked up and down the boat like she's come to read the meter. A wave's gone over her and she's shook it off. And they went up to Greenland, and they got froze in. It was a hundred and thirty days. There's no sun, there's no radio, he's got a bag of rice. And he had a hundred and six eggs. He told her everything. There's nobody else to tell. And she'd put her head on one side. And they've been all the way round now. She got her own passport. Under occupation it said hen."
SUBJECT = "Monique the hen sailing round the world on a yacht with a young French sailor, frozen in ice off Greenland"
PARTS = {"nucleus": "Itcanwait", "membrane": "Signforhim", "cytoplasm": ("Feather", "even"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "a living hen, a ginger one, called Monique",
    "today": "a young man on his own in a boat",
    "needs": "a small boat, stuck in the ice off Greenland",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAIL, HULL, HEN = W.TEAMS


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

def hen(w):
    P = curve([at(-290, 640, 60), at(-130, 640, 80), at(60, 660, 100), at(180, 760, 130)], 570, 860, 20); tube_(w, P, [(0, 90), (0.3, 168), (0.65, 158), (1, 84)], "hen", 38, 42, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else HEN, Z)
    c = at(230, 880, 180); f = W.unit(at(0.66, 0.04, 0.75)); s, u = hd(w, c, f, (90, 90, 94), 150, (28, 40, 28), lambda i, d: HEN); w.part = "beak"; rd(w, [c + f * (88 + 20 * k) - u * 4 * k for k in range(4)], 42, 40, 20, SAIL, taper=lambda t: 1.25 - 0.7 * t); w.part = "comb"
    for k in range(5):
        for j in range(1 + (k % 2) + (k == 2)):
            w.plate(c + f * (60 - 32 * k) + u * (98 + 27 * j - 2.4 * (k - 1.6) ** 2), s, u, (30, 32, 26), HULL)
    for k in range(3):
        w.part = "wattle"; w.plate(c + f * 88 - u * (52 + 24 * k), f, u, (38 - 6 * k, 30, 23), HULL)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 14 + f * 44, W.unit(s * m + f * 0.7), u, 40, SAIL)
    for k in range(5):
        w.part = "wing"; rd(w, [at(40 - 30 * g - 6 * k, 720 - 36 * k + 5 * g, 262 - 5 * k) for g in range(10 - k)], 38, 26, 29, lambda g, *_: W.BLUE if g in (3, 9 - k) else HEN, normal=Z)
    for k in range(6):
        d = W.unit(at(-0.75, 0.15 + 0.32 * k, -0.05)); w.part = "tail"; rd(w, [at(-330, 690, 50 - 10 * k) + d * (40 + 28 * g) for g in range(9 - abs(k - 3))], 40, 30, 27, lambda g, *_: W.BLUE if g == 6 else HEN, normal=Z)


def boat(w):
    for m in (-1, 1):                                                      # the sails up behind her
        for j in range(26):
            y = -330 + 52 * j; x1 = (980 if m > 0 else 900) * (1 - (y + 330) / 1440); n = int(max(0, x1 - 70) / 54)
            for i in range(n):
                p = at(m * (92 + 54 * i), y, -170 - 110 * math.sin(math.pi * (i + 0.5) / max(n, 1))); w.part = "sail"
                if 500 < np.linalg.norm(p) < 1104:
                    w.plate(p, W.unit(Z + X * 0.25 * m * math.cos(math.pi * (i + 0.5) / max(n, 1))), Y, (50, 8, 48), W.BLUE if j % 5 == 4 or i == n - 1 else SAIL)
    w.part = "mast"; rd(w, [at(0, 420 + 30 * k, -180) for k in range(22)], 52, 52, 30, lambda k, *_: W.BLUE if k % 6 == 5 else HULL)
    for j in range(7):
        hh = 760 - 34 * j - 5 * j * j; b = 330 - 24 * j - 3 * j * j; n = 76
        for i in range(n):
            a = i / n * math.tau; x = hh * math.copysign(abs(math.cos(a)) ** 0.85, math.cos(a)); z = b * math.sin(a) * (1 - 0.35 * (x / hh) ** 2); p = at(x, -470 - 50 * j + 0.00012 * x * x, z); w.part = "hull"
            if 505 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(at(math.cos(a) * 0.4, -0.25, math.sin(a))), Y, (50, 24, 47), W.BLUE if j == 1 or i % 29 == 0 else HULL)
    for q in range(34):
        a = q * W.GOLDEN; r = 340 + 360 * math.sqrt((q + 0.5) / 34); c = at(r * math.cos(a), -790, r * math.sin(a)); w.part = "ice"
        if np.linalg.norm(c) < 1060 and abs(c @ Z) > 200:
            for i in range(3):
                for k in range(3):
                    w.plate(c + X * 62 * (i - 1) + Z * 62 * (k - 1), W.unit(Y + X * 0.15 * math.sin(q)), W.unit(X + Z * 0.3 * math.sin(5 * q)), (56, 20 + 8 * (q % 3), 56), W.BLUE if (i + k + q) % 5 == 0 else SAIL) if np.linalg.norm(c + X * 62 * (i - 1) + Z * 62 * (k - 1)) < 1104 else None
    man_(w, at(560, -440, 120), 330, W.unit(at(-0.6, 0.2, 0.8)), HULL, HEN, "man")


def build(w):
    hen(w)
    boat(w)
    B.first(w, "eye", "beak", "comb", "wattle", "head", "wing", "tail", "hen", "mast", "manface", "man", "hull", "sail", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(380, 900, 1080).tolist(), "target": at(80, 740, 120).tolist(), "fov": 76},
    "deck": {"pos": at(760, -120, 980).tolist(), "target": at(180, -300, 60).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Beetle", "Space"))]
HIVES = []
