"""A family of capybaras going over a zebra crossing that goes all the way round the core, so they've not got to the other side yet.

The cars have stopped.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "capycrossing"
SEED = 1776
NAME = "They Were Here Before the Houses Were"
DESCRIPTION = "There's a very nice estate outside Buenos Aires, it's got a gate and a man on it. And they built it on a marsh. And it was some capybaras' marsh. They're like a guinea pig that's been left in the wash. And they've come back. There's four hundred of them. They're on the lawns, they've had all of the begonias, there's one been in a paddling pool since Tuesday. And they go over the road on the crossing. There's a sign been put up. There's the big one at the front, and then her sister, and then all of the little ones in a line, and an uncle. And there's a man in a very expensive car, he's late, he's got his hand over the horn. And he's not pressed it. You can't. They don't hurry and they don't look at you. They've got to the middle and one of them's sat down."
SUBJECT = "capybaras crossing a zebra crossing in a gated estate, Nordelta"
PARTS = {"nucleus": "Theymatch", "membrane": "Topfloorfront", "cytoplasm": ("Petal", "even"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "a living capybara family who were there first",
    "today": "a man on a gate",
    "needs": "a new estate on an old marsh outside Buenos Aires",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOUSE, ROAD, CAPYBARA = W.TEAMS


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


def capy(w, a, r, k, tag):
    """one of them, seen from on top, going round"""
    o = X * math.cos(a) + Y * math.sin(a); t = Y * math.cos(a) - X * math.sin(a); c = o * r + Z * (30 + 70 * k)
    q0 = np.linspace(-172, 196, 7) * k; tube_(w, W.resample(np.array([c + t * v - o * v * v / 1500 for v in q0]), 21), [(0, 46 * k), (0.12, 84 * k), (0.4, 100 * k), (0.8, 92 * k), (1, 66 * k)], tag, 30 + 8 * k, 25, lambda u, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else CAPYBARA, Z)
    h = c + t * 280 * k - o * 54 * k + Z * 30 * k; f = W.unit(t - o * 0.40)
    tube_(w, W.resample(np.array([h + f * v * k for v in (-70, -20, 40, 100)]), 20), [(0, 56 * k), (0.4, 64 * k), (1, 48 * k)], "head", 30, 25, lambda u, fa, i, q: W.BLUE if u > 0.8 else CAPYBARA, Z)
    s = W.unit(np.cross(Z, f))
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + s * m * 40 * k + f * 14 * k + Z * 76 * k, W.unit(Z + s * m * 0.6), f, (26 * k + 5, 30, 26 * k + 5), HOUSE)
        w.part = "ear"; w.plate(h + s * m * 48 * k - f * 58 * k + Z * 72 * k, W.unit(Z + s * m * 0.5), f, (30 * k, 26, 24 * k), W.BLUE)
        for g in (-1, 1):                                                  # one foot in front of the other
            w.part = "foot"; q = c + o * m * 104 * k + t * (g * 92 + m * g * 34) * k - Z * 56 * k; w.plate(q + o * m * 28 * k, Z, t, (38 * k, 30, 60 * k), CAPYBARA)


def family(w):
    a = 1.9
    for k, gap, r in ((1.22, 0, 715), (1.1, 0.92, 705), (0.60, 0.70, 700), (0.55, 0.46, 715), (0.58, 0.46, 695), (0.52, 0.45, 715), (0.58, 0.45, 700), (1.14, 0.72, 712), (1.0, 0.92, 705)):
        a -= gap; capy(w, a, r, k, "body")


def road(w):
    n = 44
    for i in range(n):                                                     # and it never gets there
        a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a)
        for j in range(8):
            r = 520 + 52 * j; w.part = "stripe" if i % 2 else "road"; w.plate(o * r - Z * 110, Z, o, (math.tau * r / n * (0.86 if i % 2 else 0.80), 14, 47), W.BLUE if i % 2 else ROAD)


def houses(w):
    for g in range(9):                                                     # with a pool each, and a gate
        a = g / 9 * math.tau + 0.2; o = X * math.cos(a) + Y * math.sin(a); t = Y * math.cos(a) - X * math.sin(a); c = o * 1005 - Z * 80
        for m in (-1, 1):
            for i in range(4):
                for j in range(4):
                    w.part = "roof"; w.plate(c + t * 52 * (i - 1.5) + o * m * (14 + 27 * j) + Z * (150 - 24 * j), W.unit(Z + o * m * 0.9), t, (49, 30, 35), W.BLUE if j == 3 else HOUSE)
        for i in range(4):
            w.part = "house"; w.plate(c + t * 52 * (i - 1.5) - o * 92 + Z * 26, o, t, (48, 30, 62), W.BLUE if i in (0, 3) else HOUSE)
        b = o * 985 + t * 235 - Z * 80                                     # he's late
        if g % 2 == 0:
            for i in range(3):
                for j in range(5):
                    w.part = "car"; w.plate(b + t * 40 * (i - 1) + o * 40 * (j - 2) + Z * (46 if 0 < j < 4 else 14), Z, o, (37, 34, 37), W.BLUE if j == 1 else ROAD)
            for m in (-1, 1):
                w.part = "lamp"; w.plate(b + t * 40 * m - o * 106 + Z * 10, o, Z, (30, 24, 30), W.BLUE)
        else:
            for i in range(9):
                u = i / 9 * math.tau; q = o * math.cos(u) * 0.7 + t * math.sin(u); w.part = "pool"; w.plate(b + q * 70, Z, W.unit(q), (44, 30, 34), HOUSE if i % 3 else W.BLUE)


def build(w):
    family(w)
    road(w)
    houses(w)
    B.first(w, "eye", "ear", "head", "body", "foot", "lamp", "car", "roof", "house", "pool", "stripe", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "front": {"pos": at(-300, 620, 1160).tolist(), "target": at(-120, 560, 60).tolist(), "fov": 84},
    "line": {"pos": at(640, -420, 1080).tolist(), "target": at(380, -260, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Dragonfly", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
