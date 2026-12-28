"""An orangutan at the wheel of a golf buggy, with the core in the middle of the wheel.

He's got one arm out for left.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "orangbuggy"
SEED = 1774
NAME = "He Has Been Right Round Twice and He Has Not Hit Anything"
DESCRIPTION = "There's a lady in Dubai and she's got an orangutan, she brought him up, he's lost his mum. And she's got a buggy, to get about the garden, it's a big garden. And he's always sat next to her. And he's watched. He's watched her feet. And she's got off to see to the giraffe, and she's looked round, and he's moved across. And he's put his hands on it at ten to two. And he's gone. He's gone off down the path, he's got his elbow out. He's gone round the pond. He's gone all round the tigers and they've stood up. And he's looked over his shoulder and reversed it. He did it better than her brother. He goes out every morning now, she can't get it off him. He gives you a look, if you're walking. He slows down, though. He's very good like that."
SUBJECT = "an orangutan driving a golf buggy"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Thisoneisoverdue", "cytoplasm": ("Leaf", "even"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living orangutan who watched her feet",
    "today": "a lady with a buggy and a big garden",
    "needs": "a garden in Dubai with animals in it, in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BUGGY, GARDEN, APE = W.TEAMS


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


def ape(w):
    c = at(40, 660, 250); f = W.unit(at(0.16, -0.46, 0.87)); s, u = hd(w, c, f, (150, 160, 146), 260, (33, 26, 33), lambda i, d: APE)
    for m in (-1, 1):                                                      # great big cheeks on him
        for r, k in ((100, 13), (66, 9), (30, 5)):
            for i in range(k):
                a = i / k * math.tau; o = s * math.cos(a) * 0.85 + u * math.sin(a) * 1.25; w.part = "cheek"; w.plate(c + s * m * 172 - u * 10 + f * (74 - 0.2 * r) + o * r, W.unit(f - s * m * 0.2), W.unit(o), (math.tau * r / k * 0.92, 30, 34), W.BLUE if r < 50 else BUGGY)
        eye_(w, c + s * m * 50 + u * 44 + f * 138, W.unit(f + s * m * 0.25), u, 40, GARDEN)
    lump(w, c - u * 62 + f * 128, s, u, f, (88, 66, 62), 60, 29, lambda i, d: BUGGY if abs(d[1] + 0.25) < 0.12 and d[2] > 0.3 else W.BLUE, "muzzle", 28)
    for g in range(9):                                                     # and a beard
        w.part = "beard"; rd(w, [c + s * 17 * (g - 4) - u * (134 + 26 * k) + f * (96 - 5 * k) for k in range(4 - abs(g - 4) // 2)], 16, 26, 27, APE)
    for m in (-1, 1):
        P = curve([at(150 * m, 600, 20), at(400 * m, 480, 0), at(600 * m, 210, -20), at(620 * m, -120, 0)], 580, 900, 20); tube_(w, P, [(0, 140), (0.5, 150), (1, 120)], "body", 40, 26, lambda t, f1, i, q: W.BLUE if (3 * i + 5 * q) % 31 == 0 else APE, Z)
    for K, tag in (((at(-350, 540, 130), at(-690, 330, 210), at(-700, 40, 330), at(-480, 60, 420)), "arm"), ((at(370, 560, 130), at(660, 520, 220), at(860, 470, 290), at(980, 420, 330)), "arm")):
        A = curve(list(K), 560, 1090, 20); tube_(w, A, [(0, 100), (1, 66)], tag, 34, 26, lambda t, f1, i, q: APE, Z)
        for g in range(len(A) // 2):                                       # it hangs off him
            p = A[2 * g]; w.part = "hair"; rd(w, [p - Y * (100 + 28 * k) + Z * 30 for k in range(2 + g % 3)], 22, 26, 29, APE)
    for g in range(4):
        w.part = "hand"; rd(w, [at(-470 + 24 * k, 60 + 36 * (g - 1.5), 440 + 12 * k) for k in range(5)], 30, 32, 25, BUGGY)
        w.part = "hand"; rd(w, [at(1000 + 19 * k, 440 - 34 * (g - 1.5) - 8 * k, 340) for k in range(3)], 28, 30, 22, BUGGY)


def buggy(w):
    n = 54
    for q in range(2):                                                     # the wheel
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a)); p = o * (470 + 34 * q) + Z * 250; w.part = "wheel"; w.plate(p, W.unit(Z + o * (0.3 - 0.6 * q)), o, (math.tau * 487 / n * 0.92, 40, 40), W.BLUE if i % 9 == 0 else BUGGY)
    slab(w, "roof", at(20, 965, 30), X * 980, Z * 460, 16, 8, ANY, lambda i, j: W.BLUE if i % 4 == 0 else BUGGY, 34)
    w.part = "fringe"; rd(w, [at(-440 + 40 * k, 925, 250) for k in range(24)], 30, 24, 36, lambda k, *_: W.BLUE if k % 2 else BUGGY, normal=Z)
    for m in (-1, 1):
        w.part = "post"; rd(w, [at(20 + (490 + 17 * k) * m, 930 - 56 * k, -60) for k in range(20)], 36, 36, 56, W.BLUE)
        c = at(560 * m, -780, 230)
        for r, k, C in ((150, 22, GARDEN), (112, 17, BUGGY), (74, 11, W.BLUE), (34, 5, W.BLUE)):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "tyre"; w.plate(c + o * r, W.unit(Z + o * (0.5 if r > 140 else 0)), o, (math.tau * r / k * 0.88, 60 if r > 140 else 30, 33), C)
        lump(w, at(390 * m, -560, 420), X, Y, Z, (58, 58, 40), 34, 29, lambda i, d: W.BLUE, "lamp")
    slab(w, "front", at(0, -560, 390), X * 620, Y * 210, 11, 4, ANY, lambda i, j: W.BLUE if j == 0 else BUGGY, 38)
    slab(w, "front", at(0, -700, 330), X * 760, Y * 100, 13, 2, ANY, lambda i, j: BUGGY, 38)


def garden(w):
    slab(w, "lawn", at(0, -955, 30), X * 1000, Z * 860, 15, 13, ANY, lambda i, j: W.BLUE if i % 5 == 2 else GARDEN, 30)
    for x, y0, k in ((820, -760, 1.0), (-860, -700, 1.1), (-960, 60, 0.8)):   # palms
        T = [at(x - 6 * j, y0 + 52 * j, -260) for j in range(int(11 * k))]; w.part = "palm"; rd(w, T, 56, 56, 48, lambda k1, *_: W.BLUE if k1 % 3 == 2 else GARDEN)
        for g in range(8):
            a = math.tau * g / 8; o = X * math.cos(a) + Z * math.sin(a); w.part = "frond"; rd(w, [T[-1] + Y * 40 + o * 30 * j + Y * (22 * j - 5.2 * j * j) for j in range(8)], 50, 24, 34, GARDEN, normal=Y, taper=lambda t: 1.15 - 0.8 * t)


def build(w):
    ape(w)
    buggy(w)
    garden(w)
    B.first(w, "eye", "muzzle", "cheek", "hand", "head", "beard", "arm", "hair", "wheel", "body", "lamp", "front", "tyre", "fringe", "roof", "post", "palm", "frond", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 600, 1260).tolist(), "target": at(60, 560, 240).tolist(), "fov": 78},
    "wheel": {"pos": at(-560, -140, 1160).tolist(), "target": at(-160, 0, 240).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Dragonfly", "Charge"), ("Gecko", "Space"))]
HIVES = []
