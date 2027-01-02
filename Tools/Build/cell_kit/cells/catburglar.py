"""A cat up on its back legs at the side of the core, getting somebody's glove off a washing line that goes right over the top.

It's got the other one at home.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catburglar"
SEED = 1791
NAME = "It Is Not Even for Itself"
DESCRIPTION = "There's a cat in Bristol and it brings things in. It's not mice. It's gloves. She's come down of a morning and there's a glove on the mat, it's a gardening one. And the next day there's a sock. And then it's a paintbrush, it's still wet. It'd had a pair of pants, it went back for the other half of the bikini. She's put a sign up. She's put a line up at the front of the house with all of it pegged out, and it says is this yours, and people come and have a look on a Sunday, like a jumble sale. And there's a big feller's come for his glove. And the cat's sat on the wall and watched him go. It's watched which house. She's got four hundred and odd. It's never once got her anything in her size."
SUBJECT = "a cat that steals gloves, socks and underwear from the neighbours and brings them home"
PARTS = {"nucleus": "Itcanwait", "membrane": "Thereismoreofhim", "cytoplasm": ("Leaf", "even"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living cat that goes out at two in the morning",
    "today": "somebody whose cat it is, with a sign",
    "needs": "a street in Bristol, with a line up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LINE, SOCK, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(-560, -420, 120), at(-720, -140, 100), at(-700, 220, 110), at(-520, 520, 140), at(-260, 680, 180)], 600, 900, 20); tube_(w, P, [(0, 150), (0.3, 168), (0.75, 132), (1, 108)], "body", 38, 19, lambda t, f, i, q: W.BLUE if i % 5 == 4 and math.cos(f) > -0.5 else CAT, Z)
    c = at(-50, 690, 290); f = W.unit(at(0.52, -0.16, 0.84)); s, u = hd(w, c, f, (144, 130, 128), 230, (31, 26, 31), lambda i, d: W.BLUE if d[1] > 0.45 and int((d[0] + 1) * 9) % 3 == 0 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 60 + u * 24 + f * 120, W.unit(f + s * m * 0.3), u, 62, LINE)
        for g in range(4):
            for h in range(4 - g):
                w.part = "ear"; w.plate(c + s * (m * 84 + 29 * (h - (3 - g) / 2)) + u * (134 + 25 * g), f, u, (26, 34, 23), W.BLUE if g < 2 and 0 < h < 3 - g else CAT)
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.25 * g)); w.part = "whisker"; rd(w, [c + s * m * 68 - u * 40 + f * 134 + d * (12 + 24 * k) for k in range(6)], 13, 13, 24, W.BLUE)
    lump(w, c - u * 42 + f * 120, s, u, f, (56, 38, 32), 24, 25, lambda i, d: W.BLUE, "muzzle"); w.part = "nose"; w.plate(c - u * 18 + f * 164, f, u, (28, 26, 20), LINE)
    for K in ((at(-220, 640, 260), at(120, 830, 330), at(330, 790, 330)), (at(-400, 520, 260), at(-560, 560, 380), at(-480, 760, 380))):
        A = curve(list(K), 620, 1000, 19); tube_(w, A, [(0, 74), (1, 50)], "arm", 30, 20, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else CAT, Z)
        e = K[-1]; d = W.unit(K[-1] - K[-2]); o = W.unit(np.cross(d, Z))
        for g in range(4):
            w.part = "paw"; rd(w, [e + d * (18 + 22 * k) + o * 26 * (g - 1.5) for k in range(3)], 23, 34, 21, W.BLUE)
    for x, z in ((-700, 230), (-420, 250)):
        L = curve([at(x * 0.96, -380, z), at(x * 1.04, -560, z + 60), at(x * 0.92, -720, z)], 600, 1000, 20); tube_(w, L, [(0, 116), (1, 56)], "leg", 33, 19, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else CAT, Z)
        lump(w, at(x * 0.92 + 50, -760, z + 20), X, Y, Z, (92, 38, 54), 34, 30, lambda i, d: W.BLUE if d[0] > 0.6 else CAT, "foot")
    T = curve([at(-720, -420, 40), at(-900, -300, 40), at(-990, -60, 50), at(-930, 180, 60)], 700, 1090, 20); tube_(w, T, [(0, 56), (1, 40)], "tail", 28, 25, lambda t, f1, i, q: W.BLUE if i % 4 > 1 else CAT, Z)


def glove(w, p, k, C, fingers=1):
    """hung up by the cuff"""
    n = W.unit(Z * 0.95 + X * 0.25 * math.sin(p @ X * 0.01)); a = W.unit(np.cross(Y, n))
    for j in range(5):
        for i in range(3):
            w.part = "glove"; w.plate(p - Y * 34 * k * (j + 0.6) + a * 33 * k * (i - 1), n, Y, (31 * k, 62, 32 * k), W.BLUE if j == 0 else C)
    if fingers:
        for g in range(4):
            w.part = "glove"; rd(w, [p - Y * (34 * k * (5.5 + 0.75 * h)) + a * 26 * k * (g - 1.5) * (1 + 0.1 * h) for h in range(4 if g in (1, 2) else 3)], 21 * k, 56, 25 * k, C)
        w.part = "glove"; rd(w, [p - Y * (100 * k + 16 * k * h) + a * (56 + 20 * h) * k for h in range(3)], 24 * k, 36, 22 * k, C)
    else:
        for h in range(4):
            w.part = "glove"; w.plate(p - Y * 34 * k * 5.6 + a * (33 * h - 20) * k, n, Y, (31 * k, 40, 62 * k), W.BLUE if h == 3 else C)
    w.part = "peg"; w.plate(p + Y * 10, n, Y, (18, 46, 50), LINE)


def line(w):                                                               # is this yours
    L = [at(1010 * math.cos(a), 1010 * math.sin(a) * 0.98, 250 + 60 * math.sin(3 * a)) for a in np.linspace(math.radians(-24), math.radians(112), 60)]; w.part = "line"; rd(w, L, 26, 26, 40, lambda k, *_: W.BLUE if k % 6 == 0 else LINE)
    for q, (x, y, k, g) in enumerate(((470, 850, 1.25, 1), (700, 690, 1.15, 0), (870, 470, 1.25, 1), (965, 250, 1.1, 0))):
        glove(w, at(x, y - 20, 250), k, SOCK, g)
    for m in (-1, 1):                                                      # a hedge, a gate, and all that she's got in a box
        w.part = "post"; rd(w, [at(985 if m > 0 else -60, (-480 if m > 0 else 990) + 40 * k, 200 if m > 0 else 160) for k in range(5 if m > 0 else 2)], 46, 46, 40, LINE)
    slab(w, "box", at(560, -700, 420), X * 560, Y * 200, 9, 3, ANY, lambda i, j: W.BLUE if j == 1 and 1 < i < 7 else LINE, 40)
    for m in (-1, 1):
        slab(w, "box", at(560 + 290 * m, -700, 270), Z * 280, Y * 200, 4, 3, ANY, lambda i, j: LINE, 36)
    for q in range(8):
        glove(w, at(330 + 66 * q, -430 - 26 * (q % 3), 300 - 40 * (q % 2)), 0.72, SOCK, q % 2)
    slab(w, "ground", at(0, -850, 60), X * 1200, Z * 880, 18, 12, ANY, lambda i, j: W.BLUE if (i + j) % 5 == 0 else LINE, 16)


def build(w):
    cat(w)
    line(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "head", "paw", "arm", "foot", "leg", "tail", "body", "peg", "glove", "line", "post", "box", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 700, 1240).tolist(), "target": at(40, 620, 260).tolist(), "fov": 76},
    "box": {"pos": at(620, -460, 1120).tolist(), "target": at(420, -420, 280).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Hedgehog", "Charge"), ("Beetle", "Space"))]
HIVES = []
