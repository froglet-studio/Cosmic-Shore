"""Two penguins side by side with the core between them, and one's got its flipper round the other.

They're looking at the lights.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguinlights"
SEED = 1767
NAME = "They Do Not Say Much but They Go Every Night"
DESCRIPTION = "There's a pier in Melbourne with rocks at the end, and there's penguins live in it, little ones, there's a thousand. And there's an old one, she's white on the back, and her husband's died. And there's a young one, and his wife has. And they've both come out of a night on to the same rock. You can see all of the city from there, over the water, it's all lit up. And they've stood there. And he's put his flipper round her. And they've stopped like that for hours, they just stand and look, and now and again she'll have a bit of a scratch. And there's a man with a camera went down three nights and he's not been allowed a light. And it went all round the world, that picture. They've not seen it. They're looking at the other thing. They think it's put on for them."
SUBJECT = "two widowed little penguins hugging and watching the city lights at St Kilda pier in Melbourne"
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Abitoverdressed", "cytoplasm": ("Minnow", "even"), "sky": "Rookery"}
ORIGIN = {
    "maker": "two living penguins who go every night",
    "today": "a man with a camera and no light",
    "needs": "the end of the pier at St Kilda, about eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CITY, ROCK, PENGUIN = W.TEAMS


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


def penguin(w, m, tag, k):
    P = curve([at(640 * m, -560, 130), at(690 * m, -300, 130), at(665 * m, 60, 140), at(610 * m, 320, 160)], 600, 980, 20); C = lambda t, f, i, q: PENGUIN
    b = B.Body(B.path(P), [(0, 140 * k), (0.3, 205 * k), (0.7, 180 * k), (1, 108 * k)], [(0, 140 * k), (0.3, 190 * k), (0.7, 170 * k), (1, 105 * k)], back=Z)
    skin(w, b, len(P), 40, 26, lambda t, f, i, q: (tag + "body", W.BLUE if math.cos(f) > 0.42 and 0.06 < t < 0.93 else PENGUIN))
    c = at(575 * m, 480 + 30 * (m > 0), 190); f = W.unit(at(-0.62 * m, 0.10, 0.78)); s, u = hd(w, c, f, (122 * k, 120 * k, 126 * k), 170, (33, 26, 33), lambda i, d: W.BLUE if d[1] < -0.45 and d[2] > 0 else PENGUIN, tag + "head")
    w.part = tag + "bill"; rd(w, [c + f * (128 * k + 23 * j) - u * (6 + 3 * j * j) for j in range(5)], 52, 46, 22, lambda j, *_: CITY, taper=lambda t: 1.2 - 0.7 * t)
    for g in (-1, 1):
        w.part = tag + "eye"; e = c + s * g * 100 * k + u * 34 + f * 66; o = W.unit(e - c)
        for i in range(8):
            a = i / 8 * math.tau; x = W.unit(np.cross(o, u)); y = np.cross(x, o); w.plate(e + o * 14 + (x * math.cos(a) + y * math.sin(a)) * 30, o, x * math.cos(a) + y * math.sin(a), (21, 24, 24), CITY)
        w.plate(e + o * 22, o, u, (26, 22, 26), W.BLUE)
    for g in (-1, 1):
        w.part = tag + "foot"
        for h in (-1, 0, 1):
            rd(w, [at(650 * m + 78 * g + 20 * h * j, -745, 170 + 27 * j) for j in range(5)], 34, 30, 25, CITY)


def penguins(w):
    penguin(w, 1, "l", 1.06)
    penguin(w, -1, "r", 0.96)
    for r in range(4):                                                     # he's put his flipper round her
        w.part = "flipper"; V = list(curve([at(560, 200 - 30 * r, 340 - 6 * r), at(320, 430 - 34 * r, 400), at(0, 520 - 34 * r, 400), at(-330, 420 - 34 * r, 380), at(-560, 180 - 26 * r, 350)], 540, 800, 26)); V = V[:len(V) - 3 * abs(r - 1)]
        rd(w, V, 40, 28, 25, lambda k, *_, r=r: W.BLUE if r == 3 else PENGUIN, normal=Z)
    for m in (-1, 1):
        for r in range(3):
            w.part = "far"; rd(w, [at((830 + 20 * r + 5 * k) * m, 200 - 36 * k - 10 * r, 130 + 46 * r) for k in range(12 - 2 * r)], 46, 26, 34, lambda k, *_: W.BLUE if k > 8 else PENGUIN, normal=X * m)


def city(w):                                                               # they think it's put on for them
    for q in range(17):
        x = -920 + 115 * q; H = (3, 5, 4, 8, 6, 10, 5, 9, 12, 7, 11, 5, 8, 4, 6, 3, 4)[q]
        for j in range(H):
            for i in (-1, 0, 1):
                p = at(x + 34 * i, 560 + 44 * j - 0.00028 * x * x, -350); w.part = "city"; w.plate(p, Z, Y, (29, 34, 36), W.BLUE if (q * 7 + 3 * j + i) % 5 == 0 else CITY) if 560 < np.linalg.norm(p) < 1108 else None
        for j in range(9):                                                 # and again in the water
            p = at(x + 12 * math.sin(j * 1.7 + q), -40 - 62 * j, -400 + 30 * j); w.part = "shine"; w.plate(p, W.unit(Z + Y * 0.8), X, (74 - 4 * j, 22, 24), W.BLUE if (q + j) % 3 else CITY) if 560 < np.linalg.norm(p) < 1108 else None


def rocks(w):
    for q in range(26):
        x = -900 + 72 * q; z = 170 + 130 * math.sin(q * 2.4); r = 82 + 26 * math.sin(q * 1.7); c = at(x, -850 + 24 * math.sin(q * 3.1), z)
        if np.linalg.norm(c) < 1040:
            lump(w, c, X, Y, Z, (r, r * 0.66, r), 46, r * 0.42, lambda i, d: W.BLUE if i % 7 == 0 else ROCK, "rock", 34)
    for q in range(16):
        c = at(-640 + 86 * q, -800, -200 + 60 * math.sin(q * 1.9)); lump(w, c, X, Y, Z, (74, 52, 74), 34, 33, lambda i, d: W.BLUE if i % 7 == 0 else ROCK, "rock", 34)


def build(w):
    penguins(w)
    rocks(w)
    city(w)
    T = ("l", "r")
    B.first(w, *[t + e for e in ("eye", "bill", "head", "foot") for t in T], "flipper", "far", "lbody", "rbody", "rock", "city", "shine")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "his": {"pos": at(560, 620, 1200).tolist(), "target": at(460, 360, 180).tolist(), "fov": 78},
    "city": {"pos": at(-120, 900, 1120).tolist(), "target": at(0, 640, -200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crab", "Time"), ("Gull", "Charge"), ("Squid", "Space"))]
HIVES = []
