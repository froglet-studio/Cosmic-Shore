"""A lynx sat on a ski lift with the core on its knee and the bar down, going up.

It hasn't got a pass. Nobody's liked to ask.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lynxlift"
SEED = 1905
NAME = "Nobody Has Liked to Ask It for Its Pass"
DESCRIPTION = "There's a ski lift in Austria and it goes round all day whether there's anybody on it or not. And it's early. And there's a lad at the bottom and he's got a cup of tea, and he's watching the chairs come round. Empty, empty, empty, lynx. And it's sat there. It's got its feet over the edge, and they're enormous. It's got tufts on. And he's put the bar down for it, he didn't think, he does it for everybody. And it's gone up. And he's rung the lad at the top and he's said, there's one coming. And he's said, one what. And it's got off at the top, and had a look at the view, and walked down."
SUBJECT = "lynx riding up on a ski chairlift"
PARTS = {"nucleus": "Roomforonemore", "membrane": "Cilia", "cytoplasm": ("Snowflake", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living lynx who wanted to see the view",
    "today": "a lad at the bottom with a cup of tea",
    "needs": "a ski lift in Austria, early on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIFT, SNOW, LYNX = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k

def lynx(w):
    P = curve([at(0, -420, -520), at(0, 0, -620), at(0, 400, -440), at(0, 570, -190), at(0, 650, 0)], 590, 1000, 18); tube_(w, P, [(0, 270), (0.4, 250), (0.8, 180), (1, 130)], "body", 50, 12, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 11 < 2 else LYNX, Z)
    c = at(0, 700, 120); f = W.unit(at(-0.20, -0.30, 0.93)); s, u = hd(w, c, f, (172, 158, 156), 320, (33, 27, 33), lambda i, d: LYNX)
    snout_(w, c, s, u, f, 74, 8, 3, 138, 28, 46, lambda g, i: W.BLUE if g else LYNX, k=11); lump(w, c + f * 226 - u * 30, s, u, f, (36, 26, 24), 11, 28, lambda i, d: LIFT, "nose", 34)
    for m in (-1, 1):
        e = c + s * m * 74 + u * 36 + f * 146
        for r, n, k, C in ((38, 10, 30, W.BLUE), (10, 3, 24, LIFT)):
            for i in range(n):
                a = i / n * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(e + v * r + f * (r < 20) * 16, W.unit(f + s * m * 0.25), v, (math.tau * r / n * 0.92, 40, k), C)
        b = c + s * m * 112 + u * 116                                      # it's got tufts on
        for j in (-1, 0, 1):
            w.part = "ear"; rd(w, [b + (u + s * m * 0.24) * 36 * k + s * j * (40 - 10 * k) for k in range(4 if j == 0 else 3)], 42, 32, 35, lambda k, *_, j=j: W.BLUE if j == 0 and k < 2 else LYNX, normal=f)
        w.part = "tuft"; rd(w, [b + (u + s * m * 0.24) * (144 + 25 * k) for k in range(4)], 24, 34, 24, LIFT)
        for j in range(7):                                                 # a ruff
            a = math.radians(-8 - 17 * j); v = s * m * math.cos(a) + u * math.sin(a); w.part = "ruff"; rd(w, [c + v * (164 + 32 * k) - u * 9 * k * k for k in range(4)], 46, 30, 31, lambda k, *_, j=j: LIFT if k == 2 and j % 2 else W.BLUE if k == 3 else LYNX, normal=f)
        A = curve([at(230 * m, 420, -160), at(530 * m, 330, 60), at(600 * m, 40, 260), at(420 * m, -190, 420), at(190 * m, -160, 540)], 540, 1000, 18); tube_(w, A, [(0, 110), (0.5, 86), (1, 84)], "arm", 36, 13, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 11 < 2 else LYNX, Z)
        L = curve([at(260 * m, -470, -300), at(420 * m, -560, 60), at(400 * m, -600, 330), at(400 * m, -790, 400)], 590, 1000, 18); tube_(w, L, [(0, 150), (0.5, 110), (1, 96)], "leg", 40, 13, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 11 < 2 else LYNX, Z)
        for g, (p, R) in enumerate(((A[-1], (92, 70, 84)), (L[-1] + at(0, -30, 60), (124, 80, 120)))):   # and they're enormous
            lump(w, p, X, Y, Z, R, 58 + 30 * g, 32, lambda i, d: W.BLUE if d[1] < -0.5 else LYNX, "foot", 27)
            for j in range(-1, 2):
                w.part = "toe"; w.plate(p + X * j * R[0] * 0.5 + Z * (R[2] + 8) + Y * 4, Z, Y, (15, 34, 46), LIFT)


def chair(w):
    w.part = "bar"; rd(w, curve([at(790, 330, -60), at(800, 60, 330), at(620, -90, 560), at(0, -130, 740), at(-620, -90, 560), at(-800, 60, 330), at(-790, 330, -60)], 560, 1040, 44), 44, 44, 42, lambda k, *_: W.BLUE if k % 5 == 0 else LIFT)
    for g in range(7):
        w.part = "slat"; rd(w, [p for p in (at(x, -420 + 122 * g, -700 + 14 * g) for x in range(-780, 781, 78)) if np.linalg.norm(p) < 1075], 60, 36, 74, lambda k, *_, g=g: W.BLUE if g % 3 == 1 else LIFT, normal=Z)
    for m in (-1, 1):
        w.part = "frame"; rd(w, curve([at(800 * m, -480, 200), at(830 * m, -300, -330), at(800 * m, 330, -480), at(520 * m, 760, -460), at(60 * m, 960, -300)], 600, 1070, 48), 56, 56, 46, LIFT)
    for g in range(3):
        w.part = "seat"; rd(w, [p for p in (at(x, -560, -420 + 96 * g) for x in range(-760, 761, 78)) if np.linalg.norm(p) < 1075], 90, 36, 74, lambda k, *_: W.BLUE if k % 6 == 0 else LIFT, normal=Y)
    w.part = "rope"; rd(w, [at(0, 1010 - 0.0002 * z * z, z) for z in range(-330, 331, 44)], 50, 50, 42, LIFT)


def hill(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 108 * i, 108 * j; p = at(x, -830 + 70 * math.sin(i * 0.5 + 1) + 46 * math.cos(j * 0.7), z); w.part = "snow"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y - X * 0.32 * math.cos(i * 0.5 + 1)), X, (104, 42, 104), W.BLUE if (3 * i + j) % 8 == 0 else SNOW)
    for q in range(9):                                                     # some trees with it on
        a = math.radians((20, 44, 70, 110, 136, 160, 184, 350, 90)[q]); b = X * 900 * math.cos(a) - Z * 900 * math.sin(a) - Y * 560
        for g in range(5):
            r = 104 - 19 * g; c = b + Y * 70 * g
            if np.linalg.norm(c) < 1085 - r:
                for i in range(8):
                    t = i / 8 * math.tau; o = X * math.cos(t) + Z * math.sin(t); w.part = "tree"; w.plate(c + o * r * 0.6, W.unit(o + Y * 0.9), Y - o, (r * 0.52, 32, r * 0.74), W.BLUE if i % 4 == 0 else SNOW)


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def build(w):
    lynx(w)
    big_(w, at(0, 660, 120), 1.20, "head", "muzzle", "nose", "eye", "ear", "tuft", "ruff")
    chair(w)
    hill(w)
    B.first(w, "nose", "eye", "tuft", "ear", "ruff", "muzzle", "head", "toe", "foot", "bar", "arm", "leg", "body", "rope", "frame", "seat", "slat", "tree", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-360, 780, 1310).tolist(), "target": at(-20, 620, 140).tolist(), "fov": 72},
    "feet": {"pos": at(420, -420, 1200).tolist(), "target": at(160, -520, 280).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
