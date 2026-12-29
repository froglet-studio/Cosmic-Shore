"""A turkey stood on the core with a man either side of it, being let off.

It hadn't done anything. Nobody's gone into that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turkeypardon"
SEED = 1822
NAME = "What Was It Supposed to Have Done"
DESCRIPTION = "They do it every year in America. There's a turkey, and the president comes out, and he pardons it. And there's all the cameras there. And they put it up in a hotel the night before. It's a proper hotel, it's got a chandelier. They put wood shavings down for it, on the carpet. And it's stood in the window looking at the traffic. And in the morning it's gone to the White House in a van, and it's stood on a table, and he's put his hand out over it, and he's said, you're free. And it's looked at him. And it doesn't know what it was up for. It's thinking back. And everybody claps, and they've took it to a farm, and it's told the others. And they said, what did you say. And it said, I didn't say anything. I thought I'd best keep quiet."
SUBJECT = "the White House turkey pardon at Thanksgiving, the president pardoning a turkey"
PARTS = {"nucleus": "Itisanutroast", "membrane": "Veins", "cytoplasm": ("Star", "even"), "sky": "Theyallwenthome"}
ORIGIN = {
    "maker": "a living turkey who thought it best to keep quiet",
    "today": "a president with his hand out",
    "needs": "a hotel with a chandelier, and then a lawn",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAWN, PARDON, TURKEY = W.TEAMS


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


def turkey(w):
    P = curve([at(-560, 420, 0), at(-420, 600, 0), at(-90, 680, 10), at(230, 640, 30), at(420, 500, 50)], 560, 960, 18); tube_(w, P, [(0, 116), (0.4, 218), (0.75, 208), (1, 116)], "body", 39, 17, lambda t, a, i, q: W.BLUE if i % 4 == 1 and q % 2 else TURKEY, Z)
    N = curve([at(400, 680, 60), at(500, 760, 100), at(520, 830, 130)], 700, 1080, 18); tube_(w, N, [(0, 104), (0.6, 60), (1, 58)], "neck", 28, 26, lambda t, a, i, q: PARDON if i % 3 == 0 else TURKEY, Z)
    c = at(520, 830, 210); f = W.unit(at(0.76, -0.16, 0.62)); s, u = hd(w, c, f, (100, 98, 112), 160, (28, 24, 28), lambda i, d: TURKEY)
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 22 + f * 48, W.unit(s * m + f * 0.5), u, 44, LAWN)
    for k in range(4):
        w.part = "bill"; w.plate(c + f * (120 + 22 * k) - u * (4 + 6 * k), W.unit(u + f * 0.2), f, (44 - 9 * k, 36, 20), W.BLUE)
    for m in (-1, 1):
        w.part = "wattle"; rd(w, [c + f * (84 - 12 * k) + s * m * 24 - u * (92 + 30 * k) for k in range(6)], 38, 46, 29, lambda k, *_: PARDON, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t), normal=W.unit(f + s * m * 0.4))
    w.part = "wattle"; rd(w, [c + f * (112 + 10 * k) + u * (52 - 26 * k) + s * 34 for k in range(6)], 22, 34, 25, PARDON, normal=f)
    for q in range(17):                                                    # it's got all its best things on
        a = math.radians(92 + 8.6 * q); d = at(math.cos(a), math.sin(a), 0); b = at(-500, 360, 20); n = 15
        for k in range(4, n):
            p = b + d * 47 * k; r = np.linalg.norm(p); w.part = "fan"
            if 640 < r < 1095:
                w.plate(p, Z, d, (8 + 5.6 * k, 44, 43), W.BLUE if k == 8 else PARDON if k > 8 else TURKEY)
    for g in range(6):
        w.part = "wing"; rd(w, [at(150 - 52 * k, 700 - 42 * g - 9 * k, 262 - 5 * g) for k in range(12 - g)], 40, 30, 48, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else TURKEY, normal=Z)
    for x in (-170, 210):
        for t in (-0.6, 0, 0.6):
            d = W.unit(at(math.sin(t) + 0.3, -0.2, math.cos(t))); w.part = "foot"; rd(w, [at(x, 470, 160) + d * 31 * k for k in range(6)], 32, 34, 30, lambda k, *_: W.BLUE if k == 5 else PARDON)


def men(w):
    for m, y in ((1, -560), (-1, -520)):
        C = PARDON if m > 0 else LAWN; K = LAWN if m > 0 else PARDON; b = at(800 * m, y, 130); h, s = man_(w, b, 640, W.unit(at(-m * 0.8, 0.0, 0.6)), C, K, "man")
        A = curve([at(700 * m, 10, 210), at(640 * m, 260, 300), at(430 * m, 470 if m > 0 else 380, 390)], 520, 1090, 26); w.part = "arm"; rd(w, A, 88, 66, 25, lambda k, *_: C, taper=lambda t: 1.1 - 0.3 * t)
        for g in range(4):                                                 # with his hand out
            e = W.unit(A[-1] - A[-3]); w.part = "hand"; rd(w, [A[-1] + e * (22 + 26 * k) + Z * 24 * (g - 1.5) + Y * 8 * (g % 2) for k in range(4)], 22, 34, 24, K)
        w.part = "tie"; rd(w, [b + Y * (560 - 38 * k) + W.unit(at(-m * 0.8, 0, 0.6)) * (150 + 6 * k) for k in range(8)], 46, 40, 34, lambda k, *_: W.BLUE if k % 3 == 2 else K, normal=W.unit(at(-m * 0.8, 0, 0.6)))


def lawn(w):
    for q in range(5):                                                     # there's all the cameras there
        x = -360 + 180 * q; w.part = "mike"; rd(w, [at(x * 1.1, -640 + 34 * k, 640 - 8 * k) for k in range(7)], 20, 26, 32, LAWN); lump(w, at(x * 1.1, -390, 580), X, Y, Z, (42, 48, 42), 20, 28, lambda i, d: W.BLUE if abs(d[1]) < 0.3 else PARDON, "mike", 40)
    for j in range(6):
        r = 520 + 92 * j; n = int(math.tau * r / 88)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * -700; w.part = "lawn"
            if np.linalg.norm(p) < 1115:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 9, 82), W.BLUE if j % 2 and i % 5 == 0 else LAWN)
    for x in (-660, -400, 400, 660):                                       # and pillars
        w.part = "pillar"; rd(w, [at(x, -650 + 50 * k, -600) for k in range(int(19 if abs(x) < 500 else 15))], 82, 40, 47, lambda k, *_: W.BLUE if k in (0, 14, 18) else LAWN, normal=Z)


def build(w):
    turkey(w)
    men(w)
    lawn(w)
    B.first(w, "eye", "bill", "wattle", "head", "foot", "neck", "wing", "body", "fan", "hand", "tie", "arm", "manface", "man", "mike", "pillar", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 860, 1220).tolist(), "target": at(260, 600, 80).tolist(), "fov": 80},
    "lawn": {"pos": at(-420, -420, 1140).tolist(), "target": at(-100, -340, 80).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
