"""A heron one side of the core and a plastic heron the other, and the core's the pond.

They've been stood there since Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "heronplastic"
SEED = 1830
NAME = "It Has Not Said a Word Against Him"
DESCRIPTION = "There's a feller with a pond, and he's got koi carp in it, they're four hundred pound each. And there's a heron been coming. So he's got one of them plastic ones. Because they don't like each other, herons, if one sees another one there it'll go somewhere else. It said so on the box. So he's stood it by the pond. And the heron's come. And it's had a look at it. And it's thought, he's keeping still, he must be on to something. And it's gone and stood next to him. And it's stood there three days. And it's getting to like him. He doesn't talk with his mouth full. And it's had two of the koi, and it's left him one. It's put it by his foot. And the feller's come out in his dressing gown, and he can't tell which is which. And he's gone and told the wrong one off."
SUBJECT = "a grey heron beside a plastic decoy heron at a garden koi pond"
PARTS = {"nucleus": "Twostepsback", "membrane": "Iusuallycutitup", "cytoplasm": ("Drop", "even"), "sky": "Waders"}
ORIGIN = {
    "maker": "a living heron who's getting to like him",
    "today": "a feller in a dressing gown",
    "needs": "a garden pond, with some very dear fish in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GARDEN, PLASTIC, HERON = W.TEAMS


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


def heron(w, m, C, tag, real):
    def k(x, y, z=0.0):
        return at(m * x, y, z)
    P = curve([k(560, 170, 20), k(700, 60, 20), k(810, -110, 10), k(870, -260, 0)], 540, 1000, 18); tube_(w, P, [(0, 84), (0.4, 142), (0.8, 104), (1, 50)], tag, 34, 20 if real else 24, lambda t, a, i, q: W.BLUE if (i % 5 == 2 and q % 2 if real else i % 9 == 0) else C, Z)
    N = curve([k(570, 190, 40), k(500, 330, 60), k(600, 470, 80), k(640, 610, 90), k(540, 720, 110)], 560, 1000, 16); tube_(w, N, [(0, 84), (0.3, 54), (1, 46)], tag, 26, 24, lambda t, a, i, q: W.BLUE if real and i % 4 == 0 and math.cos(a) > 0 else C, Z)
    c = k(500, 740, 150); f = W.unit(k(-0.88, -0.10 if real else 0.0, 0.46)); s, u = hd(w, c, f, (78, 72, 104), 130, (28, 26, 28), lambda i, d: W.BLUE if d[1] > 0.55 and real else C, tag + "head")
    for g in (-1, 1):
        eye_(w, c + s * g * 60 + u * 14 + f * 34, W.unit(s * g + f * 0.4), u, 44, GARDEN)
    for i in range(12):
        w.part = tag + "bill"; w.plate(c + f * (108 + 25 * i), W.unit(u + f * 0.02), f, (46 - 3.0 * i, 42 - 2.2 * i, 24), W.BLUE if i % 4 == 3 or real else C)
    if real:
        for g in range(3):
            w.part = "plume"; d = W.unit(-f + u * (0.35 - 0.3 * g)); rd(w, [c + u * 40 + d * (90 + 27 * i) - u * 1.5 * i * i for i in range(7)], 17, 26, 27, HERON, normal=Z)
        for g in range(6):
            w.part = "wing"; rd(w, [k(640 + 30 * i, 130 - 34 * g - 40 * i, 172 - 4 * g) for i in range(10 - g)], 36, 28, 44, lambda i, *_, g=g: W.BLUE if (i + g) % 4 == 0 else HERON, normal=Z)
    for x, z in ((690, 70), (740, -60)):
        w.part = tag + "leg"; L = curve([k(x, -70, z), k(x + 26, -330, z), k(x - 10, -640, z)], 520, 1050, 28); rd(w, L, 34, 34, 26, lambda i, *_: W.BLUE if real and i % 5 == 0 else C)
        if real:
            for t in (-0.7, 0, 0.7, math.pi):
                d = X * -m * math.cos(t) + Z * math.sin(t); w.part = "toe"; rd(w, [L[-1] - Y * 20 + d * 29 * i for i in range(1, 6 if t < 3 else 4)], 20, 28, 27, HERON)
    if not real:                                                           # it's on a stand
        for j in range(3):
            r = 40 + 56 * j; n = max(6, int(math.tau * r / 52))
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "stand"; w.plate(k(720, -690, 10) + o * r, Y, o, (math.tau * r / n * 0.88, 44, 50), W.BLUE if j == 2 and i % 3 == 0 else PLASTIC)


def pond(w):
    for j in range(3):                                                     # the stones round it
        for i in range(30):
            a = (i + 0.5 * (j % 2)) / 30 * math.tau; r = 500 + 66 * j; w.part = "stone"; w.plate(at(r * math.cos(a), -470 - 70 * j, r * math.sin(a)), W.unit(at(0.6 * math.cos(a), 1, 0.6 * math.sin(a))), at(math.cos(a), 0, math.sin(a)), (math.tau * r / 30 * 0.86, 30, 74), W.BLUE if (i + j) % 6 == 0 else GARDEN)
    for j in range(5):
        r = 660 + 92 * j; n = int(math.tau * r / 86)
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -730, r * math.sin(a)); w.part = "lawn"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.88, 18, 82), W.BLUE if i % 7 == 0 else GARDEN)
    for q in range(26):
        a = math.radians(200 + 140 * q / 25); r = 830; h = 5 + (q * 5) % 7; w.part = "reed"; rd(w, [at(r * math.cos(a), -690 + 48 * k, r * math.sin(a)) + at(4 * k * math.sin(q), 0, 0) for k in range(h)], 26, 26, 46, lambda k, *_, h=h: W.BLUE if k == h - 1 else GARDEN)
    p = at(-560, -640, 330); w.part = "fish"                               # it's left him one
    for i in range(8):
        t = i / 7; r = 44 * math.sin(math.pi * (0.1 + 0.8 * t)) + 4
        for h in range(7):
            a = h / 7 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.plate(p + X * (100 - 28 * i) + o * r, W.unit(o), X, (math.tau * r / 7 * 0.88, 26, 25), W.BLUE if i % 3 == 0 else HERON)
    rd(w, [p - X * (126 + 22 * k) for k in range(3)], 60, 34, 21, HERON, normal=Z, taper=lambda t: 0.6 + 0.8 * t)
    man_(w, at(470, -700, 640), 290, W.unit(at(-0.5, 0.35, -0.6)), PLASTIC, GARDEN, "feller")


def build(w):
    heron(w, 1, HERON, "heron", True)
    heron(w, -1, PLASTIC, "decoy", False)
    pond(w)
    B.first(w, "eye", "heronbill", "decoybill", "heronhead", "decoyhead", "plume", "wing", "toe", "fish", "heronleg", "decoyleg", "heron", "decoy", "stand", "fellerface", "feller", "reed", "stone", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "heads": {"pos": at(60, 700, 1260).tolist(), "target": at(0, 480, 80).tolist(), "fov": 80},
    "pond": {"pos": at(-420, -240, 1140).tolist(), "target": at(-80, -360, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Mass"), ("Minnow", "Time"), ("Dragonfly", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
