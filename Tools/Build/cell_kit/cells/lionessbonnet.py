"""A lioness lying along the bonnet of a car with her chin on her paws, and the core's what it's got under the bonnet.

They've turned the engine off, so it's going cold.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lionessbonnet"
SEED = 1798
NAME = "They Did Not Like to Beep"
DESCRIPTION = "There's a car park in the Kruger, well, it's a road. And they'd stopped for a photograph. And one of the lions has got up and she's come over, and she's looked at the car, and she's got on it. On the bonnet. Because it's warm, you see, it's an engine. And it's gone down a bit at the front. And she's had a turn round, and she's gone to sleep. And there's a family of four in there with a cool box. And he's said don't anybody do anything. So they haven't. It's been an hour. They've had their sandwiches ever so quietly. And there's a queue. And the bonnet's gone cold, and she's opened one eye, and she's looked through the windscreen at him, as if to say, well, put it on again then. And he did. He did, he turned the key. He said it seemed rude not to."
SUBJECT = "a lioness asleep on the warm bonnet of a safari car"
PARTS = {"nucleus": "Thismaysting", "membrane": "Fronds", "cytoplasm": ("Grain", "even"), "sky": "Theycantseeme"}
ORIGIN = {
    "maker": "a living lioness who likes it warm",
    "today": "a family of four with a cool box",
    "needs": "a road in the Kruger, with a queue",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, SAVANNAH, LIONESS = W.TEAMS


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


def wheel_(w, c, n, R, tag, C, D):
    """a wheel seen along n"""
    g = W.unit(np.cross(n, Y + X * 0.01)); h = np.cross(g, n)
    for r, k, t, C1 in ((R, 22, 52, C), (R * 0.55, 12, 40, D), (R * 0.2, 5, 40, W.BLUE)):
        for i in range(k):
            a = i / k * math.tau; o = g * math.cos(a) + h * math.sin(a); p = c + o * r; w.part = tag; w.plate(p, n, o, (math.tau * r / k * 0.88, t, R * 0.34), C1) if 520 < np.linalg.norm(p) < 1108 else None


def lioness(w):
    P = curve([at(-720, 560, 80), at(-480, 640, 100), at(-120, 660, 110), at(220, 650, 150)], 600, 960, 20); tube_(w, P, [(0, 118), (0.15, 162), (0.6, 150), (1, 138)], "body", 38, 34, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else LIONESS, Z)
    c = at(400, 640, 330); f = W.unit(at(0.10, -0.32, 0.94)); s, u = hd(w, c, f, (156, 146, 142), 260, (32, 26, 32), lambda i, d: LIONESS)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 34 + f * 128, W.unit(f + s * m * 0.35), u, 54, CAR)
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 132 + u * 144 + o * 34, f, o, (24, 40, 34), W.BLUE if i % 2 else LIONESS)
        lump(w, c + s * m * 36 - u * 54 + f * 138, s, u, f, (48, 42, 38), 24, 26, lambda i, d: W.BLUE, "muzzle")
        for g in range(3):
            d = W.unit(s * m - u * (0.05 + 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 82 - u * 56 + f * 158 + d * (12 + 24 * k) for k in range(5)], 13, 13, 24, W.BLUE)
    w.part = "nose"; w.plate(c - u * 16 + f * 182, f, u, (54, 30, 32), CAR); w.plate(c - u * 44 + f * 184, f, u, (16, 28, 26), CAR)
    for x0, x1, y in ((260, 640, 500), (180, 250, 460)):                   # her chin on her paws
        A = curve([at(x0, 600, 190), at(x0 + 60, 520, 340), at(x1, y, 480)], 560, 1000, 20); tube_(w, A, [(0, 88), (1, 58)], "arm", 32, 24, lambda t, f1, i, q: LIONESS, Z)
        lump(w, A[-1] + at(6, -14, 30), X, Y, Z, (74, 44, 62), 30, 29, lambda i, d: W.BLUE if d[2] > 0.5 else LIONESS, "paw")
    lump(w, at(-560, 600, 210), X, Y, Z, (190, 138, 90), 90, 38, lambda i, d: LIONESS, "haunch"); L = curve([at(-520, 520, 300), at(-330, 480, 360), at(-120, 470, 380)], 560, 1000, 20); tube_(w, L, [(0, 74), (1, 48)], "leg", 30, 24, lambda t, f1, i, q: W.BLUE if t > 0.85 else LIONESS, Z)
    T = curve([at(-760, 540, 110), at(-930, 420, 220), at(-950, 160, 320), at(-860, -60, 380)], 640, 1080, 20); tube_(w, T, [(0, 50), (1, 32)], "tail", 26, 24, lambda t, f, i, q: LIONESS, Z); lump(w, at(-840, -120, 390), X, Y, Z, (52, 74, 50), 26, 28, lambda i, d: W.BLUE, "tuft")


def car(w):
    slab(w, "bonnet", at(0, 440, 170), X * 1240, Z * 520, 17, 7, ANY, lambda i, j: W.BLUE if i in (0, 16) or j == 6 else CAR, 26)
    for r, n, C in ((462, 38, W.BLUE), (536, 42, CAR)):                    # it's an engine
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "grille"; w.plate(o * r + Z * 250, Z, o, (math.tau * r / n * 0.88, 34, 64), C)
    for m in (-1, 1):
        slab(w, "wing", at(720 * m, 120, 230), X * 250, Y * 620, 4, 9, ANY, lambda i, j: W.BLUE if j == 6 else CAR, 26)
        disc_(w, at(730 * m, 180, 285), Z, 96, SAVANNAH, "lamp", 14, 40); wheel_(w, at(740 * m, -420, 230), Z, 210, "wheel", CAR, SAVANNAH)
        slab(w, "side", at(850 * m, 40, -170), Z * 700, Y * 560, 10, 8, ANY, lambda i, j: W.BLUE if j == 6 else CAR, 24)
    for q in range(3):
        w.part = "bumper"; rd(w, [at(-520 + 58 * k, -500 - 50 * q, 300) for k in range(19)], 44, 40, 54, lambda k, *_, q=q: W.BLUE if q == 1 else CAR, normal=Z)
    for q in range(4):                                                     # a family of four, not doing anything
        x = -450 + 300 * q; h = at(x, 560, -430); lump(w, h, X, Y, Z, (58, 66, 60), 42, 28, lambda i, d: CAR if d[1] > 0.4 else SAVANNAH, "family", 34)
    for a, b in ((at(-760, 480, -200), at(-560, 880, -470)), (at(760, 480, -200), at(560, 880, -470)), (at(-560, 880, -470), at(560, 880, -470))):
        n = max(8, int(np.linalg.norm(b - a) / 46)); w.part = "frame"; rd(w, [a + (b - a) * k / (n - 1) for k in range(n)], 40, 40, 44, CAR)


def savannah(w):
    slab(w, "ground", at(0, -760, 20), X * 1560, Z * 1000, 21, 13, ANY, lambda i, j: W.BLUE if i in (8, 12) and j % 2 else SAVANNAH, 26)
    for m in (-1, 1):                                                      # one of them flat trees
        b = at(880 * m, -700, -330)
        w.part = "trunk"; rd(w, [b + Y * 46 * k + X * m * 10 * math.sin(k * 0.6) for k in range(17)], 54, 50, 44, SAVANNAH, taper=lambda t: 1.2 - 0.5 * t)
        for j in range(3):
            n = 7 - 2 * j; w.part = "leaf"; [w.plate(at(840 * m + (k - (n - 1) / 2) * 62, 130 + 46 * j, -500), Z, Y, (57, 90, 42), W.BLUE if k % 4 == 1 else SAVANNAH) for k in range(n)]
    for q in range(26):
        x = -760 + 61 * q
        if abs(x) > 380:
            w.part = "grass"; rd(w, [at(x + 5 * k * math.sin(q), -720 + 30 * k, 440 - 20 * (q % 3)) for k in range(5 + q % 3)], 20, 24, 29, SAVANNAH, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    lioness(w)
    car(w)
    savannah(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "head", "paw", "arm", "leg", "haunch", "tuft", "tail", "body", "lamp", "grille", "wheel", "bonnet", "wing", "side", "bumper", "family", "frame", "trunk", "leaf", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(460, 620, 1260).tolist(), "target": at(300, 520, 280).tolist(), "fov": 78},
    "length": {"pos": at(-560, 720, 1080).tolist(), "target": at(-140, 560, 160).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Kestrel", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
