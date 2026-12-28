"""A shark on its back over the core with a hand on its nose, fast asleep.

It's gone. You could do anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sharkhypnotised"
SEED = 1829
NAME = "Ask It What It Had for Its Breakfast"
DESCRIPTION = "If you turn a shark upside down it goes to sleep. It isn't tired. It's just what happens. And there's a lady, a diver, she'd go down with a bit of fish, and there's a big one come for it, and she'd put her hand on its nose. And she's stroked it. And it's gone all soft, and she's tipped it over, and it's laid there in the water with its mouth a bit open. For a quarter of an hour. And it's eleven foot long. And she's got hooks out of them like that, she's had two hundred out. She's got her whole arm in. And then she lets go and it rolls over, and it has a look round, as if it's missed its stop. And they've started queueing up. There's one comes and puts its head in her lap, and it hasn't got a hook. It just likes to go off."
SUBJECT = "tonic immobility, a diver putting a shark to sleep upside down"
PARTS = {"nucleus": "Suds", "membrane": "Nobodysaidanything", "cytoplasm": ("Bubbles", "even"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "a living shark who's gone all soft",
    "today": "a diver with her whole arm in",
    "needs": "a reef in the Bahamas, with a queue",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
REEF, DIVER, SHARK = W.TEAMS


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


def shark(w):                                                              # it's laid there with its mouth a bit open
    P = curve([at(840, 330, 60), at(660, 560, 60), at(330, 690, 60), at(-60, 710, 50), at(-440, 620, 40), at(-760, 420, 20), at(-930, 180, 0)], 600, 1080, 17)
    tube_(w, P, [(0, 84), (0.12, 150), (0.38, 196), (0.65, 132), (1, 34)], "body", 40, 15, lambda t, a, i, q: W.BLUE if math.cos(a) * 0 + (q % 24 in (5, 6, 7)) and t < 0.85 else (REEF if (3 * i + 5 * q) % 29 == 0 else SHARK), Z)
    n0 = len(P); d = W.unit(P[3] - P[9]); g = W.unit(np.cross(d, Z)); g = g if g @ Y > 0 else -g
    c = P[6] + g * 120                                                     # upside down, so it's on the top
    for i in range(17):
        a = math.radians(-150 + 300 * i / 16) if False else math.pi * (i / 16); o = d * math.sin(a) * 1.0 + Z * math.cos(a) * 1.1; w.part = "lip"; w.plate(c + o * 104 + g * 24, W.unit(g + o * 0.3), W.unit(o), (34, 40, 32), W.BLUE); 
        if i % 2:
            w.part = "tooth"; w.plate(c + o * 70 + g * 34, W.unit(g), W.unit(o), (24, 34, 26), W.BLUE)
    for z in (-1, 1):
        e = P[5] + Z * z * 150 * 0.95 + g * -20; eye_(w, e, W.unit(Z * z), g, 44, REEF)
        for k in range(4):
            b = P[int(n0 * (0.24 + 0.022 * k))]; w.part = "gill"; rd(w, [b + Z * z * 178 + g * 26 * (j - 1.5) for j in range(4)], 15, 36, 25, W.BLUE, normal=Z)
        b = P[int(n0 * 0.36)]; e1 = W.unit(at(-0.62, 0.62, 0.5 * z)); w.part = "fin"; rd(w, [b + Z * z * 130 + e1 * 34 * k for k in range(10)], 170, 40, 33, lambda k, *_: W.BLUE if k == 9 else SHARK, taper=lambda t: 1.05 - 0.75 * t, normal=Z)
    b = P[int(n0 * 0.46)]; w.part = "fin"; rd(w, [b - Y * 0 + g * -150 + (g * -1 - d * 0.7) * 27 * k for k in range(5)], 150, 44, 30, lambda k, *_: W.BLUE if k == 4 else SHARK, taper=lambda t: 1.0 - 0.6 * t, normal=Z)
    for sgn, L in ((1, 9), (-1, 6)):
        e = W.unit(at(-0.55, -0.2, 0) + at(0.3, -1.0, 0) * sgn * 0.9) if sgn > 0 else W.unit(at(-0.9, 0.55, 0)); w.part = "tail"; rd(w, [P[-3] + e * 36 * k for k in range(1, L)], 96, 42, 35, lambda k, *_, L=L: W.BLUE if k == L - 2 else SHARK, taper=lambda t: 1.1 - 0.7 * t, normal=Z)


def diver(w):
    B0 = curve([at(860, -640, 190), at(850, -380, 190), at(830, -120, 190)], 620, 1100, 20); tube_(w, B0, [(0, 92), (0.5, 104), (1, 84)], "suit", 34, 34, lambda t, a, i, q: W.BLUE if i % 7 == 0 else DIVER, Z)
    c = at(850, 50, 230); f = W.unit(at(-0.35, 0.45, 0.82)); s, u = hd(w, c, f, (92, 96, 92), 120, (32, 40, 32), lambda i, d: DIVER)
    for i in range(14):
        a = i / 14 * math.tau; v = s * math.cos(a) * 1.3 + u * math.sin(a); w.part = "mask"; w.plate(c + f * 96 + u * 14 + v * 56, f, W.unit(v), (28, 50, 26), W.BLUE)
    A = curve([at(760, -110, 300), at(600, 60, 380), at(570, 330, 380), at(640, 520, 300)], 560, 1000, 22); tube_(w, A, [(0, 52), (1, 40)], "sleeve", 28, 40, lambda t, a, i, q: DIVER, Z)      # and she'd put her hand on its nose
    for g in range(4):
        w.part = "hand"; rd(w, [at(630 + 25 * (g - 1.5), 560 + 24 * k, 300 - 6 * k) for k in range(4)], 21, 44, 24, W.BLUE)
    lump(w, at(960, -300, 40), X, Y, Z, (56, 170, 56), 44, 36, lambda i, d: W.BLUE if abs(d[1]) < 0.12 else DIVER, "bottle", 40)
    for q in range(9):
        p = at(870 + 30 * math.sin(q * 1.7), 200 + 74 * q * 0.8, 330 - 30 * q); r = 22 + 3 * (q % 3); w.part = "bubble"
        if np.linalg.norm(p) < 1090:
            for i in range(8):
                a = i / 8 * math.tau; v = X * math.cos(a) + Y * math.sin(a); w.plate(p + v * r, Z, v, (18, 34, 16), DIVER)


def reef(w):
    for j in range(8):
        r = 300 + 104 * j; n = int(math.tau * r / 104)
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -690 + 46 * math.sin(3 * a + j), r * math.sin(a)); w.part = "sand"
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Y + X * 0.2 * math.cos(3 * a)), X, (98, 13, 98), W.BLUE if (i + 3 * j) % 8 == 0 else REEF)
    for q, (x, z, k) in enumerate(((-700, 380, 1.1), (-420, 620, 0.8), (-860, -60, 1.0), (330, 680, 0.8), (-300, -720, 1.2))):
        for g in range(7):
            a = g / 7 * math.tau; d = W.unit(at(0.5 * math.cos(a), 1, 0.5 * math.sin(a))); w.part = "coral"; rd(w, [at(x, -640, z) + d * 40 * k * i for i in range(1, 7)], 38 * k, 34, 38 * k, lambda i, *_: W.BLUE if i == 5 else REEF, taper=lambda t: 1.1 - 0.5 * t)
    for q in range(3):                                                     # they've started queueing up
        p = at(-330 - 210 * q, -340 - 40 * q, 470 - 130 * q); w.part = "queue"
        for i in range(9):
            t = i / 8; r = 52 * math.sin(math.pi * (0.12 + 0.8 * t)) + 6
            for h in range(8):
                a = h / 8 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.plate(p + X * (120 - 30 * i) + o * r, W.unit(o), X, (math.tau * r / 8 * 0.88, 22, 27), W.BLUE if h in (3, 4, 5) else SHARK)
        rd(w, [p + Y * (54 + 22 * k) - X * 14 * k for k in range(3)], 50, 30, 21, SHARK, normal=Z, taper=lambda t: 1.1 - 0.7 * t); rd(w, [p - X * (150 + 20 * k) + Y * 24 * k for k in range(3)], 38, 30, 24, SHARK, normal=Z)


def build(w):
    shark(w)
    diver(w)
    reef(w)
    B.first(w, "tooth", "lip", "eye", "hand", "mask", "gill", "head", "sleeve", "fin", "tail", "body", "bubble", "bottle", "suit", "queue", "coral", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 700, 1160).tolist(), "target": at(500, 440, 160).tolist(), "fov": 78},
    "queue": {"pos": at(-560, -240, 1100).tolist(), "target": at(-300, -280, 160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Crab", "Charge"), ("Seahorse", "Space"))]
HIVES = []
