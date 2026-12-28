"""A chimpanzee sat round the core with its arms either side and a brush in its hand, and a great big fan of paint behind.

It'll say when it's done.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chimppaint"
SEED = 1797
NAME = "He Knew When to Stop, Which Is the Hard Part"
DESCRIPTION = "There was a chimpanzee at London Zoo and he painted. Somebody'd given him a pencil and he'd done a line. And he looked at it, and he did another one. And he did these fans, they'd come down to him like that. And if you put a dot on one side of the paper, he'd put something on the other side. To level it up. And if you took it off him before he'd finished, he'd go mad. And if he had finished, you could give him it back all day and he'd not touch it. He just wouldn't. He did four hundred. And there was an exhibition, and people came in hats. Picasso had one on his wall. And somebody asked him about it, what did he think of the monkey one, and he bit them. That's what it says. It wasn't the chimp that bit them, it was Picasso."
SUBJECT = "Congo the chimpanzee that painted abstract pictures"
PARTS = {"nucleus": "Mindyourback", "membrane": "Mindthewetink", "cytoplasm": ("Petal", "even"), "sky": "Atouchoffthetop"}
ORIGIN = {
    "maker": "a living chimpanzee who knew when to stop",
    "today": "somebody who had given him a pencil",
    "needs": "London Zoo, and then a gallery",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAPER, PAINT, CHIMP = W.TEAMS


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


def chimp(w):
    P = curve([at(0, -650, -120), at(0, -640, 60)], 560, 900, 22); tube_(w, P, [(0, 250), (1, 220)], "seat", 42, 24, lambda t, f, i, q: CHIMP, Y)
    for m in (-1, 1):
        A = curve([at(180 * m, 720, 20), at(500 * m, 660, 90), at(700 * m, 330, 200), at(660 * m, -40, 330), at(520 * m, -240, 470)] if m < 0 else [at(180, 720, 20), at(520, 640, 90), at(740, 330, 220), at(790, 60, 380), at(760, 280, 520)], 560, 1050, 20)
        tube_(w, A, [(0, 128), (0.5, 100), (1, 66)], "arm", 36, 19, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 17 == 0 else CHIMP, Z)
        e = A[-1]; d = W.unit(A[-1] - A[-3]); o = W.unit(np.cross(d, Z))
        for g in range(4):
            w.part = "hand"; rd(w, [e + d * (30 + 23 * k) + o * 30 * (g - 1.5) + Z * 10 * k for k in range(5)], 26, 36, 22, lambda k, *_: W.BLUE if k == 4 else CHIMP)
        L = curve([at(190 * m, -640, 60), at(520 * m, -560, 150), at(700 * m, -480, 330), at(560 * m, -680, 460)], 560, 1040, 20); tube_(w, L, [(0, 130), (0.6, 100), (1, 66)], "leg", 36, 19, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 17 == 0 else CHIMP, Z)
        for g in range(5):
            w.part = "toe"; rd(w, [at((500 + 34 * (g - 2)) * m, -730 + 14 * k, 480 + 24 * k) for k in range(4)], 27, 36, 25, lambda k, *_: W.BLUE if k == 3 else CHIMP)
    B1 = curve([at(-260, 690, -30), at(0, 740, -20), at(260, 690, -30)], 600, 900, 20); tube_(w, B1, [(0, 130), (0.5, 170), (1, 130)], "body", 40, 24, lambda t, f, i, q: CHIMP, Z)
    c = at(0, 690, 330); f = W.unit(at(0.14, -0.46, 0.88)); s, u = hd(w, c, f, (172, 166, 156), 290, (34, 27, 34), lambda i, d: CHIMP)
    for m in (-1, 1):
        for i in range(11):                                                # you'd know those ears
            a = i / 11 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 226 + u * 20 + o * 48, f, o, (28, 34, 36), W.BLUE if i % 3 == 0 else CHIMP)
        w.part = "ear"; w.plate(c + s * m * 226 + u * 20, f, u, (46, 26, 46), PAPER)
        for i in range(12):
            a = i / 12 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "mask"; w.plate(c + s * m * 62 + u * 40 + f * 158 + o * 50, W.unit(f + o * 0.2), o, (25, 34, 32), PAPER)
        w.part = "eye"; w.plate(c + s * m * 62 + u * 40 + f * 172, f, u, (36, 34, 36), W.BLUE)
    for j in range(4):
        R = (112, 104, 88, 62)[j]
        for i in range(14):
            a = i / 14 * math.tau; o = s * math.cos(a) * 1.15 + u * math.sin(a) * 0.78; w.part = "mouth"; w.plate(c - u * 74 + f * (136 + 25 * j) + o * R, W.unit(f + o * (0.3 + 0.2 * j)), W.unit(o), (math.tau * R / 14 * 0.88, 26, 27), PAPER)
    w.part = "lip"; rd(w, [c - u * (78 + 10 * math.cos((k - 4) * 0.5)) + f * (232 - 1.2 * (k - 4) ** 2) + s * 23 * (k - 4) for k in range(9)], 18, 24, 22, CHIMP)
    w.part = "brush"; rd(w, [at(740 - 12 * k, 330 + 30 * k, 560 - 6 * k) for k in range(13)], 26, 30, 30, lambda k, *_: W.BLUE if k > 10 else PAPER)
    lump(w, at(570, 760, 480), X, Y, Z, (34, 58, 34), 16, 26, lambda i, d: PAINT, "brush", 40)


def painting(w):                                                           # he did these fans
    slab(w, "paper", at(0, 60, -760), X * 1500, Y * 1300, 20, 17, ANY, lambda i, j: W.BLUE if i in (0, 19) or j in (0, 16) else PAPER, 13)
    for q in range(13):
        a = math.radians(-66 + 11 * q); d = X * math.sin(a) + Y * math.cos(a); n = 14 - (q % 2) * 2; w.part = "stroke"
        rd(w, [at(0, -420, -690) + d * (260 + 58 * k) + Z * 8 * math.sin(k) for k in range(n)], 62, 52, 56, lambda k, *_, q=q, n=n: W.BLUE if k > n - 2 else PAINT, normal=Z, taper=lambda t: 0.5 + 0.9 * t)
    for q, (x, z) in enumerate(((-840, 330), (-700, 560), (-910, 80))):    # and people came in hats, so these are the pots
        for j in range(4):
            for i in range(10):
                a = i / 10 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "pot"; w.plate(at(x, -560 + 38 * j - 60, z) * 0.93 + o * 66, o, Y, (38, 26, 34), PAINT if j == 3 or q == 1 else PAPER)
    slab(w, "ground", at(0, -850, 60), X * 1200, Z * 900, 17, 12, ANY, lambda i, j: PAINT if (i * 7 + j * 5) % 11 == 0 else PAPER, 15)


def build(w):
    chimp(w)
    painting(w)
    B.first(w, "eye", "lip", "mask", "mouth", "ear", "head", "brush", "hand", "toe", "arm", "leg", "body", "seat", "stroke", "pot", "paper", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 680, 1220).tolist(), "target": at(40, 480, 280).tolist(), "fov": 82},
    "fan": {"pos": at(-520, 620, 1040).tolist(), "target": at(0, 260, -300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Beetle", "Time"), ("Macaw", "Charge"), ("Gecko", "Space"))]
HIVES = []
