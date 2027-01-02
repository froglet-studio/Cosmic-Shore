"""Looking down on a python going right round the core with an electric blanket inside it, and the wire hanging out.

It was on. It was on number two.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pythonblanket"
SEED = 1899
NAME = "It Is Still Warm From the Inside"
DESCRIPTION = "There's a man in Idaho and he's got a python, it's twelve foot. And he keeps it warm. He's put an electric blanket in with it, it's a double. And he's gone in the morning, and there's no blanket. There's the plug. And there's a wire, and it goes across the floor, and it goes in the snake. And it's looking at him. It's square. It's got corners. And he's looked at the box on the wire, with the numbers, and he's not known whether to turn it off. So he's took it to the vet's, there's four of them carried it, and one of them was carrying the flex. And they've had it X-rayed, and there it is, all folded up. It must have took it six hours, they said. And they've got it out. And it's gone home, and it's had a look round its box. And he's got it a lamp."
SUBJECT = "python that swallowed an electric blanket with the wire hanging out, Idaho vet X-ray"
PARTS = {"nucleus": "Heathasgonein", "membrane": "Halfofhimishome", "cytoplasm": ("Spark", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living python who only wanted to keep it",
    "today": "a man who doesn't know whether to turn it off",
    "needs": "the vet's in Idaho, with the light on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VET, BLANKET, PYTHON = W.TEAMS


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

def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def python(w):
    A = np.linspace(math.radians(-250), math.radians(396), 260); Q = []
    for a in A:
        t = (a - A[0]) / (A[-1] - A[0]); Q.append(ring_(a, 900 - 330 * t, -230 + 330 * t))
    P = W.resample(np.array(Q), 19); n = len(P)
    def look(t, a, i, q):
        if 0.62 < t < 0.75:                                                # it's square. it's got corners
            return BLANKET if (i // 3 + q // 3) % 2 else W.BLUE
        return W.BLUE if (i % 9 < 3 and 0.7 < a % 3.14 < 2.4) or i % 9 == 7 else PYTHON
    tube_(w, P, [(0, 26), (0.2, 78), (0.55, 96), (0.62, 170), (0.68, 186), (0.74, 160), (0.80, 96), (1, 74)], "coil", 38, 13, look, Z)
    d = W.unit(P[-1] - P[-4]); c = P[-1] + d * 120 + Z * 110; f = W.unit(d * 0.84 + Z * 0.55); s, u = hd(w, c, f, (142, 92, 190), 270, (32, 28, 32), lambda i, e: W.BLUE if abs(e[0]) < 0.2 and e[1] > 0 else PYTHON)
    for m in (-1, 1):
        eye_(w, c + s * m * 100 + u * 58 + f * 80, W.unit(s * m + u * 0.6 + f * 0.5), u, 42, VET)
    b = c + f * 196 - u * 22; F = curve([b, b + f * 90 + Z * 40, ring_(math.radians(92), 700, 420), ring_(math.radians(130), 860, 300), ring_(math.radians(166), 800, 380), ring_(math.radians(190), 900, 260)], 560, 1070, 24); w.part = "flex"; rd(w, F, 24, 34, 23, lambda k, *_: VET if k % 6 == 0 else BLANKET)
    e = F[len(F) // 2] + Z * 40                                             # the box on the wire, with the numbers
    for i in range(-1, 2):
        for j in range(-2, 3):
            w.part = "switch"; w.plate(e + X * 40 * i + Y * 40 * j, Z, Y, (38, 48, 38), W.BLUE if i == 0 and abs(j) < 2 else BLANKET)
    lump(w, F[-1], X, Y, Z, (52, 60, 44), 18, 32, lambda i, x: BLANKET, "plug", 34); w.part = "pin"
    for x in (-24, 0, 24):
        rd(w, [F[-1] + X * x - Y * (66 + 24 * k) for k in range(2)], 17, 34, 23, W.BLUE)


def vets(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(108 * i, 108 * j, -640); w.part = "table"
            if np.linalg.norm(p) < 1080:
                w.plate(p, Z, Y, (104, 12, 104), W.BLUE if abs(i) == 4 and abs(j) < 7 or abs(j) == 7 and abs(i) < 5 else VET)
    for q, a in enumerate((28, 74, 118, 206, 252, 318)):                   # there's four of them carried it
        e = math.radians(a); c = ring_(e, 940, -390 if q != 2 else -420); lump(w, c, X, Y, Z, (92, 92, 74), 44, 18, lambda i, d: VET if d[2] > 0.2 else W.BLUE, "nurse", 30)
        for m in (-1, 1):
            H = [c + ring_(e + math.pi / 2, 84 * m) - ring_(e, 30 + 40 * k) + Z * (10 + 18 * k) for k in range(4)]; w.part = "glove"; rd(w, H, 48, 44, 40, lambda k, *_: W.BLUE if k == 3 else VET)
    for g in range(3):                                                     # with the light on
        c = ring_(math.radians(140 - 50 * g) if g != 1 else math.radians(270), 1000, 230 if g != 1 else 120); hoop_(w, c, X, Y, 76, "light", 50, 36, lambda i: VET if i % 2 else W.BLUE, 520, 1105, face=Z)


def build(w):
    python(w)
    vets(w)
    B.first(w, "eye", "head", "switch", "pin", "plug", "flex", "coil", "glove", "nurse", "light", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 460, 1280).tolist(), "target": at(300, 240, 160).tolist(), "fov": 74},
    "flex": {"pos": at(-420, 520, 1240).tolist(), "target": at(-420, 420, 300).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Gecko", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
