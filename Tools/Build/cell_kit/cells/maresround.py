"""An old mare going over the core on her usual way round, with a card on her neck so nobody rings the police.

She does the baker's first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "maresround"
SEED = 1816
NAME = "I Have Not Run Off, I Am Having My Walk"
DESCRIPTION = "There's an old horse in Frankfurt and she lets herself out. She used to go round with a feller, every day, the same way, and he got too old to do it. So she does it. He opens the gate for her in the morning and off she goes. She goes past the flats, and she has a stop where the tram stops, and she does the baker's. And she stands at the crossing. And people kept ringing up. They'd say, there's a horse loose. And they'd say, is she a white one? Has she got as far as the baker's? So they've wrote her a card and hung it on her. It says, I'm called Jenny, I have not run off, I'm only having my walk. She's done it about fourteen years. And there's people in them flats haven't got anybody, and they come down for her. She's never been late. She's back for her tea, and he shuts the gate."
SUBJECT = "Jenny, an old white horse in Frankfurt who walks her daily round through the city by herself with a note round her neck"
PARTS = {"nucleus": "Andtheyreoff", "membrane": "Veins", "cytoplasm": ("Leaf", "even"), "sky": "Streetlamps"}
ORIGIN = {
    "maker": "a living mare who has done it about fourteen years",
    "today": "a feller who opens the gate for her",
    "needs": "some flats and a tram stop in Frankfurt",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, CARD, MARE = W.TEAMS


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


def mare(w):
    P = curve([at(-560, 480, 0), at(-440, 640, 0), at(-120, 640, 0), at(200, 620, 0), at(500, 590, 0)], 560, 950, 18); tube_(w, P, [(0, 124), (0.25, 186), (0.6, 160), (1, 170)], "body", 37, 15, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 23 == 0 else MARE, Z)
    N = curve([at(470, 640, 30), at(560, 730, 60), at(610, 780, 100)], 640, 1090, 18); tube_(w, N, [(0, 168), (0.6, 116), (1, 92)], "neck", 33, 19, lambda t, a, i, q: MARE, Z)
    c = at(600, 750, 210); f = W.unit(at(0.50, -0.62, 0.62)); s, u = hd(w, c, f, (100, 108, 126), 190, (30, 22, 30), lambda i, d: MARE)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 34 + f * 30, W.unit(s * m + u * 0.2 + f * 0.2), u, 52, STREET)
        w.part = "ear"
        for r, k in ((0, 3), (1, 2), (2, 1)):
            for j in range(k):
                w.plate(c + u * (122 + 30 * r) - f * 40 + s * m * (52 + 6 * r) + s * (j - (k - 1) / 2) * 25, W.unit(f + u * 0.2), u, (23, 34, 27), W.BLUE if r == 0 and j == 1 else MARE)
    for g in range(8):
        R = 80 - 4.5 * abs(g - 6) if g < 6 else 84 - 8 * (g - 5)
        for i in range(12):
            a = i / 12 * math.tau; o = s * math.cos(a) * 0.86 + u * math.sin(a); w.part = "nose"; w.plate(c + f * (112 + 29 * g) - u * 16 + o * R, W.unit(o), f, (math.tau * R / 12 * 0.86, 20, 27), W.BLUE if abs(i - 3) < 1 or g > 5 else MARE)
    for q in range(12):                                                    # mane
        t = q / 11; b = at(455 + 130 * t - (128 - 34 * t), 650 + 130 * t + (128 - 34 * t), 40 + 40 * t); w.part = "mane"; rd(w, [b + at(-20 - 21 * k, 26 + 17 * k - 4 * k * k, 4 * k) for k in range(4)], 40, 24, 25, lambda k, *_, q=q: W.BLUE if (q + k) % 3 else MARE, normal=Z)
    for x, z, h, bend in ((500, 130, 1, 130), (430, -130, 1, -50), (-540, 130, 0, -110), (-470, -130, 0, 110)):      # she's on her way
        V = [at(x, 500 if h else 480, z), at(x + (bend * 0.6 if h else -60), 150, z), at(x + bend * (0.7 if h else 0.2) + (0 if h else 10), -190, z), at(x + bend, -590, z)]; L = curve(V, 500, 1000, 20)
        tube_(w, L, [(0, 116 if h else 140), (0.35, 62), (0.55, 52), (0.6, 60), (0.66, 42), (1, 46)], "leg", 32, 20, lambda t, a, i, q: W.BLUE if t > 0.9 else MARE, Z)
        for j in range(3):
            for i in range(11):
                a = i / 11 * math.tau; o = X * math.cos(a) + Z * math.sin(a); r = 56 + 11 * j; w.part = "hoof"; w.plate(at(x + bend, -628 - 28 * j, z) + o * r, W.unit(o + Y * 0.3), Y, (math.tau * r / 11 * 0.88, 30, 27), STREET)
    for q in range(5):
        T = curve([at(-600 - 6 * q, 500, 24 * (q - 2)), at(-740 - 18 * q, 400, 30 * (q - 2)), at(-790 - 22 * q, 100, 34 * (q - 2)), at(-760 - 30 * q, -160 + 30 * q, 34 * (q - 2))], 600, 1050, 32); w.part = "tail"; rd(w, T, 34, 28, 30, lambda k, *_, q=q: W.BLUE if (k + q) % 4 == 0 else MARE)


def card(w):                                                               # so they've wrote her a card
    e = W.unit(at(0.96, 0.04, -0.20)); n0 = W.unit(np.cross(e, Y)); n0 = n0 if n0 @ Z > 0 else -n0; b = at(440, 470, 330); u = np.cross(n0, e); u = u if u @ Y > 0 else -u
    for i in range(9):
        for j in range(7):
            line = j in (1, 3, 5) and 0 < i < (8 if j != 1 else 5); w.part = "card"; w.plate(b + e * 38 * (i - 4) + u * 34 * (j - 3), n0, u, (35, 60, 31), W.BLUE if line else CARD)
    for m in (-1, 1):
        w.part = "string"; rd(w, curve([b + e * 150 * m + u * 125, b + e * 128 * m + u * 210 + at(20, 40, -60), at(500 + 80 * m, 740 + 40 * m, 170)], 500, 1080, 30), 18, 34, 27, CARD)


def street(w):
    for j in range(9):
        z = -560 + 140 * j
        for i in range(19):
            p = at(-970 + 108 * i, -740 + 4 * (j % 2), z); r = np.linalg.norm(p)
            if r < 1110:
                w.part = "road"; w.plate(p, Y, X, (100, 11, 128), (W.BLUE if j in (2, 6) and i % 2 else STREET))
    for q in range(7):                                                     # and she stands at the crossing
        w.part = "stripe"; rd(w, [at(-330 + 110 * q, -700, -90 + 66 * k) for k in range(9)], 62, 44, 60, CARD, normal=Y)
    for q, (x, h, wd) in enumerate(((-820, 9, 4), (-560, 13, 4), (560, 12, 4), (830, 8, 4))):      # them flats
        for j in range(h):
            for i in range(wd):
                p = at(x + 62 * (i - 1.5), -680 + 74 * j, -560)
                if 500 < np.linalg.norm(p) < 1110:
                    w.part = "flats"; w.plate(p, Z, Y, (57, 30, 69), W.BLUE if (i + j) % 2 and j < h - 1 else STREET)
    for q, (x, z, k) in enumerate(((-760, 470, 220), (-900, 260, 190), (800, 430, 220))):      # they come down for her
        man_(w, at(x, -700, z), k, W.unit(at(-0.5 if x > 0 else 0.5, 0.55, -0.3)), CARD, STREET, "folk")


def build(w):
    mare(w)
    card(w)
    street(w)
    B.first(w, "eye", "ear", "nose", "head", "card", "string", "mane", "neck", "hoof", "leg", "tail", "body", "folkface", "folk", "stripe", "flats", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 740, 1260).tolist(), "target": at(420, 560, 140).tolist(), "fov": 78},
    "crossing": {"pos": at(-420, -460, 1100).tolist(), "target": at(-80, -420, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Gull", "Charge"), ("Butterfly", "Space"))]
HIVES = []
