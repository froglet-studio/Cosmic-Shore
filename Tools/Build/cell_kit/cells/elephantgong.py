"""An elephant with a drumstick in its trunk, and the core's the gong.

It's in the band. It isn't the loudest.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantgong"
SEED = 1673
NAME = "He Comes In a Bit Early"
DESCRIPTION = "There's an elephant hospital, and there's a chap from New York, he's a musician, he plays the violin so you'd leave. And he says to the man, they like music, they come and stand near the radio. So let's get them some instruments. And they've made them big ones. There's a gong off a sawmill. There's a harmonica, they do that with the end of the trunk. There's a thing like a xylophone, it's as long as a bus, it's made of iron pipes so they don't eat it. And nobody told them what to play. So there's one starts. It's got a stick in its trunk, it goes bong, and it shuts its eyes, and it goes bong. It keeps time better than he does. It's got very slightly quicker by the end. And there's one at the back with a tambourine. And he put a wrong note on the xylophone, he did it on purpose, and she tried it once and she wouldn't touch it. And then one day she wouldn't stop. They've done three records."
SUBJECT = "Thai Elephant Orchestra playing gongs and drums at Lampang"
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Hecametostay", "cytoplasm": ("Ring", "even"), "sky": "Readyornotthen"}
ORIGIN = {
    "maker": "a living elephant, and a gong off a sawmill",
    "today": "a violinist from New York",
    "needs": "a clearing in the north of Thailand, just before tea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAND, GONG, ELEPHANT = W.TEAMS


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


def elephant(w):
    c = at(0, 760, 20); f = W.unit(at(0.05, -0.18, 0.98)); s, u = hd(w, c, f, (270, 240, 220), 420, (46, 20, 46), lambda i, d: W.BLUE if i % 17 == 0 else ELEPHANT)
    for m in (-1, 1):
        eye_(w, c + s * m * 196 + u * 6 + f * 140, W.unit(f + s * m * 0.7), u, 50, GONG)
        for j in range(8):                                                 # and it shuts its eyes
            for i in range(9 - max(0, j - 4)):
                p = at(m * (330 + 66 * i), 990 - 84 * j - 0.00065 * (62 * i) ** 2 * (1 if j < 3 else 0.3), 40 - 0.00022 * (62 * i) ** 2 + 20 * math.sin(i + 0.5 * j)); w.part = "ear"
                if 500 < np.linalg.norm(p) < 1108:
                    w.plate(p, W.unit(Z + X * m * 0.25), Y, (61, 34, 79), W.BLUE if i == 8 - max(0, j - 4) or (i + j) % 9 == 0 else ELEPHANT)
        w.part = "tusk"; T = curve([c + s * m * 130 + f * 190 - u * 130, at(m * 250, 500, 420), at(m * 300, 400, 520), at(m * 290, 360, 640)], 540, 1000, 21); w.rod(list(T), 44, 42, 21, W.BLUE, taper=lambda t: 1.4 - 0.9 * t)
        L = curve([at(m * 420, 420, -330), at(m * 620, 60, -260), at(m * 660, -330, -200), at(m * 650, -690, -170)], 560, 1000, 25); tube_(w, L, [(0, 170), (0.5, 150), (1, 158)], "leg", 44, 19, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
        for g in range(-1, 3):
            w.part = "nail"; w.plate(at(m * 650 - 60 + 45 * g, -720, 0), Z, Y, (38, 28, 48), W.BLUE)
    T = curve([c + f * 200 - u * 90, at(-40, 600, 330), at(-330, 560, 340), at(-640, 330, 330), at(-760, 0, 350), at(-690, -260, 420), at(-520, -330, 500)], 560, 1000, 22); tube_(w, T, [(0, 92), (0.4, 70), (1, 40)], "trunk", 32, 16, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z)
    e = T[-1]; w.part = "stick"; d = W.unit(at(0.55, 0.62, -0.10)); rd(w, [e + d * 26 * k for k in range(-5, 12)], 34, 34, 27, GONG); w.part = "mallet"; ball(w, e + d * 330, (X, Y, Z), (62, 62, 62), 54, (28, 24, 28), lambda i, d1: W.BLUE if i % 4 == 0 else GONG)


def band(w):
    for r, k, C in ((508, 44, GONG), (556, 40, W.BLUE), (600, 40, GONG)):  # there's a gong off a sawmill
        n = int(math.tau * r / 66)
        for i in range(n):
            a = (i + 0.5) / n * math.tau; w.part = "gong"; w.plate(ring(a, r, -30), Z, ring(a, 1), (math.tau * r / n * 0.87, 40, k), C)
    for i in range(-7, 8):                                                 # it's as long as a bus
        x = 116 * i; h = 300 - 14 * i; z = 560 - 0.00034 * x * x; w.part = "pipe"; rd(w, [at(x, -560, z - h / 2 + 40 + 40 * k) for k in range(int(h / 40))], 74, 66, 38, lambda k, *_: W.BLUE if k in (0, int(h / 40) - 1) else GONG if i % 2 else BAND)
    for m in (-1, 1):
        rd(w, [at(58 * i, -620, 430 + 200 * (m > 0) - 0.00034 * (58 * i) ** 2) for i in range(-15, 16)], 50, 40, 56, BAND); D = at(m * 850, -430, 330); w.part = "drum"
        for j in range(5):
            r = 118 + 16 * math.sin(math.pi * j / 4)
            for i in range(16):
                a = i / 16 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = D + o * r + Y * (44 * j - 88); w.plate(p, o, Y, (math.tau * r / 16 * 0.86, 24, 40), W.BLUE if j in (0, 4) else BAND) if np.linalg.norm(p) < 1106 else None
        w.plate(D + Y * 100, Y, X, (150, 22, 150), W.BLUE)
    for i in range(560):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 560); p = at(r * math.cos(a), -790 + 22 * math.sin(1.3 * i), r * math.sin(a)); w.part = "clearing"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + ring(2.0 * i, 0.3)), X, (58, 24, 58), W.BLUE if i % 9 == 0 else BAND)


def build(w):
    elephant(w)
    band(w)
    B.first(w, "eye", "mallet", "stick", "tusk", "trunk", "nail", "head", "ear", "gong", "leg", "pipe", "drum", "clearing")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 820, 1240).tolist(), "target": at(0, 680, 120).tolist(), "fov": 82},
    "trunk": {"pos": at(-760, -60, 1140).tolist(), "target": at(-420, 40, 460).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Egret", "Space"))]
HIVES = []
