"""An opossum sat on the floor of a cake shop with the core for its belly, and nothing left on the bottom two shelves.

It can't get up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "possumbakery"
SEED = 1773
NAME = "It Has Had All of the Ones With Jam In"
DESCRIPTION = "There's a cake shop in Florida and they've come in at six to do the buns, and there's a possum on the floor. And it's sat up against the cabinet with its legs out. And it's got icing on it. And they thought it was poorly. So they've rung a lady, and she's come with a box, and she's picked it up, and it's groaned. She's had a feel. And she's had a look along the shelves, and she's counted. It'd had twenty two. It'd had all of the ones with jam in and it'd had a bite out of the ones with nuts and put them back. She's said it's not poorly, it's just got to sit there for a bit. So they put it on a diet. And they put it on a cake, and all. They sold hundreds. There's a queue. It had a little photograph took, it's not sorry."
SUBJECT = "an opossum too full to move after eating pastries in a Florida bakery"
PARTS = {"nucleus": "Andopenwide", "membrane": "Fairsfair", "cytoplasm": ("Petal", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living opossum, full",
    "today": "a lady who came with a box",
    "needs": "a cake shop in Florida, at six in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, CAKE, POSSUM = W.TEAMS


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


def possum(w):
    c = at(0, 660, 270); f = W.unit(at(0.10, -0.50, 0.86)); s, u = hd(w, c, f, (168, 158, 158), 290, (34, 26, 34), lambda i, d: W.BLUE if d[2] > 0.05 and not (abs(d[0]) < 0.10 and d[1] > 0.3) else POSSUM)
    w.part = "muzzle"
    for g in range(5):
        R = 78 - 11 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a) * 0.85; w.part = "muzzle"; w.plate(c + f * (150 + 30 * g) - u * (24 + 6 * g) + o * R, W.unit(o + f * 0.3), f, (math.tau * R / 10 * 0.88, 26, 29), W.BLUE)
    lump(w, c + f * 306 - u * 56, s, u, f, (30, 26, 24), 14, 23, lambda i, d: CAKE, "nose")
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 34 + f * 138, W.unit(f + s * m * 0.45), u, 48, SHOP)
        lump(w, c + s * m * 138 + u * 128 - f * 20, s, u, f, (66, 66, 26), 40, 29, lambda i, d: W.BLUE if d[1] > 0.62 else SHOP, "ear")
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.25 * g)); w.part = "whisker"; rd(w, [c + f * 232 - u * 44 + s * m * 60 + d * (14 + 25 * k) for k in range(6)], 13, 13, 25, W.BLUE)
        P = curve([at(150 * m, 600, 40), at(470 * m, 460, 30), at(670 * m, 130, 40), at(660 * m, -240, 80), at(450 * m, -520, 120)], 590, 900, 20); tube_(w, P, [(0, 130), (0.5, 170), (1, 150)], "body", 40, 26, lambda t, f1, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else POSSUM, Z)
        A = curve([at(400 * m, 470, 220), at(590 * m, 230, 330), at(520 * m, 10, 420), at(330 * m, -80, 470)], 560, 900, 19); tube_(w, A, [(0, 82), (1, 50)], "arm", 32, 25, lambda t, f1, i, q: POSSUM, Z)
        for g in range(4):                                                 # both hands on it
            w.part = "hand"; rd(w, [at((330 - 24 * k) * m, -80 + 30 * (g - 1.5) * (1 + 0.16 * k), 474 + 4 * k) for k in range(5)], 21, 26, 24, W.BLUE)
        L = curve([at(480 * m, -500, 240), at(420 * m, -560, 420), at(400 * m, -520, 600)], 600, 940, 20); tube_(w, L, [(0, 92), (1, 62)], "leg", 34, 25, lambda t, f1, i, q: POSSUM, Y)
        e = at(400 * m, -470, 640); lump(w, e, X, Y, Z, (60, 84, 40), 44, 30, lambda i, d: W.BLUE, "foot")
        for g in range(5):
            a = math.radians(90 + 32 * (g - 2)); d = X * math.cos(a) + Y * math.sin(a); w.part = "toe"; rd(w, [e + d * (84 + 22 * k) for k in range(3)], 22, 26, 21, W.BLUE)
    T = curve([at(-560, -640, 140), at(-800, -660, 200), at(-930, -480, 240), at(-860, -300, 280), at(-740, -380, 330)], 600, 1090, 20); tube_(w, T, [(0, 46), (1, 26)], "tail", 26, 24, lambda t, f1, i, q: W.BLUE if i % 4 else POSSUM, Z)


def croissant(w, c, k, a):
    d = X * math.cos(a) + Y * math.sin(a); e = Y * math.cos(a) - X * math.sin(a)
    for i in range(9):
        t = -1.15 + 2.3 * i / 8; w.part = "cake"; w.plate(c + (d * math.sin(t) + e * (math.cos(t) - 0.6)) * 62 * k, Z, W.unit(d * math.sin(t) + e * math.cos(t)), (21 * k, 58, (66 - 32 * abs(t) / 1.15) * k), W.BLUE if i % 3 == 1 else CAKE)


def bun(w, c, k):
    for q in range(3):
        R = (56 - 16 * q) * k; n = 10 - 2 * q
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "cake"; w.plate(c + o * R + Y * 25 * q * k, W.unit(o + Y * 0.6 * q), Y, (math.tau * R / n * 0.86, 40, 27 * k), W.BLUE if q == 1 else CAKE)
    w.part = "cherry"; w.plate(c + Y * 76 * k, Y, X, (26 * k, 26, 26 * k), SHOP)


def shop(w):
    for j, (y, full) in enumerate(((740, 1), (500, 1), (250, 1), (0, 0), (-250, 0))):
        for m in (-1, 1):
            x0 = 330 if y > 700 else 560 if y > 400 else 760; x1 = min(1040, math.sqrt(1080 ** 2 - y * y))
            n = max(3, round((x1 - x0) / 60)); slab(w, "shelf", at(m * (x0 + x1) / 2, y, -120), X * (x1 - x0), Z * 230, n, 4, ANY, lambda i, k: W.BLUE if k == 3 and i % 2 else SHOP, 30)
            if full:
                g = int((x1 - x0) / 170)
                for q in range(max(1, g)):
                    p = at(m * (x0 + 90 + 176 * q), y + 86, 10)
                    (croissant(w, p, 1.4, 0.0) if (q + j) % 2 else bun(w, p - Y * 40, 1.4)) if np.linalg.norm(p) < 1040 else None
            else:
                for q in range(3):
                    p = at(m * (800 + 70 * q), y + 32, -60 + 30 * q); w.part = "crumb"; w.plate(p, Y, X, (26, 22, 26), CAKE)
    for m in (-1, 1):
        w.part = "upright"; rd(w, [at(740 * m, -320 + 56 * k, -240) for k in range(20)], 44, 44, 53, lambda k, *_: W.BLUE if k % 5 == 0 else SHOP)
    slab(w, "floor", at(0, -870, 60), X * 1240, Z * 900, 14, 10, ANY, lambda i, j: W.BLUE if (i + j) % 2 else CAKE, 40)
    for x, y, k, a in ((650, -640, 1.5, 0.4), (200, -690, 1.5, 0.2), (-150, -710, 1.5, -0.3)):   # it couldn't
        croissant(w, at(x, y, 330), k, a)
    for q in range(30):
        w.part = "crumb"; w.plate(at(900 * ((q * 0.618) % 1) - 450, -800, 150 + 420 * ((q * 0.7549) % 1)), Y, X, (24, 24, 24), CAKE)


def build(w):
    possum(w)
    shop(w)
    B.first(w, "nose", "eye", "ear", "muzzle", "whisker", "head", "hand", "toe", "foot", "arm", "leg", "tail", "body", "cherry", "cake", "crumb", "shelf", "upright", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 560, 1260).tolist(), "target": at(20, 560, 260).tolist(), "fov": 78},
    "cakes": {"pos": at(760, 420, 1100).tolist(), "target": at(420, 300, 40).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
